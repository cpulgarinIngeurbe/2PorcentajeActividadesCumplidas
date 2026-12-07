# Cronogramas desde ACC — qué se quiere
**Problema:** actualizar un cronograma en PAC es manual: buscarlo en ACC, descargar el .mpp y correr `subir_cronograma.bat` por cada obra.

**Resultado:** al oprimir la extensión de Chrome, esta revisa en ACC las programaciones de construcción de todos los proyectos, avisa cuáles tienen una versión nueva y descarga la última de cada una.

## Requisitos
1. Un solo clic, sin entrar proyecto por proyecto.
2. Solo programaciones de construcción (no compras, diseños ni otros archivos).
3. Por cada una: proyecto, nombre, versión y fecha de la última actualización.
4. Notificar las que cambiaron desde la última descarga.
5. Descargar solo las nuevas, en la carpeta elegida en `instalar.bat`, como `<slug de PAC>_<fecha de subida a ACC>.mpp`.
6. Si un proyecto falla, se informa y se sigue con los demás.

## Decisiones
- Usa la sesión de ACC ya abierta en Chrome: no guarda contraseñas ni tokens de Autodesk.
- La extensión es código fijo, sin IA: usarla no consume tokens.
- Solo lee y descarga; nunca modifica nada en ACC.
- Se simulan clics en la pantalla de ACC (como una persona, a ritmo pausado); no se usan sus consultas internas.
- Los .mpp **no** van a GitHub (repositorio público). La v0.1.0 los subía a `data/`; desde la v0.2.0 ya no.

## Por confirmar
- (Resuelto) Todas están en CENTRO DE PROYECTOS > Schedule; la de construcción dice "construcción" en el nombre, con o sin tilde. Por ahora solo Albura, Cortteza, Treze, Nativa, Terra y Piazza.
- (Resuelto) La equivalencia obra de ACC → slug de PAC está en `PAC`, en `revisar.js`.

## Fuera de alcance por ahora
Revisión automática sin oprimir el botón.
