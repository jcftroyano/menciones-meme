#!/usr/bin/env python3
"""
Put comprado en papel para cada señal de corto nueva (CORTO_MV y CORTO_PICO). Juan, 17-dic-2026. REGLA FIJA:
- Vencimiento: el primero con >= 21 días naturales, el más cercano a 30 días.
- Strike: el más cercano al último precio de la acción (ATM).
- Prima: el ASK (CBOE, retrasado) en el momento del registro (tras el cierre USA); si no hay ask > 0, se apunta "sin_ask" y no cuenta.
- Si la acción no tiene opciones listadas: "sin_opciones".
- Cada día se apunta el BID del mismo put (lo que se cobraría al venderlo) y el precio de la acción.
- Al vencer: valor = max(K - cierre del día de vencimiento, 0).
- Resultado: (valor - prima) / prima, a D5 y D20 sesiones tras el registro (marca más cercana) y a vencimiento.
Datos: cotizaciones retrasadas de CBOE (gratis); Yahoo no da opciones desde GitHub e IBKR no es accesible. Las cotizaciones de opciones de small caps
fuera de horario pueden estar viejas o vacías: por eso se guarda también el último precio negociado.
"""
import datetime as dt
from pathlib import Path
import numpy as np, pandas as pd, yfinance as yf

OUT = Path(__file__).resolve().parent / "datos" / "volumen"
F_PUTS, F_MARCAS = OUT / "puts.csv", OUT / "puts_marcas.csv"


def leer(f):
    return pd.read_csv(f, keep_default_na=False, na_values=[""]) if f.exists() else pd.DataFrame()


def cadena_cboe(t):
    """Cotizaciones retrasadas (~15 min) de CBOE: todas las opciones del subyacente. None si no tiene opciones."""
    import requests, re
    r = requests.get(f"https://cdn.cboe.com/api/global/delayed_quotes/options/{t.replace('.', '')}.json", timeout=60,
                     headers={"User-Agent": "Mozilla/5.0"})
    if r.status_code in (403, 404):
        return None, None
    r.raise_for_status()
    d = r.json()["data"]
    filas = []
    for o in d.get("options", []):
        m = re.match(r"^([A-Z.]+?)(\d{6})([CP])(\d{8})$", o["option"])
        if not m or m.group(3) != "P":
            continue
        filas.append({"contrato": o["option"], "vencimiento": dt.datetime.strptime(m.group(2), "%y%m%d").date().isoformat(),
                      "strike": int(m.group(4)) / 1000, "bid": o.get("bid"), "ask": o.get("ask"),
                      "ultimo": o.get("last_trade_price"), "iv": o.get("iv"), "open_interest": o.get("open_interest")})
    return pd.DataFrame(filas), float(d.get("current_price") or d.get("close") or np.nan)


def elegir_put(t):
    puts, spot = cadena_cboe(t)
    if puts is None or puts.empty:
        return {"estado": "sin_opciones"}
    hoy = dt.date.today()
    dias = puts.vencimiento.map(lambda v: (dt.date.fromisoformat(v) - hoy).days)
    ok = puts[dias >= 21]
    if ok.empty:
        return {"estado": "sin_vencimiento_21d"}
    v = ok.vencimiento.iloc[(ok.vencimiento.map(lambda v: abs((dt.date.fromisoformat(v) - hoy).days - 30))).argsort().iloc[0]]
    c = ok[ok.vencimiento == v]
    fila = c.iloc[(c.strike - spot).abs().argsort().iloc[0]]
    ask = float(fila["ask"] or 0)
    return {"estado": "abierto" if ask > 0 else "sin_ask", "vencimiento": v, "strike": float(fila["strike"]),
            "contrato": fila["contrato"], "spot": spot, "ask": ask, "bid": fila["bid"], "ultimo": fila["ultimo"],
            "iv": fila["iv"], "open_interest": fila["open_interest"], "fuente": "CBOE retrasado"}


def marcar(r):
    puts, spot = cadena_cboe(r["ticker"])
    if puts is None:
        return {"spot": np.nan}
    f = puts[puts.contrato == r["contrato"]]
    if f.empty:
        return {"spot": spot}
    f = f.iloc[0]
    return {"spot": spot, "bid": f["bid"], "ask": f["ask"], "ultimo": f["ultimo"]}


def actualizar(nuevas_senales):
    hoy = dt.date.today().isoformat()
    puts, marcas = leer(F_PUTS), leer(F_MARCAS)
    ya = set(puts["id"]) if len(puts) else set()
    filas = []
    for s in nuevas_senales.itertuples():
        if not str(s.tipo).startswith("CORTO"):
            continue
        pid = f"{s.fecha}_{s.tipo}_{s.ticker}"
        if pid in ya:
            continue
        try:
            d = elegir_put(s.ticker)
        except Exception as e:
            d = {"estado": f"error: {str(e)[:60]}"}
        filas.append({"id": pid, "fecha_senal": s.fecha, "tipo": s.tipo, "ticker": s.ticker, "fecha_registro": hoy, **d})
        print("put", pid, d.get("estado"), d.get("strike"), d.get("ask"), flush=True)
    if filas:
        puts = pd.concat([puts, pd.DataFrame(filas)], ignore_index=True)
    # marcas diarias de los abiertos
    nuevas_m = []
    for i, r in puts[puts.get("estado", pd.Series(dtype=str)) == "abierto"].iterrows():
        if r["vencimiento"] < hoy:
            try:
                h = yf.Ticker(r["ticker"].replace(".", "-")).history(start=r["vencimiento"], period="5d")
                c = float(h["Close"].iloc[0])
                puts.at[i, "valor_vencimiento"] = max(r["strike"] - c, 0.0)
                puts.at[i, "estado"] = "vencido"
            except Exception as e:
                print("venc", r["id"], e)
            continue
        if r["fecha_registro"] == hoy:
            continue
        try:
            nuevas_m.append({"fecha": hoy, "id": r["id"], **marcar(r)})
        except Exception as e:
            print("marca", r["id"], e)
    if nuevas_m:
        marcas = pd.concat([marcas, pd.DataFrame(nuevas_m)], ignore_index=True).drop_duplicates(["fecha", "id"], keep="last")
    if len(puts):
        puts.to_csv(F_PUTS, index=False)
    if len(marcas):
        marcas.to_csv(F_MARCAS, index=False)
    resumen(puts, marcas)


def resumen(puts, marcas):
    if puts.empty:
        return
    lin = ["# Puts en papel sobre los cortos (desde 17-dic-2026)", "",
           "Prima = ask al registrar; valor = bid de ese día (o valor intrínseco al vencer). Rentabilidad sobre la prima.", "",
           "| tipo | señales | sin opciones/ask | con put | prima mediana % del precio | IV mediana | n D5 | media D5 | n D20 | media D20 | vencidos | media venc. | aciertos venc. |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for tipo in sorted(puts.tipo.unique()):
        p = puts[puts.tipo == tipo]
        con = p[p.estado.isin(["abierto", "vencido"])]
        res = {}
        for h, n in (("D5", 5), ("D20", 20)):
            xs = []
            for r in con.itertuples():
                m = marcas[marcas.id == r.id].sort_values("fecha") if len(marcas) else pd.DataFrame()
                if len(m) >= n and pd.notna(m.iloc[n - 1].get("bid")):
                    xs.append(m.iloc[n - 1]["bid"] / r.ask - 1)
            res[h] = xs
        v = con[con.estado == "vencido"]
        rv = (v.valor_vencimiento / v.ask - 1) if len(v) else pd.Series(dtype=float)
        prima = (con.ask / con.spot).median() if len(con) else np.nan
        f = lambda xs: f"{np.mean(xs):+.0%}" if len(xs) else "-"
        lin.append(f"| {tipo} | {len(p)} | {len(p) - len(con)} | {len(con)} | {prima:.1%} | {con.iv.median() if len(con) else np.nan:.0%} | "
                   f"{len(res['D5'])} | {f(res['D5'])} | {len(res['D20'])} | {f(res['D20'])} | {len(v)} | {f(list(rv))} | "
                   f"{(rv > 0).mean() if len(rv) else float('nan'):.0%} |")
    (OUT / "puts_resumen.md").write_text("\n".join(lin), encoding="utf-8")
