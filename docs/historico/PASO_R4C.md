# Reparación del 4c en Crafter: diagnóstico (A) y puerta

Encargo del 6/12/2026, rama `conducta/reparacion-4c` (sale de `main`, `f4e3318`). Autorizado por el autor tras la atribución del cierre (`docs/historico/DIAG_ATRIBUCION.md`, rama `diag/atribucion-fase`): el coste de B1 está en el tramo de la exploración del 4c (`7e52808` → `b209a47`), con plántulas y plantas a la baja. La puerta tras el diagnóstico se escribió en `docs/HOJA_DE_RUTA.md` antes de medir (commit `bc47931`).

**Resultado: la puerta no se cumple. El paso se para en A.** `ida/` no cambia (`git diff --stat main -- ida` vacío). No hay parte B ni C. La medición de `ef9a235` en Crafter 71–77 (punto 0) se canceló al cerrar A; terminaron las semillas 71 y 72 y sus ficheros no se han abierto ni se suben: las semillas 71–77 siguen sin usar para decidir.

## A · Diagnóstico (Crafter 31, 32 y 33; solo desarrollo)

**Comando.** `diagnostico_coste_crafter.py ejecutar --raiz <worktree> --version {p3,4c} --semilla S --pasos 50000` (opciones de B1: `--sin-herencia --manual estricto`, perfil Equilibrado, plazo lógico 40), con `p3` = `7e52808` y `4c` = `b209a47` en worktrees propios, 6/12/2026, 3 en paralelo. Resumen: `diagnostico_coste_crafter.py reparacion datos/evaluacion/r4c_diag_{p3,4c}_31.json … _33.json`. Comprobado en los 6 ficheros: commit esperado, árbol limpio, 50 000 pasos del entorno, 0 latidos cortados. Datos: `datos/evaluacion/r4c_diag_{p3,4c}_{31,32,33}.json`.

**Qué se guarda por latido** (lo que el organismo percibía al decidir: la Propiocepción «yo» de ese latido). Estrategia y verbo ganadores y su motivo; lo de delante; retoños y madera del inventario; lo útil al alcance con el criterio de `Explorar._util` (un Objeto al alcance con recurso ≥ 0,4 y peligro < 0,3); y, de los candidatos del Tribunal (`onda.notas["evaluados"]`), si había uno a coger hierba (el intento de recoger un retoño: COGER con objetivo `hierba…`), a poner la mesa (USAR `place_table`) o a «coger lo útil» de `explorar`, y si era el mejor puntuado. Los ganchos solo leen: la vida es la misma con y sin ellos (`tests/test_diagnostico_reparacion_4c.py`). En Crafter la hierba solo se percibe como «lo de delante» (`ida/mundos/crafter/adaptador.py:427-439`), y el retoño sale de COGER sobre hierba con probabilidad 0,1 (`crafter/data.yaml`, `collect: grass`).

Salida de `reparacion` (las cifras de «Retoños», «Plantas» y los intentos son por mil latidos; las de la primera tabla de logros, % de vidas con el logro):

### Reparación del 4c · A: cantidades por versión y semilla (latidos de todas las vidas; madera para la mesa: 2)

| Versión | Semilla | Vidas | Latidos | Score | Cortados | collect_sapling (% vidas) | place_plant (% vidas) | place_table (% vidas) | Intentos de recoger sobre hierba (‰ latidos) | Retoños recogidos (‰) | Plantas puestas (‰) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p3 | 31 | 168 | 48668 | 21.53 | 0 | 66.1 | 66.1 | 81.0 | 33.06 | 2.45 | 2.28 |
| 4c | 31 | 181 | 48576 | 20.74 | 0 | 66.9 | 66.9 | 81.8 | 31.97 | 2.74 | 2.49 |
| p3 | 32 | 181 | 48452 | 21.1 | 0 | 70.7 | 70.2 | 84.0 | 38.49 | 2.79 | 2.62 |
| 4c | 32 | 169 | 48510 | 21.41 | 0 | 62.1 | 61.5 | 82.2 | 33.40 | 2.25 | 2.14 |
| p3 | 33 | 171 | 48576 | 22.34 | 0 | 71.9 | 71.3 | 83.0 | 35.59 | 2.72 | 2.51 |
| 4c | 33 | 178 | 48602 | 18.98 | 0 | 62.9 | 61.8 | 82.0 | 32.96 | 2.47 | 2.26 |

#### Intentos de recoger sobre hierba por estrategia (‰ latidos)

| Versión | Semilla | explorar | perseguir_metas | proteger | salir_del_recinto |
|---|---|---|---|---|---|
| p3 | 31 | 0.72 | 32.16 | 0.18 | 0.00 |
| 4c | 31 | 0.80 | 30.96 | 0.21 | 0.00 |
| p3 | 32 | 0.66 | 37.58 | 0.25 | 0.00 |
| 4c | 32 | 0.72 | 32.43 | 0.25 | 0.00 |
| p3 | 33 | 0.51 | 34.91 | 0.14 | 0.02 |
| 4c | 33 | 0.66 | 32.10 | 0.21 | 0.00 |

#### Tribunal: candidato a coger hierba (lo útil al alcance para el retoño)

| Versión | Semilla | Latidos con candidato (% latidos) | Es el mejor puntuado (% de esos) | Cuando no lo es, gana (% de esos latidos) |
|---|---|---|---|---|
| p3 | 31 | 8.6 | 30.7 | huir · MOVER 37.7 %; explorar · MOVER 32.4 %; alimentarse · MOVER 8.4 %; sobresalto · MOVER 8.0 % |
| 4c | 31 | 9.6 | 25.0 | huir · MOVER 36.2 %; explorar · MOVER 34.4 %; alimentarse · MOVER 9.0 %; sobresalto · MOVER 8.9 % |
| p3 | 32 | 8.4 | 36.4 | explorar · MOVER 41.2 %; huir · MOVER 29.4 %; alimentarse · MOVER 12.2 %; sobresalto · MOVER 8.1 % |
| 4c | 32 | 8.1 | 31.6 | explorar · MOVER 34.7 %; huir · MOVER 28.9 %; alimentarse · MOVER 10.5 %; sobresalto · MOVER 9.9 % |
| p3 | 33 | 8.2 | 34.1 | huir · MOVER 37.6 %; explorar · MOVER 35.5 %; alimentarse · MOVER 7.8 %; sobresalto · MOVER 7.0 % |
| 4c | 33 | 8.7 | 29.4 | huir · MOVER 38.3 %; explorar · MOVER 30.6 %; alimentarse · MOVER 11.1 %; sobresalto · MOVER 10.4 % |

#### Conducta ganadora cuando hay algo útil al alcance (Objeto al alcance con recurso ≥ 0,4 y peligro < 0,3)

| Versión | Semilla | Latidos con algo útil al alcance (% latidos) | Gana (% de esos latidos) |
|---|---|---|---|
| p3 | 31 | 30.0 | huir 27.5 %; perseguir_metas 25.4 %; sobresalto 11.6 %; proteger 8.0 %; alimentarse 6.5 % |
| 4c | 31 | 30.4 | huir 28.5 %; perseguir_metas 25.4 %; sobresalto 11.1 %; proteger 8.3 %; alimentarse 7.4 % |
| p3 | 32 | 30.3 | perseguir_metas 28.8 %; huir 22.6 %; sobresalto 11.0 %; alimentarse 8.1 %; sin candidatos 7.9 % |
| 4c | 32 | 30.2 | perseguir_metas 27.6 %; huir 21.5 %; proteger 10.6 %; sobresalto 10.2 %; alimentarse 7.6 % |
| p3 | 33 | 26.2 | perseguir_metas 27.6 %; huir 24.4 %; sobresalto 11.3 %; proteger 8.6 %; alimentarse 7.3 % |
| 4c | 33 | 28.4 | huir 28.5 %; perseguir_metas 25.4 %; sobresalto 11.6 %; proteger 7.5 %; alimentarse 6.3 % |

#### Tiempo en la frontera frente a tiempo cerca de lo útil (% latidos)

| Versión | Semilla | explorar · MOVER: frontera | prueba | vecino | Algo útil al alcance | Candidato a coger hierba |
|---|---|---|---|---|---|---|
| p3 | 31 | 0.0 | 0.0 | 6.0 | 30.0 | 8.6 |
| 4c | 31 | 4.6 | 0.6 | 0.2 | 30.4 | 9.6 |
| p3 | 32 | 0.0 | 0.0 | 6.7 | 30.3 | 8.4 |
| 4c | 32 | 4.3 | 0.6 | 0.5 | 30.2 | 8.1 |
| p3 | 33 | 0.0 | 0.0 | 7.1 | 26.2 | 8.2 |
| 4c | 33 | 4.5 | 0.5 | 0.2 | 28.4 | 8.7 |

#### La mesa: latidos con madera ≥ 2 y aún sin mesa en la vida

| Versión | Semilla | Latidos así (por vida) | Con candidato a poner la mesa (% de esos) | Es el mejor (% con candidato) | Gana en esos latidos (%) | Cuando el candidato no es el mejor, gana (%) |
|---|---|---|---|---|---|---|
| p3 | 31 | 4.5 | 69.7 | 28.1 | huir 42.4 %; perseguir_metas 38.1 %; alimentarse 9.0 %; sobresalto 4.8 % | huir · MOVER 77.0 %; sobresalto · MOVER 5.3 %; quieto_o_huir · MOVER 5.3 %; alimentarse · MOVER 4.2 % |
| 4c | 31 | 4.1 | 55.2 | 37.9 | huir 46.3 %; perseguir_metas 31.3 %; sobresalto 8.6 %; alimentarse 4.3 % | huir · MOVER 68.4 %; sobresalto · MOVER 12.5 %; defenderse · ATACAR 5.1 %; quieto_o_huir · MOVER 3.9 % |
| p3 | 32 | 1.8 | 69.9 | 70.2 | perseguir_metas 69.9 %; alimentarse 12.1 %; huir 10.6 %; sobresalto 7.1 % | huir · MOVER 49.3 %; sobresalto · MOVER 28.4 %; alimentarse · COMER 9.0 %; alimentarse · MOVER 4.5 % |
| 4c | 32 | 2.3 | 57.9 | 64.6 | perseguir_metas 52.5 %; huir 23.4 %; alimentarse 11.2 %; sobresalto 9.1 % | huir · MOVER 59.5 %; sobresalto · MOVER 29.1 %; perseguir_metas · USAR 2.5 %; refugiarse · MOVER 2.5 % |
| p3 | 33 | 4.8 | 37.5 | 51.0 | perseguir_metas 47.7 %; huir 23.3 %; sin candidatos 11.5 %; alimentarse 6.5 % | huir · MOVER 62.7 %; sobresalto · MOVER 15.3 %; afrontar · ESPERAR 9.3 %; alimentarse · COMER 6.0 % |
| 4c | 33 | 4.7 | 31.8 | 57.3 | perseguir_metas 57.3 %; huir 14.4 %; sin candidatos 9.6 %; alimentarse 5.5 % | huir · MOVER 64.0 %; sobresalto · MOVER 18.4 %; defenderse · ATACAR 7.9 %; alimentarse · COMER 4.4 % |

#### Hipótesis: en los latidos en que la referencia recoge un retoño, qué gana en la otra versión (mismo latido de la misma vida)

| Semilla | Referencia → versión | Latidos | Gana en la versión (%) | Vida ya acabada |
|---|---|---|---|---|
| 31 | p3 → 4c | 115 | perseguir_metas · COGER 50.4 %; perseguir_metas · MOVER 10.4 %; perseguir_metas · COMER 7.8 %; huir · MOVER 7.0 %; alimentarse · MOVER 5.2 % | 4 |
| 32 | p3 → 4c | 121 | perseguir_metas · COGER 49.6 %; perseguir_metas · MOVER 14.9 %; perseguir_metas · USAR 6.6 %; explorar · MOVER 6.6 %; perseguir_metas · COMER 5.8 % | 3 |
| 33 | p3 → 4c | 124 | perseguir_metas · COGER 49.2 %; perseguir_metas · MOVER 8.9 %; huir · MOVER 8.9 %; perseguir_metas · COMER 8.9 %; alimentarse · MOVER 7.3 % | 8 |

#### Primera divergencia de cada vida (primer latido con otra estrategia, verbo o motivo)

| Semilla | Referencia → versión | Vidas que divergen / comunes | Latido (cuartiles) | Gana en la versión (%) | Pares más frecuentes (referencia → versión) |
|---|---|---|---|---|---|
| 31 | p3 → 4c | 150 / 168 | 6 · 11 · 32 | explorar 56.0 %; sobresalto 13.3 %; perseguir_metas 12.7 %; alimentarse 8.0 % | explorar · COGER → explorar · MOVER (36); sobresalto · MOVER → explorar · MOVER (25); explorar · MOVER → sobresalto · MOVER (16) |
| 32 | p3 → 4c | 151 / 169 | 7 · 14 · 44 | explorar 47.0 %; perseguir_metas 25.8 %; sobresalto 11.9 %; alimentarse 4.6 % | explorar · MOVER → explorar · COGER (24); explorar · COGER → explorar · MOVER (19); sobresalto · MOVER → explorar · MOVER (14) |
| 33 | p3 → 4c | 153 / 171 | 7 · 14 · 39 | explorar 48.4 %; perseguir_metas 20.9 %; sobresalto 15.0 %; alimentarse 7.8 % | sobresalto · MOVER → explorar · MOVER (24); explorar · MOVER → sobresalto · MOVER (20); explorar · COGER → explorar · MOVER (18) |

#### Quién gana al candidato de coger hierba (‰ de todos los latidos; explorar · MOVER por tipo)

| Versión | Semilla | huir | explorar: vecino | explorar: frontera | alimentarse | sobresalto | perseguir_metas | quieto_o_huir | explorar: prueba | proteger | afrontar | explorar | refugiarse | recordar_comida | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p3 | 31 | 22.58 | 19.40 | 0.00 | 5.30 | 4.81 | 1.17 | 3.76 | 0.00 | 0.72 | 0.88 | 0.64 | 0.04 | 0.62 | 59.92 |
| 4c | 31 | 26.12 | 0.21 | 21.80 | 7.00 | 6.40 | 2.49 | 0.93 | 2.86 | 1.48 | 0.97 | 0.78 | 0.86 | 0.35 | 72.26 |
| p3 | 32 | 15.64 | 21.98 | 0.00 | 6.96 | 4.33 | 2.08 | 0.33 | 0.00 | 0.66 | 0.37 | 0.66 | 0.23 | 0.04 | 53.29 |
| 4c | 32 | 16.04 | 0.14 | 16.31 | 6.56 | 5.48 | 2.14 | 2.19 | 2.78 | 1.13 | 1.28 | 0.70 | 0.52 | 0.23 | 55.49 |
| p3 | 33 | 20.36 | 19.21 | 0.00 | 4.59 | 3.79 | 2.61 | 1.67 | 0.00 | 0.64 | 0.64 | 0.43 | 0.19 | 0.04 | 54.16 |
| 4c | 33 | 23.58 | 0.06 | 15.76 | 7.35 | 6.38 | 1.67 | 0.70 | 3.00 | 0.60 | 0.76 | 0.62 | 0.82 | 0.29 | 61.58 |

#### Diferencia por semilla (versión − referencia) con IC 95 % bootstrap por vidas (1000 réplicas, semilla 0)

| Semilla | Referencia → versión | Intentos sobre hierba (‰ latidos) | Candidato a coger hierba es el mejor (‰ latidos) | Retoños recogidos (‰ latidos) | collect_sapling (% vidas) |
|---|---|---|---|---|---|
| 31 | p3 → 4c | -1.09 [-6.67; +4.40] | -2.42 [-7.77; +2.59] | +0.29 [-0.18; +0.74] | +0.78 [-9.08; +10.51] |
| 32 | p3 → 4c | -5.10 [-11.50; +0.98] | -4.82 [-11.04; +0.93] | -0.54 [-0.96; -0.13] | -8.59 [-18.18; +0.84] |
| 33 | p3 → 4c | -2.63 [-8.28; +2.90] | -2.32 [-7.57; +2.80] | -0.25 [-0.71; +0.19] | -9.01 [-19.44; +0.80] |

## Puerta (HOJA_DE_RUTA, «Reparación del 4c»), punto por punto

**Hipótesis que se miró primero** («en los latidos en que 7e52808 recoge una plántula, en b209a47 gana la frontera o la prueba frente a coger lo útil»): **no se sostiene.** En esos latidos, en `b209a47` gana `perseguir_metas · COGER` en el 49–50 % de los casos en las tres semillas y `explorar · MOVER` en el 6,6 % como mucho (tabla «Hipótesis»). La comparación latido a latido pierde valor pronto: las vidas de las dos versiones divergen en la mediana en el latido 11–14 (tabla «Primera divergencia»), casi siempre porque `explorar` elige otro destino (la frontera en lugar del vecino más nuevo, o mover en lugar de coger lo útil, y también al revés).

1. **¿La diferencia va en el mismo sentido en 31, 32 y 33?** Solo en cantidades intermedias, no en el resultado. Bajan en las tres semillas los intentos de recoger sobre hierba (−1,1, −5,1 y −2,6 ‰ latidos) y los latidos en que el candidato a coger hierba es el mejor puntuado (−2,4, −4,8 y −2,3 ‰), pero cada IC 95 % por semilla incluye el 0. Los retoños recogidos y `collect_sapling` no van en el mismo sentido: en la semilla 31 suben (2,45 → 2,74 ‰; 66,1 → 66,9 % de vidas) y en 32 y 33 bajan (−8,6 y −9,0 pp de vidas). **No se cumple** para la diferencia que se quiere reparar.
2. **¿Está en una cantidad que lleva a las plántulas o las plantas?** En parte. La cantidad que baja en las tres es la de intentos sobre hierba. Pero la conducta ganadora cuando hay algo útil al alcance no cambia de forma consistente: con un candidato a coger hierba que no es el mejor, `explorar` (de cualquier tipo) gana en 20,0 → 25,7, 22,6 → 19,9 y 19,6 → 19,4 ‰ latidos (sube en 31, baja en 32 y 33). La frontera (16–22 ‰) y la prueba (≈ 3 ‰) de `b209a47` ocupan casi exactamente el sitio del vecino más nuevo de `7e52808` (19–22 ‰): sustituyen a la exploración que había, no la añaden frente a lo útil. Lo que sí crece algo en las tres es el total de latidos en que el candidato a coger hierba pierde (59,9 → 72,3, 53,3 → 55,5 y 54,2 → 61,6 ‰), repartido entre `huir`, `alimentarse`, `sobresalto` y `explorar`, sin una conducta que lo explique. Con lo útil al alcance (Objetos), las conductas ganadoras tienen el mismo orden y pesos parecidos en las dos versiones. La mesa: el candidato a ponerla aparece en menos latidos de los que podría en las tres semillas (69,7 → 55,2, 69,9 → 57,9 y 37,5 → 31,8 %), pero `place_table` no baja en las tres (81,0 → 81,8, 84,0 → 82,2 y 83,0 → 82,0 % de vidas) y quien gana cuando el candidato pierde es sobre todo `huir`. **No se cumple** la parte de la conducta ganadora.
3. **¿Admite una corrección general que no apague la frontera?** **No con lo medido.** La corrección prevista (forrajeo: aprovechar lo útil al alcance antes de viajar a la frontera) actuaría sobre `explorar · MOVER` frente a lo útil, y esa cantidad no aumenta de `7e52808` a `b209a47` en dos de las tres semillas. Lo que baja no tiene una conducta concreta a la que corregir.

**Veredicto: diagnóstico sin mecanismo claro** (falla el punto 1 en el resultado —retoños y `collect_sapling` no van en el mismo sentido en las tres semillas— y fallan el 2, en la conducta ganadora, y el 3). Siguiendo el encargo, no se diseña ni se valida nada.

**Límites.** 50 000 pasos por semilla (unas 170 vidas): los IC por semilla de las cantidades intermedias son anchos (por ejemplo, intentos sobre hierba en la 32: −5,1 ‰ con un IC que incluye el 0). El coste de B1 en plántulas (−3,9 pp con 2399 pares) es menor que la dispersión de una semilla aquí. No medido: si con más pasos por semilla las cantidades intermedias se separan del 0, ni el tramo de la vida en que se concentra la diferencia de retoños.

## Lo que no cambia

- `ida/` idéntico a `main` (`f4e3318`). Sin Componentes, piezas propias ni parámetros nuevos (D18): 0 → 0.
- Auditoría de generalidad (D20): el paso no toca la base.
- Herramienta: `herramientas/diagnostico_coste_crafter.py` (traída de `diag/atribucion-fase` y ampliada con `reparacion`, la semilla 33 y el bootstrap por vidas), con `tests/test_diagnostico_reparacion_4c.py`.
