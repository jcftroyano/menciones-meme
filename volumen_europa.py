#!/usr/bin/env python3
"""
Réplica en Europa de volumen.py v1_00 (16-dic-2026): MISMAS reglas, sin reoptimizar.
- Universo: acciones listadas hoy en Yahoo (yf.screen) por país, bolsa principal, cap > 50 M en moneda local.
- Precios y volumen en € equivalentes (tipo de cambio fijo aproximado) solo para los filtros 1-100 y 1 M/día.
- Base = media del universo líquido del MISMO país el mismo día. "SPY" en las tablas = ETF STOXX 600 (EXSA.DE).
- Cada país con su propio calendario de sesiones.
"""
import time, sys
from pathlib import Path
import numpy as np, pandas as pd, yfinance as yf
from yfinance import EquityQuery
import volumen as V

OUT = Path(__file__).resolve().parent / "datos" / "volumen"
PAISES = {"de": ".DE", "fr": ".PA", "gb": ".L", "es": ".MC", "it": ".MI", "nl": ".AS", "ch": ".SW",
          "se": ".ST", "be": ".BR", "pt": ".LS", "at": ".VI", "dk": ".CO", "fi": ".HE", "no": ".OL", "ie": ".IR"}
FX = {"EUR": 1.0, "GBp": 0.0117, "GBP": 1.17, "GBX": 0.0117, "CHF": 1.07, "SEK": 0.087, "NOK": 0.085, "DKK": 0.134}


def universo_pais(region, suf):
    out, off, vistos = {}, 0, set()
    while True:
        q = EquityQuery("and", [EquityQuery("eq", ["region", region]), EquityQuery("gt", ["intradaymarketcap", 5e7])])
        try:
            r = yf.screen(q, size=250, offset=off, sortField="intradaymarketcap", sortAsc=False)
        except Exception as e:
            print("screen error", region, off, e, flush=True); break
        qs = r.get("quotes", []) if isinstance(r, dict) else []
        antes = len(vistos)
        for x in qs:
            vistos.add(x.get("symbol", ""))
            s = x.get("symbol", "")
            if s.endswith(suf):
                out[s] = x.get("currency", "EUR")
        if len(qs) < 250 or len(vistos) == antes or off > 6000:  # sin novedades: la paginación no avanza
            break
        off += 250
        time.sleep(1)
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--diario":
        return diario()
    inicio = sys.argv[1] if len(sys.argv) > 1 else "2020-01-01"
    ref = yf.download("EXSA.DE", start="2019-10-01", interval="1d", auto_adjust=True, progress=False)
    ref = pd.DataFrame({"Open": ref["Open"].squeeze(), "Close": ref["Close"].squeeze()})
    todas, lin_univ = [], []
    for region, suf in PAISES.items():
        u = universo_pais(region, suf)
        print(region, len(u), flush=True)
        if len(u) < 20:
            lin_univ.append(f"{region}: {len(u)} (omitido)"); continue
        syms = sorted(u)
        p = V.descargar(syms, None, (pd.Timestamp(inicio) - pd.Timedelta(days=60)).strftime("%Y-%m-%d"))
        filas_validas = p["Close"].notna().sum(axis=1) > 0.2 * p["Close"].shape[1]
        for k in p:
            p[k] = p[k].loc[filas_validas]
        fx = pd.Series({s: FX.get(u.get(s, "EUR"), np.nan) for s in p["Close"].columns})
        fx = fx.dropna()
        for k in ("Open", "High", "Low", "Close"):
            p[k] = p[k][fx.index] * fx
        p["Volume"] = p["Volume"][fx.index]
        lin_univ.append(f"{region}: {len(u)} acciones, {len(fx)} con datos y divisa conocida")
        sen = V.senales(p)
        if sen.empty:
            continue
        sen = sen[sen.fecha >= inicio].reset_index(drop=True)
        r = ref.reindex(p["Close"].index).ffill()
        sen = V.rentabilidades(sen, p, r)
        sen["pais"] = region
        todas.append(sen)
    sen = pd.concat(todas, ignore_index=True)
    sen.to_csv(OUT / "europa_senales.csv", index=False)
    txt = "# Volumen anómalo v1_00: réplica en Europa\n\nMismas reglas que en EE. UU. Universo listado hoy (sesgo de supervivencia, mitigado con la base del mismo país y día). 'SPY' = ETF STOXX 600.\n\n"
    txt += "\n".join("- " + x for x in lin_univ) + "\n\n" + V.resumen(sen, "Todos los países juntos")
    for g, nombre in ((["gb"], "Reino Unido"), (["de", "at", "ch"], "DACH"), (["fr", "nl", "be", "pt", "ie", "it", "es"], "Euronext + sur"), (["se", "dk", "fi", "no"], "Nórdicos")):
        s = sen[sen.pais.isin(g)]
        if len(s):
            txt += "\n\n" + V.resumen(s, nombre)
    (OUT / "europa_resumen.md").write_text(txt, encoding="utf-8")
    print(txt)



def diario():
    """Registro en papel (desde 16-dic-2026): señales del último día por país; rellena rentabilidades."""
    f = OUT / "europa_diario.csv"
    hist = pd.read_csv(f, keep_default_na=False, na_values=[""]) if f.exists() else pd.DataFrame()
    ref = yf.download("EXSA.DE", period="6mo", interval="1d", auto_adjust=True, progress=False)
    ref = pd.DataFrame({"Open": ref["Open"].squeeze(), "Close": ref["Close"].squeeze()})
    nuevas_todas, act = [], []
    for region, suf in PAISES.items():
        u = universo_pais(region, suf)
        if len(u) < 20:
            continue
        p = V.descargar(sorted(u), "6mo")
        ok = p["Close"].notna().sum(axis=1) > 0.2 * p["Close"].shape[1]
        for k in p:
            p[k] = p[k].loc[ok]
        fx = pd.Series({s: FX.get(u.get(s, "EUR"), np.nan) for s in p["Close"].columns}).dropna()
        for k in ("Open", "High", "Low", "Close"):
            p[k] = p[k][fx.index] * fx
        p["Volume"] = p["Volume"][fx.index]
        sen = V.senales(p)
        r = ref.reindex(p["Close"].index).ffill()
        if len(sen):
            ult = sen.fecha.max()
            nuevas = sen[sen.fecha == ult].assign(pais=region)
            nuevas_todas.append(nuevas)
        previas = hist[hist.get("pais", pd.Series(dtype=str)) == region] if len(hist) else pd.DataFrame()
        if len(previas):
            cols = [c for c in previas.columns if c.startswith(("ret_", "spy_", "base_", "entrada"))]
            prev_vals = previas[cols].apply(pd.to_numeric, errors="coerce")
            nuevo = V.rentabilidades(previas[[c for c in previas.columns if c not in cols]], p, r)
            for c in cols:
                nuevo[c] = nuevo[c].fillna(prev_vals[c].values)
            act.append(nuevo)
        if len(sen):
            act.append(V.rentabilidades(nuevas_todas[-1], p, r))
    todo = pd.concat(act, ignore_index=True) if act else hist
    todo = todo.drop_duplicates(["fecha", "tipo", "ticker"], keep="first")
    todo.to_csv(f, index=False)
    (OUT / "europa_diario_resumen.md").write_text(V.resumen(todo, "Europa en papel desde 16-dic-2026"), encoding="utf-8")
    print("filas", len(todo))


if __name__ == "__main__":
    main()
