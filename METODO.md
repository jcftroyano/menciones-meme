# Menciones meme: señal por aceleración de menciones (v1_00, 16-dic-2026)

Objetivo (Juan, 16-dic): detectar ANTES una meme que empieza a acelerar en menciones (caso Beyond Meat 4 -> 40, que el agente diario vio tarde), dar señal de COMPRA, y también de VENTA, y guardar los resultados unos meses antes de decidir nada. **No opera.**

## Por qué un script en el PC y no una tarea programada
- Las tareas programadas de Claude van como mínimo cada hora, y cada ejecución es una sesión de IA entera (lenta y cara para algo cada 10 min).
- El contenedor de Claude no llega a ApeWisdom ni a Yahoo (red bloqueada).
- Solución: `menciones_meme_v1_00.py` en el PC de Juan con el Programador de tareas de Windows. Sin IA, sin claves, gratis.

## Fuente
ApeWisdom API, `all-stocks`, páginas 1-3 (top ~300). Cada ticker trae `mentions` = menciones en las **últimas 24 h (ventana móvil)** y `mentions_24h_ago` = la ventana de 24 h de hace un día. ApeWisdom no publica cada cuánto se actualiza: `datos/capturas.csv` (columna `cambio`) lo medirá. Si solo cambia cada hora, bajar a 1 captura por hora no pierde nada.

## Matemática: de la ventana móvil a la tasa por hora
Con M(t) = menciones en (t-24h, t]:
  M(t) - M(t-1h) = N(t-1h, t] - N(t-25h, t-24h]
La hora que sale de la ventana no se conoce; se aproxima por la media horaria del día anterior, d24/24. Así
  r1h(t) = M(t) - M(t-1h) + d24(t)/24   (menciones estimadas en la última hora)
  r1h_prev = lo mismo una hora antes.   base = max(d24/24, 1).
Si el ticker no estaba en el top-300 hace 1 h, se usa el mínimo de esa foto como cota superior de M(t-1h) (estimación conservadora de r1h).

## Regla fijada de antemano (no se toca; si se cambia, v1_01 con fecha)
Graba 24 h todos los días (Juan 16-dic: la aceleración puede salir antes de la apertura). Señales de lunes a viernes a cualquier hora, marcadas por fase (hora NY): pre 4:00-9:30, sesion 9:30-16:00, post 16:00-20:00, noche. El fin de semana solo graba. Se excluyen falsos positivos (DTE, CD, API...), ETFs de índice y grandes valores (NVDA, TSLA, AAPL...).
- **COMPRA**: r1h >= 15 y r1h >= 5 x base y r1h >= 2 x r1h_prev. Una por ticker y día.
- **VENTA (agotamiento)**: en los 3 días hábiles tras una COMPRA del mismo ticker, cuando r1h <= 40 % del pico de r1h desde la compra y r1h < r1h_prev. Una por compra. Se evalúa como corto.
En cada señal se guarda el precio y el % ya subido desde el cierre anterior (`ret_desde_cierre_pct`), para ver después si la señal llega tarde (lo que pasó con Beyond Meat) y si "comprar tarde" debería ser en realidad una venta contraria. Eso se analiza al final, no se cambia ahora.

## Evaluación en papel
`--evaluar` (una vez al día tras el cierre): `entrada` = primer minuto tras la señal, incluido pre/post (yfinance 1m con extended hours), y de ahí la rentabilidad a +60 min. `entrada_apertura` = si la señal es en sesión, el primer minuto de sesión tras ella; si no, la apertura de la siguiente sesión regular (cuando se puede operar el CFD). Desde ahí, cierre del día, D+1 y D+5. Lo mismo para SPY. El resumen sale por fase, para ver si las señales tempranas (pre/noche) anticipan. `--resumen`: media neta de SPY y de un coste de 0,4 % ida y vuelta, % aciertos y t por horizonte, COMPRA y VENTA por separado.
yfinance solo guarda 7 días de datos de 1 minuto: si `--evaluar` no corre en una semana, se pierde la cifra de 60 min de esas señales.

## Cuándo decidir (regla de Juan de los 2 meses)
- Todas las señales son fuera de muestra porque la regla está fijada hoy.
- Se graba unos meses (Juan, 16-dic). Mínimo ~30 señales de COMPRA antes de mirar en serio.
- Si al revisar se quieren probar otros umbrales con las fotos guardadas (se puede, `snapshots/` tiene todo), los **2 últimos meses grabados no se usan para elegirlos** y se dan aparte. Cuidado con el sobreajuste: muchas variantes de umbral sobre pocas memes.
- Coste real: CFD de acciones pequeñas en MT5 con spread amplio; mirar el spread del bróker antes de pensar en operar.

## Archivos (en la carpeta `datos/` junto al script)
- snapshots/AAAA-MM-DD.csv: foto cada 10 min (ts_utc,ticker,name,rank,mentions,mentions_24h_ago,upvotes)
- capturas.csv: cada captura y si cambió respecto a la anterior
- senales.csv: COMPRA/VENTA con métricas y precio
- evaluacion.csv: rentabilidades y SPY
- estado.json: compras abiertas (pico de r1h) para las ventas
- log.txt
