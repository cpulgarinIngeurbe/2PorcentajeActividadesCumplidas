# Estado
Actualizado: 2026-12-07

**Producción (main):** commit `72d4557` (2026-12-07, PrePAC por unidad estructural). Último tag `produccion-2026-12-07_1414`. La extensión ACC no depende del deploy.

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

**Imágenes BIM del acta (publicado 2026-12-09):** antes 640×360 JPEG 0.62 y el PDF del correo las recomprimía a 100 ppp (/screen) → pixeladas. Ahora resolución según cuántas van (≤3: 1600×900, ≤5: 1280×720, ≤9: 960×540, más: 640×360), JPEG 0.85 (0.7 si se pasa de su parte del tope de 850 KB) y Ghostscript /ebook a 220 ppp (`enviar-acta-email.yml`).
- (sin publicar) Cada imagen va como fila debajo de su actividad en la tabla del contratista (tras su última tarea); en el cuerpo del correo esa fila dice "Imagen … en el PDF adjunto". Probado en `probar_reabrir.py` (8 OK).

**Pendiente del usuario**
- Activar SSTA en cada proyecto que la use (Gestionar entornos). Está apagada por defecto.
