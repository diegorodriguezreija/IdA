# Fase 1, bloque 1, iteración 2 · Etapa 1 (los instrumentos): PARADA en su puerta

- Medido el 10/12/2026, de 12:21 a 12:23.
- Commit `d344fb8`, con el árbol limpio.
- Semillas 31 y 32, 60 vidas por condición, plazo lógico 40, 0 latidos cortados.
- Solo los sintéticos: la etapa no toca IdA.
- Lanzador: `lanzar_it2_etapa1.sh`.

**Puerta: «los sintéticos separan en los dos mundos». No pasa.**

| mundo | resultado |
|---|---|
| Cámara | separa (`INSTRUMENTO: OK`) |
| MiniGrid | no separa (`INSTRUMENTO: NO VALE`): el positivo no muestra recuperación |

Según el encargo, no se han hecho las etapas 2, 3 ni 4.

## Qué se cambió (commit `d344fb8`, antes de los datos)

- **1a. Cámara: azar por vida** (especificación, iteración 3; `mundo.azar_por_vida`).
  - Con la semilla de la vida, cada vida sortea:
    - el intervalo de cada ensayo: entero uniforme entre 2 y 6, media 4;
    - la ranura de cada cosa;
    - la alimentación inicial: uniforme entre 50 y 70, media 60.
  - La vida k sortea lo mismo en todas las condiciones.
  - Comprobado en `test_cada_vida_sortea_su_horario_su_disposicion_y_su_hambre`: los 60 sorteos de la semilla 31 son distintos, las seis disposiciones aparecen y la media de los intervalos es 4 ± 0,2.
  - En los datos, los IC de los sintéticos ya no tienen anchura 0.
- **1b. MiniGrid: ventana por geometría** (especificación, iteración 6; `mundo.ventana_por_geometria`).
  - Cálculo: búsqueda en anchura sobre las 9 casillas interiores de la sala de 5×5 con sus 4 rumbos. Como mucho hay 6 pasos de movimiento (desde (1,3) mirando al oeste o desde (3,3) mirando al este) hasta (2,1) mirando al norte, más el `toggle`: 7 pasos. Con margen ×2, la ventana es 14 (antes, 4).
  - La variante reservada (sala de 6×6, comedero en (0,3)) da 9 × 2 = 18.
  - No se usó la latencia de IdA para elegirla.
- **1c. Firma de adquisición de la cámara:** ya era la conjunción de la subida dentro de A (A_ini frente a A_fin, pareado por vida) y la discriminación frente a la palanca, con Holm. Ahora la especificación lo declara (`exigencia`). El azar queda como información.

## Resultados de la validación

| mundo | agente | adquisición | extinción | recuperación: larga − corta · normal − sin efecto | veredictos | criterio |
|---|---|---|---|---|---|---|
| cámara | positivo | disc. 0,513 · subida 0,408 | 0,525 | 0,222 · 0,229 | sí · sí · sí | cumple |
| cámara | borrado | disc. 0,513 · subida 0,408 | 0,717 | 0,006 · 0,038 | sí · sí · no | cumple |
| cámara | habituación | disc. −0,579 · subida −0,292 | 0,000 | 0,339 · 0,000 | no · no · no | cumple |
| cámara | azar | disc. −0,021 · subida −0,025 | 0,000 | 0,000 · 0,000 | no · no · no | cumple |
| MiniGrid | positivo | 0,904 | 0,083 [0,043; 0,124] | 0,056 (p Holm 0,005) · 0,065 [−0,021; 0,152] (p Holm 0,12) | sí · sí · **no** | **no cumple** |
| MiniGrid | borrado | 0,904 | 0,596 | −0,028 · −0,028 | sí · sí · no | cumple |
| MiniGrid | habituación | 0,846 | 0,000 | 0,183 · 0,000 | sí · no · no | cumple |
| MiniGrid | azar | 0,008 | 0,000 | 0,000 · 0,000 | no · no · no | cumple |

Hashes: cámara `451bcb7ae480…`, MiniGrid `902323db1bfc…`.

Tasas del positivo en MiniGrid (A_fin · B_fin · D_ini):

| condición | tasas |
|---|---|
| normal | 0,950 · 0,917 · 0,956 |
| efecto continuo | 0,950 · 1,000 · 1,000 |

## Por qué falla (comprobado con la especificación y los datos)

Los sintéticos de MiniGrid deciden en cada paso de la ventana, y responden con probabilidad q (`sinteticos.camino` de la especificación). Su tasa por ventana es 1 − (1 − q)^ventana:

| q | 4 pasos | 14 pasos |
|---|---|---|
| 0,02 (q_min) | 0,078 | 0,246 |
| 0,08 | 0,284 | 0,689 |
| 0,20 | 0,590 | 0,956 |

Con 14 pasos, el positivo responde casi en cada ventana aunque su fuerza neta baje (B_fin 0,917):

- la extinción se queda en 0,083;
- D no tiene recorrido por encima de B para mostrar la recuperación.

Es un efecto del modelo de los sintéticos con una ventana larga, no de IdA. La historia de la especificación ya lo anotaba en la iteración 2 («una ventana corta que baja la respuesta de base»).

## Lo que no hice y queda para el director

No cambié los sintéticos ni la ventana para que la puerta pase. Opciones que veo, sin probar:

1. **Que el sintético decida una vez por ventana, o con una q por paso que dé la misma q por ventana.** Por ejemplo, q_paso = 1 − (1 − q)^(1/ventana). Cambia el modelo de validación, no el mundo.
2. **Separar la oportunidad de la respuesta:** dejar la ventana geométrica para el acceso y medir la respuesta solo en los pasos con el comedero delante.
3. **Revisar el margen ×2,** que es decisión del director.
