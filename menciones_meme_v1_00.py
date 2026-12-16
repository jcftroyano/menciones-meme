#!/usr/bin/env python3
"""
Menciones meme v1_00 (16-dic-2026)
Graba cada 10 min las menciones de Reddit (ApeWisdom, ventana móvil de 24 h) y
marca señales de COMPRA (aceleración de menciones) y VENTA (agotamiento tras la
compra). NO opera: solo guarda señales para evaluarlas en papel durante meses.

Fases: pre 4:00-9:30, sesion 9:30-16:00, post 16:00-20:00, noche, finde (hora NY).
Uso:
  python menciones_meme_v1_00.py            -> captura + señales (cada 10 min)
  python menciones_meme_v1_00.py --evaluar  -> rellena rentabilidades (1 vez al día, tras el cierre USA)
  python menciones_meme_v1_00.py --resumen  -> imprime el resumen de resultados

Requisitos: pip install requests pandas yfinance tzdata
Avisos opcionales por Telegram: variables de entorno MM_TG_TOKEN y MM_TG_CHAT.
"""
import argparse, csv, json, os, sys, time, hashlib, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

VERSION = "v1_00"
CARPETA = Path(__file__).resolve().parent / "datos"
NY = ZoneInfo("America/New_York")
UTC = dt.timezone.utc
API = "https://apewisdom.io/api/v1.0/filter/all-stocks/page/{p}"
PAGINAS = 12  # todo el ranking de ApeWisdom (~800-1.000 tickers); para al llegar a una página vacía

# ---------------- REGLA FIJADA DE ANTEMANO (16-dic-2026) ----------------
# No tocar estos números: si se cambian, nueva versión (v1_01) y se anota la fecha.
MIN_HORA = 15        # COMPRA: menciones estimadas en la última hora >= 15
MULT_BASE = 5.0      # COMPRA: r1h >= 5 x media horaria del día anterior
MULT_ACEL = 2.0      # COMPRA: r1h >= 2 x la hora anterior (acelera)
FRAC_AGOT = 0.4      # VENTA: r1h <= 40 % del pico de r1h desde la compra...
DIAS_AGOT = 3        # ...dentro de los 3 días siguientes a la compra, y r1h < hora anterior
SESION = (dt.time(9, 30), dt.time(16, 0))    # sesión regular USA (hora NY)
PRE = dt.time(4, 0); POST = dt.time(20, 0)   # premarket 4:00-9:30, post 16:00-20:00 NY
# Juan 16-dic: graba 24 h todos los días; señales lunes-viernes a cualquier hora, marcadas por fase.
# Fin de semana solo graba (no hay dónde operar).
COSTE_IDA_VUELTA = 0.004                     # 0,4 % supuesto (spread CFD acciones pequeñas)
TOL_MIN = 15                                 # tolerancia al buscar la foto de hace 1 h / 2 h (cron de GitHub se retrasa)
EXCLUIR = set((
    "SPY QQQ IWM DIA VOO VTI TQQQ SQQQ SPX NDX VIX UVXY SOXL SOXS TSLL NVDL SPXL SPXS "
    "DTE CD API YOU AM IT ID CSV FOR FCF ALL LINK ES VC CEO USA AI DD ATH EPS IPO ETF "
    "GDP CPI FED FOMC IMO YOLO OP PM EV RSI MACD ER"
).split())
MEGA = set((  # grandes valores: no son "meme" aunque se hable mucho de ellos
    "NVDA AAPL MSFT AMZN GOOGL GOOG META TSLA AVGO BRK.B ORCL AMD NFLX JPM V MA LLY "
    "UNH XOM WMT COST TSM ASML BAC JNJ PG HD KO PEP MU INTC"
).split())
# -------------------------------------------------------------------------

F_SNAP_DIR = CARPETA / "snapshots"
F_CAPTURAS = CARPETA / "capturas.csv"
F_SENALES = CARPETA / "senales.csv"
F_EVAL = CARPETA / "evaluacion.csv"
F_ESTADO = CARPETA / "estado.json"
F_LOG = CARPETA / "log.txt"

COLS_SNAP = ["ts_utc", "ticker", "name", "rank", "mentions", "mentions_24h_ago", "upvotes"]
COLS_SEN = ["id", "ts_utc", "ts_ny", "fase", "tipo", "ticker", "name", "rank", "m24", "d24",
            "r1h", "r1h_prev", "base_h", "ratio_base", "ratio_acel", "pico_r1h",
            "precio", "cierre_prev", "ret_desde_cierre_pct", "version"]
COLS_EVAL = ["id", "tipo", "fase", "ticker", "ts_utc", "entrada", "ret_60m", "entrada_apertura", "ret_cierre_d0",
             "ret_d1", "ret_d5", "spy_60m", "spy_cierre_d0", "spy_d1", "spy_d5", "nota"]


def log(msg):
    CARPETA.mkdir(parents=True, exist_ok=True)
    linea = f"{dt.datetime.now(UTC):%Y-%m-%d %H:%M:%S}Z {msg}"
    print(linea)
    with open(F_LOG, "a", encoding="utf-8") as f:
        f.write(linea + "\n")


def append_csv(path, cols, filas):
    nuevo = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if nuevo:
            w.writeheader()
        for r in filas:
            w.writerow({c: r.get(c, "") for c in cols})


def leer_csv(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fase(ts):
    ny = ts.astimezone(NY)
    if ny.weekday() >= 5:
        return "finde"
    t = ny.time()
    if SESION[0] <= t < SESION[1]:
        return "sesion"
    if PRE <= t < SESION[0]:
        return "pre"
    if SESION[1] <= t < POST:
        return "post"
    return "noche"


# ---------------------------- captura ----------------------------
def descargar():
    filas = []
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (compatible; menciones-meme/1.0)"
    for p in range(1, PAGINAS + 1):
        res = []
        for intento in range(2):
            try:
                r = s.get(API.format(p=p), timeout=20)
                r.raise_for_status()
                res = r.json().get("results", [])
                filas += res
                break
            except Exception as e:
                if intento == 1:
                    log(f"ERROR página {p}: {e}")
                time.sleep(3)
        else:
            continue
        if not res:
            break
    return filas


def guardar_snapshot(ts, filas):
    path = F_SNAP_DIR / f"{ts.astimezone(NY):%Y-%m-%d}.csv"
    out = [{"ts_utc": ts.strftime("%Y-%m-%dT%H:%M:%SZ"), "ticker": r.get("ticker", ""),
            "name": r.get("name", ""), "rank": r.get("rank", ""),
            "mentions": r.get("mentions", 0), "mentions_24h_ago": r.get("mentions_24h_ago", 0),
            "upvotes": r.get("upvotes", 0)} for r in filas]
    append_csv(path, COLS_SNAP, out)
    huella = hashlib.md5(json.dumps([(r["ticker"], r["mentions"]) for r in out]).encode()).hexdigest()[:10]
    ant = leer_csv(F_CAPTURAS)
    cambio = "" if not ant else ("si" if ant[-1]["huella"] != huella else "no")
    append_csv(F_CAPTURAS, ["ts_utc", "n", "huella", "cambio"],
               [{"ts_utc": out[0]["ts_utc"] if out else ts.isoformat(), "n": len(out),
                 "huella": huella, "cambio": cambio}])


def cargar_fotos(ahora):
    """Devuelve {ts(datetime): {ticker: (m24, d24)}} de hoy y ayer (fecha NY)."""
    fotos = {}
    for d in (0, 1, 3):  # hoy, ayer y (lunes) viernes
        f = F_SNAP_DIR / f"{(ahora.astimezone(NY) - dt.timedelta(days=d)):%Y-%m-%d}.csv"
        for r in leer_csv(f):
            ts = dt.datetime.strptime(r["ts_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
            fotos.setdefault(ts, {})[r["ticker"]] = (float(r["mentions"] or 0), float(r["mentions_24h_ago"] or 0))
    return fotos


def foto_cercana(fotos, objetivo):
    mejor = None
    for ts in fotos:
        dif = abs((ts - objetivo).total_seconds()) / 60
        if dif <= TOL_MIN and (mejor is None or dif < mejor[0]):
            mejor = (dif, ts)
    return fotos[mejor[1]] if mejor else None


def m_en(foto, t):
    """Menciones 24 h de t en una foto. Si no está (fuera del top), cota superior = mínimo de la foto."""
    if t in foto:
        return foto[t][0], foto[t][1]
    return min(v[0] for v in foto.values()), None


def r1h(f_ahora, f_antes, t):
    """Menciones estimadas en la última hora.
    M(t) - M(t-1h) = nuevas última hora - las que salen de la ventana (hora de hace 24-25 h).
    Lo que sale se aproxima por la media horaria del día anterior: d24/24."""
    m1, d1 = f_ahora[t]
    m0, _ = m_en(f_antes, t)
    return (m1 - m0) + d1 / 24.0


# ---------------------------- precios ----------------------------
def yf_sym(t):
    return t.replace(".", "-")


def precio_ahora(t):
    try:
        import yfinance as yf
        tk = yf.Ticker(yf_sym(t))
        h = tk.history(period="2d", interval="1m", prepost=True)
        d = tk.history(period="10d", interval="1d")
        precio = float(h["Close"].iloc[-1]) if len(h) else None
        hoy = dt.datetime.now(NY).date()
        dd = d[[x.date() < hoy for x in d.index]]
        cierre = float(dd["Close"].iloc[-1]) if len(dd) else None
        return precio, cierre
    except Exception as e:
        log(f"precio {t}: {e}")
        return None, None


def telegram(texto):
    tok, chat = os.environ.get("MM_TG_TOKEN"), os.environ.get("MM_TG_CHAT")
    if not tok or not chat:
        return
    try:
        requests.post(f"https://api.telegram.org/bot{tok}/sendMessage",
                      data={"chat_id": chat, "text": texto}, timeout=15)
    except Exception as e:
        log(f"telegram: {e}")


# ---------------------------- señales ----------------------------
def senales(ahora, filas):
    fotos = cargar_fotos(ahora)
    f0 = {r["ticker"]: (float(r["mentions"] or 0), float(r["mentions_24h_ago"] or 0)) for r in filas}
    f1 = foto_cercana(fotos, ahora - dt.timedelta(hours=1))
    f2 = foto_cercana(fotos, ahora - dt.timedelta(hours=2))
    if not f1 or not f2:
        log("sin fotos de hace 1 h y 2 h: no se evalúan señales")
        return
    nombres = {r["ticker"]: (r.get("name", ""), r.get("rank", "")) for r in filas}
    estado = json.loads(F_ESTADO.read_text(encoding="utf-8")) if F_ESTADO.exists() else {}
    hoy_ny = ahora.astimezone(NY).strftime("%Y-%m-%d")
    nuevas = []

    for t, (m24, d24) in f0.items():
        if not t or t in EXCLUIR or t in MEGA:
            continue
        a = r1h(f0, f1, t)
        if t in f1:
            b = r1h(f1, f2, t)
        else:
            b = 0.0  # no estaba en el top hace 1 h: la hora anterior era casi nula
        base = max(d24 / 24.0, 1.0)
        st = estado.get(t)

        # VENTA (agotamiento) solo si hubo COMPRA en los últimos DIAS_AGOT días
        if st:
            ts_c = dt.datetime.fromisoformat(st["ts_compra"])
            if ahora - ts_c > dt.timedelta(days=DIAS_AGOT + 2):  # +2 por el fin de semana
                estado.pop(t)
                st = None
            else:
                st["pico"] = max(st["pico"], a)
        if st and not st.get("venta") and a <= FRAC_AGOT * st["pico"] and a < b:
            st["venta"] = ahora.isoformat()
            nuevas.append(("VENTA", t, m24, d24, a, b, base, st["pico"]))

        # COMPRA: una por ticker y día
        if (a >= MIN_HORA and a >= MULT_BASE * base and a >= MULT_ACEL * max(b, 1.0)
                and not (st and st["dia"] == hoy_ny)):
            estado[t] = {"ts_compra": ahora.isoformat(), "dia": hoy_ny, "pico": a, "venta": None}
            nuevas.append(("COMPRA", t, m24, d24, a, b, base, a))

    F_ESTADO.write_text(json.dumps(estado, indent=1), encoding="utf-8")
    filas_out = []
    for tipo, t, m24, d24, a, b, base, pico in nuevas:
        precio, cierre = precio_ahora(t)
        ret = round(100 * (precio / cierre - 1), 2) if precio and cierre else ""
        nm, rk = nombres.get(t, ("", ""))
        fila = {"id": f"{ahora:%Y%m%d%H%M}_{t}_{tipo[0]}", "ts_utc": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "ts_ny": ahora.astimezone(NY).strftime("%Y-%m-%d %H:%M"), "fase": fase(ahora), "tipo": tipo, "ticker": t,
                "name": nm, "rank": rk, "m24": int(m24), "d24": int(d24), "r1h": round(a, 1),
                "r1h_prev": round(b, 1), "base_h": round(base, 2), "ratio_base": round(a / base, 2),
                "ratio_acel": round(a / max(b, 1.0), 2), "pico_r1h": round(pico, 1),
                "precio": precio or "", "cierre_prev": cierre or "", "ret_desde_cierre_pct": ret,
                "version": VERSION}
        filas_out.append(fila)
        msg = (f"[Menciones meme] {tipo} ({fase(ahora)}) {t} ({nm}) r1h={a:.0f} (base {base:.1f}/h, hora ant. {b:.0f})"
               f" precio {precio} ({ret} % hoy). Solo registro en papel, no operar.")
        log(msg)
        telegram(msg)
    if filas_out:
        append_csv(F_SENALES, COLS_SEN, filas_out)


def capturar():
    ahora = dt.datetime.now(UTC).replace(second=0, microsecond=0)
    filas = descargar()
    if len(filas) < 50:
        log(f"captura incompleta ({len(filas)} filas): no se guarda")
        return
    guardar_snapshot(ahora, filas)
    if fase(ahora) != "finde":
        senales(ahora, filas)


# ---------------------------- evaluación ----------------------------
def evaluar():
    import pandas as pd
    import yfinance as yf
    sen = leer_csv(F_SENALES)
    ev = {r["id"]: r for r in leer_csv(F_EVAL)}
    cache = {}

    def datos(sym):
        if sym not in cache:
            tk = yf.Ticker(yf_sym(sym))
            m1 = tk.history(period="7d", interval="1m", prepost=True)
            d1 = tk.history(period="3mo", interval="1d")
            m1.index = m1.index.tz_convert(UTC) if len(m1) else m1.index
            cache[sym] = (m1, d1)
        return cache[sym]

    def rets(sym, ts):
        """entrada: primer minuto tras la señal (incluye pre/post, si yfinance lo da) -> ret_60m.
        entrada_apertura: si la señal es en sesión, la misma entrada en sesión; si no, la apertura
        de la siguiente sesión regular (cuando se podría operar el CFD). d0/d1/d5 = cierres desde ahí."""
        m1, d1 = datos(sym)
        out = {"entrada": "", "60m": "", "ap": "", "d0": "", "d1": "", "d5": ""}
        ts_p = pd.Timestamp(ts) + pd.Timedelta(minutes=1)
        if len(m1):
            tras = m1[m1.index >= ts_p]
            if len(tras):
                e = float(tras["Open"].iloc[0])
                out["entrada"] = e
                t60 = m1[m1.index >= tras.index[0] + pd.Timedelta(minutes=60)]
                if len(t60) and t60.index[0] - tras.index[0] <= pd.Timedelta(minutes=75):
                    out["60m"] = float(t60["Close"].iloc[0]) / e - 1
        if not len(d1):
            return out
        ny = ts.astimezone(NY)
        dias = [(x.date(), float(o), float(c)) for x, o, c in zip(d1.index, d1["Open"], d1["Close"])]
        if fase(ts) == "sesion":
            reg = m1[(m1.index >= ts_p)] if len(m1) else m1
            if len(reg):
                reg = reg[[SESION[0] <= x.tz_convert(NY).time() < SESION[1] for x in reg.index]]
            if not len(reg):
                return out
            ap, dia0 = float(reg["Open"].iloc[0]), ny.date()
        else:
            dia_min = ny.date() if ny.time() < SESION[0] else ny.date() + dt.timedelta(days=1)
            sig = [d for d in dias if d[0] >= dia_min]
            if not sig:
                return out
            ap, dia0 = sig[0][1], sig[0][0]
        out["ap"] = ap
        cierres = [(d[0], d[2]) for d in dias if d[0] >= dia0]
        hoy_ny = dt.datetime.now(NY)
        for k, n in (("d0", 0), ("d1", 1), ("d5", 5)):
            if len(cierres) > n and (cierres[n][0] < hoy_ny.date() or hoy_ny.time() > dt.time(16, 5)):
                out[k] = cierres[n][1] / ap - 1
        return out

    for s in sen:
        r = ev.get(s["id"], {c: "" for c in COLS_EVAL})
        if r.get("ret_d5") not in ("", None):
            continue
        ts = dt.datetime.strptime(s["ts_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
        try:
            a, b = rets(s["ticker"], ts), rets("SPY", ts)
        except Exception as e:
            log(f"evaluar {s['id']}: {e}")
            continue
        r.update({"id": s["id"], "tipo": s["tipo"], "fase": s.get("fase", ""), "ticker": s["ticker"], "ts_utc": s["ts_utc"]})
        if r.get("entrada_apertura") in ("", None) and a["ap"] != "":
            r["entrada_apertura"] = a["ap"]
        for k_out, k in (("60m", "60m"), ("cierre_d0", "d0"), ("d1", "d1"), ("d5", "d5")):
            if r.get(f"ret_{k_out}") in ("", None) and a[k] != "":
                r[f"ret_{k_out}"] = round(a[k], 5)
            if r.get(f"spy_{k_out}") in ("", None) and b[k] != "":
                r[f"spy_{k_out}"] = round(b[k], 5)
        if r.get("entrada") in ("", None) and a["entrada"] != "":
            r["entrada"] = a["entrada"]
        if r.get("ret_60m") in ("", None) and (dt.datetime.now(UTC) - ts).days >= 7:
            r["nota"] = "sin datos 1m (más de 7 días)"
        ev[s["id"]] = r
    CARPETA.mkdir(parents=True, exist_ok=True)
    with open(F_EVAL, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS_EVAL)
        w.writeheader()
        for r in ev.values():
            w.writerow({c: r.get(c, "") for c in COLS_EVAL})
    log(f"evaluación: {len(ev)} señales")
    resumen()


def resumen():
    import math
    ev = leer_csv(F_EVAL)
    print(f"\nResumen ({VERSION}), coste ida y vuelta {COSTE_IDA_VUELTA:.2%}. VENTA = corto (signo invertido).")
    for tipo, fs in [(t, f) for t in ("COMPRA", "VENTA") for f in ("todas", "pre", "sesion", "post", "noche")]:
        for h in ("60m", "cierre_d0", "d1", "d5"):
            xs = []
            for r in ev:
                if fs != "todas" and r.get("fase") != fs:
                    continue
                if r["tipo"] != tipo or r[f"ret_{h}"] == "" or r[f"spy_{h}"] == "":
                    continue
                signo = 1 if tipo == "COMPRA" else -1
                xs.append(signo * (float(r[f"ret_{h}"]) - float(r[f"spy_{h}"])) - COSTE_IDA_VUELTA)
            if not xs:
                continue
            n = len(xs); m = sum(xs) / n
            sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else float("nan")
            t = m / (sd / math.sqrt(n)) if n > 1 and sd > 0 else float("nan")
            acierto = sum(x > 0 for x in xs) / n
            print(f"{tipo:6} {fs:6} {h:9} n={n:3}  media neta vs SPY {m:+.2%}  aciertos {acierto:.0%}  t={t:+.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--evaluar", action="store_true")
    ap.add_argument("--resumen", action="store_true")
    a = ap.parse_args()
    if a.evaluar:
        evaluar()
    elif a.resumen:
        resumen()
    else:
        capturar()
