#!/usr/bin/env python3
"""
Volumen anómalo en acciones USA (idea: en BYND el volumen se adelantó a las menciones).
REGLA FIJADA DE ANTEMANO el 16-dic-2026 (v1_00). No tocar umbrales: si se cambian, v1_01 con fecha.

  med20  = mediana del volumen de los 20 días anteriores (sin hoy)
  RVOL   = volumen de hoy / med20
  fresco = ningún día con RVOL >= 3 en los 20 días anteriores
  liquidez (con datos de ayer): cierre 1-100 $ y mediana 20 d de volumen en $ >= 1 M$
  COMPRA       : RVOL >= 3, fresco, subida del día >= +5 %
  VENTA_CAIDA  : RVOL >= 3, fresco, caída del día <= -5 %
  VENTA_CLIMAX : RVOL >= 3, precio >= +50 % sobre hace 20 sesiones, cierre en la mitad baja del rango del día
  Entrada: apertura del día siguiente. Salidas: cierre D+1, D+5, D+20. Se resta SPY y un coste de 0,4 %.
  La VENTA se evalúa como corto (signo invertido).

Uso:
  python volumen.py --backtest   (2025-01 a hoy; forward = 2 últimos meses, aparte)
  python volumen.py --diario     (tras el cierre: añade señales nuevas y rellena rentabilidades)
"""
import argparse, io, sys, time, datetime as dt
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import yfinance as yf

VERSION = "v1_00"
OUT = Path(__file__).resolve().parent / "datos" / "volumen"
RVOL_MIN, FRESCO_D, RET_MIN, SUBIDA_20, MIN_DOLAR, P_MIN, P_MAX = 3.0, 20, 0.05, 0.5, 1e6, 1.0, 100.0
COSTE = 0.004
HORIZ = {"d1": 1, "d5": 5, "d20": 20}
INICIO_FORWARD = "2026-10-16"   # regla de Juan: 2 últimos meses aparte


def universo():
    urls = ["https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt",
            "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt"]
    syms = set()
    for u in urls:
        t = requests.get(u, timeout=60, headers={"User-Agent": "Mozilla/5.0"}).text
        df = pd.read_csv(io.StringIO(t), sep="|", dtype=str, keep_default_na=False)
        df = df[~df.iloc[:, 0].astype(str).str.startswith("File Creation")]
        col = "Symbol" if "Symbol" in df.columns else "ACT Symbol"
        df = df[(df["ETF"] == "N") & (df["Test Issue"] == "N")]
        nombre = df["Security Name"].astype(str)
        df = df[~nombre.str.contains(r"Warrant|Right|Unit|Preferred|Notes|Debenture|%", case=False, regex=True)]
        for s in df[col].astype(str):
            if s.isalpha() and len(s) <= 5:
                syms.add(s)
    return sorted(syms)


def descargar(syms, periodo):
    trozos = []
    for i in range(0, len(syms), 250):
        lote = syms[i:i + 250]
        for intento in range(3):
            try:
                d = yf.download(lote, period=periodo, interval="1d", auto_adjust=True,
                                group_by="column", threads=True, progress=False)
                trozos.append(d)
                break
            except Exception as e:
                print("error lote", i, e, flush=True); time.sleep(20)
        print(f"descargados {min(i + 250, len(syms))}/{len(syms)}", flush=True)
        time.sleep(2)
    panel = {}
    for k in ("Open", "High", "Low", "Close", "Volume"):
        panel[k] = pd.concat([d[k] for d in trozos if k in d], axis=1)
        panel[k] = panel[k].loc[:, ~panel[k].columns.duplicated()]
    return panel


def senales(p):
    O, H, L, C, V = (p[k] for k in ("Open", "High", "Low", "Close", "Volume"))
    V = V.where(V > 0)
    med20 = V.shift(1).rolling(20, min_periods=15).median()
    rvol = V / med20
    pico = (rvol >= RVOL_MIN).astype(float)
    fresco = pico.shift(1).rolling(FRESCO_D, min_periods=FRESCO_D).sum() == 0
    c1 = C.shift(1)
    dolar = (C * V).shift(1).rolling(20, min_periods=15).median()
    liquido = (c1 >= P_MIN) & (c1 <= P_MAX) & (dolar >= MIN_DOLAR)
    ret = C / c1 - 1
    sub20 = C / C.shift(20) - 1
    pos = (C - L) / (H - L).replace(0, np.nan)
    base = liquido & (rvol >= RVOL_MIN)
    tipos = {"COMPRA": base & fresco & (ret >= RET_MIN),
             "VENTA_CAIDA": base & fresco & (ret <= -RET_MIN),
             "VENTA_CLIMAX": base & (sub20 >= SUBIDA_20) & (pos <= 0.5)}
    filas = []
    for tipo, m in tipos.items():
        st = m.stack()
        for (fecha, sym) in st[st].index:
            filas.append({"fecha": fecha.strftime("%Y-%m-%d"), "tipo": tipo, "ticker": sym,
                          "rvol": round(float(rvol.at[fecha, sym]), 2), "ret_dia": round(float(ret.at[fecha, sym]), 4),
                          "subida_20d": round(float(sub20.at[fecha, sym]), 3), "cierre": round(float(C.at[fecha, sym]), 4),
                          "volumen": int(V.at[fecha, sym]), "version": VERSION})
    return pd.DataFrame(filas)


def rentabilidades(sen, p, spy):
    O, C = p["Open"], p["Close"]
    idx = C.index
    for h in HORIZ:
        sen[f"ret_{h}"] = np.nan; sen[f"spy_{h}"] = np.nan
    sen["entrada"] = np.nan
    for i, r in sen.iterrows():
        f = pd.Timestamp(r["fecha"])
        if f not in idx:
            continue
        k = idx.get_loc(f)
        if k + 1 >= len(idx):
            continue
        e = O[r["ticker"]].iloc[k + 1]; es = spy["Open"].iloc[k + 1] if len(spy) > k + 1 else np.nan
        if not np.isfinite(e) or e <= 0:
            continue
        sen.at[i, "entrada"] = e
        for h, n in HORIZ.items():
            if k + n < len(idx):
                sen.at[i, f"ret_{h}"] = C[r["ticker"]].iloc[k + n] / e - 1
                sen.at[i, f"spy_{h}"] = spy["Close"].iloc[k + n] / es - 1
    return sen


def resumen(sen, titulo):
    lin = [f"## {titulo}", "", "Neto = (rent. - SPY) x signo - 0,4 %. t sobre la media diaria (señales del mismo día agrupadas).", "",
           "| tipo | periodo | horizonte | señales | días | media neta | mediana | aciertos | t |", "|---|---|---|---|---|---|---|---|---|"]
    sen = sen.copy()
    sen["periodo"] = np.where(sen["fecha"] >= INICIO_FORWARD, "forward", "IS 2025-oct26")
    for tipo in ("COMPRA", "VENTA_CAIDA", "VENTA_CLIMAX"):
        signo = 1 if tipo == "COMPRA" else -1
        for per in ("IS 2025-oct26", "forward"):
            for h in HORIZ:
                d = sen[(sen.tipo == tipo) & (sen.periodo == per)].dropna(subset=[f"ret_{h}"])
                if d.empty:
                    continue
                x = signo * (d[f"ret_{h}"] - d[f"spy_{h}"]) - COSTE
                dia = x.groupby(d["fecha"]).mean()
                t = dia.mean() / (dia.std(ddof=1) / np.sqrt(len(dia))) if len(dia) > 2 else np.nan
                lin.append(f"| {tipo} | {per} | {h} | {len(x)} | {len(dia)} | {x.mean():+.2%} | {x.median():+.2%} | {(x > 0).mean():.0%} | {t:+.2f} |")
    return "\n".join(lin)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backtest", action="store_true")
    ap.add_argument("--diario", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    syms = universo()
    print("universo", len(syms), flush=True)
    p = descargar(syms + ["SPY"], "2y" if a.backtest else "6mo")
    spy = {k: p[k]["SPY"] for k in ("Open", "Close")}
    spy = pd.DataFrame(spy)
    for k in p:
        p[k] = p[k].drop(columns=["SPY"], errors="ignore")
    sen = senales(p)
    if a.backtest:
        sen = sen[sen.fecha >= "2025-01-01"].reset_index(drop=True)
        sen = rentabilidades(sen, p, spy)
        sen.to_csv(OUT / "backtest_senales.csv", index=False)
        txt = f"# Volumen anómalo {VERSION}: backtest {dt.date.today()}\n\nUniverso: {len(syms)} acciones USA listadas hoy (sesgo de supervivencia: faltan las deslistadas).\n\n"
        txt += resumen(sen, "Resultados")
        bynd = sen[sen.ticker == "BYND"]
        txt += "\n\n## BYND\n\n" + ("```\n" + bynd.to_string(index=False) + "\n```" if len(bynd) else "sin señales")
        (OUT / "backtest_resumen.md").write_text(txt, encoding="utf-8")
        print(txt)
    else:
        f = OUT / "senales.csv"
        hist = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=sen.columns)
        ultima = sen.fecha.max() if len(sen) else None
        nuevas = sen[sen.fecha == ultima] if ultima else sen.iloc[0:0]
        clave = set(zip(hist.get("fecha", []), hist.get("tipo", []), hist.get("ticker", [])))
        nuevas = nuevas[[(r.fecha, r.tipo, r.ticker) not in clave for r in nuevas.itertuples()]]
        todas = pd.concat([hist[[c for c in sen.columns if c in hist.columns]], nuevas], ignore_index=True)
        cols = ["entrada"] + [f"{a}_{h}" for h in HORIZ for a in ("ret", "spy")]
        previo = todas.reindex(columns=cols).copy()
        todas = rentabilidades(todas, p, spy)
        for c in cols:  # no borrar rentabilidades ya calculadas que queden fuera de la ventana de 6 meses
            todas[c] = todas[c].fillna(pd.to_numeric(previo[c], errors="coerce"))
        todas.to_csv(f, index=False)
        print(f"señales nuevas {ultima}: {len(nuevas)}")
        print(nuevas.to_string(index=False))
        (OUT / "resumen.md").write_text(resumen(todas, f"En papel desde 16-dic-2026 ({VERSION})"), encoding="utf-8")


if __name__ == "__main__":
    main()
