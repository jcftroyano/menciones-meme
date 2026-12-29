## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 65 | 9 | -0.06% | -0.80% | 42% | +0.29 | -0.09% | +0.21 |
| COMPRA | forward | d5 | 58 | 6 | +0.97% | -0.11% | 48% | -0.01 | -0.17% | -1.43 |
| VENTA_CAIDA | forward | d1 | 36 | 8 | +0.18% | -0.80% | 44% | +0.97 | +0.22% | +1.02 |
| VENTA_CAIDA | forward | d5 | 31 | 5 | +0.35% | -1.01% | 45% | +0.87 | +1.65% | +1.72 |
| VENTA_CLIMAX | forward | d1 | 8 | 5 | -1.98% | +3.37% | 62% | -1.16 | -1.90% | -1.13 |
| VENTA_CLIMAX | forward | d5 | 6 | 3 | +7.72% | +8.30% | 50% | +0.51 | +8.81% | +0.69 |
| CORTO_PICO | forward | d1 | 65 | 9 | -0.84% | -0.09% | 48% | -1.05 | -0.81% | -0.95 |
| CORTO_PICO | forward | d5 | 58 | 6 | -2.26% | -1.19% | 38% | -1.26 | -1.13% | +0.03 |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.45% | -3.95% | 0% | -12.61 | -3.45% | -8.83 |
| CORTO_MV p25 | forward | d5 | 3 | 3 | -10.54% | -10.93% | 33% | -1.45 | -9.11% | -1.27 |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.75% | -4.24% | 0% | -13.70 | -3.74% | -9.59 |
| CORTO_MV p100 | forward | d5 | 3 | 3 | -12.03% | -12.42% | 33% | -1.65 | -10.60% | -1.48 |