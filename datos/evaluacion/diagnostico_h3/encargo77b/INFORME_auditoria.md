# Auditoría del cuerpo: actos elegidos que no hacen nada

- **Fecha:** 25/12/2026, Windows, 1 proceso, plazo lógico 40, 0 latidos cortados en los cinco mundos.
- **Commit:** `acdb95b9` (`herramientas/auditoria_cuerpo.py`; `ida/` igual que `a6da3bb0`), árbol limpio.
- **Comando:** `python -m herramientas.auditoria_cuerpo` (pradera, KeyCorridorS3R2, UnlockPickup, DoorKey-8x8 y LavaGapS7;
  4 linajes × 40 vidas, semilla 42, núcleo v2 completo). Tablas por acto y ejemplos: `auditoria/INFORME.md` y los JSON.
- **Clasificación** (docstring de la herramienta): a) el motor no emite primitivas; b) las emite y no pueden funcionar
  (lo que cierra el paso o lo que hay delante no es la clase del acto, o postura: mano llena, mundo dormido); c) actúa
  sobre la cosa y el mundo no responde. No se usaron registros existentes: ninguno guarda el `Efecto` por acto.
- **Predicciones:** `083bd191`.

## Totales (veces elegido)

| Mundo | Elegidos | Ocurre | a | b | c |
| --- | ---: | ---: | ---: | ---: | ---: |
| pradera | 60 823 | 46 905 | 0 | 1 519 (868 con el mundo dormido) | 10 142 |
| KeyCorridorS3R2 | 19 136 | 10 345 | 0 | 1 515 | 7 252 |
| UnlockPickup | 13 674 | 9 790 | 0 | 449 | 3 423 |
| DoorKey-8x8 | 10 393 | 7 602 | 0 | 330 | 2 460 |
| LavaGapS7 | 1 609 | 1 564 | 0 | 42 | 3 |

(`esperar`, 2251 veces en la pradera, no pretende nada y no se clasifica; «fin», el episodio acabó a mitad del acto.)

## Actos con más del 20 % en a) o b)

Ninguno en a). En b):

| Mundo | Acto | Elegido | b | Ejemplo | Línea responsable |
| --- | --- | ---: | ---: | --- | --- |
| KeyCorridorS3R2 | `recorrer` | 2396 | 39,0 % | linaje 1, vida 1, latido 16: `[left, forward]` contra una pared | `repertorio.py:247` (`paso or self._al_azar(...)`) con `_al_azar` (`repertorio.py:173-181`), que elige una vecina al azar sin mirar si es libre |
| KeyCorridorS3R2 | `coger:bola` | 194 | 53,1 % | linaje 1, vida 1, latido 50: `[pickup]` con la bola delante y la llave en la mano | `repertorio.py:267-268` ofrece los actos de `MotorCuadricula.actos_sobre_cosa` (`motor.py:210`) sin mirar si la mano está llena; MiniGrid solo coge con la mano vacía |
| UnlockPickup | `coger:caja` | 222 | 45,0 % | linaje 1, vida 2, latido 61: `[pickup]` con la caja delante y la llave en la mano | la misma (`repertorio.py:267-268`) |
| pradera | `tocar:rio` | 35 | 28,6 % | linaje 2, vida 38, latido 890: `[move_left]` con el mundo dormido | `ida/core/latido.py:381`: el Core despierta con descanso ≥ 95 y energía ≥ 85, y la pradera solo despierta con la energía al máximo (`ida/mundos/pradera/entorno.py:877-878`); mientras tanto ningún acto mueve el cuerpo |
| pradera | `tocar:arbusto_sin_bayas` | 44 | 25,0 % | linaje 2, vida 13, latido 233: `[move_left]` con el mundo dormido | la misma (`latido.py:381` frente a `entorno.py:877-878`) |

Comprobado en cada ejemplo con lo registrado (primitivas, lo de delante, inventario y sueño del mundo antes del acto).
**No verificado:** que todos los b) de `recorrer` salgan de `_al_azar`. Lo deduzco del código: `_camino` solo devuelve
casillas de `libres`, que no incluye clases sin lugar como la pared; no lo he contado.

En la pradera, los dos actos marcados tienen pocas elecciones (35 y 44) y todos sus b) son con el mundo dormido (10 y 11).
El desfase de sueño afecta a todos los actos: 868 de los 1519 b) de la pradera son con el mundo dormido.

## Contra mis predicciones

- b) en `ir:<clase>` de MiniGrid entre el 15 y el 40 %: no; queda entre el 0,8 y el 11,3 %. El paso al azar pesa en
  `recorrer` (39 % en KeyCorridorS3R2; 11,3 % en DoorKey-8x8, 8,1 % en UnlockPickup, 5,8 % en LavaGapS7).
- b) en `coger:<clase>` con la mano llena por encima del 20 % en KeyCorridorS3R2 y UnlockPickup: sí (53,1 y 45,0 %).
- Ninguno en a): sí.
- Pradera sin nada por encima del 20 %: no; dos actos poco elegidos, por el desfase de sueño, que no preveía.

## Otros datos

- `soltar`, con el cambio del encargo 77: b) 4,9 % en KeyCorridorS3R2 (57 de 1155), 0 % en UnlockPickup y DoorKey-8x8.
  En la prueba previa vi un caso de soltar detrás sobre una puerta abierta; no he comprobado si son todos así.
- c) altos son los esperables: `comer`, `tocar`, `usar` y `coger` sobre puertas y llaves (100 %), y `dormir` sin sueño
  en la pradera (53,3 %).
- No se ha arreglado nada.
