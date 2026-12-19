# La pradera: piloto de `main` parado y diagnóstico de las 30 vidas

- **Fecha:** 19/12/2026
- **Rama y base:** `mundo/pradera`, sobre `main` `371c77ec` (sin fusionar `main`)
- **Configuración:** `lobos=3`, `reposicion=60`, `longitud=3000`, semillas `31–33`, 10 vidas por semilla (`sem_vida = s * 1000 + v`, 30 vidas por agente), plazo lógico `40`, **0 latidos cortados** (`guillotinas = 0`), sin manual, un solo proceso.
- **Comando:** `python datos/evaluacion/pradera/piloto/diagnostico_piloto.py` (desde la raíz del worktree, con `PYTHONPATH=<worktree>`).
- **Datos brutos:** [`diagnostico_30vidas.json`](diagnostico_30vidas.json). Scripts: [`diagnostico_piloto.py`](diagnostico_piloto.py), [`piloto_pradera.py`](piloto_pradera.py), [`suelo_aleatorio.py`](suelo_aleatorio.py).

## Cómo presenta el adaptador el río (Parte A.3a)

En [`ida/mundos/pradera/adaptador.py`](../../../../ida/mundos/pradera/adaptador.py) (líneas 214–216, 226–233, 242 y 252), cada casilla de `rio` dentro de la ventana se entrega a IdA como **entidad** en `Observacion.entidades` (`Entidad(id=f"rio_{fx}_{fy}", clase="rio", rasgos={"proximidad": ..., "agente": 0.0}, datos={"pos": (fx, fy)})`) y también como terreno de fondo en `Observacion.cuerpo["casillas"]` (`{pos_marco: "rio"}`). El `vado` solo va en `cuerpo["casillas"]` (y como lugar `"suelo"` si es contiguo). En las 19/30 vidas de `main` en que entró agua en la ventana, el río apareció en `Observacion.entidades` en 19/19, y como candidato en `onda.acc("Accion")` en 4/30.

## Tabla comparativa (30 vidas por agente, semillas 31–33)

| Medida | `main` (`371c77ec`) | Aleatorio | Buscador guionizado |
|---|---|---|---|
| Duración de vida, media / mediana (pasos) | 231,0 / **269,0** | 255,0 / **294,0** | 1064,6 / **730,0** |
| Guillotinas (latidos cortados) | 0 | 0 | 0 |
| Distancia al agua al nacer, media / mediana | 14,6 / 14,0 | 14,6 / 14,0 | 14,6 / 14,0 |
| Desplazamiento máximo, media / mediana | 46,1 / 45,0 | 14,3 / 14,0 | 43,1 / 39,0 |
| Casillas distintas visitadas, media / mediana | 67,4 / 67,5 | 51,1 / 55,0 | 170,9 / 153,0 |
| **Agua:** entró en ventana (`rio` o `vado`) | 19 / 30 (med. paso 14,0) | 7 / 30 (med. paso 61,0) | 28 / 30 (med. paso 18,5) |
| **Agua:** `rio` en `Observacion.entidades` | 19 / 30 | 7 / 30 | 28 / 30 |
| **Agua:** `rio` candidato en `onda.acc("Accion")` | 4 / 30 | — | — |
| **Agua:** llegó a casilla junto al río | 17 / 30 | 5 / 30 | 27 / 30 |
| **Agua:** bebió ≥ 1 vez (med. paso / vista→trago) | 3 / 30 (91 / 20) | 5 / 30 (215 / 167) | 27 / 30 (38 / 8) |
| **De cara al río:** moverse / interactuar / dormir / noop (%) | 19,4 / 14,7 / 0,5 / 65,4 (n=217) | 57,4 / 17,0 / 11,7 / 13,8 (n=94) | 66,6 / 32,7 / 0,4 / 0,3 (n=4059) |
| **Bayas:** entró `arbusto_con_bayas` en ventana | 20 / 30 (med. paso 13,5) | 15 / 30 (med. paso 21,0) | 30 / 30 (med. paso 19,0) |
| **Bayas:** en `Observacion.entidades` | 20 / 30 | 15 / 30 | 30 / 30 |
| **Bayas:** candidato en `onda.acc("Accion")` | 2 / 30 | — | — |
| **Bayas:** llegó a casilla junto a arbusto con bayas | 17 / 30 | 10 / 30 | 29 / 30 |
| **Bayas:** comió ≥ 1 vez (med. paso / vista→baya) | 2 / 30 (140,0 / 86,5) | 4 / 30 (173,5 / 84,0) | 28 / 30 (73,5 / 50,0) |
| **De cara a bayas:** moverse / interactuar / dormir / noop (%) | 24,5 / 30,6 / 1,0 / 43,9 (n=98) | 58,4 / 9,0 / 20,2 / 12,4 (n=89) | 51,0 / 48,4 / 0,6 / 0,0 (n=1716) |
| **Acciones toda la vida:** moverse / interactuar / dormir / noop (%) | 34,9 / 0,9 / 2,2 / 62,0 (n=6931) | 55,5 / 15,0 / 15,5 / 14,1 (n=7650) | 70,7 / 6,8 / 0,4 / 22,1 (n=31939) |
| **Causas de muerte** (sobre 30 vidas) | sed 21, lobo 8, hambre 1 | sed 19, lobo 8, hambre 3 | lobo 16, hambre 5, sed 4, viva (3000) 5 |

## Veredicto del buscador guionizado (Parte B)

- **Criterio fijado antes:** mediana de vida ≥ 600 pasos.
- **Resultado:** mediana de vida **730,0 pasos** (media 1064,6 pasos; 5/30 vidas llegan al límite de 3 000 pasos) → **el mundo es JUSTO**.
- **Primer recurso:** mediana del paso del primer trago **38** (27/30 bebieron); mediana del paso de la primera baya **73,5** (28/30 comieron).
- **Causas de muerte:** muere sobre todo por **lobos** (16/30 vidas, 64,0 % de las 25 muertes; el buscador no huye de los lobos), seguido de hambre (5), sed (4) y 5 vivas al límite.

## Tres vidas de `main` (`371c77ec`)

- **Vida más larga (`sem_vida=31008`, 589 pasos, muerte por `sed`):** nació a distancia 10 del agua, vio bayas en el paso 25 y el río en el paso 28, bebió por primera vez en el paso 91 (14 tragos) y comió en el paso 192 (17 bayas); visitó 143 casillas distintas (desplazamiento máximo 68), con 246 `noop`, 241 `moverse`, 71 `dormir` y 31 `interactuar`.
- **Muerta de sed sin haber visto nunca el río (`sem_vida=31002`, 269 pasos, 1 de 8 casos):** nació a distancia 10 del agua, recorrió 64 casillas distintas (desplazamiento máximo 44) sin que entraran en su ventana ni río ni bayas; ejecutó 188 `noop`, 80 `moverse`, 1 `dormir` y 0 `interactuar` hasta morir de sed en el paso 269.
- **Vio el río y no bebió (`sem_vida=31001`, 269 pasos, 1 de 16 casos; 10 llegaron junto al río y murieron de sed):** nació a distancia 16 del agua, vio el río en el paso 25 (presente en `Observacion.entidades`, nunca como candidato en `onda.acc("Accion")`) y estuvo 12 pasos de cara al río eligiendo `noop` (10) y `moverse` (2); en total ejecutó 188 `noop`, 80 `moverse`, 1 `dormir` y 0 `interactuar`, visitando 78 casillas (desplazamiento máximo 70).
