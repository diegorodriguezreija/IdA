# Foto de partida del mapa de cobertura · Predicciones antes de medir

**Fecha:** 26/12/2026. **Quién:** Claude Code (Opus 5.5), por encargo de Diego, tras cerrar la medida del 84 (que cumplió su regla; `medicion/sueno-ineludible`, `ad115c0a`). Comparte modelo con A1, A2 y Opus.

**Es una foto: no decide nada.** Sirve de punto de partida para el mapa de cobertura.

## Protocolo

- Código: `origin/nucleo/sueno-ineludible` (`17714b5a`), sin cambios en `ida/`. Medidor del 81 sin cambios (`herramientas/mapa/`, traído de `origin/medicion/mapa-cobertura`).
- Mundos, por este orden: Snake (`simulado=1`), `minimo`, pradera y Crafter. Ajedrez no: espera al 85.
- Condiciones del medidor: `v2`, `v2_sin_aprender`, `azar` y `anterior_sin_herencia`, más `techo` en Snake, `minimo` y pradera (Crafter no tiene jugador guionizado). Todas sin manual.
- 20 linajes × 40 vidas; cuentan las 21-40, y la vida 1 se informa aparte. **Semilla 7044** (asignada por Diego). Mismos sorteos en todas las condiciones (`Azar(7044).derivar(10000 * linaje + vida)`).
- Tope de 1000 latidos, salvo en la pradera: su tope es de 3000 pasos del mundo, que se da con `--tope-latidos 60000` (20 latidos por paso, como en `sueno_82/medir_82.py`). En el techo de la pradera, cada latido es un paso, y el mundo termina igualmente en 3000.
- Plazo lógico 40, 0 latidos cortados y 2 procesos como mucho (dos condiciones a la vez, cada una en su carpeta de salida).
- Si algo falla o aparece un latido cortado, se para ese mundo, se anota y se sigue con el siguiente.

## Ayudas que hay que declarar

- **Snake oculta las casillas mortales mientras quede otra** (`ida/mundos/snake/adaptador.py:235-251`): pared y cuerpo solo se ofrecen si no queda ninguna casilla segura. Además entrega `peligro` calculado por relleno por inundación (`espacio_libre`) y `nutritivo` según si la casilla acerca a la comida, y declara `rasgos_declarados=("peligro", "nutritivo")` (L103). Estas ayudas llegan a la v2, a la IdA anterior y al azar.
- `minimo` declara `rasgos_declarados=("peligro", "nutritivo", "recurso", "novedad")` (`ida/mundos/minimo/adaptador.py:64`) y los entrega calculados. Llegan a todas las condiciones.
- Pradera y Crafter: `rasgos_declarados=()` (`ida/mundos/pradera/perfil.py:30`, `ida/mundos/crafter/adaptador.py:228`).
- **Ayudas que recibe solo la IdA anterior** (`nucleo="actual"`): monta las estrategias y los Componentes del registro del mundo, que la v2 no monta (`ida/core/montaje.py:91-95`: de ese registro, la v2 solo toma los sensores de `CORE.Sentir`). En concreto:
  - `minimo`: la estrategia `Defensa` en S1 (`ida/mundos/minimo/adaptador.py:216-217`).
  - Pradera: los opcionales generales `Apetencia` y `Amenaza` (`ida/mundos/pradera/adaptador.py:289-294`).
  - Crafter: `Recinto` en `S1.Interpretar` (refugio local por BFS), la estrategia `SalirDelRecinto` en S1, y los opcionales `Apetencia`, `Amenaza`, `Afrontar` y `Proteger` (`ida/mundos/crafter/adaptador.py:493-501`).
  - Snake: ninguna propia.
- Techo: jugadores guionizados del 81 (`herramientas/mapa/techos.py`), que conocen todo el mundo. Son solo una vara de medir.

## Predicciones (vidas 21-40, métrica principal del medidor)

| Mundo | Métrica | v2 | v2 sin aprender | Azar | Anterior sin herencia | Techo |
| --- | --- | --- | --- | --- | --- | --- |
| Snake | Puntos por vida | 1-5 | 0,1-1,5 | 0,05-0,5 | 2-30 (confianza baja) | 50-70 |
| `minimo` | Latidos | 70-110 | 60-95 | 55-85 | 80-250 (confianza baja) | 1000 (tope) |
| Pradera | Pasos | 800-1150 | 300-650 | 150-450 | 380-520 | 2900-3000 |
| Crafter | Latidos | 165-205 | 150-210 | 140-210 | 150-400 (confianza baja) | sin techo |
| Crafter | Score de las vidas 21-40 | 0,5-1,1 % | 0,5-2,0 % | 0,8-1,8 % | 0,5-3,0 % | — |

Otras predicciones:

- **F1.** La v2 supera a su azar en Snake, `minimo` y pradera, y no lo supera en el Score de Crafter.
- **F2.** La v2 supera a la v2 sin aprender en la pradera y en Snake; en `minimo`, la diferencia es menor de 15 latidos.
- **F3.** Con la definición de competente de Diego (límite inferior del IC al menos a un tercio del camino entre el mejor control, azar o sin aprender, y el techo), la v2 no es competente en ninguno de los tres mundos con techo.
- **F4.** Vida 1: en Snake, `minimo` y pradera, la v2 queda dentro del ±30 % de su cifra de las vidas 21-40.
- **F5.** 0 latidos cortados en todos los mundos.
