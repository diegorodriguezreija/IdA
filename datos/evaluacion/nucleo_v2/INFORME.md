# Encargo 68, parte A: el núcleo v2 vive en IdA

Rama `nucleo/v2` (commits `76c296c9`…`a205a161`); la pieza 0 también está en `nucleo/actos` (`0c3defbf`). Fecha: 23/12/2026. Todo lo medido se hizo con el código de `a205a161`.

## Puerta

| Punto | Resultado | Evidencia |
| --- | --- | --- |
| 1. Equivalencia con `"actual"` | **OK** a la primera: todas las vidas IDÉNTICO; minimo, archivos, crafter, ajedrez y snake OK | `herramientas/equivalencia.py` en Windows, con la máquina libre (OCUPADO.txt mío) |
| 2. `test_nucleo_v2.py` | **Verde**: 22 pasados y 1 saltado (MiniHack) en Windows; en WSL, con `test_minihack` y `test_contrato_adaptadores`, 66 pasados y 1 xfail | Las ocho comprobaciones: `test_la_suma_del_tribunal_es_q_mas_novedad_menos_cansancio`; `test_llegar_a_la_meta_sube…` y `test_morir_baja…`; `test_los_pesos_pasan_al_hijo_y_con_valores_no`; `test_con_aprender_apagado_no_cambia_ningun_peso`; `test_sin_necesidad_de_cansancio_hay_esfuerzo_y_en_la_pradera_no`; `test_un_acto_sin_efecto_repetido_pierde_fuerza_y_la_recupera`; `test_misma_semilla_misma_vida*` (pasillo, MiniGrid y MiniHack); `test_el_nucleo_v2_solo_usa_el_contrato_del_mundo` y `test_las_piezas_de_v2_no_leen_la_observacion_ni_importan_mundos` |
| 3. Suite, ruff, mypy, pureza y trinquete | **OK**: 2632 pasados, 20 saltados y 1 xfail; ruff «All checks passed!»; mypy «no issues found in 221 source files»; `test_pureza.py` y `test_trinquete_mundos.py` sin cambios frente a `origin/main` | Ver la nota sobre tests |
| 4. Latidos cortados | **0** en las 720 vidas medidas | Campo `cortados` de `medida/*.jsonl` |

**Nota sobre tests.** La primera suite dio 3 fallos que no tienen que ver con la conducta. Los arreglé así (commit `a205a161`):

- **`test_laboratorio`** espera 79 elementos en el mapa. Con los seis de D23 son 85: actualicé la cifra, como en pasos anteriores (G2, fase 2).
- **`test_t5b`** comprueba citas a líneas del código. Las moví a las líneas nuevas en el test, en `lab/biologia.js` y en la tabla de `DISENO_OBSERVABILIDAD.md`: `latido.py` 292→291, 374→381, 389→396 y 383-386→390-393; `mundo.py` 229→238. El texto citado es el mismo y la aserción no cambia.

Que lo revise el autor: el encargo pide parar si una regla choca con un test. Yo lo traté como mantenimiento, no como choque.

## Medida informativa (sin puerta)

Guion `tmp/e68/medida.py`, fuera del repositorio. Arquetipo equilibrado (0,5 en los cuatro rasgos; umbral de miedo 0,6). Tope de 20 × `max_pasos` latidos.

- La vida g del linaje l usa `Azar(33).derivar(10000*l + g)`.
- El legado pasa de una vida a la siguiente con `Memoria.heredar(legado, tasa_herencia)`.
- `contrato=2`, sin manual, `ops_por_ms = 40`.
- Se cuenta como éxito la causa `meta` u `objetivo`.
- Datos: `medida/*.jsonl`, una línea por vida.

| Tarea | 1–10 | 11–20 | 21–40 | **41–60** | 41–60 por linaje | Predicción |
| --- | --- | --- | --- | --- | --- | --- |
| MiniGrid-UnlockPickup-v0 | 10,0 % | 20,0 % | 62,5 % | **80,0 %** (64/80) | 20, 16, 9 y 19 de 20 | ≥ 60 %: se cumple |
| MiniGrid-DoorKey-8x8-v0 | 100 % | 100 % | 100 % | **100 %** (80/80) | 20/20 en los cuatro | ≥ 90 %: se cumple |
| MiniHack-KeyRoom-S5-v0 | 92,5 % | 95,0 % | 97,5 % | **96,2 %** (77/80) | 19, 20, 19 y 19 de 20 | ≥ 85 %: se cumple |

- Todos los fracasos de las vidas 41–60 son por `tiempo`: 16 en UnlockPickup y 3 en KeyRoom. Ninguno es por muerte.
- En UnlockPickup el linaje 3 queda en 9/20. Sus decenas van 0, 0, 2, 2, 3 y 6: sigue subiendo en la última.
- El linaje 1 repite, decena a decena, la vida de desarrollo con la misma semilla.
- Solo se usó la semilla 33, la de desarrollo: no hay semillas de validación (regla 16).

## Auditoría de generalidad (D20) y sobriedad (D18)

**Qué hay en la base y qué no**
- Las piezas de la base no nombran ningún mundo y no leen la Observación ni atributos del mundo; lo comprueba la expresión regular del test. Son `ValorActos`, `TribunalV2`, los valoradores de S1, S2 y S3, el montaje y los interruptores de `Perfil`.
- El Repertorio es del cuerpo cuadrícula (`ida/cuerpos/cuadricula/core/sentir/repertorio.py`). Ofrece los verbos de `ctx.verbos` y los actos que el Motor declara sobre una cosa.
- Abrir y golpear viven en `ida/mundos/minihack/`.

**Constantes y rasgos**
- Las constantes son las mismas en los tres mundos y no se afinaron para ninguno.
- La señal es la bajada del impulso homeostático: la suma de los déficits del `Perfil`.
- El esfuerzo solo se cobra si ninguna necesidad declarada usa el cansancio.
- El rasgo que modula es la **apertura**, a través de la novedad: `CURIOSIDAD × apertura / √(1 + veces)`, en `ida/s2/reaccionar/valor_llevado.py:22`.

**Recuento (D18)**
- **Componentes del mapa:** 79 antes, 85 después: Repertorio, ValorActos, ValorPresente, ValorLlevado, ValorPlan y TribunalV2.
- **Piezas propias de mundo:** sin cambios (el trinquete pasa). MiniHack gana las primitivas `open_*` y `kick_*` y el verbo USAR con acto, no piezas.
- **Parámetros nuevos:** doce.
  - `ALFA`, `GAMMA`, `LAMBDA`, `TOPE`, `TRAZA_MINIMA`, `ESFUERZO_MOVER`, `ESFUERZO_OTRO` y `OLVIDO_CANSANCIO`, en `ida/core/memoria/valor_actos.py:113-120`.
  - `CURIOSIDAD` y `CANSANCIO`, en `ValorLlevado`.
  - `RECORRER_NUEVO`, en el Repertorio.
  - `TEMPERATURA`, en `ida/core/actuar/tribunal_v2.py:26`.
- **Campos nuevos en `Perfil`:** dos, `nucleo` y `nucleo_sin`.
- Con `"actual"` nada cambia (punto 1 de la puerta).

## Dudas y decisiones anotadas (lo más simple, según el encargo)

1. En `herramientas/mapa_componentes.py` añadí el paso `"V2"` a `PASOS` para poder declarar las entradas nuevas.
2. **Cansancio.** Vuelve a 0 cuando el acto cambia la firma, como en el prototipo. Los demás actos olvidan × 0,9 por latido.
3. **Contexto de la novedad.** Se cuenta con los rasgos `junto:` y `llevo:`; el prototipo incluía además `bajo:` y el sesgo.
4. **Esfuerzo.** Se cobra por `max(1, primitivas ejecutadas)`.
5. **Orden.** Se aprende antes de valorar en el mismo latido; el prototipo elegía antes de actualizar.
6. **Dopamina.** En v2, el `rpe` de la memoria del Core no va a la dopamina (`latido.py:290`); va el error TD de ValorActos, sin escalar.
7. **Montaje.** Con v2, del registro del mundo solo se montan sus sensores (`CORE.Sentir`). Con v2 hay que crear los sistemas con `crear_sistemas(perfil)`; si no, el montaje da error (`montaje.py:124`). Es un aviso para el arnés del encargo 67.
8. **Ablación.** `"plan"` se acepta pero aún no hace nada: `ValorPlan` vale 0 en todos los actos.
9. **Juicio de USAR.** USAR con un acto dirigido (abrir, golpear) se juzga `NO_EJECUTADA` en el juicio actual. No afecta a v2, que aprende de la firma y del impulso.
10. **Arquetipo de la medida.** El encargo no lo fija: elegí el equilibrado.
