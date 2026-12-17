## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 13 | 3 | -0.27% | -0.73% | 46% | -1.73 | -0.18% | -1.27 |
| VENTA_CAIDA | forward | d1 | 15 | 3 | -1.32% | -1.54% | 27% | -4.37 | -1.35% | -3.02 |
| VENTA_CLIMAX | forward | d1 | 1 | 1 | -20.90% | -20.90% | 0% | +nan | -21.28% | +nan |
| CORTO_PICO | forward | d1 | 13 | 3 | -0.63% | -0.17% | 38% | -2.46 | -0.71% | -1.74 |
| CORTO_MV p25 | forward | d1 | 2 | 2 | -3.21% | -3.21% | 0% | +nan | -3.18% | +nan |
| CORTO_MV p100 | forward | d1 | 2 | 2 | -3.50% | -3.50% | 0% | +nan | -3.48% | +nan |