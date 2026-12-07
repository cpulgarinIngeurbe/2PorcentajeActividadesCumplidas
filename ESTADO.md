# Estado
Actualizado: 2026-12-07

**Producción (main):** commit `59bf877` (2026-12-07): ventana de subida ACC→PAC y "Fecha cargue PAC/ACC". Último tag `desarrollo-2026-12-07_1018`. La extensión ACC no depende del deploy.

**Extensión ACC v0.13.0** (v0.11.0 confirmada en ACC real; v0.12.0 sin probar en real).
- Descarga en `...\0.1.1. Automatización de procesos\A30. ProgramacionesControl` (carpeta en `%LOCALAPPDATA%\PAC-ACC\config.json`).
- v0.12.0: al terminar abre `scripts/publicar_descargas.bat` (vía guardador, `accion: publicar`): lista por slug el .mpp más reciente, marca [x] las que son otra programación que la última subida desde ACC (`archivoOrigen` + `archivoSha` en `cronogramasGenerales`); ventana gráfica (tkinter, pythonw) con casillas, botón Subir y registro. Llama a `procesar_cronograma.py` con fecha de corte = día del ciclo y `subidoPor` "Extensión ACC". Probado en seco (`--probar`, sin escribir).
- v0.13.0: nombre con versión (`_v5`); la app (publicada) muestra "Fecha cargue PAC · Fecha cargue ACC (v5)".
- Falta: confirmar la primera subida real a PAC.
- Ideas sin pedir: descargar solo si la fecha de ACC es nueva.

**PrePAC (publicado 2026-12-07):** "Frente de trabajo" pasa a "Unidad estructural": `unidadesDeNombre` detecta Torre N, UE N, Edificio Comunal N, Tanque <tipo>, Parqueaderos, Portería, Plataforma [Etapa N], Urbanismo en el nombre de la tarea y sus capítulos (`unidadesDeTarea`). Probado contra los 8 cronogramas reales (Parkview no tiene unidades).

**Pendiente del usuario**
- Activar SSTA en cada proyecto que la use (Gestionar entornos). Está apagada por defecto.
