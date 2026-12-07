# Estado
Actualizado: 2026-12-07

**Producción (main):** tag `produccion-2026-12-03_1327`. La extensión ACC no depende del deploy.

**Extensión ACC v0.13.0** (v0.11.0 confirmada en ACC real; v0.12.0 sin probar en real).
- Descarga en `...\0.1.1. Automatización de procesos\A30. ProgramacionesControl` (carpeta en `%LOCALAPPDATA%\PAC-ACC\config.json`).
- v0.12.0: al terminar abre `scripts/publicar_descargas.bat` (vía guardador, `accion: publicar`): lista por slug el .mpp más reciente, marca [x] las que son otra programación que la última subida desde ACC (`archivoOrigen` + `archivoSha` en `cronogramasGenerales`); ventana gráfica (tkinter, pythonw) con casillas, botón Subir y registro. Llama a `procesar_cronograma.py` con fecha de corte = día del ciclo y `subidoPor` "Extensión ACC". Probado en seco (`--probar`, sin escribir).
- v0.13.0: nombre con versión (`_v5`); la app (sin publicar) muestra "Fecha cargue PAC · Fecha cargue ACC (v5)".
- Falta: primera subida real, publicar la app a producción y commit.
- Ideas sin pedir: descargar solo si la fecha de ACC es nueva.

**Pendiente del usuario**
- Activar SSTA en cada proyecto que la use (Gestionar entornos). Está apagada por defecto.
