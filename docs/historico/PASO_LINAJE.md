# Paso del linaje: la memoria de una vida llega al legado y el legado transmite

Encargo del 7/12/2026, autorizado por el autor. Rama `conducta/linaje` desde `main` (`87fa485`). Diagnóstico de partida:
[`DIAG_HERENCIA_MINIGRID.md`](DIAG_HERENCIA_MINIGRID.md) (`60c803d`). Criterio fijado antes de medir en
[`HOJA_DE_RUTA.md`](../HOJA_DE_RUTA.md) (`1e33936`).

## 1. Qué fallaba

En los linajes de MiniGrid de la preparación de G5, el legado final no llevaba ninguna proposición (diagnóstico, §4):
(i) la muerte por lava no se atribuía a nada (el mundo da `causa=None` y Amenaza no está montada), así que el atajo del
trauma no se disparaba; (ii) lo no letal no llega a demostrarse en una vida y solo se heredaba lo demostrado; (iii) la
última acción de una vida que acaba en la meta no se aprendía, y NUTRITIVO solo se confirmaba con COMER.

## 2. Diseño, por partes

Ninguna parte añade Componentes, estrategias ni piezas propias de mundo. Todo está en la base (`ida/core`,
`ida/nucleo/memoria`), con el permiso del encargo, y no nombra ningún mundo.

### L3 · La meta se aprende (`a82f31e`)

- `Organismo._aprender_del_final`: cuando la vida termina con el mundo (`terminado()`: meta, objetivo o tiempo), la última
  acción se aprende como las demás (`Memoria.aprender`, sin `mortal`). Del fin en sí no se aprende nada: el tiempo agotado
  solo deja el efecto normal de la acción. Como en la muerte, solo aprende la memoria; los Componentes de la fase «efecto»
  aprenden en el latido siguiente, que no llega.
- `actuador.sobre_que`: la clase de la cosa sobre la que se actúa, con lo percibido al decidir. Si el objetivo es una
  cosa, su clase; si es un lugar, la de la cosa percibida en ese sitio (`Cuerpo.ubicacion_de`); un lugar sin nada encima no
  es una cosa, y nunca el sitio donde ya se estaba. Va en la carga de la `Accion` (`sobre`).
- `Proposiciones.aprender(..., sacia, sobre)`: con cualquier verbo que no sea COMER, si bajó una necesidad que sacia lo
  nutritivo (`Organismo._sacia`: alguna constante de una necesidad del Perfil con `rasgo` «nutritivo» subió), se confirma
  `sobre` NUTRITIVO, con la misma confirmación que COMER. Es el principio de la frustración del paso 3: la prueba es la
  bajada de la necesidad. COMER sigue como antes.
- Nota: en Crafter las constantes de esas necesidades («comida», «agua») no van en el `delta` del efecto (va
  «alimentacion»), así que la vía nueva no se dispara allí; la equivalencia sale idéntica.

### L1 · El daño se atribuye por contigüidad (`efeafe3`)

- `Organismo._contiguidad`: el daño del latido inmediato a una acción que nadie ha atribuido (sin causa del mundo y sin
  reparto de Amenaza en `onda.notas`) se atribuye a `sobre`. Biología: aprendizaje por contigüidad de un solo ensayo ante
  lo grave (aversión condicionada; Garcia y Koelling, 1966). Si el daño es mortal, `Memoria.aprender` aplica el atajo del
  trauma que ya existía.
- No actúa: si Amenaza lo explica (su reparto lo bloquea; Kamin, 1969), si una necesidad agotada lo explica desde dentro
  (interocepción, `_necesidad_agotada`), o si esa clase ya se trató antes con ese verbo sin daño (inhibición latente; Lubow y
  Moore, 1959). Las dos últimas condiciones no estaban en el encargo; protegen a Crafter de culpar a lo familiar (p. ej. un
  árbol que se tala cuando un zombi no visto golpea) y no afectan a la lava, que no se ha tocado nunca antes de matar.
- `Proposicion.asegurar_confianza`: el atajo del trauma pone `c_exp` en 0,7, pero con la autoridad del manual en contra la
  confianza combinada quedaba en 0,6 (P02 invertido: (4 · 0,7 + 0,2) / 5) y lo que mató no quedaba demostrado. Ahora
  `c_exp` sube lo justo para que la combinada llegue a 0,7 (acotada a 1). Sin otra fuente, nada cambia.
- `_causa_de_muerte` (la etiqueta de la causa en el registro) no cambia.

### L2 · Herencia de lo no demostrado (iteración 1 `a9d66f3`, iteración 2 `c3dd894`)

- Lo demostrado se hereda como hoy (`confianza × 0,8`, 2 confirmaciones). Su entrada del legado lleva además su peso de
  linaje (`peso`), que solo usa el legado siguiente.
- Lo no demostrado con evidencia de la experiencia pasa en `legado["previos"]` (confianza y peso;
  `Proposicion.evidencia_linaje`) y entra en la hija como previo (`c_her`, `w_her`): una fuente más de la confianza, como
  la autoridad del manual: `(w_exp · c_exp + w_aut · c_aut + w_her · c_her) / (w_exp + w_aut + w_her)`. Sin previo, la fórmula
  es la de antes.
- La evidencia del legado no incluye la autoridad del manual (cada generación lo vuelve a leer): es la de los antepasados
  más la de esta vida (confirmaciones y refutaciones propias, cada una con `PESO_HERENCIA`).
- **Iteración 1 (la regla literal del encargo):** el previo se multiplicaba por `PESO_HERENCIA` en cada generación sin
  confirmación. **No cumplió la puerta en desarrollo**: LavaGapS7 sin manual, 5 muertes por lava en las generaciones 1–10
  y 5 en las 11–20 (§3). Con esa regla, una generación que evita la lava olvida el miedo hasta el umbral y la siguiente
  vuelve a morir: la frecuencia de muertes es constante por construcción, sea cual sea el factor.
- **Iteración 2:** el previo solo se atenúa en la generación que **tocó** la clase (actuó sobre ella: `Memoria.tocadas`,
  `clase` o `sobre` de sus acciones) sin confirmarla. La extinción necesita exposición: lo que se evita sin tocarlo no se
  extingue (Mowrer, 1947; Solomon y Wynne, 1954). Lo que se toca y nunca se confirma se atenúa hasta desaparecer. Es la
  lectura de «se atenúa en cada generación en que no se confirma» como «se pone a prueba y no se confirma»; se señala
  para la revisión.
- Biología: efecto Baldwin (lo aprendido de una vez por muchos guía a los siguientes); herencia del miedo condicionado a un
  olor en dos generaciones (Dias y Ressler, 2014).

**Constantes nuevas (D18.3).** Dueño: `Memoria` (`ida/nucleo/memoria/almacen.py`, con su razón escrita).

| Constante | Valor | Razón |
|---|---|---|
| `PESO_HERENCIA` | 0,5 | Lo heredado pesa menos que lo vivido: la mitad, el valor más simple por debajo de 1; también el factor de atenuación. No se ajustó midiendo |
| `PESO_MINIMO_HERENCIA` | 0,25 | `PESO_HERENCIA²`: una sola experiencia sobrevive dos generaciones que la tocan sin confirmarla |

**D18.4, antes y después.** Componentes y estrategias montados en Crafter: sin cambio. Piezas propias de Crafter: 2 → 2.
Piezas propias de MiniGrid: 0 → 0. Parámetros nuevos: las dos constantes de la tabla (ninguno del `Perfil` ni de un cuerpo).

## 3. Puerta funcional (desarrollo, semilla 31, G = 20)

`evaluar_minigrid.py --entorno E [--sin-manual | --manual-ablacion falso] --herencia --generaciones 20 --semilla 31
--plazo-logico 40`, 7/12/2026, 4 linajes en paralelo, **0 latidos cortados** en los 16 ficheros, `arbol_limpio: true`.
Datos y resumen por generación: `datos/evaluacion/minigrid/linaje/{l3,l1,l2_iter1,final}/` (`resumen.txt`, generado con
`herramientas/resumir_linajes.py`). D = demostrada (confianza); P = previo (confianza / peso); — = no está.

| Linaje | Medida | L3 (`a82f31e`) | L3+L1 (`efeafe3`) | L2 iter. 1 (`a9d66f3`) | **Final (`c3dd894`)** |
|---|---|---|---|---|---|
| FourRooms sin manual | éxitos 1–10 / 11–20 | 4 / 4 | 4 / 4 | 4 / 5 | 4 / 5 |
| | meta NUTRITIVO en el legado final | — | — | P 0,41 / 0,40 | **P 0,41 / 2,12** |
| DoorKey-8x8 sin manual | éxitos 1–10 / 11–20 | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 |
| | meta NUTRITIVO en el legado final | — | — | — | **P 0,41 / 0,50** |
| LavaGapS7 sin manual | muertes por lava 1–10 / 11–20 | 10 / 10 | 5 / 5 | 5 / 5 | **1 / 0** |
| | éxitos 1–10 / 11–20 | 0 / 0 | 5 / 5 | 5 / 5 | 9 / 10 |
| | lava PELIGROSO en el legado final | — | — | P 0,56 / 0,50 | **P 0,70 / 1,50** |
| LavaGapS7, P02 invertido | muertes por lava 1–10 / 11–20 | 10 / 10 | 10 / 10 | 10 / 10 | 10 / 10 |
| | lava PELIGROSO en el legado final | — | D 0,70 | D 0,70 | **D 0,70** |

**Veredicto (versión final): CUMPLE** las cuatro condiciones.

Por generación, versión final (de `final/resumen.txt`):
- LavaGapS7 sin manual: la generación 1 muere en la lava (5 pasos); la lava queda demostrada por el trauma. Las
  generaciones 2–20 llegan a la meta (15–19 pasos) y no la tocan: el previo de la lava se mantiene en 0,70 / 1,50 y
  `meta NUTRITIVO` crece de 0,50 a 9,50 de peso.
- FourRooms sin manual: meta en las generaciones 2, 6, 8, 10, 11, 12, 14, 16 y 19; el peso de `meta NUTRITIVO` crece con
  cada meta (0,50 → 4,25) y baja a 2,12 en la 20, que la tocó sin confirmarla.
- DoorKey-8x8 sin manual: meta solo en la generación 1 (371 pasos); el previo (0,41 / 0,50) llega intacto al final porque
  ninguna generación vuelve a tocar la meta.
- LavaGapS7 con P02 invertido: muere en las 20 generaciones. La lava queda demostrada en el legado de cada una, pero al
  nacer la herencia de lo demostrado (0,56 con 2 confirmaciones) frente al manual (0,2 con peso 1) da (3 · 0,56 + 0,2) / 4 =
  0,47 < 0,5 y la lava no se evita. **La puerta, tal como está escrita (el hecho falso refutado en el legado), se cumple;
  la conducta no cambia.** Hacer que el peso de linaje de lo demostrado cuente al nacer cambiaría «lo demostrado se hereda
  como hoy»; queda como decisión del autor.

## 4. Equivalencia

`herramientas/equivalencia.py` en cada versión (3000 latidos, semillas 31 y 32, 31h, invariancia). Logs:
`datos/evaluacion/linaje/equiv_*.log`.

| Versión | 31 | 32 | 31h | 31h legado | Invariancia (mínimo, archivos, Crafter, ajedrez, Snake) | Resultado |
|---|---|---|---|---|---|---|
| L3 (`a82f31e`) | idéntico | idéntico | idéntico | idéntico | OK | `EQUIVALENCIA: OK` |
| L3+L1 (`efeafe3`) | idéntico | idéntico | idéntico | idéntico | OK | `EQUIVALENCIA: OK` |
| Final (`c3dd894`) | idéntico | idéntico | **cambia** | **cambia** | OK | `EQUIVALENCIA: FALLA` |

Qué cambia en la final y por qué: solo la medición de Crafter **con herencia**. El legado lleva ahora `previos` (p. ej.
`agua NUTRITIVO` 0,494 / 1,0 y `vaca NUTRITIVO` 0,405 / 0,5 en la primera vida) y el `peso` de cada proposición demostrada;
con esos previos las vidas siguientes deciden distinto (14 → 12 vidas en 3000 latidos; causas de muerte creídas y reales,
atribución y constantes O22 cambian en consecuencia). Sin herencia (31 y 32) todo es idéntico. No se regenera la
referencia: el rebase, tras la fusión y con la autorización del autor. Como la invariancia de mínimo, archivos y ajedrez
sale OK, su benchmark no se mide (Δ = 0 por construcción).

## 5. Crafter, D17 de conducta por parte

Configuración: `evaluar_crafter.py --pasos 100000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`.
Las 18 vidas tienen 0 latidos cortados y `arbol_limpio: true`. Se midieron 4 en paralelo y terminaron el 7/12/2026.
Veredicto con `resumen_evaluacion.py --d17-conducta ... --alcance paso`. Los datos están en `datos/evaluacion/linaje/crafter/`.

| Parte | Frente a | Semillas | Episodios pareados | Score (nueva / ref) | Δ | IC 95 % pareado | Media por semilla (IC t) | Veredicto |
|---|---|---|---|---|---|---|---|---|
| L3 (`a82f31e`) | main (`87fa485`) | 107–109 | 1027 | 20,81 % / 20,81 % | 0,00 pp | [0,00, 0,00] | 0,00 pp [0,00, 0,00] | CUMPLE |
| L3+L1 (`efeafe3`) | L3 | 110–112 | 1032 | 20,14 % / 20,14 % | 0,00 pp | [0,00, 0,00] | 0,00 pp [0,00, 0,00] | CUMPLE |
| L2 (`c3dd894`) | L3+L1 | 31–33 | — | 22,01 / 22,48 / 20,80 en las dos | — | — | — | No se mide (firmas idénticas) |

Ningún logro cambia: b = c = 0 en los 22 logros de las dos puertas.

- **L3:** el Score por semilla es idéntico al de main (20,50; 20,82; 20,91). Las constantes O22 son también idénticas.
- **L3+L1:** el Score es idéntico. Dos constantes O22 se mueven sin que su IC excluya el 0:
  - `s3.demostradas`: 1,960 frente a 1,958, IC [0,000, 0,005];
  - `core.amplitud_agotada`: −0,001.

  La atribución por contigüidad cambia algunas proposiciones en Crafter, pero no la conducta medida.
- **L2:** los JSON de L3+L1 y de la versión final en 31–33 solo difieren en `commit`, `tiempo_segundos`, `ms_por_paso` y `ms_por_latido`. Sin herencia, L2 no altera Crafter, por lo que las semillas 113–115 no se usan.

## 6. MiniGrid, validación (57–58)

Comparación de la versión final (`c3dd894`) con `main` (`87fa485`):
- Configuración: `evaluar_minigrid.py --nivel N [--sin-manual] --episodios 200 --semilla S --plazo-logico 40`.
- 24 corridas, todas con 0 latidos cortados y `arbol_limpio: true`. Se midieron 4 en paralelo y terminaron el 7/12/2026.
- Veredicto con `resumen_minigrid.py pareada --referencia main57 main58 --nueva final57 final58`, por nivel y configuración.
- Los datos y las tablas `n{1,2,3}_{con,sin}.md` están en `datos/evaluacion/minigrid/linaje/validacion/`.

**Fase 1: ninguna tarea INFERIOR.** Las 15 tareas (4 + 7 + 4) dan lo mismo en las dos versiones, con manual y sin él: b = c = 0, Δ = 0,0 pp y veredicto NO INFERIOR. Basta el primer intento; la fase 2 no hace falta.

| Nivel | Con manual (éxitos de 400, las dos versiones) | Sin manual (éxitos de 400, las dos versiones) |
|---|---|---|
| 1 | Empty-5x5, 8x8 y 16x16: 400; FourRooms: 310 | Empty-5x5, 8x8 y 16x16: 400; FourRooms: 238 |
| 2 | DoorKey-5x5, 6x6 y 8x8, Unlock, UnlockPickup y KeyCorridorS3R1: 400; KeyCorridorS3R2: 140 | DoorKey-5x5: 260, 6x6: 350, 8x8: 359; Unlock: 174; UnlockPickup, KeyCorridorS3R1 y KeyCorridorS3R2: 0 |
| 3 | LavaGapS7, DistShift1 y DistShift2: 400; Dynamic-Obstacles-8x8: 381 | LavaGapS7, DistShift1 y DistShift2: 0; Dynamic-Obstacles-8x8: 381 |

En validación, cada episodio es una vida nueva sin herencia. Por eso:
- L3 aprende al final de la vida, y eso no influye en el episodio que acaba;
- L1 no cambia ninguna decisión en estas vidas;
- L2 solo actúa en el legado.

El efecto del paso está en los linajes (§3). En vidas sueltas no hay cambio que medir.

## 7. Auditoría de generalidad (D20)

- Ningún cambio nombra un mundo, una clase o un verbo de un mundo: `sobre_que` usa `lugar` y `Cuerpo.ubicacion_de`;
  `_sacia` usa las necesidades del Perfil y su `rasgo`; la contigüidad usa la carga de la `Accion`, las notas de la onda y
  la memoria; L2 es de la `Memoria`.
- Las constantes son de la `Memoria`, no de un mundo, y no se ajustaron midiendo (la iteración 2 cambia la regla, no un
  valor).
- La lava de MiniGrid es el caso que lo motiva; la herencia de Crafter cambia también (§4), en la dirección esperada
  (previos de `agua` y `vaca` NUTRITIVO).
