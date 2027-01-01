## En papel desde 16-dic-2026 (v1_00)

Neto vs universo = (rent. - media de todas las acciones líquidas ese día, mismas entradas/salidas) x signo - 0,4 % (CORTO_PICO además - préstamo 25 % anual; CORTO_MV con 25 % y 100 %).
Neto vs SPY igual pero restando SPY. t de Newey-West (lag = horizonte) sobre la media diaria (señales del mismo día agrupadas).

| tipo | periodo | horizonte | señales | días | neto vs universo | mediana | aciertos | t | neto vs SPY | t SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| COMPRA | forward | d1 | 68 | 11 | -0.06% | -0.77% | 43% | +0.30 | -0.10% | +0.18 |
| COMPRA | forward | d5 | 63 | 8 | +2.06% | -0.14% | 48% | +1.17 | +0.90% | +0.49 |
| VENTA_CAIDA | forward | d1 | 39 | 10 | +0.07% | -1.07% | 44% | +0.65 | +0.13% | +0.81 |
| VENTA_CAIDA | forward | d5 | 35 | 7 | +1.31% | +0.49% | 51% | +1.69 | +2.63% | +2.60 |
| VENTA_CLIMAX | forward | d1 | 10 | 7 | -0.02% | +4.05% | 70% | -0.60 | +0.08% | -0.57 |
| VENTA_CLIMAX | forward | d5 | 7 | 4 | +7.43% | +5.80% | 57% | +0.87 | +8.60% | +1.14 |
| CORTO_PICO | forward | d1 | 68 | 11 | -0.84% | -0.13% | 47% | -1.23 | -0.80% | -1.09 |
| CORTO_PICO | forward | d5 | 63 | 8 | -3.36% | -1.16% | 38% | -1.86 | -2.19% | -1.17 |
| CORTO_MV p25 | forward | d1 | 3 | 3 | -3.46% | -3.96% | 0% | -12.59 | -3.45% | -8.83 |
| CORTO_MV p25 | forward | d5 | 3 | 3 | -10.56% | -10.93% | 33% | -1.45 | -9.11% | -1.27 |
| CORTO_MV p100 | forward | d1 | 3 | 3 | -3.76% | -4.26% | 0% | -13.68 | -3.74% | -9.59 |
| CORTO_MV p100 | forward | d5 | 3 | 3 | -12.05% | -12.42% | 33% | -1.66 | -10.60% | -1.48 |