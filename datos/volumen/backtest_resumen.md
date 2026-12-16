# Volumen anómalo v1_00: backtest 2026-12-16

Universo: 5741 acciones USA listadas hoy (sesgo de supervivencia: faltan las deslistadas).

## Resultados

Neto = (rent. - SPY) x signo - 0,4 %. t sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | media neta | mediana | aciertos | t |
|---|---|---|---|---|---|---|---|---|
| COMPRA | IS 2025-oct26 | d1 | 4211 | 433 | -0.79% | -0.95% | 41% | -6.31 |
| COMPRA | IS 2025-oct26 | d5 | 4211 | 433 | -0.78% | -1.59% | 43% | -2.70 |
| COMPRA | IS 2025-oct26 | d20 | 4211 | 433 | -0.68% | -2.82% | 43% | -3.08 |
| COMPRA | forward | d1 | 379 | 40 | +0.63% | +0.04% | 50% | +1.17 |
| COMPRA | forward | d5 | 332 | 36 | -0.22% | -0.46% | 47% | +1.09 |
| COMPRA | forward | d20 | 262 | 21 | +0.35% | +1.49% | 53% | +0.95 |
| VENTA_CAIDA | IS 2025-oct26 | d1 | 3670 | 424 | -0.27% | -0.24% | 48% | -2.04 |
| VENTA_CAIDA | IS 2025-oct26 | d5 | 3670 | 424 | +0.16% | +0.38% | 52% | +0.38 |
| VENTA_CAIDA | IS 2025-oct26 | d20 | 3670 | 424 | -0.73% | +0.54% | 52% | -0.12 |
| VENTA_CAIDA | forward | d1 | 474 | 38 | +0.20% | +0.01% | 50% | -0.10 |
| VENTA_CAIDA | forward | d5 | 428 | 34 | -0.66% | -0.04% | 50% | -1.55 |
| VENTA_CAIDA | forward | d20 | 319 | 21 | +0.10% | +0.27% | 51% | -0.30 |
| VENTA_CLIMAX | IS 2025-oct26 | d1 | 1233 | 360 | +0.15% | +0.78% | 55% | +0.39 |
| VENTA_CLIMAX | IS 2025-oct26 | d5 | 1233 | 360 | +1.08% | +4.90% | 61% | +1.14 |
| VENTA_CLIMAX | IS 2025-oct26 | d20 | 1233 | 360 | +6.22% | +10.94% | 64% | +5.26 |
| VENTA_CLIMAX | forward | d1 | 35 | 24 | +2.61% | -0.14% | 49% | +1.75 |
| VENTA_CLIMAX | forward | d5 | 32 | 21 | +4.55% | +0.24% | 50% | +1.35 |
| VENTA_CLIMAX | forward | d20 | 21 | 14 | +6.41% | -0.56% | 48% | +0.84 |

## BYND

```
     fecha         tipo ticker  rvol  ret_dia  subida_20d  cierre  volumen version    ret_d1    spy_d1    ret_d5    spy_d5   ret_d20   spy_d20   entrada
2026-02-27       COMPRA   BYND  5.69   0.1537       0.219   28.38  4936907   v1_00 -0.014337  0.011316 -0.052569 -0.009312 -0.238949 -0.063177 25.110001
2026-04-17       COMPRA   BYND  7.52   0.0524       0.158   24.69  6595303   v1_00  0.394231 -0.000085  0.049279  0.007280 -0.033654  0.042877 24.959999
2026-12-02       COMPRA   BYND  3.54   0.1257      -0.150    6.18  3935100   v1_00  0.079734  0.008294  0.455150 -0.011390       NaN       NaN  6.020000
2025-09-29  VENTA_CAIDA   BYND 33.94  -0.3614      -0.272   54.60  2177013   v1_00  0.044199  0.004902  0.298343  0.013094  0.000000  0.033654 54.299999
2026-08-11  VENTA_CAIDA   BYND  5.43  -0.1962      -0.327   12.54  4796983   v1_00 -0.021277 -0.002866  0.003940 -0.009371 -0.141056 -0.015890 12.690000
2026-09-23  VENTA_CAIDA   BYND  3.14  -0.1286      -0.293   10.03  3126700   v1_00 -0.087388  0.004070 -0.179742 -0.001885 -0.322741  0.011805 10.070000
2026-04-22 VENTA_CLIMAX   BYND  3.92   0.0526       0.601   33.00  4475527   v1_00 -0.136364 -0.001480 -0.259091  0.002932 -0.284545  0.044750 33.000000
```