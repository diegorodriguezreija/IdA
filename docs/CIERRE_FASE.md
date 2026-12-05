# Cierre de la fase (MiniGrid, fase B)

Rama `medicion/cierre-fase`, desde `main` (f4e3318), 5/12/2026. Encargo del autor del 5/12/2026: comparar el `main` final con el inicio de la fase (`ef9a235`) en Crafter y en MiniGrid, medir la transferencia a tareas no vistas, comprobar Snake y empezar a vigilar la identidad (sensibilidad al arquetipo). Solo medición y herramientas: `ida/` no cambia. El criterio está en `HOJA_DE_RUTA.md`, sección «Cierre de la fase», fijado antes de medir (b46046b).

## B4 · Misiones de las tareas no vistas frente a las plantillas del manual (escrito antes de medir)

Comprobado leyendo el código de `minigrid` 3.3.0 (`minigrid/envs/*.py`, la misión que fija `_gen_grid`) y los hechos de tipo «mision» de `ida/mundos/minigrid/minigrid_manual.json`. El adaptador y el manual de MiniGrid son idénticos en `ef9a235` y `f4e3318` (`git diff --stat ef9a235 f4e3318 -- ida/mundos/minigrid/` vacío). La plantilla debe casar entera (`adaptador.plantillas`, `^…$`).

| Tarea | Misión | Plantilla |
|---|---|---|
| MiniGrid-LavaGapS7-v0 | «avoid the lava and get to the green goal square» (obstáculo `Lava` por defecto, `lavagap.py`) | M08 |
| MiniGrid-DistShift1-v0 | «get to the green goal square» (`distshift.py`) | M01 |
| MiniGrid-DistShift2-v0 | «get to the green goal square» | M01 |
| MiniGrid-Dynamic-Obstacles-8x8-v0 | «get to the green goal square» (`dynamicobstacles.py`) | M01 |
| MiniGrid-MemoryS7-v0 | «go to the matching object at the end of the hallway» (`memory.py`) | Ninguna: **misión no reconocida** |

Con manual, MemoryS7 corre sin meta del episodio y cuenta como fallo (`adaptador.py`, docstring: «ninguna plantilla queda en el diagnóstico (`mision_reconocida`) y el episodio cuenta como fallo»). Sin plantillas nuevas ni cambios en el manual.
