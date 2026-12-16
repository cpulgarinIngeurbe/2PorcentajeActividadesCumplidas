# Estado
Actualizado: 2026-12-16

**Producción (main):** commit `72d4557` (2026-12-07, PrePAC por unidad estructural). Último tag `produccion-2026-12-07_1414`. La extensión ACC no depende del deploy.

**Pendiente de publicar (desarrollo):** `4a99052` (visores solo con elementos vinculados) y `4281146` (Control: filtros sin rearmar el visor, Programados por defecto, estética Bitácora BIM, menú 🎨 Color por). Pendiente: revisar con el usuario el caso Cortteza "otro usuario ve tareas que no programó" (necesita permiso para leer actas con la credencial).

**Extensión ACC v0.13.0** (v0.11.0 confirmada en ACC real; v0.12.0 sin probar en real).
- Descarga en `...\0.1.1. Automatización de procesos\A30. ProgramacionesControl` (carpeta en `%LOCALAPPDATA%\PAC-ACC\config.json`).
- v0.12.0: al terminar abre `scripts/publicar_descargas.bat` (vía guardador, `accion: publicar`): lista por slug el .mpp más reciente, marca [x] las que son otra programación que la última subida desde ACC (`archivoOrigen` + `archivoSha` en `cronogramasGenerales`); ventana gráfica (tkinter, pythonw) con casillas, botón Subir y registro. Llama a `procesar_cronograma.py` con fecha de corte = día del ciclo y `subidoPor` "Extensión ACC". Probado en seco (`--probar`, sin escribir).
- v0.13.0: nombre con versión (`_v5`); la app (publicada) muestra "Fecha cargue PAC · Fecha cargue ACC (v5)".
- Falta: confirmar la primera subida real a PAC.
- Ideas sin pedir: descargar solo si la fecha de ACC es nueva.

**PrePAC (publicado 2026-12-07):** "Frente de trabajo" pasa a "Unidad estructural": `unidadesDeNombre` detecta Torre N, UE N, Edificio Comunal N, Tanque <tipo>, Parqueaderos, Portería, Plataforma [Etapa N], Urbanismo en el nombre de la tarea y sus capítulos (`unidadesDeTarea`). Probado contra los 8 cronogramas reales (Parkview no tiene unidades).

**Calendario de reuniones (publicado 2026-12-07, solo admin):** Parametrización > 📅 Calendario de reuniones (`abrirReuniones`). Pestaña Horarios: tablero Sin programar + lunes a sábado, arrastrar cambia el día, hora en la tarjeta (`config/reuniones`). Pestaña Cumplimiento (`evaluarReuniones`): por reunión, acta cerrada el día o el anterior = verde; ±3 días = amarillo; sin acta = rojo; indicador realizadas/teóricas, columnas por mes (3/6/12), se mide con el horario actual desde la primera acta. Clic en una tarjeta: detalle del proyecto (reunión programada, debía cerrarse, acta cerrada, diferencia, estado). Curva de evolución mensual (`svgEvolucionReuniones`: realizadas y a tiempo, meta 90 %) bajo el tablero y bajo el detalle. Probado con `probar_reuniones.py` (14 OK).
- Informe mensual por correo: `.github/workflows/informe-reuniones.yml` (cron días 28-31, 23:00 UTC = 6 p. m. Colombia; solo envía el último día) → `scripts/informe_reuniones.py` (mismas reglas, sin proyectos de prueba/demo ni sin actas; destinatarios `config/informeReuniones.destinos` o admins; `--probar archivo.html`). Probado con datos reales en `--probar`. El cron solo corre desde main.

**Actividades complementarias (publicado 2026-12-07):** antes "adicionales" (`actividadesManuales`). Al programar no se pide unidad (usa la de la actividad) y no se puede pasar de lo pendiente del total; barra de avance ejecutado/total en la tarjeta y en la tabla (`avanceComplementaria`); salen en "Solo programadas" con su detalle (`filasComplementariasProgramadas`); en la tabla, el historial y el acta se marcan con un logo "C" pequeño (sin la palabra, para no confundir al contratista). Completada (ejecutado ≥ total): no se puede programar más, barra al 100 %. Hover en la tarjeta o la fila: histórico de ejecución con acumulado (`construirTooltipTraza`). Probado con `probar_complementarias.py` (14 OK).

**Correcciones 2026-12-09 (publicadas):** tag `produccion-2026-12-09_0856-EstableVelitas`.
- Aviso de registro: correo validado sin acceso → `avisarRegistroPendiente` dispara `aviso_registro` → `.github/workflows/aviso-registro.yml` (destino fijo cpulgarin@construccion.com.co; una vez por navegador). Solo funciona desde main.
- Reabrir acta: espera la configuración (contratistas) antes de `loadProject`; el editor agrega como opción el contratista/unidad que traiga la línea aunque ya no esté en la lista.
- Eliminar tarea programada: sin confirmación.
- Tarjetas de proyectos: hover con Fecha PAC y Sincronización ACC (`CARGUES_PROYECTO`, `htmlCarguesProyecto`).
- Probado con `probar_reabrir.py` (7 OK) y regresión (21/13/14 OK).

**Imágenes BIM del acta nítidas (publicado 2026-12-09):** render 4K → WebP adaptativo dentro de ~850 KB (`codificarFotoAjustada`), sin cambiar reglas.
**Actas por registrador (en desarrollo, sin publicar; spec `docs/actas-por-registrador/spec.md`):** cada línea guarda `responsable`/`responsableNombre` (`conResponsable`, `_firma` al abrir editor). Finalizar: consolidado al proyecto + copia; a cada registrador su parte (`registradoresConCambios`, tras reabrir solo a quien cambió; `construirHtmlActa({registrador})`). Al entrar con acta sin calificar pregunta Reabrir/Calificar; al reabrir cada uno ve solo lo suyo y `lineasAjenasDe` une lo de los demás al finalizar. Botón Cerrar sesión. Programación sin finalizar compartida en `estadoEjecucion/{slug}.programacionPendiente[correo]` (`subirPendiente`, `reconciliarPendiente`); `generateActa` la une y la marca `{consumidaEl}`. Calificación por partes (`esMia`, `guardarParteCalificacion` en `preregistros/{slug}.partes`); el avance lo da el último, si faltan alerta con nombres; PAC guarda `porRegistrador`. Prueba: `probar_registradores.py` (22 OK).

**Pendiente del usuario**
- Activar SSTA en cada proyecto que la use (Gestionar entornos). Está apagada por defecto.
