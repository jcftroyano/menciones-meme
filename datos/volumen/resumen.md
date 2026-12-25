## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 63 | 8 | -0.41% | -0.89% | 41% | -1.32 | -0.44% | -1.36 |
| COMPRA | forward | d5 | 23 | 4 | +1.66% | -0.33% | 43% | +1.51 | +0.38% | -0.43 |
| VENTA_CAIDA | forward | d1 | 35 | 7 | +0.08% | -1.11% | 43% | +0.30 | +0.11% | +0.36 |
| VENTA_CAIDA | forward | d5 | 18 | 4 | +0.11% | -0.86% | 50% | +0.68 | +1.60% | +1.26 |
| VENTA_CLIMAX | forward | d1 | 7 | 4 | +1.68% | +3.71% | 71% | -0.35 | +1.75% | -0.32 |
| VENTA_CLIMAX | forward | d5 | 1 | 1 | -18.31% | -18.31% | 0% | +nan | -16.90% | +nan |
| CORTO_PICO | forward | d1 | 63 | 8 | -0.49% | -0.01% | 49% | +0.11 | -0.46% | +0.22 |
| CORTO_PICO | forward | d5 | 23 | 4 | -2.95% | -0.97% | 35% | -3.25 | -1.67% | -1.35 |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.45% | -3.94% | 0% | -12.66 | -3.45% | -8.83 |
| CORTO_MV p25 | forward | d5 | 3 | 3 | -10.52% | -10.92% | 33% | -1.45 | -9.11% | -1.27 |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.75% | -4.24% | 0% | -13.76 | -3.74% | -9.59 |
| CORTO_MV p100 | forward | d5 | 3 | 3 | -12.01% | -12.41% | 33% | -1.65 | -10.60% | -1.48 |