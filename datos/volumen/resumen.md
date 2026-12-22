## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 58 | 6 | -0.30% | -0.76% | 43% | -0.70 | -0.30% | -0.70 |
| COMPRA | forward | d5 | 9 | 2 | +2.99% | +0.66% | 56% | +nan | +1.41% | +nan |
| VENTA_CAIDA | forward | d1 | 31 | 5 | -0.34% | -1.20% | 39% | -0.09 | -0.35% | -0.09 |
| VENTA_CAIDA | forward | d5 | 14 | 2 | -2.28% | -2.29% | 43% | +nan | -0.66% | +nan |
| VENTA_CLIMAX | forward | d1 | 6 | 3 | +1.43% | +3.99% | 67% | -0.54 | +1.41% | -0.54 |
| VENTA_CLIMAX | forward | d5 | 1 | 1 | -18.32% | -18.32% | 0% | +nan | -16.90% | +nan |
| CORTO_PICO | forward | d1 | 58 | 6 | -0.60% | -0.13% | 47% | -0.36 | -0.60% | -0.31 |
| CORTO_PICO | forward | d5 | 9 | 2 | -4.28% | -1.96% | 22% | +nan | -2.71% | +nan |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.45% | -3.92% | 0% | -12.67 | -3.45% | -8.83 |
| CORTO_MV p25 | forward | d5 | 2 | 2 | -20.08% | -20.08% | 0% | +nan | -18.44% | +nan |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.75% | -4.22% | 0% | -13.76 | -3.74% | -9.59 |
| CORTO_MV p100 | forward | d5 | 2 | 2 | -21.57% | -21.57% | 0% | +nan | -19.92% | +nan |