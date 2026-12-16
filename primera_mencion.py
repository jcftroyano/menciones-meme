#!/usr/bin/env python3
"""
Primera mención en Reddit + pico de volumen (Juan, 16-dic-2026). REGLA FIJADA ANTES DE VER RESULTADOS:
- Menciones: posts (título + texto) de los subreddits descargados en datos/reddit/ (r/Shortsqueeze y, si está, r/wallstreetbets).
  Ticker = $TICKER, o palabra en MAYÚSCULAS de 2-5 letras que sea un ticker USA listado y no esté en la lista de palabras comunes.
- Día del post = última sesión USA con fecha <= fecha del post en hora de Nueva York.
- PRIMERA MENCIÓN: el ticker no aparece en ningún post de esos subreddits en los 30 días naturales anteriores.
- PICO DE VOLUMEN: acción líquida (cierre 1-100 $, mediana 20 d >= 1 M$) con RVOL >= 3 (vol / mediana 20 d anteriores).
- Señales (todas LARGAS, entrada en la apertura de la sesión siguiente al día de la señal):
    M  = solo primera mención (acción líquida)
    V  = solo pico de volumen fresco (sin RVOL>=3 en 20 d), cualquier dirección
    MV = primera mención y pico de volumen el mismo día o el siguiente; día de señal = el último de los dos
- D5, D20, D60 contra la media del universo líquido el mismo día; coste 0,4 %; t de Newey-West; forward desde 2026-10-16 aparte.
"""
import glob, gzip, re, datetime as dt, sys
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
import volumen as V

OUT = Path(__file__).resolve().parent / "datos" / "volumen"
NY = ZoneInfo("America/New_York")
HZ = {"d5": 5, "d20": 20, "d60": 60}
COMUNES = set("""A I AM AN AND ARE AS AT BE BY DD DO FOR GO HE IF IN IS IT ME MY NO OF OK ON OR SO TO UP US WE
ALL ANY ARE BIG CAN CEO CFO DD DTE EOD EPS ETF EV FDA FED FOR FUD GDP HAS HOW IMO IPO ITM LOL NEW NOT NOW NYSE OTM OUT
PM PT RH SEC SI THE USA WSB YOLO ATH BUY SELL HOLD MOON APE APES GAIN LOSS CALL PUT CALLS PUTS SHORT LONG FREE FLOAT
NEXT JUST LIKE THIS THAT WHAT WHEN WILL WITH YOU YOUR HUGE REAL GOOD BEST EVER HIGH LOW OPEN CASH DAY DAYS WEEK EDIT
UPDATE TLDR NFA IV OI CTB FTD FTDS HF HFS MM MMS SSR NSS ER AH PR CEO TA DM""".split())
RE_CASH = re.compile(r"\$([A-Za-z]{1,5})\b")
RE_MAY = re.compile(r"\b([A-Z]{2,5})\b")


def menciones(universo):
    filas = []
    for f in sorted(glob.glob(str(Path(__file__).resolve().parent / "datos" / "reddit" / "*.csv.gz"))):
        sub = Path(f).name.split("_")[0]
        d = pd.read_csv(f, keep_default_na=False, na_values=[""])
        for cu, ti, tx in zip(d.created_utc, d.title.fillna("").astype(str), d.selftext.fillna("").astype(str)):
            texto = ti + " " + tx
            ts = {m.upper() for m in RE_CASH.findall(texto)} | {m for m in RE_MAY.findall(texto) if m not in COMUNES}
            fecha = dt.datetime.fromtimestamp(int(cu), dt.timezone.utc).astimezone(NY).date()
            for t in ts & universo:
                filas.append((t, fecha, sub))
    m = pd.DataFrame(filas, columns=["ticker", "fecha_post", "sub"]).drop_duplicates(["ticker", "fecha_post"])
    print("menciones (ticker-día):", len(m), "subs:", m["sub"].value_counts().to_dict(), flush=True)
    return m


def main():
    inicio = sys.argv[1] if len(sys.argv) > 1 else "2020-01-01"
    syms = V.universo()
    univ = set(syms)
    m = menciones(univ)
    m = m.sort_values(["ticker", "fecha_post"])
    m["prev"] = m.groupby("ticker")["fecha_post"].shift(1)
    m["primera"] = m["prev"].isna() | ((pd.to_datetime(m.fecha_post) - pd.to_datetime(m.prev)).dt.days > 30)
    # el primer día de cada ticker en los datos no sabemos si es primera: se descarta si está en los 30 primeros días de datos
    ini_datos = pd.to_datetime(m.fecha_post).min()
    m = m[(pd.to_datetime(m.fecha_post) - ini_datos).dt.days > 30]
    prim = m[m.primera]
    tick = sorted(set(prim.ticker))
    print("primeras menciones:", len(prim), "tickers:", len(tick), flush=True)
    p = V.descargar(sorted(set(tick) | set(syms)) + ["SPY"], None, (pd.Timestamp(inicio) - pd.Timedelta(days=60)).strftime("%Y-%m-%d"))
    for k in p:
        p[k] = p[k].drop(columns=["SPY"], errors="ignore")
    C, Vol, O = p["Close"], p["Volume"].where(p["Volume"] > 0), p["Open"]
    liq = V.liquidez(p)
    rvol = Vol / Vol.shift(1).rolling(20, min_periods=15).median()
    pico = (rvol >= 3) & liq
    fresco = (rvol >= 3).astype(float).shift(1).rolling(20, min_periods=20).sum() == 0
    idx = C.index
    # día de sesión de cada post
    pos = idx.searchsorted(pd.to_datetime(prim.fecha_post), side="right") - 1
    prim = prim.assign(dia=[idx[k] if k >= 0 else pd.NaT for k in pos]).dropna(subset=["dia"])
    ev = []
    for r in prim.itertuples():
        if r.ticker not in C.columns:
            continue
        k = idx.get_loc(r.dia)
        if liq.at[r.dia, r.ticker]:
            ev.append(("M", r.dia, r.ticker))
        for j in (k, k + 1):
            if j < len(idx) and pico.iat[j, C.columns.get_loc(r.ticker)]:
                ev.append(("MV", idx[j], r.ticker)); break
    st = (pico & fresco).stack()
    ev += [("V", d, t) for (d, t) in st[st].index]
    ev = pd.DataFrame(ev, columns=["tipo", "fecha", "ticker"]).drop_duplicates()
    ev = ev[ev.fecha >= pd.Timestamp(inicio)]
    # rentabilidades
    ent = O.shift(-1)
    for h, n in HZ.items():
        R = (C.shift(-n) / ent - 1).where(ent > 0).clip(-0.95, 5)
        base = R.where(liq).mean(axis=1)
        ev[f"x_{h}"] = [R.at[d, t] - base.get(d, np.nan) - 0.004 for d, t in zip(ev.fecha, ev.ticker)]
    ev["fecha"] = ev.fecha.dt.strftime("%Y-%m-%d")
    ev["periodo"] = np.where(ev.fecha >= "2026-10-16", "forward", "IS " + ev.fecha.str[:4])
    ev.to_csv(OUT / "primera_mencion_eventos.csv", index=False)
    lin = ["# Primera mención en Reddit + pico de volumen (largos)", "",
           "x = rent. - media del universo líquido el mismo día - 0,4 %. t de Newey-West (lag = horizonte).", "",
           "| señal | periodo | h | n | media | mediana | aciertos | t |", "|---|---|---|---|---|---|---|---|"]
    for tipo in ("MV", "M", "V"):
        for per in ["todo IS"] + sorted(ev.periodo.unique(), key=lambda x: (x == "forward", x)):
            s = ev[(ev.tipo == tipo) & ((ev.periodo != "forward") if per == "todo IS" else (ev.periodo == per))]
            for h, n in HZ.items():
                x = s[f"x_{h}"].dropna()
                if len(x) == 0:
                    continue
                dia = x.groupby(s.loc[x.index, "fecha"]).mean().sort_index()
                e = (dia - dia.mean()).values; N = len(dia); L = min(n, N - 1)
                v = e @ e / N + sum(2 * (1 - k / (L + 1)) * (e[k:] @ e[:-k]) / N for k in range(1, L + 1)) if N > 2 else np.nan
                t = dia.mean() / np.sqrt(v / N) if N > 2 and v > 0 else np.nan
                lin.append(f"| {tipo} | {per} | {h} | {len(x)} | {x.mean():+.1%} | {x.median():+.1%} | {(x > 0).mean():.0%} | {t:+.2f} |")
    b = ev[ev.ticker == "BYND"]
    lin += ["", "## BYND", "", "```", b.to_string(index=False) if len(b) else "sin eventos", "```"]
    txt = "\n".join(lin)
    (OUT / "primera_mencion.md").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
