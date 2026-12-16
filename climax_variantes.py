#!/usr/bin/env python3
"""
Corto tras clímax de volumen (VENTA_CLIMAX v1_00): limpieza del sesgo de contrasplits y 3 formas de operarlo.
TODO FIJADO DE ANTEMANO el 16-dic-2026, antes de ver resultados:

Limpieza: el filtro de precio (1-100 $) se recalcula con el precio SIN ajustar por splits/contrasplits
          (precio real = ajustado x producto de los ratios de split posteriores a la fecha).
V0 base       : corto en la apertura de D+1; cierre en D+20 / D+60.
V1 confirmación: corto en la apertura siguiente al primer cierre por debajo del mínimo del día del clímax,
                 dentro de 5 sesiones; si no ocurre, no se opera. Salida 20/60 sesiones tras el clímax.
V2 stop        : como V0, pero se cierra con pérdida si el máximo diario llega a +50 % sobre la entrada
                 (se asume salida a entrada x 1,5, o a la apertura si abre por encima: hueco).
Cobertura      : todo se mide contra IWM (largo IWM / corto acción = neutral a small caps) y contra SPY.
Costes         : 0,4 % ida y vuelta + préstamo del corto: 0, 25, 50 y 100 % anual (memes suelen estar en 20-100 %).
Pruebas en total: 3 variantes x 2 horizontes x 4 costes de préstamo = 24 cifras (+ por año). Ojo sobreajuste.
Forward: señales desde 2026-10-16 aparte (solo D20 tiene datos).
"""
import time, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd, yfinance as yf

OUT = Path(__file__).resolve().parent / "datos" / "volumen"
INICIO_FORWARD = "2026-10-16"
COSTE, STOP = 0.004, 0.5
PRESTAMO = [0.0, 0.25, 0.5, 1.0]
HZ = {"d20": 20, "d60": 60}


def nw_t(x, fechas, lag):
    dia = x.groupby(fechas).mean().sort_index()
    n = len(dia)
    if n < 3:
        return np.nan
    e = (dia - dia.mean()).values
    v = e @ e / n
    for k in range(1, min(lag, n - 1) + 1):
        v += 2 * (1 - k / (min(lag, n - 1) + 1)) * (e[k:] @ e[:-k]) / n
    return dia.mean() / np.sqrt(max(v, 1e-18) / n)


def main():
    sen = pd.read_csv(OUT / "backtest_senales_2020.csv", keep_default_na=False, na_values=[""])
    sen = sen[sen.tipo == "VENTA_CLIMAX"].reset_index(drop=True)
    tick = sorted(sen.ticker.unique())
    print("señales", len(sen), "tickers", len(tick), flush=True)
    # precios
    trozos = []
    for i in range(0, len(tick), 200):
        trozos.append(yf.download(tick[i:i + 200], start="2019-10-01", interval="1d", auto_adjust=True,
                                  group_by="column", threads=True, progress=False))
        time.sleep(2)
    P = {k: pd.concat([t[k] for t in trozos], axis=1) for k in ("Open", "High", "Low", "Close")}
    ref = yf.download(["SPY", "IWM"], start="2019-10-01", interval="1d", auto_adjust=True, group_by="column", progress=False)
    # splits
    factor_post = {}
    for j, t in enumerate(tick):
        try:
            s = yf.Ticker(t).splits
            factor_post[t] = s if s is not None else pd.Series(dtype=float)
        except Exception:
            factor_post[t] = pd.Series(dtype=float)
        if j % 100 == 0:
            print("splits", j, flush=True); time.sleep(1)
    def precio_real(t, fecha, adj):
        s = factor_post[t]
        if s is None or len(s) == 0:
            return adj
        idx = s.index.tz_localize(None) if s.index.tz is not None else s.index
        f = float(np.prod(s.values[idx > pd.Timestamp(fecha)])) if (idx > pd.Timestamp(fecha)).any() else 1.0
        return adj * f
    sen["cierre_real"] = [precio_real(t, f, c) for t, f, c in zip(sen.ticker, sen.fecha, sen.cierre)]
    # el filtro se aplicó con el cierre de ayer; aproximamos con el real de hoy / (1+ret_dia)
    sen["cierre_ayer_real"] = sen.cierre_real / (1 + sen.ret_dia)
    sen["pasa_real"] = (sen.cierre_ayer_real >= 1) & (sen.cierre_ayer_real <= 100)
    print("pasan con precio real:", sen.pasa_real.sum(), "de", len(sen), flush=True)

    idx = P["Close"].index
    filas = []
    for r in sen.itertuples():
        f = pd.Timestamp(r.fecha)
        if f not in idx or r.ticker not in P["Close"].columns:
            continue
        k = idx.get_loc(f)
        O, H, L, C = (P[x][r.ticker].values for x in ("Open", "High", "Low", "Close"))
        res = {"fecha": r.fecha, "ticker": r.ticker, "pasa_real": r.pasa_real}
        # entradas
        k0 = k + 1
        k1 = None
        for j in range(k + 1, min(k + 6, len(idx))):
            if C[j] < L[k]:
                k1 = j + 1
                break
        for h, n in HZ.items():
            ks = k + n
            for nombre, ke, stop in (("V0", k0, False), ("V1", k1, False), ("V2", k0, True)):
                if ke is None or ke >= len(idx) or ks >= len(idx) or ke > ks or not np.isfinite(O[ke]) or O[ke] <= 0:
                    continue
                e = O[ke]
                sal = C[ks]
                if stop:
                    for j in range(ke, ks + 1):
                        if O[j] >= e * (1 + STOP):
                            sal = O[j]; break
                        if H[j] >= e * (1 + STOP):
                            sal = e * (1 + STOP); break
                if not np.isfinite(sal):
                    continue
                ret = sal / e - 1
                dias = ks - ke + 1
                for bm in ("IWM", "SPY"):
                    rb = ref["Close"][bm].iloc[ks] / ref["Open"][bm].iloc[ke] - 1
                    res[f"{nombre}_{h}_{bm}"] = -(ret - rb)
                res[f"{nombre}_{h}_dias"] = dias
        filas.append(res)
    df = pd.DataFrame(filas)
    df["periodo"] = np.where(df.fecha >= INICIO_FORWARD, "forward", "IS " + df.fecha.str[:4])
    df.to_csv(OUT / "climax_variantes.csv", index=False)

    lin = ["# Corto tras clímax: limpieza de contrasplits y variantes (16-dic-2026)", "",
           f"Señales VENTA_CLIMAX 2020-26: {len(sen)}; pasan el filtro con precio real (sin ajustar): {int(sen.pasa_real.sum())}.",
           "Ganancia del corto neta = -(rent. acción - rent. IWM) - 0,4 % - préstamo x días/252. t de Newey-West (lag = horizonte) sobre la media diaria.", ""]
    d = df[df.pasa_real]
    for h in HZ:
        lin += [f"## {h}", "", "| variante | préstamo anual | periodo | n | media | mediana | aciertos | t | peor 5 % |", "|---|---|---|---|---|---|---|---|---|"]
        for v in ("V0", "V1", "V2"):
            col = f"{v}_{h}_IWM"
            if col not in d:
                continue
            for pr in PRESTAMO:
                for per in ["todo IS"] + sorted(d.periodo.unique(), key=lambda x: (x == "forward", x)):
                    s = d[d.periodo != "forward"] if per == "todo IS" else d[d.periodo == per]
                    s = s.dropna(subset=[col])
                    if s.empty:
                        continue
                    x = s[col] - COSTE - pr * s[f"{v}_{h}_dias"] / 252
                    if per != "todo IS" and pr not in (0.0, 0.5):
                        continue
                    lin.append(f"| {v} | {pr:.0%} | {per} | {len(x)} | {x.mean():+.1%} | {x.median():+.1%} | {(x > 0).mean():.0%} | {nw_t(x, s.fecha, HZ[h]):+.2f} | {x.quantile(0.05):+.0%} |")
        lin.append("")
    txt = "\n".join(lin)
    (OUT / "climax_variantes.md").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
