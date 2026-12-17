#!/usr/bin/env python3
"""
Put comprado en papel para cada señal de corto nueva (CORTO_MV y CORTO_PICO). Juan, 17-dic-2026. REGLA FIJA:
- Vencimiento: el primero con >= 21 días naturales, el más cercano a 30 días.
- Strike: el más cercano al último precio de la acción (ATM).
- Prima: el ASK de Yahoo en el momento del registro (tras el cierre USA); si no hay ask > 0, se apunta "sin_ask" y no cuenta.
- Si la acción no tiene opciones listadas: "sin_opciones".
- Cada día se apunta el BID del mismo put (lo que se cobraría al venderlo) y el precio de la acción.
- Al vencer: valor = max(K - cierre del día de vencimiento, 0).
- Resultado: (valor - prima) / prima, a D5 y D20 sesiones tras el registro (marca más cercana) y a vencimiento.
Datos: Yahoo vía yfinance (gratis); IBKR no es accesible desde GitHub. Las cotizaciones de opciones de small caps
fuera de horario pueden estar viejas o vacías: por eso se guarda también el último precio negociado.
"""
import datetime as dt
from pathlib import Path
import numpy as np, pandas as pd, yfinance as yf

OUT = Path(__file__).resolve().parent / "datos" / "volumen"
F_PUTS, F_MARCAS = OUT / "puts.csv", OUT / "puts_marcas.csv"


def leer(f):
    return pd.read_csv(f, keep_default_na=False, na_values=[""]) if f.exists() else pd.DataFrame()


def elegir_put(t):
    tk = yf.Ticker(t.replace(".", "-"))
    venc = list(tk.options or [])
    if not venc:
        return {"estado": "sin_opciones"}
    hoy = dt.date.today()
    cand = [(abs((dt.date.fromisoformat(v) - hoy).days - 30), v) for v in venc if (dt.date.fromisoformat(v) - hoy).days >= 21]
    if not cand:
        return {"estado": "sin_vencimiento_21d"}
    v = min(cand)[1]
    spot = float(tk.history(period="5d")["Close"].iloc[-1])
    puts = tk.option_chain(v).puts
    if puts.empty:
        return {"estado": "sin_puts"}
    fila = puts.iloc[(puts["strike"] - spot).abs().argsort().iloc[0]]
    ask = float(fila.get("ask", np.nan) or np.nan)
    return {"estado": "abierto" if ask > 0 else "sin_ask", "vencimiento": v, "strike": float(fila["strike"]),
            "contrato": fila["contractSymbol"], "spot": spot, "ask": ask, "bid": float(fila.get("bid", np.nan) or np.nan),
            "ultimo": float(fila.get("lastPrice", np.nan) or np.nan), "iv": float(fila.get("impliedVolatility", np.nan) or np.nan),
            "open_interest": fila.get("openInterest", np.nan)}


def marcar(r):
    tk = yf.Ticker(r["ticker"].replace(".", "-"))
    spot = float(tk.history(period="5d")["Close"].iloc[-1])
    puts = tk.option_chain(r["vencimiento"]).puts
    f = puts[puts["contractSymbol"] == r["contrato"]]
    if f.empty:
        return {"spot": spot}
    f = f.iloc[0]
    return {"spot": spot, "bid": float(f.get("bid", np.nan) or np.nan), "ask": float(f.get("ask", np.nan) or np.nan),
            "ultimo": float(f.get("lastPrice", np.nan) or np.nan)}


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
