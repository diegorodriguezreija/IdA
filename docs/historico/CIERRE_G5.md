# Cierre de G5

> Borrador del arquitecto director (7/12/2026), pendiente de la revisión del segundo arquitecto y de la aprobación del autor. Protocolo: [`PROTOCOLO_G5.md`](PROTOCOLO_G5.md). Cifras completas: [`G5_RESULTADOS.md`](G5_RESULTADOS.md).

## 1. Qué se midió

- **Commit medido:** `87fa485` (fijado por el autor antes de medir).
- **Bloque A** · evaluación reservada de MiniGrid: semillas `3000–3009`, 1000 episodios por tarea y configuración (con manual, sin manual y azar), 22 tareas: las 15 de desarrollo de los niveles 1–3 y 7 reservadas que IdA nunca había visto.
- **Bloque B** · ablación del manual: 100 %, 50 % (sin reglas instrumentales ni pasos), 0 % y un hecho falso (`P02` invertido), en las 15 tareas de desarrollo.
- **Bloque C** (herencia): fuera de G5 por la comprobación 4.2b (el legado salía vacío). La causa era de IdA, no de la herramienta ([diagnóstico de herencia](DIAG_HERENCIA_MINIGRID.md)). El paso del linaje resolvió (a) y (b), y el paso T resolvió (c), el hecho falso. Pasa a la evaluación reservada del linaje (`3100–3109`, `LavaCrossingS9N2`), tras los pasos T y M.
- **Bloque D** (Crafter): no se mide por 5.1b. El Crafter de `main` es idéntico, episodio a episodio, al evaluado en `2000–2009`; las semillas `4000–4009` se conservan.
- **Integridad:** 96 000 episodios, 0 latidos cortados. Todas las cifras de las reglas 2.4 y 3.3 fueron **recalculadas de forma independiente** por los dos arquitectos desde los 180 ficheros de episodios, y coinciden exactamente.
- **Vigencia:** el commit medido es anterior al paso del linaje, pero las cifras valen para el `main` actual: sin herencia, el linaje no cambia nada (su validación en `57–58` dio firmas idénticas en las 30 comparaciones, b = c = 0).

## 2. Transferencia a tareas nunca vistas (regla 2.4)

| Tarea reservada | Azar | Con manual | Sin manual |
|---|---:|---:|---:|
| DoorKey-16x16 (escala ×4) | 0,4 % | **99,1 %** | **93,8 %** |
| LavaCrossingS9N1 (peligro) | 0,9 % | **99,8 %** | 0,0 % |
| ObstructedMaze-1Dl (nivel 5) | 0,4 % | **100,0 %** | 0,0 % |
| KeyCorridorS3R3 (profundidad) | 0,0 % | **25,8 %** | 0,0 % |
| MultiRoom-N2-S4 | 2,9 % | 2,9 % (= azar) | **7,1 %** |
| BlockedUnlockPickup (nivel 5) | 0,1 % | 0,0 % | 0,0 % |
| LockedRoom (nivel 5, regla 4.3) | 0,0 % | 0,0 % | 0,0 % |

- **Con manual** transfiere en 4 de 7 tareas reservadas. Lo que transfiere es **saber usar el conocimiento del manual** (misiones y reglas) en tareas nuevas: un logro real, pero no aprender solo.
- **Sin manual**, lo que IdA aprende por sí misma (M6) escala a DoorKey-16x16 (94 %) y supera al azar en MultiRoom. Cualquier cita pública de estas cifras debe mantener esta distinción.
- **Ninguna caída de generalización** en las tareas de desarrollo frente a su última validación.
- **No transfieren** las tareas que exigen planes largos o apartar un obstáculo (BlockedUnlockPickup, LockedRoom). Todas las misiones se reconocieron.

## 3. Ablación del manual (regla 3.3, Holm sobre 15 tareas)

- **El conocimiento instrumental aporta** (100 % frente a 50 %) en las 7 tareas de objetos: de +36 a +98 pp.
- **La señal de misión y los invariantes aportan** (50 % frente a 0 %) en FourRooms, KeyCorridorS3R1, UnlockPickup y las tres de lava.
- **Un hecho falso perjudica** donde debe: en las tres tareas de lava (−96 a −100 pp), y en ninguna otra.

## 4. Hallazgo central: saber la meta sin los medios empeora a IdA

Con el manual al 50 % (la misión sí, las reglas no), IdA rinde **peor que sin manual** en cuatro tareas, con Holm < 1e-8:

| Tarea | 50 % | 0 % | Δ |
|---|---:|---:|---:|
| Unlock | 1,5 % | 45,9 % | −44,4 pp |
| DoorKey-8x8 | 45,2 % | 88,5 % | −43,3 pp |
| DoorKey-6x6 | 55,3 % | 84,6 % | −29,3 pp |
| DoorKey-5x5 | 58,5 % | 70,5 % | −12,0 pp |

En la reservada MultiRoom se observa un patrón compatible: con manual, igual que el azar (2,9 %); sin manual, 7,1 %. Allí no se ha diagnosticado la causa.

**Lectura.** Los datos son compatibles con que, cuando el organismo sabe qué quiere pero no cómo conseguirlo, deja de explorar los medios. La hipótesis principal es la regla de M6c (la curiosidad cede si la necesidad tiene plan o balbuceo de G3-b). En biología ocurre lo contrario: una meta que no se alcanza aumenta la exploración de los medios. Si se confirma, es el defecto de arquitectura más importante que deja G5, porque en un mundo nuevo casi siempre se sabe el qué antes que el cómo. **El paso M lo diagnostica y, si se confirma, lo corrige.**

## 5. Lo que G5 deja abierto

1. **La meta sin los medios**: el paso M confirmó la hipótesis y mejoró mucho con el manual al 50 %, pero salió negativo por KeyCorridorS3R2 con manual (7/12/2026). Sigue en M2.
2. **La experiencia corrige el testimonio**: hecho (paso T, 7/12/2026). Con el hecho falso, las muertes por lava del linaje pasan de 10 / 10 a 1 / 0 (generaciones 1–10 / 11–20); D19 se cumple.
3. **Planes largos y obstáculos que hay que apartar** (BlockedUnlockPickup, LockedRoom).
4. **La memoria de trabajo**, que no existe todavía (MemoryS7 y MemoryS13Random fuera de G5).
5. **La cautela ante lo nuevo sin manual**: la lava sigue en 0 % en una sola vida; el linaje la aprende entre generaciones, y se medirá en su evaluación reservada.

## 6. Crafter

G5 no tiene cifra propia de Crafter: el bloque D no se midió (5.1b). La comparación vigente es la de la evaluación reservada del cierre de la fase B (`reservada_2000`) frente a la publicación M7, con las mismas opciones:

| | Semillas | Score | IC 95 % | Método del IC |
|---|---|---:|---|---|
| M7 (publicado) | 1000–1009 | 17,49 % | [16,92; 18,06] | t sobre las 10 Scores por semilla (DE 0,79) |
| `reservada_2000` | 2000–2009 | 20,80 % | [20,31; 21,26] | bootstrap estratificado por semilla (DE entre semillas 0,60) |

Los intervalos no se solapan: **+3,3 pp**. La evaluación reservada se reproduce exactamente con el árbol limpio (semillas 2000 y 2001: 348 de 348 y 339 de 339 episodios idénticos).

## 7. Aprobación

- Borrador del arquitecto director: 7/12/2026.
- Revisión del segundo arquitecto: hecha (7/12/2026), con seis cambios de redacción incorporados; recalculó el contraste del §4 desde los episodios (DoorKey-5x5, el caso más justo: p ≈ 1,0·10⁻⁹; con Holm, ≈ 6·10⁻⁹).
- Aprobación del autor: hecha (7/12/2026)
