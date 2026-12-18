## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 23 | 4 | +0.77% | +0.02% | 52% | +0.44 | +0.85% | +0.43 |
| VENTA_CAIDA | forward | d1 | 18 | 4 | -0.50% | -0.81% | 39% | -0.06 | -0.54% | -0.07 |
| VENTA_CLIMAX | forward | d1 | 1 | 1 | -20.90% | -20.90% | 0% | +nan | -21.28% | +nan |
| CORTO_PICO | forward | d1 | 23 | 4 | -1.66% | -0.92% | 35% | -1.89 | -1.74% | -1.78 |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.44% | -3.91% | 0% | -12.62 | -3.45% | -8.83 |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.74% | -4.21% | 0% | -13.72 | -3.74% | -9.59 |