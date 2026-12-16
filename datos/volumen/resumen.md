## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 3 | 1 | -0.67% | -0.74% | 33% | +nan | -1.09% | +nan |
| VENTA_CAIDA | forward | d1 | 6 | 1 | +0.60% | +1.24% | 50% | +nan | +1.02% | +nan |
| CORTO_PICO | forward | d1 | 3 | 1 | -0.23% | -0.16% | 33% | +nan | +0.19% | +nan |