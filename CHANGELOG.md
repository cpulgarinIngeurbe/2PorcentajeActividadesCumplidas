# Registro de cambios - PAC Ingeurbe

> Nota: este log registra cambios de la aplicación (código), no datos operativos.
> Los datos operativos (actas, calificaciones, PAC, restricciones, auditoría) viven
> únicamente en Firestore, nunca en este repositorio.

## 2026-12-29 (hora Colombia) - Clúster sobre los entornos

- Gestionar entornos: cada entorno se asocia a un clúster (nivel superior; columna Clúster con sugerencias y en Nuevo entorno).
- Control de actividades: el selector Clúster agrupa los entornos de ese clúster; los entornos sin clúster no aparecen en él.
- Control de actividades: las aristas marcadas de los elementos del modelo se ven siempre (se quitó la opción del menú 🎨).

## 2026-12-16 (hora Colombia) - Pantalla completa y app embebida
- Control de actividades: selector de clúster (entornos) antes del proyecto; con "Todos los proyectos del clúster" se ve solo el histórico, a lo ancho. Los contratistas se pueden filtrar de a varios.
- Control de actividades: en Programados, el panel se titula "Actividades programadas" y muestra la tarea y el día de terminación de la última programación. Con Ejecutados, Pendientes o Todos aparece debajo el histórico: evolución del PAC (promedio por semana o mes de planeación, una línea por contratista filtrado) o, con el interruptor junto a los estados, las causas de incumplimiento (gráfico radial de mayor a menor y detallado con causa, fecha, observación y actividad). Por defecto, la evolución del PAC.
- Programar: el cuadro para elegir el día de terminación se ve completo (lo recortaba la tabla) y su botón tiene un ícono nuevo, con el estilo de los demás campos.
- Semana de planeación: empieza el día en que se cerró el acta y suma 7 días. Con un acta reabierta ya no se corre cada día; si se programa una nueva, empieza hoy. También aplica al calendario 📅 y a la fecha por defecto de PrePAC.
- Encabezado: junto al nombre de quien inició sesión aparece su correo entre paréntesis.
- Programar: el administrador ve en "Solo programadas" lo suyo y lo que los demás registradores tienen sin finalizar, con su registrador (lo ajeno, solo lectura). Los demás perfiles ven solo lo que programaron, también en la pestaña "Actividades programadas" de la vista sencilla. Al finalizar un acta reabierta por el administrador ya no se repiten tareas.
- Programar: al pasar el cursor por la etiqueta PR/LB de una tarea de PrePAC se ve también el registrador, con nombre y correo (igual en el círculo de iniciales).
- Reabrir acta: las tareas de actas viejas sin registrador ya no se le cargan a cualquier registrador (parecían programadas por otro usuario); se conservan en el acta al finalizar y solo el administrador las edita.
- Programar: al recuperar un borrador, cada registrador carga solo sus tareas; las marcadas a nombre de otro se descartan (siguen en el borrador o el acta de su dueño). El administrador conserva lo de todos.
- Modelos BIM (Gestionar entornos): "⬇ IFC con actividades…" por modelo. Se elige el IFC original y se descarga con el grupo de propiedades PAC_Programacion (WBS, actividad, capítulo, contratista, estado, fechas de proyección y línea base) en cada elemento vinculado. Corre en el navegador; el IFC no se sube.
- Control de actividades: lo pendiente por ejecutar se ve en gris claro (antes azul).
- Control de actividades: filtro de modelo BIM (todos por defecto) cuando el proyecto tiene varios modelos con elementos vinculados (p. ej. estructura y arquitectura); al pasar el cursor se ve el modelo del elemento.
- Programar: la vista completa vuelve a mostrar toda la programación (compras, trámites, etc.); solo la vista sencilla y el PrePAC se limitan a construcción.
- Control de actividades: botón 📅 Fechas (ocultas por defecto) con inicio/fin de línea base y de proyección. El filtro Programados muestra en amarillo la última programación y en rojo lo calificado como no cumplido; se quita el filtro "No ejecutados".
- Programar: botón 📅 en cada tarea para indicar el día de terminación dentro de la semana de planeación (opcional). Sale "(Finaliza ...)" en lo programado, "Se terminará el ..." en el acta y en la calificación.
- Tablero PAC y Control de actividades comparten proyecto y contratista al cambiar de pestaña. Control: las barras del Gantt se ven solo con el botón "📊 Gantt" (apagadas por defecto: queda la tabla).
- Tablero PAC: entre Tablero y Control se cambia de pestaña sin recargar (sin splash; cada vista conserva su estado). Semanas por fecha de planeación ("15–22 nov") en vez de S1, S2…; Evolución con fecha de corte y rango (6 semanas por defecto).
- Ejes: se leen en la unidad del IFC (mm, cm, pies); los de modelos ya subidos en mm o cm se corrigen al cargar (antes quedaban lejos del modelo y no se veían). Control de actividades: filtro de unidad estructural (Torre, UE, Plataforma...), igual que en PrePAC.
- Tablero PAC nuevo, por proyecto, con tres pestañas: Semana evaluada (indicadores, PAC por contratista, causas de incumplimiento, resumen por registrador y detalle paginado), Semana programada y Evolución. Filtros: semana, contratista, registrador, estado y búsqueda. Pestaña "Tablero PAC" sin ícono en Control de actividades. Micrófono de la programación oculto por ahora.
- Programar: el plan de contratación y compras ya no se abre solo al entrar; nuevo botón "Plan CyC". Botones Cambiar proyecto, Restricciones, Lecciones y Fotos con la estética de PrePAC. Selector de proyectos: al bajar, las tarjetas ya no tapan el encabezado. Ejes: en el nivel del elemento visible más bajo.
- Programar: PrePAC, filtros y vista sencilla solo muestran construcción (fuera plan de contratación y compras y trámites de servicios públicos). En Alcázar la tarea raíz del cronograma se llama "PROGRAMACIÓN DE OBRA" y dejaba pasar todo.

- Ejes: se dibujan en el primer nivel de los elementos visibles (al filtrar un piso suben a ese piso; con
  pilotes se quedan en el nivel de la rejilla).

- Ejes: el botón tiene tres modos en ciclo: marcados (gris oscuro) → tenues → ocultos. Por defecto, ocultos.

- Ejes: también se marcan o atenúan con clic sobre su línea (a menos de 4 px), no solo en el círculo.

- Ejes: siempre tenues con su nombre; clic en el nombre de un eje lo marca en gris oscuro (otro clic lo atenúa);
  el botón marca o atenúa todos.

- Ejes: grises y casi invisibles por defecto (sin nombres); el botón los marca en gris oscuro con nombres
  pequeños. Al filtrar una unidad (modelo o edificación) en el detalle de actividad se apagan.

- Control de actividades: el visor arranca con fondo claro (se puede cambiar a oscuro en 🎨).

- Visores BIM: botón de ejes (rejilla de Revit, IfcGrid): líneas rojas punteadas con el nombre de cada eje en
  sus extremos, visibles a través del modelo (para pilotes y cimentación). Se leen al subir el IFC (una rejilla
  por eje, la del nivel más bajo); los modelos ya subidos los tienen al volver a subir el IFC.
- "Color por > Materialidad" funciona con los modelos ya subidos si sus elementos traen un parámetro de
  material (color por nombre); con el IFC subido de nuevo usa el color del material del IFC.

- Control de actividades a página completa con la estética de la Bitácora BIM: encabezado blanco con pestañas
  (Control de actividades / Tablero PAC / Ir a la programación), barra de filtros a todo el ancho, paneles sin
  tarjetas separados por líneas, pestañas Control/Simulación subrayadas en verde y fila elegida en verde claro.

- Control de actividades: los filtros (estado, contratista, actividad) ya no rearman el visor: se arma una vez
  por modelo y cada filtro solo cambia qué se dibuja y su color (de segundos a ~30 ms). El filtro de estado
  arranca en "Programados" (ámbar). Estética de la Bitácora BIM: barra de filtros con rótulos, chips y botones
  verdes, barra de herramientas del visor (ver todo, planta, limpiar selección, esqueleto) y menú 🎨 "Color por"
  (estado, contratista, actividad, materialidad del IFC), aristas marcadas y fondo oscuro/claro (se recuerdan).
  Los IFC que se suban desde ahora guardan el color del material (`colorIFC`).

- Visores BIM de programar y de Control de actividades: solo se dibujan los elementos vinculados a alguna
  actividad (más rápido). Para vincular (Detalle de actividad / Programación visual) se sigue viendo todo.

- Visor BIM (programar y Control de actividades): botón "🦴 Ocultar esqueleto" / "Encender esqueleto" para ver
  solo los elementos de la actividad; se recuerda en el navegador.

- Control de actividades: al elegir una actividad se puede asignar su contratista (👷 en el encabezado del
  modelo), igual que en el detalle de la programación.

- Control de actividades más fluido: el Gantt dibuja solo las filas visibles y las aristas del modelo se
  calculan una vez por elemento (repintar el Gantt 2,9 s → 0,02 s; cambiar de actividad ~2 s → <0,1 s).

- Corrección: al reabrir otra vez la misma acta, las tareas eliminadas ya no reaparecen (el borrador recuerda
  sobre qué acta se hizo). La programación pendiente en Firestore se reemplaza completa (antes se mezclaba y
  podían quedar tareas eliminadas o volver a unirse al acta siguiente).

- Control de actividades: el administrador puede vincular elementos del modelo a una actividad desde
  "🔗 Detalle de actividad" (mismo proceso que en la programación).

- Corrección: tareas eliminadas volvían a aparecer al cerrar sesión y entrar de nuevo (quedaba la copia
  anterior en Firestore). Cerrar sesión la actualiza y el borrador vacío recuerda que se eliminaron.

- La app pasa a pantalla completa con el primer clic o tecla (Esc queda para la app; para salir, mantener Esc).
- Embebida (SharePoint): con el cursor sobre la app, la rueda no desplaza la página de afuera.
- Embebida: el Esc que saca de pantalla completa cierra la ventana abierta y la pantalla completa vuelve con el
  siguiente clic; con dos Esc seguidos se queda afuera.

## 2026-12-15 (hora Colombia) - PrePAC

- PrePAC no incluye actividades con "% Avance" del cronograma al 100 %.
- Esc cierra el resumen de reunión que sale al iniciar (y las demás ventanas de ese tipo).

## 2026-12-09 (hora Colombia) - Actas por registrador

- Corrección: lo programado en actividades complementarias se perdía al salir y volver a entrar
  (se guardaba con un id temporal); ahora se guarda por la actividad.

- Cada tarea queda con su responsable: quien la creó o la editó por última vez (iniciales en la tarea).
- Al finalizar la reunión, cada registrador recibe por correo solo su acta (lo general + sus tareas);
  el consolidado va a los correos del proyecto y a la copia fija. El PDF local es el consolidado.
  Si se finaliza tras reabrir, solo se reenvía a quien cambió su parte.
- Al entrar a un proyecto con el acta sin calificar se pregunta si reabrirla o calificar.
- Al reabrir, cada registrador ve y edita solo sus tareas (el administrador, todas); las de los demás
  se conservan y se unen solas al acta al finalizar.
- Lo programado sin finalizar (al cerrar sesión) se comparte en Firestore y se une al acta de quien
  finalice la reunión, aunque sea en otro equipo; al volver, ese borrador ya no se recarga.
- Cada registrador califica sus tareas; el avance semanal lo da el último que falte (si faltan otros,
  alerta con sus nombres). El PAC guarda además el PAC de cada registrador.
- Botón "Cerrar sesión" junto a "Finalizar reunión": sale sin finalizar; lo programado queda en el
  navegador para esa cuenta (pide confirmar si hay tareas).

## 2026-12-09 (hora Colombia) - Reabrir acta y PrePAC con BIM

- Reabrir un acta ya no duplica las tareas cuando había un borrador local de una reapertura anterior.
- En una tarea creada por PrePAC con elementos BIM vinculados, el visor del modelo solo le asocia
  los elementos elegidos: la tarea queda igual (texto, % teórico y unidad) y no se crea otra.
- Una tarea programada se puede editar con el botón Editar o con un clic sobre la tarea.

## 2026-12-09 (hora Colombia) - Imágenes del modelo en el acta

- Las imágenes del modelo BIM del acta se generan con más resolución (según cuántas van) y
  mejor calidad; el PDF del correo ya no las recomprime a 100 ppp (ahora 220 ppp).
- Cada imagen del modelo va debajo de su actividad en la tabla del contratista.
- Imágenes del modelo nítidas: render 4K reducido con suavizado y WebP adaptativo dentro
  del límite del acta (6 imágenes ≈ 2560 px), a todo el ancho; el PDF del correo no las
  reduce y, si pesa más de 3 MB, se adjunta por sesión de carga.

## 2026-12-09 (hora Colombia) - Correcciones

- Aviso por correo al administrador cuando un usuario valida su correo y aún no tiene acceso
  (workflow `aviso-registro.yml`, una vez por navegador).
- Reabrir acta: ya no se pierden los contratistas (espera la configuración y conserva el
  contratista o la unidad aunque ya no estén en la lista).
- Eliminar una tarea programada ya no pide confirmación.
- Selección de proyectos: al pasar el mouse por la tarjeta, Fecha PAC y Sincronización ACC.

## 2026-12-07 (hora Colombia) - Actividades complementarias

- "Actividades adicionales" pasa a "Actividades complementarias". Al programar no se pide
  unidad (usa la de la actividad) y no se puede programar más de lo pendiente del total.
- Barra de avance (ejecutado / total). Completada: barra al 100 % y no se puede seguir programando.
- Al pasar el mouse: histórico de ejecución con lo programado, lo ejecutado y el acumulado.
- Se ven en "Solo programadas" con su detalle. En la tabla, el historial y el acta se marcan
  con un logo "C" pequeño.

## 2026-12-07 (hora Colombia) - Calendario de reuniones

- Parametrización > Calendario de reuniones (solo administrador). Horarios: tablero con
  Sin programar y lunes a sábado; arrastrar la tarjeta del proyecto cambia el día y la hora
  se edita en la tarjeta (`config/reuniones`).
- Cumplimiento: semáforo de cierre de actas por reunión (verde el día o el anterior,
  amarillo hasta 3 días antes o después, rojo sin acta), indicador realizadas / teóricas,
  columnas por mes (3/6/12), detalle por proyecto y curva de evolución mensual.
- Informe mensual por correo el último día de cada mes, 6 p. m. (workflow
  `informe-reuniones.yml` + `scripts/informe_reuniones.py`), sin proyectos de prueba.
  Destinatarios configurables en Cumplimiento (vacío = administradores).

## 2026-12-07 (hora Colombia) - PrePAC por unidad estructural

- PrePAC: "Frente de trabajo" pasa a "Unidad estructural". Se detectan en los nombres del
  cronograma (Torre N, UE N, Edificio Comunal, Tanque, Portería, Plataforma, Parqueaderos,
  Urbanismo); cada torre por separado y con todas sus actividades en cualquier capítulo.

## 2026-12-07 (hora Colombia)

- Cronogramas de ACC a PAC: al terminar las descargas, la extensión (v0.13.0) abre la ventana
  "Subir cronogramas a PAC" (`scripts/publicar_descargas.bat`), con casillas para elegir qué
  proyectos actualizar; vienen marcados los que traen otra programación. Fecha de corte = día
  del ciclo. Los archivos incluyen la versión de ACC (`<slug>_<fecha>_v<N>.mpp`).
- La app muestra "Fecha cargue PAC · Fecha cargue ACC (vN)" en los cronogramas traídos de ACC.

## 2026-12-07 10:20 (hora Colombia)

- Extensión ACC v0.11.0: un clic descarga, en una pestaña de fondo, la última versión de las
  programaciones de construcción (Albura, Cortteza, Treze, Nativa, Terra, Piazza) como
  `<slug>_<fecha>.mpp` en una carpeta local (guardador `ExtensionACC/equipo`). Valida sesión,
  retoma tras caídas de memoria, pausa y avisa al terminar. Se quita la subida de .mpp a GitHub.
- `CLAUDE.md`, `ESTADO.md` y `docs/acc-cronogramas/` para trabajar con menos contexto.
- Scripts: `publicar.sh` y pruebas en `scripts/pruebas/`.

## 2026-10-22 13:51 (hora Colombia)

- Se crea este registro de cambios.
- Se eliminaron los datos de prueba de actas/calificaciones/PAC en Firestore para
  pasar a producción con datos reales.
- Se creó el proyecto "Proyecto de Pruebas" (slug `pruebas`) en Firestore, exclusivo
  para pruebas sin afectar los proyectos productivos.
- Se creó la rama `desarrollo` para implementar nuevas funcionalidades sin afectar
  `main` (producción). Solo los push a `main` disparan el deploy a GitHub Pages.
- Se implementó el log de auditoría (`registrarAuditoria`): cada registro nuevo
  (actas, calificaciones, PAC, restricciones, config, cantidades PAC, actividades
  manuales) queda guardado en la colección `auditoria` de Firestore con usuario,
  fecha y hora. Disponible por ahora solo en la rama `desarrollo`.
- Se agregó `scripts/probar_rama_desarrollo.bat` para probar la rama `desarrollo`
  en local contra el Firestore real.
- Se creó un acceso directo en el escritorio con el logo de la aplicación.

## 2026-10-26 10:14 (hora Colombia)

- Se publicó a producción (`main`) todo el trabajo de la rama `desarrollo`:
  - Registro de auditoría (incluye inicio/cierre de sesión) y pantalla "Ver auditoría".
  - Edición de nombres de contratistas y equipo administrativo.
  - Observación opcional junto a "No Cumplió" en la calificación semanal.
  - Capítulo/subcapítulo visible al filtrar por nombre y en "Solo programadas"
    (tabla, Gantt y PDF del acta), con colores por nivel de WBS.
  - Edición de una tarea ya programada desde "Solo programadas".
  - Corrección: el agente de voz ya no borraba tareas programadas manualmente.
  - Corrección: el correo del acta no se estaba enviando (dependía de un bucket
    de Firebase Storage que nunca se creó); ahora se envía como HTML con toda
    la información del acta, sin adjunto PDF.
  - Limpieza de "trozos" huérfanos en Firestore al resubir una versión del cronograma.
  - Interruptor para activar/desactivar el agente de voz desde Parametrización.
  - Cambio del agente de voz al esquema "clásico" de ElevenLabs (voz → texto →
    LLM → voz), que permite elegir el modelo de lenguaje (antes solo dejaba
    elegir entre dos modelos de voz propios de ElevenLabs, sin control de costo).
- Se agregó la herramienta de voz `registrar_restriccion`, para registrar
  restricciones de obra por comando de voz.
- Se agregó la ventana "Restricciones" (botón en la barra superior) con todas
  las restricciones del proyecto abierto, filtrable por tipo y por responsable,
  ordenada por fecha de cumplimiento más próxima.
- Se agregó una pestaña "Restricciones" en el detalle de cada tarea.
- Se corrigió que las ventanas de administración (auditoría, restricciones,
  agente de voz, etc.) no tenían forma de cerrarse.

## 2026-10-27 14:13 (hora Colombia)

- Se reprogramó el "Proyecto de Pruebas" con un cronograma robusto (~1000 filas:
  20 capítulos × 5 subcapítulos × 9 actividades), con fechas de línea base
  repartidas entre pasado, presente y futuro (para poder probar filtros,
  PrePAC, etc.), y se limpiaron los datos de prueba antiguos ligados al
  cronograma anterior.
- Se agregó "Crear PrePAC": programa de un clic todas las actividades cuya
  línea base (inicio-fin) incluye el día de hoy, con el % de avance esperado
  según el plan original como cantidad (unidad "%"); el contratista queda
  pendiente de asignar.
- Se agregó un resumen automático al abrir cualquier proyecto, con dos
  pestañas: "Plan de contratación y compras" (actividades de ese capítulo,
  detectado por nombre, cuyo inicio en línea base cae dentro de un plazo
  configurable: 1/2/3/6 semanas o todas) y "Restricciones" (con el mismo
  filtro de plazo).
- Se agregó un borrador local en el navegador (localStorage) de la
  programación en curso: si se cierra la pestaña o falla el internet antes
  de "Finalizar reunión", se recupera automáticamente al volver a abrir el
  proyecto; se borra en cuanto el acta queda guardada de verdad en Firestore.
- Se agregó el registro fotográfico de avance para el proyecto PARKVIEW (y
  disponible para cualquier proyecto): botón para subir una foto desde el
  detalle de cada tarea, que se comprime en el navegador y se envía a una
  nueva GitHub Action (`subir-foto-sharepoint.yml`), la cual la sube al
  OneDrive de la cuenta de correo de la organización (vía Microsoft Graph,
  mismas credenciales que el envío de actas por correo) y registra el link
  más una miniatura en Firestore. Pestaña "Fotos" en el detalle de cada
  tarea y ventana general "Fotos" del proyecto, filtrable por capítulo.
  Requiere el secret `FIREBASE_SERVICE_ACCOUNT_JSON` en GitHub (ya
  configurado) y la regla de Firestore para `registroFotografico` (ya
  agregada).
- Se corrigió el error 422 al subir fotos (el límite de 64KB de
  `repository_dispatch` de GitHub): la imagen se redimensiona y comprime
  en el navegador antes de enviarla.
- Se agregó miniatura visible dentro de la app para cada foto subida (la
  Action la descarga vía Microsoft Graph y la guarda en base64 en
  Firestore, para que no dependa de sesión abierta en OneDrive ni caduque).
- Se agregó una ventana "📷 Fotos" con todas las fotos del proyecto,
  filtrable por capítulo.
- Se agregó la subida de **videos** de avance: a diferencia de las fotos,
  el video se sube directo del navegador a OneDrive (no pasa por GitHub,
  por el límite de 64KB) usando una sesión de subida de Microsoft Graph
  que crea una nueva GitHub Action (`crear-sesion-video.yml`); el
  navegador sube el archivo en pedazos mostrando una barra de progreso, y
  al terminar registra el resultado directo en Firestore. Requiere la
  regla de Firestore para `sesionesSubidaVideo` y el permiso de `create`
  en `registroFotografico` (ya agregadas).

## 2026-10-27 14:59 (hora Colombia)

- Se hizo la app responsive para celular, en tres fases:
  1. Base: se quitó el `zoom:0.8` del body en pantallas chicas (mal
     soportado en móviles), se colapsaron a una columna los formularios de
     grilla fija, las pestañas de los modales ahora se deslizan en vez de
     desbordarse, y se agrandaron botones pequeños para tocar con el dedo.
  2. La vista principal de programación (la tabla) se convierte en una
     lista de tarjetas (una por actividad) en celular, reusando toda la
     lógica existente de filtrado/render por CSS (sin duplicar código).
  3. El editor de "programar" dejó de depender solo de Enter/Esc del
     teclado físico (se agregaron botones "Guardar"/"Cancelar" visibles) y
     en celular se convierte en un panel que sube desde abajo, como una
     app nativa.

## 2026-10-29 13:42 (hora Colombia)

Cambios de código (todos publicados en `main`):
- **Programación visual con el modelo BIM.** Reemplaza la grilla de torres,
  pisos y series. Al programar una actividad con elementos del modelo
  vinculados (icono de cubo) se abre el visor con solo esos elementos:
  gris pendiente, amarillo programado, verde ejecutado. Solo los pendientes
  se pueden elegir; la cantidad de la línea es el número de elementos
  seleccionados y se guardan sus `globalId` (`elementosBIM`). Se eliminaron
  la parametrización "Torres, pisos y series", los campos torre/nivel/código
  y el filtro "Solo Programación visual" (queda "Solo con modelo BIM").
- **Estado por elemento** en `estadoEjecucion/{slug}.elementosBIM`: al guardar
  el acta pasan a programados; al calificar, a ejecutados o de vuelta a
  pendientes. Se corrigió `upsertEstadoEjecucion`, que sobrescribía el
  documento completo.
- **Selección múltiple en el visor:** clic acumulativo al programar y
  Shift+arrastrar para seleccionar por área (también al vincular).
- **Calificación 4D:** al marcar "No cumplió" en una tarea con elementos del
  modelo se abre el visor para marcar lo que sí se ejecutó; eso queda en
  verde, la cantidad ejecutada pasa a ese número y el resto vuelve a
  pendiente.
- **Fotos directo a OneDrive** como los videos: la GitHub Action solo crea
  la sesión de subida; el navegador sube la foto (hasta ~1.5 MB), genera la
  miniatura y guarda el registro. `subir-foto-sharepoint.yml` quedó sin uso.
- **Corrección:** el rectángulo de selección por área salía desplazado del
  cursor por el `zoom:0.8` del body; ahora se calcula en proporciones del
  lienzo.
- **Cubo de vista** (como el ViewCube de Revit) en la esquina superior
  derecha de los visores: clic en una cara da la vista de esa cara, en una
  arista o esquina la vista diagonal; ⌂ vuelve a la vista inicial.
- **Corrección:** al cerrar la sesión de un contratista y entrar con otra
  cuenta sin recargar, seguía visible la pantalla del contratista anterior.
  Ahora cerrar sesión recarga la página y los demás roles ocultan esa pantalla.
- **Corrección:** el borrador local de programación (sin guardar) se guardaba
  en el navegador solo por proyecto; en un PC compartido le aparecía a otra
  cuenta. Ahora se guarda por cuenta y proyecto (los borradores viejos pasan
  a la primera cuenta que abra el proyecto).
- **Pantalla completa desde el escritorio:** el acceso directo "PAC Ingeurbe"
  abre Chrome en modo aplicación y pantalla completa con `?pantalla=completa`;
  con ese parámetro la página quita el `zoom:0.8` del body para verse grande.

## 2026-10-30 (hora Colombia)

- **Visor BIM más rápido:** el modelo se precarga en segundo plano al abrir
  un proyecto con actividades vinculadas (junto con three.js), la precarga y
  el visor comparten una sola descarga, y el modelo comprimido queda guardado
  en el navegador (IndexedDB) por proyecto y huella: al recargar la página no
  se vuelve a descargar mientras el modelo no cambie.
- **Tablero PAC** en `.../dashboard` (o `?vista=dashboard`, o el menú ⚙️ →
  "📊 Tablero PAC"): misma aplicación, mismo inicio de sesión y permisos por
  entorno. Por proyecto muestra el PAC de la última semana calificada con su
  estado (Bueno ≥85%, Atención ≥60%, Crítico), la variación frente a la semana
  anterior, la gráfica semanal con la meta de 85% y el detalle por contratista.
  `deploy.yml` publica la carpeta `dashboard/` que redirige al tablero.
  Muestra **todos los proyectos** (los cronogramas publicados en Firestore) a
  cualquier rol que no sea contratista, sin el filtro por entornos.

Configuración y datos (Firebase):
- Reglas de Firestore: se agregó `modelosBIM/{slug}/vinculos/{wbs}` (lectura
  no contratista, escritura admin). Faltaba y bloqueaba "Asignar" con
  "Missing or insufficient permissions".
- Proyecto demo `demoparkview` ("Demo 4D - Torre Parkview", entorno
  "Demo 4D"): torre de 4 pisos con muros y placas (76 elementos), cronograma
  de 8 actividades ya vinculadas, contratista PR PARKVIEW y su cuenta
  `contratista.parkview@construccion.com.co` (rol contratista).
- Se borraron los registros de prueba (actas, calificaciones, PAC, cantidades
  PAC, actividades adicionales, fotos/videos, preregistros y estados) de
  Pruebas, Demo Parkview, Albura y Cortezza, más los 5 archivos de prueba en
  OneDrive. Alcazar no se tocó. Se conservan cronogramas, modelos, vínculos,
  contratistas y cuentas.

## 2026-11-05 (hora Colombia)

- **Acta por correo con copia fija:** al finalizar la reunión el acta se envía
  al correo registrado del proyecto y siempre también a
  `cpulgarin@construccion.com.co` (aunque el proyecto no tenga correo). El
  workflow `enviar-acta-email.yml` acepta varios destinatarios separados por
  coma o punto y coma.

## 2026-11-06 (hora Colombia)

- **Propiedades del elemento** en la pestaña "Programación visual": al
  seleccionar un elemento del modelo aparece un panel con sus propiedades
  (nombre, tipo, nivel, grupo, actividad, cantidades, actividad vinculada,
  GlobalId) y la lista completa de parámetros del modelo.
- `subir_cronograma.bat` toma la credencial de Firebase de `%USERPROFILE%\Secrets`.

## 2026-11-09 (hora Colombia)

- **Vista sencilla** (interruptor arriba a la derecha de la barra de la tabla,
  recordado por persona): tabla plana con columnas Capítulo, Subcapítulo y
  Actividad (más las demás columnas elegidas) en tres pestañas:
  - *Actividades completadas*: al 100 %.
  - *Por ejecutar esta semana*: inician o terminan entre hoy y dentro de
    8 días, con switch Línea base / Proyección.
  - *En ventana de tiempo*: inician entre hoy y 2, 4 o 6 semanas, 3 o 6
    meses (mismo switch).
  Solo actividades del último nivel; se programan igual que en la tabla
  normal (mismo editor y visor 3D). El Gantt sigue la pestaña elegida.
- **Vista sencilla, ajustes:** Capítulo y Subcapítulo toman el ancho de su
  texto más largo (hasta 420 px, con el texto completo al pasar el mouse) en
  vez de cortarse; las actividades al 100 % ya no aparecen en "por ejecutar
  esta semana" ni en "ventana de tiempo".
- **Vista sencilla, solo programación de obra:** muestra únicamente las
  actividades bajo el capítulo cuyo nombre dice "programación" (compras,
  contratos y redes quedan solo en la vista normal). Capítulo es el nivel
  siguiente a ese, Subcapítulo los intermedios y Actividad el último, p. ej.
  Cortezza: PILOTAJE | PILOTES PRE EXCAVADOS TORRES 1.5 PILOTES DIARIOS |
  ADECUACIÓN PLATAFORMA DE PILOTAJE ZONA 1.
- **Vista sencilla:** Capítulo y Subcapítulo ya no tienen ancho máximo; el
  texto se ve completo aunque el subcapítulo junte varios niveles.
- **Vista sencilla, orden de columnas:** Capítulo | Subcapítulo | Actividad |
  Inicio línea base | Fin línea base | Inicio | Fin | resto de columnas. Las
  cuatro fechas se muestran siempre en esta vista.
- **Vista sencilla, niveles de abajo hacia arriba:** Actividad es el último
  nivel, Subcapítulo el inmediatamente superior y Capítulo el de encima de
  ese; los niveles más altos (p. ej. "ETAPA 1 TORRES") no se muestran y quedan
  en el tooltip del capítulo.
- **Vista sencilla, pestaña "Actividades pendientes"** (después de
  completadas): actividades cuyo fin de línea base y fin proyectado ya
  pasaron y con avance menor al 100 %, de la más atrasada a la más reciente.
- **Vista sencilla:** siempre abre en "Actividades por ejecutar esta semana"
  (al cargar un proyecto y al activarla); se siguen recordando el interruptor,
  el switch Línea base / Proyección y el periodo.
- **Vista sencilla, nueva estética** (inspirada en el componente de navegación
  con framer-motion, hecha en el mismo HTML/JS de la app): pestañas en
  píldora con indicador deslizante y resaltado al pasar el mouse, contadores
  en pastilla, control segmentado Línea base / Proyección, menú desplegable
  animado para el periodo y entrada suave de las filas al cambiar de pestaña.
  Respeta "reducir movimiento" del sistema.
- **Vista sencilla:** letra más grande (~25 %) en pestañas, contadores,
  control Línea base / Proyección, menú del periodo e interruptor.
- **Visor al programar y al calificar:** al pasar el mouse sobre un elemento
  se ve su nivel, nombre y estado (sin hacer clic); el resto del IFC se
  dibuja como esqueleto gris translúcido (no seleccionable) y los elementos
  de la actividad siguen sólidos con sus colores de estado.
- **Vista previa del modelo en "Modelo BIM…":** se ve el modelo guardado en 3D
  (rotar, acercar, desplazar, cubo de vista), con el nivel al pasar el mouse,
  las propiedades al hacer clic y en azul lo ya vinculado a actividades.
- **Tabla más legible (vista normal y sencilla):** letra de 12,5 a 15 px,
  encabezados de 10,5 a 12 px y filas más altas. Columnas visibles por
  defecto: WBS, Actividad, Inicio/Fin línea base, Inicio/Fin, % Avance,
  % Avance PAC y Restricción (Duración, Inicio real, Duración real, Cant.
  total PAC y Avance PAC se activan en "Columnas").
- **Priorizar compras y contratos:** en el "Resumen de reunión" → "Plan de
  contratación y compras", cada actividad tiene "⭐ Priorizar", que abre el
  formulario de restricción prellenado (tipo Contrato o Material según el
  capítulo, fecha = inicio de línea base, observación); se elige el
  responsable y se guarda. Al cerrar, vuelve al resumen con la actividad
  marcada "✓ Priorizada".
- **Restricciones:** al priorizar, la observación incluye capítulo, actividad e
  inicio de línea base. En todos los proyectos el responsable por defecto de
  cualquier restricción es el nombre de la obra (siempre disponible en la
  lista); se puede cambiar por alguien del equipo administrativo.
- **Plan de contratación y compras:** columna "Inicio proyectado" y el mismo
  dato en el detalle de la restricción al priorizar.
- **% Avance PAC** con la misma barrita de "% Avance" (vacía con "—" si la
  actividad no tiene cantidad total PAC; llena con ⚠ si se superó).
- **IFC: más tipos de elemento** al convertir: anclajes y fijaciones
  (IfcMechanicalFastener, IfcFastener, IfcDiscreteAccessory), refuerzos
  (IfcReinforcingBar, IfcReinforcingMesh, IfcTendon, IfcTendonAnchor), puertas
  y ventanas. Antes se descartaban (p. ej. los 297 anclajes HIT-V de
  ParkviewRefuerzo.ifc). Hay que volver a subir el IFC para que aparezcan.

## 2026-11-17 14:44 (hora Colombia)

Publicado a producción (`main`) entre el 2026-11-10 y el 2026-11-13; versión
marcada con el tag `produccion-2026-11-13_1521` (commit `a7f0b96`).

- **IFC: ensambles.** Al convertir, las láminas quedan agrupadas con sus anclajes
  (IfcRelAggregates, campo `ensamble`); en el visor un clic selecciona el
  ensamble completo. Coordenadas con precisión milimétrica.
- **Programación:** se pueden eliminar tareas creadas (tradicionales o sobre el
  modelo BIM) desde el resumen y desde el editor; si una tarea queda sin
  descripción toma el nombre de la actividad.
- **Visor BIM** casi a pantalla completa ("Programación visual" y "Programar en
  el modelo") y sin la grilla de piso.
- **Nuevo tablero "Control de actividades"** (`?vista=control`): Gantt de la
  programación con estética tipo cronograma ACC (tabla ID/Actividad/Inicio/Fin,
  expandir/contraer, barras con avance, línea de hoy) y, a la derecha, el modelo
  BIM de la actividad elegida coloreado por estado de ejecución.
- **Fecha de corte:** `subir_cronograma.bat` la pide (obligatoria, validada) y se
  guarda como `fechaCorte`; la app la muestra en la cabecera de la programación,
  en Control de actividades (etiqueta y línea "Corte") y en Cronograma general.
- Se descartaron sin publicar dos cambios de la vista sencilla (pestaña
  "Actividades pendientes" y actividades de la semana anterior).

## 2026-11-24 13:00 (hora Colombia)

- **Vista sencilla → detallada:** si hay una actividad seleccionada (editor
  abierto o resaltada) al apagar "Vista sencilla", la vista detallada despliega
  todo el árbol y lleva a esa actividad, centrada y resaltada.

## 2026-11-25 (hora Colombia)

- **Control de actividades: colores por contratista.** Cada contratista tiene un
  color fijo (chips clicables para filtrar bajo la barra); las barras del Gantt
  y un punto junto a cada actividad llevan ese color; el "Modelo completo" se
  pinta por contratista; la Simulación 4D tiene el modo "Por contratista
  (proyección)" (por defecto), con los frentes activos de cada semana en el
  color de su contratista.
- **Demo 4D en "Proyecto de Pruebas"** (`scripts/generar_demo_4d_pruebas.js`):
  cronograma realista de 312 filas generado desde el modelo (especialidad >
  torre > piso, 286 actividades vinculadas), contratistas de Albura, 11 actas
  semanales, 10 calificaciones y PAC, y estado por elemento (ejecutado,
  programado, no ejecutado). Respaldo del cronograma anterior en
  `cronogramasGenerales/zz_respaldo_pruebas_20261125`.
- **Corrección (Control de actividades):** los nombres de las actividades se
  truncaban. La columna "Actividad" ahora se ajusta sola al nombre más largo
  (entre 410 y 760 px) y se puede ensanchar o angostar arrastrando su borde en
  el encabezado (se recuerda en el navegador; doble clic vuelve al automático).
- El proyecto de demostración (slug `pruebas`) se muestra con el nombre
  "Proyecto".

## 2026-11-26 (hora Colombia)

- **Corrección (Calificación):** la ventana de calificar cortaba la lista de
  actividades al alto de la pantalla y no tenía barra de desplazamiento. Ahora
  la tabla ocupa el alto disponible del modal con scroll vertical propio
  (encabezado fijo); el panel de validación también hace scroll si es largo.

## 2026-11-27 (hora Colombia)

- **Programación:** hover con la trazabilidad completa de ejecución de cada
  actividad (programaciones, cumplió / no cumplió, causas, cantidad
  ejecutada) en la vista sencilla y la detallada.
- **Actividades terminadas (PAC):** círculo junto a "Restricción" para marcarlas;
  salen de la programación y del PrePAC y quedan en la pestaña nueva
  "Actividades terminadas".
- **Correcciones:** las actividades adicionales ya no pierden lo programado al
  crear otra; al reabrir un acta se conservan los contratistas; unidad por
  defecto "Unidad"; no se puede finalizar la reunión con tareas sin
  contratista; finalizar con Esc exige dos Esc seguidos.
- **PrePAC por frente de trabajo** (torres, capítulos, etapas) y botón PrePAC
  destacado.
- **Historial de actas** (junto a Reabrir acta): consultar cada acta y
  descargar su PDF regenerado.
- **Calificación:** scroll vertical de la lista y guardado del avance semanal
  mucho más rápido (escrituras en lote).
- **Tabla:** columnas con ancho mínimo legible, barra horizontal, columna de la
  actividad fija al desplazar y tamaño adaptado a pantallas grandes.
- **Control de actividades** como panel lateral desde una solapa a la izquierda
  (ampliar / reducir / ocultar), fijo en el proyecto abierto.
- **Plan de compras:** sin repetir el capítulo del plan.
- **Login nuevo:** logo PAC con ondas y las fotos de los proyectos girando en
  hélice; formulario animado.
- **Perfiles:** el registrador no accede a accesos, entornos, cronograma
  general, auditoría ni reabrir acta; contratistas, equipo administrativo y
  correos solo de sus proyectos (requiere las reglas nuevas de
  `firestore.rules` publicadas en Firebase).
- **Inicio de sesión obligatorio:** la sesión vive solo en la pestaña; abrir el
  link en una pestaña o ventana nueva siempre pide iniciar sesión (las sesiones
  guardadas antes en el navegador se cierran). Recargar o cambiar de vista en
  la misma pestaña la conserva.
- **Datos:** se borró el historial (actas, calificaciones y PAC) de los
  proyectos de prueba `demoparkview` (D) y `pruebas` (P).
- **Seguridad (`firestore.rules`):** toda lectura/escritura exige correo
  verificado y acceso activo en `accesos` (antes bastaba con tener cuenta);
  los roles no admin solo escriben datos operativos de proyectos de sus
  entornos. Requiere publicar las reglas en Firebase.

## 2026-12-01 (hora Colombia)

- **Reporte de avances:** columnas Programado y Ejecutado. Al marcar "No
  Cumplió" la cantidad ejecutada queda vacía (= 0) para escribir lo que de
  verdad se hizo; cada calificación guarda también lo programado. Lo
  ejecutado parcialmente en incumplidas suma a las cantidades PAC.
- **Acta (PDF):** en "Actividades Calificadas — Semana Anterior" se ven lo
  programado y lo ejecutado; el histórico de la actividad muestra
  "ejecutado X de Y".
- **Login:** se quita el lema "Control de gestión constructivo en obra".
- **Datos:** se cargaron 21 contratistas del proyecto Treze.
- **Actividades pendientes:** switch Línea base / Proyección para ver lo
  atrasado según el plan original o según el cronograma actualizado (antes
  exigía que ambos fines hubieran pasado).

## 2026-12-02 (hora Colombia)

- **Tag** `produccion-2026-12-02_0920`: versión estable anterior a estos cambios.
- **Formulario SSTA con teclado:** ↓ marca "Cumple" y baja, → y ← recorren
  Cumple / No cumple / No aplica, escribir llena la observación, Enter dos
  veces guarda. Ya no se pierde lo escrito en "Proceso constructivo".
- **Avance semanal:** con la función SSTA activa no se finaliza hasta que
  todos los contratistas del acta tengan su calificación SSTA.
- **Reporte:** el resumen final y el acta (PDF y correo) muestran el
  cumplimiento SSTA junto al PAC, solo en proyectos con la función.
- **Función SSTA:** ahora solo cuenta si se activa expresamente en Gestionar
  entornos (antes estaba activa por defecto).

## 2026-12-03 (hora Colombia)

- **Modelos BIM por torre:** cada elemento se identifica por modelo + GlobalId.
  Torre 3 y Torre 4 de Albura comparten 465 GlobalId y, al asignar elementos
  de una, se tomaban también los de la otra. Igual para los ensambles.
- **Datos:** se corrigen los vínculos guardados de Albura ("T3- Muro Piso 1"
  tenía 101 elementos de Torre 4).
