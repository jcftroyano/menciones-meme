# menciones-meme

Graba las menciones de Reddit (ApeWisdom) y marca señales de COMPRA (aceleración) y VENTA (agotamiento) en acciones meme. **Solo papel, no opera.** Regla y matemática en METODO.md.

- `captura.yml`: cada 30 min, todos los días, guarda `datos/snapshots/` y `datos/senales.csv`.
- `evaluar.yml`: L-V tras el cierre USA, rellena `datos/evaluacion.csv` y muestra el resumen en el log.
- Avisos por Telegram opcionales: secretos del repo `MM_TG_TOKEN` y `MM_TG_CHAT`.
