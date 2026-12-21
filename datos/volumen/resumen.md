## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 52 | 5 | +0.25% | -0.41% | 46% | +0.42 | +0.28% | +0.41 |
| COMPRA | forward | d5 | 6 | 1 | +3.59% | +1.01% | 50% | +nan | +2.16% | +nan |
| VENTA_CAIDA | forward | d1 | 31 | 5 | -0.33% | -1.19% | 39% | -0.08 | -0.35% | -0.09 |
| VENTA_CAIDA | forward | d5 | 8 | 1 | -6.88% | -6.93% | 25% | +nan | -5.45% | +nan |
| VENTA_CLIMAX | forward | d1 | 5 | 2 | +1.01% | +3.71% | 80% | +nan | +0.94% | +nan |
| VENTA_CLIMAX | forward | d5 | 1 | 1 | -18.33% | -18.33% | 0% | +nan | -16.90% | +nan |
| CORTO_PICO | forward | d1 | 52 | 5 | -1.15% | -0.49% | 44% | -2.25 | -1.18% | -2.11 |
| CORTO_PICO | forward | d5 | 6 | 1 | -4.88% | -2.30% | 17% | +nan | -3.45% | +nan |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.45% | -3.92% | 0% | -12.62 | -3.45% | -8.83 |
| CORTO_MV p25 | forward | d5 | 1 | 1 | -29.25% | -29.25% | 0% | +nan | -27.82% | +nan |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.74% | -4.22% | 0% | -13.71 | -3.74% | -9.59 |
| CORTO_MV p100 | forward | d5 | 1 | 1 | -30.74% | -30.74% | 0% | +nan | -29.31% | +nan |