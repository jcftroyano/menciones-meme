## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 63 | 8 | -0.41% | -0.88% | 41% | -1.31 | -0.44% | -1.36 |
| COMPRA | forward | d5 | 52 | 5 | +1.81% | +0.04% | 50% | +2.45 | +0.70% | -0.11 |
| VENTA_CAIDA | forward | d1 | 35 | 7 | +0.08% | -1.11% | 43% | +0.30 | +0.11% | +0.36 |
| VENTA_CAIDA | forward | d5 | 31 | 5 | +0.37% | -0.97% | 48% | +0.88 | +1.65% | +1.72 |
| VENTA_CLIMAX | forward | d1 | 8 | 5 | -1.86% | +3.37% | 62% | -1.15 | -1.79% | -1.12 |
| VENTA_CLIMAX | forward | d5 | 5 | 2 | +5.84% | -0.64% | 40% | +nan | +6.91% | +nan |
| CORTO_PICO | forward | d1 | 63 | 8 | -0.49% | -0.02% | 49% | +0.12 | -0.46% | +0.22 |
| CORTO_PICO | forward | d5 | 52 | 5 | -3.11% | -1.33% | 38% | -4.94 | -1.99% | -2.33 |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.45% | -3.94% | 0% | -12.64 | -3.45% | -8.83 |
| CORTO_MV p25 | forward | d5 | 3 | 3 | -10.52% | -10.92% | 33% | -1.45 | -9.11% | -1.27 |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.75% | -4.24% | 0% | -13.73 | -3.74% | -9.59 |
| CORTO_MV p100 | forward | d5 | 3 | 3 | -12.01% | -12.41% | 33% | -1.65 | -10.60% | -1.48 |