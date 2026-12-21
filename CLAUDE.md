# PAC Ingeurbe
App web de programación semanal de obra y PAC (porcentaje de actividades cumplidas). Un solo HTML + Firestore, publicada en GitHub Pages. Repo `cpulgarinIngeurbe/2PorcentajeActividadesCumplidas` (**público**).

## Cómo trabajar (mínimo consumo)
- Este archivo basta para retomar. `ESTADO.md` dice en qué vamos. Abrir `docs/<req>/spec.md`/`plan.md` solo si se trabaja en ese requerimiento.
- Un paso por conversación. Al terminar: actualizar `ESTADO.md` (máx. 40 líneas, se reemplaza) y, si cambió la arquitectura, este archivo.
- `template/visualizador.html` (~12.600 líneas, CRLF): nunca leerlo entero. Grep del nombre y Read de 30-80 líneas.
- Lo repetible va en un script. Salidas cortas (`| tail`, `cut -c1-200`).
- Responder en español, corto: qué cambió, qué se probó, qué falta.
- En heredocs de bash, `\\` puede llegar como `\`: código con barras invertidas, escribirlo con Python usando `chr(92)` o revisar con grep después.

## Mapa de la app web
- `template/visualizador.html`: toda la app. Buscar por función: `showComplianceModal` (calificar), `construirHtmlActa` (PDF y correo), `sstaFormulario`, `descargarModeloBIM`, `descargarIFCConActividades` (IFC original + Pset PAC_Programacion), `vsCumplePestana` (vista sencilla), `trasSesion` (login y roles), `computePacSummary`, `unidadesDeNombre` (unidades estructurales de PrePAC), `conResponsable`/`guardarParteCalificacion` (actas por registrador: responsable por línea, correo por registrador, calificación por partes), `ponerAjenas`/`programadasVista` (el administrador ve, sin editar, lo que otros tienen sin finalizar), `funcionActiva` (SSTA solo si `=== true`), `ctlDetalleActividad` (Control de actividades: el admin vincula elementos BIM con `inicializarSeccionBIM`), `ctlMontarVisor`/`ctlActualizarVisor` (visor del tablero: se arma una vez; los filtros solo cambian índices y colores), `mostrarDashboard`/`cargarDatosTablero`/`tpPintar` (Tablero PAC por proyecto: pestañas semana evaluada, programada y evolución; lee calificaciones + actas), `abrirReuniones` (Calendario de reuniones, solo admin: horarios en `config/reuniones` = slug → {dia 1-6, hora} y cumplimiento de cierre de actas `evaluarReuniones`; informe mensual por correo: `scripts/informe_reuniones.py` + workflow `informe-reuniones.yml`).
- `firestore.rules`: se publica a mano en la consola de Firebase, no con el deploy.
- Firestore: `cronogramasGenerales/{slug}` (+`trozos` gzip), `proyectos/{slug}` (`entornos`, `funciones`), `accesos/{correo}`, `config/*` (mapas slug→valor, p. ej. `contractors`), historiales en `actas|calificaciones|pac|restricciones|evaluacionesSSTA/{slug}/historial`, `estadoEjecucion`, `preregistros`, `modelosBIM/{slug}/vinculos`.
- Slugs: `Alcazar`, `Nativa`, `Parkview`, `Piazza`, `Terra`, `Treze`, `proyectoalbura`, `proyectocortezza`; de prueba: `pruebas`, `demoparkview`.
- `scripts/subir_cronograma.bat` → `procesar_cronograma.py <mpp> <slug> <nombre> <correo> [logo] [fecha_corte]`: .mpp → Firestore (Java + MPXJ en `%LOCALAPPDATA%\pac-jdk17`).
- Credencial de administrador de Firebase: `%USERPROFILE%\Secrets\` (nunca al repo). Usarla solo con permiso del usuario.

## Extensión ACC (`ExtensionACC/`, MV3, Chrome)
Un clic descarga la última versión de las programaciones de construcción desde Autodesk Construction Cloud.
- `background.js`: abre una pestaña de fondo **en la ventana del clic**, valida la sesión (consulta `login.acc.autodesk.com/.../authentication/refresh`: 200 sí, 401 no; sin sesión trae la pestaña al frente y da 30 s), va a CENTRO DE PROYECTOS > Schedule (`URL_SCHEDULE`) e inyecta `revisar.js`. Fases en `storage.session.revision`: validando > (esperando > vencida) > abriendo > revisando > terminada. Alarma `vigia`: si la página se cae o se queda quieta 3 min, la reabre. Notificación fija al terminar. Recibe el enlace del .mpp, lo baja y lo manda al guardador en partes de 24 MB.
- `revisar.js`: **una programación por carga de página** (ACC acumula memoria: con varias seguidas, "Out of Memory"). Avance en `storage.local.recorrido` (`hechos`, `intentos`, `pausado`); se retoma sin repetir. Vista por líneas → filtra → entra → panel de versiones → tarjeta "Current" → fecha → descarga (captura el `<a>` que ACC crea y cancela el clic, así Chrome no pregunta dónde guardar) → recarga. Ritmo pausado (`calma`). Botón Pausar/Continuar.
- Qué descarga: nombre con "construcción" (sin tilde, mayúsculas ni letras dobles), sin "prueba", y de una obra de `PAC` (obra → slug). Hoy: Albura, Cortteza, Treze, Nativa, Terra, Piazza, Alcazar. Archivo: `<slug>_<AAAA-MM-DD de cargue en ACC>_v<N>.mpp`.
- `oculta.js` (mundo MAIN, document_start): con la pestaña oculta reemplaza `requestAnimationFrame`; los cuadros los marca `revisar.js` (evento `pac-cuadro`, temporizador en el service worker). Si algo no aparece oculto, pide ver la pestaña y reintenta.
- `equipo/guardar.py`: host de native messaging `com.ingeurbe.pac_acc` (Chrome no deja escribir fuera de Descargas). Valida firma OLE del .mpp y escribe atómico. `equipo/instalar.bat` lo copia a `%LOCALAPPDATA%\PAC-ACC`, guarda la carpeta en `config.json` y lo registra en HKCU para el id de la extensión. Si se cambia `guardar.py`, copiarlo de nuevo allí.
- Selectores ACC (`data-testid`): `TimelinesView__toolbar-viewMode--list`, `TimelinesView__toolbar-groups--schedules`, `div.HomePageNameCell__inline-edit-wrapper`, `ScheduleHeaderCaption__version`, `VersionCard-<n>`, `download` (es un SVG: oprimir con `dispatchEvent`). Detalle: URL con `schedules/<uuid>`.
- Al terminar abre `scripts/publicar_descargas.bat` (guardador `accion: publicar`, por explorer.exe): ventana gráfica (tkinter) con casillas; marca las que son otra programación (`archivoOrigen`/`archivoSha`) y el usuario elige; guarda `fechaAcc`/`versionAcc`, que la app muestra como "Fecha cargue PAC · Fecha cargue ACC (vN)" (`textoCargues`); fecha de corte = día del ciclo. `--probar` no escribe; `--auto "1 3"` para pruebas.
- Instalar o actualizar: `chrome://extensions` > Cargar descomprimida / recargar ↻.

## Comandos
- Revisar sintaxis del HTML: `bash scripts/publicar.sh --revisar`
- Probar app con datos simulados: `python scripts/pruebas/probar_ssta.py` (reutilizar su base simulada). Reuniones: `probar_reuniones.py`. Complementarias: `probar_complementarias.py` (abre un proyecto simulado). Reabrir acta, eliminar, tarjetas y aviso de registro: `probar_reabrir.py`. Registradores: `probar_registradores.py`. Dos cuentas en el mismo navegador: `probar_usuarios.py`. Ejes del IFC: `probar_ejes.py <archivo.ifc> [captura.png]` (IFC local, no se sube). Fluidez de Control de actividades (proyecto grande simulado): `medir_control.py`. Tablero PAC: `probar_tablero.py [carpeta_capturas]`. Día de terminación: `probar_findia.py`. IFC con actividades (PAC_Programacion): `probar_ifc_pac.py <archivo.ifc>` (IFC local, no se sube). Solo construcción al programar: `probar_capitulos.py <cronograma.json>` (JSON local de `scripts/extract.py`, no se sube).
- Probar extensión: `python scripts/pruebas/probar_extension.py --rapido` (ACC simulado; sin `--rapido` incluye ACC real sin sesión) y `node scripts/pruebas/probar_fondo.mjs` (pestaña oculta real, Chromium de Playwright).
- Publicar a producción: `bash scripts/publicar.sh "mensaje"` (antes, anotar en `CHANGELOG.md`). Tag: `bash scripts/publicar.sh --tag` (sobre main).

## Reglas
- Se trabaja en `desarrollo`; `main` es producción (push a main despliega). Publicar solo cuando el usuario lo pida. Commits terminan con `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Repo público**: nunca subir .mpp, Excel (`PlanDeTrabajo.xlsx`), respaldos, credenciales, rutas personales ni datos de obra. `git add` por archivo.
- Borrar o corregir datos en Firestore: contar, respaldar en disco, verificar el respaldo y después escribir.
- El HTML usa CRLF: con Python, escribir con `newline='\r\n'`. Firestore rechaza `undefined`. Un elemento BIM es modelo + GlobalId.
