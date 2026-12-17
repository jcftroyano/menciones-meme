# Puts en papel sobre CORTO_MV con precios de IBKR (regla fijada 17-dic-2026, no tocar)

Lo hace una tarea diaria de Claude (L-V 16:07 Madrid, ~10:07 Nueva York), porque solo el conector de IBKR da cadenas de opciones
(Yahoo y CBOE bloquean a GitHub). Archivo: `datos/volumen/puts_ibkr.csv`. Solo añadir filas o rellenar columnas vacías; no borrar.

## 1. Abrir puts nuevos
Para cada fila de `datos/volumen/senales.csv` con `tipo == CORTO_MV` cuyo id (`fecha_tipo_ticker`) no esté aún en `puts_ibkr.csv`:
1. `search_contracts` del ticker (fila con símbolo exacto, país US, sección OPT). Si no hay OPT: fila con `estado = sin_opciones`.
2. `get_option_parameters`: vencimiento regular con >= 21 días naturales y el más cercano a 30 días. Si no hay: `sin_vencimiento_21d`.
3. `get_price_snapshot` de la acción (`bid_ask`, `last`) -> spot = mitad de bid/ask (o last).
4. `get_option_data` con strikes entre 0,7 y 1,3 x spot; strike = el más cercano a spot.
5. `get_price_snapshot` del put (`bid_ask`, `last`, `implied_vol`). Prima = ASK. Si ask <= 0 o sin cotización: `estado = sin_ask`.
6. Fila: id, fecha_senal, ticker, fecha_entrada (hoy), hora_utc, spot, vencimiento, strike, put_conid, ask, bid, iv_anual, estado=abierto.

## 2. Marcas
Para cada put `abierto`: cuando hayan pasado 5 y 20 sesiones desde `fecha_entrada` (y si no está rellena), apuntar el BID del put
en `bid_d5` / `bid_d20` y el spot en `spot_d5` / `spot_d20` (con `get_price_snapshot` del `put_conid`).
Tras el vencimiento: `valor_venc = max(strike - cierre de la acción el día de vencimiento, 0)` (`get_price_history` diaria) y `estado = vencido`.

## 3. Resumen
Actualizar `datos/volumen/puts_ibkr_resumen.md`: señales, sin opciones/ask, con put, prima mediana en % del spot, IV mediana,
rentabilidad media y mediana sobre la prima a D5 (bid_d5/ask-1), D20 y vencimiento, y % de aciertos.

Límites: search_contracts máx. 30/min. Si un dato falla, dejar la celda vacía y seguir; no reintentar en bucle.
