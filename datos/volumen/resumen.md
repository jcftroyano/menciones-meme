## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 61 | 7 | -0.30% | -0.88% | 43% | -0.60 | -0.25% | -0.62 |
| COMPRA | forward | d5 | 13 | 3 | +0.62% | -0.72% | 31% | +0.05 | -0.52% | -0.68 |
| VENTA_CAIDA | forward | d1 | 34 | 6 | +0.18% | -0.81% | 44% | +0.85 | +0.22% | +0.88 |
| VENTA_CAIDA | forward | d5 | 15 | 3 | -1.52% | -1.75% | 40% | -0.61 | -0.63% | +0.01 |
| VENTA_CLIMAX | forward | d1 | 7 | 4 | +1.78% | +3.70% | 71% | -0.31 | +1.73% | -0.33 |
| VENTA_CLIMAX | forward | d5 | 1 | 1 | -18.32% | -18.32% | 0% | +nan | -16.90% | +nan |
| CORTO_PICO | forward | d1 | 61 | 7 | -0.60% | -0.02% | 49% | -0.60 | -0.65% | -0.64 |
| CORTO_PICO | forward | d5 | 13 | 3 | -1.91% | -0.58% | 31% | -1.02 | -0.77% | -0.27 |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.45% | -3.92% | 0% | -12.67 | -3.45% | -8.83 |
| CORTO_MV p25 | forward | d5 | 2 | 2 | -19.18% | -19.18% | 0% | +nan | -18.44% | +nan |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.75% | -4.22% | 0% | -13.76 | -3.74% | -9.59 |
| CORTO_MV p100 | forward | d5 | 2 | 2 | -20.67% | -20.67% | 0% | +nan | -19.92% | +nan |