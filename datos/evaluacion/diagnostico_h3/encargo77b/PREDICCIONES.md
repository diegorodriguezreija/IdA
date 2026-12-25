# Encargo 77 (segunda parte) · Predicciones antes de medir

- **Fecha:** 25/12/2026, antes de ejecutar ninguna de estas medidas.
- **Código:** `ida/` igual que `nucleo/v2-h2` `a6da3bb0` (rama `diagnostico/h3`, que lo trae por merge).
- **Autor:** el agente que implementa (Opus). Referencia: KeyCorridorS3R2 con el cambio, 81–100: 92,0 %; 1–20: 38,5 %.

## 1. KeyCorridorS4R3 (límite 480 pasos), semilla 42, 20 × 100

| Condición | Éxito 1–20 | Éxito 81–100 |
| --- | --- | --- |
| Núcleo completo | 12 % [5; 25] | 55 % [35; 75] |
| `--sin aprender` | 10 % [4; 20] | 10 % [4; 20] |
| Diferencia (completo − sin aprender) | +2 [−5; +10] | +45 [+25; +65] |

Eslabón que espero más bajo en el núcleo completo: «ve la llave» o «la coge» (encontrar la llave en una de 6 salas
cuesta más pasos que en S3R2), no los posteriores a abrir.

## 2. Auditoría del cuerpo (4 linajes × 40 vidas por mundo)

Predigo que pasarán del 20 % en a) o b):

- b) en MiniGrid: los pasos de `ir:<clase>` cuando no hay camino y el repertorio cae en un paso al azar contra una
  pared o una cosa (`Repertorio._al_azar`), entre el 15 % y el 40 % de las veces.
- b) en MiniGrid: `coger:<clase>` con la mano ocupada (MiniGrid no coge si ya lleva algo), por encima del 20 % en
  KeyCorridorS3R2 y UnlockPickup.
- a) en MiniGrid: ninguno por encima del 20 %.
- Pradera: ninguno por encima del 20 % en a) ni b); `comer:<clase>` sobre lo que no alimenta quedará en c).
