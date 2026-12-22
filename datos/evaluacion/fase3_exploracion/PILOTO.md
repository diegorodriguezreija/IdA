# Encargo 54, cola D · Exploración: los sintéticos y el piloto de `main` en las celdas M y ARS

22/12/2026. Sin ningún mecanismo nuevo. Semillas de desarrollo (sintéticos: base 31; piloto: 31). La reserva 5180–5189 no
se ha usado.

## Sintéticos (DISENO, E.1), ejecutados tal como están escritos

`python sinteticos/evaluar_sinteticos.py --salida sinteticos.json` (5 réplicas × 60 vidas, α 0,01) →
[`datos_encargo54/sinteticos.json`](datos_encargo54/sinteticos.json). `test_sinteticos.py`: 2 pasan.

| Prueba | Agente | Esperado | Medido (5 réplicas) |
|---|---|---|---|
| Celda M, alta − moderada y moderada − saciado | `modos_completo` | aparece | aparece 5/5 y 5/5 |
| Celda M | `local_como_main` | no aparece | no aparece 5/5 y 5/5 |
| Celda M | `azar` | no aparece | no aparece 5/5 y 5/5 |
| Celda ARS, desplazamiento y giros | `modos_completo` | aparece | aparece 5/5 y 5/5 |
| Celda ARS | `local_como_main` / `azar` | no aparece | no aparece 5/5 en los cuatro |
| Firma 2 (vuelta) | `vuelta_completa` − `sin_vuelta` | aparece | aparece 5/5 |
| Firma 2 | `sin_vuelta` frente a `azar` | no aparece | **no se calcula**: el evaluador no tiene ese contraste |
| Firma 3 (predictivo) | `predictivo_completo` | aparece | aparece 5/5 |
| Firma 3 | `sin_predictivo` | no aparece | **sin potencia 5/5** (no «no aparece») |

14 de los 15 contrastes calculados dan lo esperado; `sin_predictivo` da «sin potencia» en vez de «no aparece».

## Piloto de `main` (IdA de `origin/main` `a30787b6`) en las celdas M y ARS

Instrumento: [`piloto_main.py`](piloto_main.py), que arma las celdas de C.2 sobre `ID_EXTINCION` con el `Anotador` y
`vida_ida_celda` de `fase3_paso1/lab_paso1.py` (como la celda B del paso 1) y se ejecuta con la raíz de un árbol de
`main`. 30 vidas por condición (semilla 31, k = 1…30), plazo lógico 40, **0 latidos cortados**, 0 toques de pared.
Datos: [`datos_encargo54/piloto/`](datos_encargo54/piloto/); resumen: [`datos_encargo54/resumen_piloto.json`](datos_encargo54/resumen_piloto.json).

**Celda M** (60 pasos; medias por condición):

| Condición | desplazamiento máx. | final | rectitud | cobertura | avances |
|---|---|---|---|---|---|
| saciado (nivel 95) | 19,4 | 17,8 | 0,507 | 0,952 | 35,1 |
| moderada (40) | 21,7 | 21,1 | 0,598 | 0,923 | 35,3 |
| alta (8) | 22,7 | 22,4 | 0,635 | 0,908 | 35,3 |

Contrastes pareados (IC 99 %): alta − moderada en desplazamiento **+1,03 [−0,22; +2,28]**; moderada − saciado
**+2,30 [+0,24; +4,36]**; alta − moderada en rectitud +0,037 [−0,006; +0,079]. Con el margen de la firma (±3,0 casillas),
`main` no muestra la firma de modos: ninguno de los dos contrastes supera 3,0. A diferencia de lo que el DISENO supone para
`main` («moderada y alta producen trayectorias idénticas o indistinguibles»), sí hay un gradiente pequeño con la
privación, por debajo del margen.

**Celda ARS** (nivel 40; 20 pasos tras el hallazgo): en `con_hallazgo` **solo 15 de 30 vidas llegan a comer** en la ventana
de 5 pasos; en las otras 15 no hay hallazgo y el tramo se mide desde el primer paso, como en `sin_hallazgo`. Medias:
desplazamiento_20 10,13 (con) y 9,73 (sin); tasa de giros 0,400 y 0,357. Contrastes (IC 99 %): desplazamiento sin − con
**−0,40 [−1,35; +0,55]**; giros con − sin **+0,043 [−0,001; +0,088]**. `main` no muestra la firma ARS. Para la puerta
del subpaso 3.1, la celda ARS necesita que el hallazgo ocurra: con `ventana = 5` la mitad de las vidas de `main` no comen.

## Órdenes

`python <wt_d>/datos/evaluacion/fase3_exploracion/piloto_main.py <M|ARS> <condición> 31 <k_desde> <k_hasta> <salida.jsonl>`,
con un árbol de `main` como directorio actual (15 órdenes de 10 vidas, 2 procesos).
