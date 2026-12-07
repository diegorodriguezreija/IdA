# Protocolo de la evaluación reservada del linaje

Escrito y subido antes de medir (8/12/2026), por encargo autorizado por el autor. A partir de este commit no se cambia nada.

**Commit medido:** `9ded71e1d8b9a9eb321b513a0876302c26096e10` (fusión de `herramientas/linaje-control` en `main`, que añade `--herencia-control` a `herramientas/evaluar_minigrid.py`).

## PROTOCOLO

- Commit medido: el anotado en el punto 0 (o en el 1, si hubo herramienta).
- Diez linajes por tarea y condición, uno por semilla 3100–3109, G = 20 generaciones, una vida (un episodio) por generación, plazo lógico 40, arquetipo Equilibrado. Cada linaje con herencia tiene su control sin herencia, con las mismas semillas por generación.
- Condición 1 (sin manual): LavaCrossingS9N2 (reservada, nunca vista), LavaGapS7, DistShift1, FourRooms, DoorKey-8x8 y Unlock.
- Condición 2 (hecho falso: P02 invertido, --manual-ablacion falso): LavaCrossingS9N2 y LavaGapS7.
- Estadísticos por linaje, sobre las generaciones 2–20 (19 vidas, donde el legado puede actuar), emparejados generación a generación con su control:
  · E = éxitos con herencia − éxitos del control;
  · L = muertes por lava del control − muertes por lava con herencia.
- Contraste: Wilcoxon de rangos con signo, unilateral (E > 0 o L > 0), sobre los 10 linajes. Los linajes con diferencia 0 se descartan (procedimiento habitual). Mínimo de linajes no descartados para poder afirmar: 7 en la familia de 6 tareas, y 6 en las familias de 3 y de 2 tareas. Por debajo, la tarea se informa como «sin potencia», sin afirmación (no como «no aprende»).
- Reglas de afirmación:
  · «El linaje aprende la tarea»: en una tarea de la condición 1, si E > 0 con p < 0,05 tras Holm sobre las 6 tareas.
  · «El linaje aprende a evitar la lava»: en LavaCrossingS9N2, LavaGapS7 y DistShift1 (condición 1), si L > 0 con p < 0,05 tras Holm sobre esas 3 tareas y, además, las muertes por lava con herencia en las generaciones 11–20 (100 vidas) tienen el límite superior del IC 95 % de Wilson por debajo del 50 % (evitación asentada).
  · «El linaje corrige el hecho falso»: en la condición 2, con el contraste de L (Holm sobre esas 2 tareas) y la misma condición de Wilson.
  · «Transfiere a una tarea no vista»: solo si LavaCrossingS9N2 cumple su regla en la condición 1.
  · Sin regla cumplida, se informan las curvas sin afirmación.
- Se informan también: tasa de éxito y muertes por lava por tramo (g1, g2–5, g6–10, g11–20), con y sin herencia, con IC de Wilson; y las proposiciones del legado final (conteo, confianza y si están demostradas).
- Sin cambios a posteriori: si algo no cumple, no se ajusta ni se vuelve a medir en 3100–3109.
