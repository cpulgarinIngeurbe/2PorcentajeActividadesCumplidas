# Actas por registrador

## Decisiones del usuario (2026-12-09)
- Responsable de una tarea = el último usuario que la creó o editó (correo de su cuenta).
- Un solo registro de acta en Firestore; cada tarea lleva su responsable (sin cambiar reglas).
- Correo: cada registrador recibe solo su acta (todo lo general + sus tareas). El administrador
  (copia fija) y los correos del proyecto reciben el consolidado. El PDF local es el consolidado.
- Cada registrador califica lo suyo. El avance semanal solo lo puede dar la última persona que falte
  por calificar; si faltan otros, alerta con sus nombres.
- Al entrar a un proyecto cuya última acta no está calificada: preguntar "Reabrir la última acta"
  o "Calificar".

## Comportamiento
1. **Responsable**: al guardar en el editor, cada línea nueva o modificada queda con
   `responsable` (correo) y `responsableNombre`. También PrePAC, voz y complementarias. Las líneas
   sin cambios conservan su responsable. Actas viejas: sin responsable.
   El resumen de la tarea muestra las iniciales del responsable (tooltip con el nombre).
2. **Finalizar reunión**: se guarda el consolidado (como hoy) con `responsable` por tarea y
   `registradores`. Correos:
   - Consolidado → correos del proyecto + copia fija.
   - Acta de cada responsable → solo a su correo, con sus tareas y sus imágenes BIM.
     Si se finaliza después de reabrir, solo se reenvía a quienes cambió su parte.
2b. **Reabrir**: cada registrador carga solo sus tareas y las sin responsable (admin: todas). Al finalizar,
   `lineasAjenasDe` une las de los demás de la última acta sin calificar (sin reabrir: todas).
3. **Entrar al proyecto** con acta sin calificar: ventana con dos opciones,
   "Reabrir la última acta (agregar tu programación)" y "Calificar".
4. **Calificar**: cada registrador ve solo sus tareas. Las tareas sin responsable las ve
   cualquiera. El administrador puede ver y calificar todas.
   - "Guardar preregistro" guarda su parte sin cerrarla.
   - "Dar avance semanal":
     - si faltan otros por terminar, guarda su parte como terminada y alerta:
       "Faltan por calificar: …";
     - si es el último, une todas las partes y da el avance como hoy (ejecuciones, BIM, SSTA,
       PAC total). El PAC además guarda `porRegistrador`, que se muestra en el resumen.
   - Las partes se guardan en `preregistros/{slug}.porRegistrador.<correo>`
     = {ratings por índice de fila, terminado, nombre, fecha}. Se escriben por campo, sin pisar
     las de otros.

## Fuera de alcance
- Cambiar reglas de Firestore, informes de reuniones, vista del contratista.
