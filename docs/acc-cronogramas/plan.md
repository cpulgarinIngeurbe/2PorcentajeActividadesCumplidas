# Cronogramas desde ACC — pasos
Un paso por conversación. No empezar el siguiente sin que el usuario pruebe el anterior. Arquitectura: `CLAUDE.md` > Extensión ACC.

- [x] **0. Abrir ACC y validar sesión** (30 s para ingresar).
- [x] **1. Recorrer y descargar** las de construcción de las obras de `PAC`, con fecha de subida en el nombre, por partes, en la carpeta del guardador local.
- [x] **2. Robustez:** una por carga de página (memoria), retoma, vigía, pausa, ritmo pausado.
- [x] **3. Segundo plano:** pestaña de fondo en la ventana del clic y aviso al terminar.
- [ ] **4. Solo nuevas:** saltar la obra si ya existe `<slug>_<fecha>.mpp`.
- [ ] **5. Publicar en PAC:** tomar el .mpp más reciente de cada slug y llamar a `procesar_cronograma.py`; pedir fecha de corte y confirmar antes de escribir. *Listo cuando:* funciona con `pruebas`.
