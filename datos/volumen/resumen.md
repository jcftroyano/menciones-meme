## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 66 | 10 | -0.06% | -0.78% | 42% | +0.31 | -0.10% | +0.18 |
| COMPRA | forward | d5 | 61 | 7 | +2.74% | -0.07% | 49% | +1.46 | +1.59% | +1.09 |
| VENTA_CAIDA | forward | d1 | 38 | 9 | +0.07% | -1.08% | 42% | +0.63 | +0.13% | +0.80 |
| VENTA_CAIDA | forward | d5 | 34 | 6 | +1.37% | +0.50% | 53% | +1.50 | +2.67% | +2.19 |
| VENTA_CLIMAX | forward | d1 | 9 | 6 | -0.97% | +3.71% | 67% | -1.02 | -0.84% | -0.97 |
| VENTA_CLIMAX | forward | d5 | 7 | 4 | +7.45% | +5.79% | 57% | +0.87 | +8.60% | +1.14 |
| CORTO_PICO | forward | d1 | 66 | 10 | -0.84% | -0.12% | 47% | -1.16 | -0.80% | -1.02 |
| CORTO_PICO | forward | d5 | 61 | 7 | -4.03% | -1.23% | 36% | -1.82 | -2.89% | -1.44 |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.45% | -3.95% | 0% | -12.54 | -3.45% | -8.83 |
| CORTO_MV p25 | forward | d5 | 3 | 3 | -10.52% | -10.90% | 33% | -1.45 | -9.11% | -1.27 |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.74% | -4.24% | 0% | -13.62 | -3.74% | -9.59 |
| CORTO_MV p100 | forward | d5 | 3 | 3 | -12.01% | -12.39% | 33% | -1.65 | -10.60% | -1.48 |