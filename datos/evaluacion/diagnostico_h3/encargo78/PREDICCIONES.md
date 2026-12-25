# Encargo 78 · Predicciones antes de medir

- **Fecha:** 25/12/2026, antes de ejecutar ninguna medida con el cambio.
- **Cambio:** `nucleo/v2-h2` `e15c8c2c` (el paso al azar descarta las vecinas que el cuerpo sabe intransitables).
- **Antes:** `a6da3bb0`. KeyCorridorS4R3: `encargo77b/s4r3_completo` (81–100: 54,5 %; no ven la llave 93/400).
  KeyCorridorS3R2: `encargo77/s3r2_despues` (81–100: 92,0 %). `recorrer` en KeyCorridorS3R2: b) 39,0 %
  (`encargo77b/auditoria`). Room-Monster-15x15: se mide antes y después en WSL.
- **Autor:** el agente que implementa (Opus). A2: S4R3 62 [55; 69]; Room-Monster ±3.

| Medida (vidas 81–100) | Antes | Predicción después (IC 80 % subjetivo) |
| --- | ---: | --- |
| KeyCorridorS4R3, éxito | 54,5 % | 58 % [52; 64]; diferencia +4 [−2; +10] |
| KeyCorridorS4R3, vidas que no ven la llave | 93/400 | 80 [60; 95] |
| KeyCorridorS3R2, éxito | 92,0 % | 92 % [89; 95] |
| KeyCorridorS3R2, `recorrer` en b) (auditoría 4 × 40) | 39,0 % | menos del 10 % |
| Room-Monster-15x15, éxito, diferencia | — | 0 [−4; +4] |

Riesgo que espero ver: en MiniHack la mayor parte del terreno no transitable es pared vista, así que el cambio también
actúa allí; no espero que cambie el éxito porque el paso al azar pesa poco en una sala abierta.
