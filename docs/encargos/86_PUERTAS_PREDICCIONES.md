# Encargo 86, «si sobra noche» · Diagnóstico de las puertas: predicciones antes de medir

**Fecha:** 27/12/2026. **Quién:** Claude Code (Opus 5.5). Escritas y subidas antes de lanzar el diagnóstico.

**Pregunta (quinto hallazgo de la auditoría externa, `../wt-pro/auditoria/INFORME.md`, F5.1):** en KeyCorridorS3R2, ¿cuántas veces por vida vuelve a cerrar IdA una puerta que ya había abierto, y pasa más en las vidas que fracasan? La auditoría contó 39 cierres en 18 vidas (2,2 por vida; semilla 7050, 6 linajes × 3 vidas, aproximadamente).

**Es un diagnóstico:** no se arregla nada.

## Protocolo

- Código: el de la rama `nucleo/arreglos-86` con todos los arreglos (`wt-86-todo`, `c8babd34`). En KeyCorridorS3R2 es idéntico acto a acto a `nucleo/sueno-ineludible` (prueba de identidad del 86).
- Guion: `datos/evaluacion/arreglos_86/medir_puertas_86.py`. Camino del arnés (`crear_mundo` con `contrato=2` y sin manual, `preparar_perfil(nucleo="v2")`, la vida de `_ejecutar_vida_real`), con un `al_latir` que compara las puertas abiertas antes y después de cada latido.
- 20 linajes × 40 vidas, semilla 7061, plazo lógico 40, 2 procesos, 0 latidos cortados.
- **Cierre:** una puerta abierta antes del latido y cerrada después. En MiniGrid solo el agente cierra puertas. Se cuenta aparte si ese latido llevaba el acto `usar:puerta`.
- Comparación: cierres por vida en las vidas que fracasan frente a las que tienen éxito, todas las vidas y también solo las vidas 21-40. Medias con IC 95 % t sobre las vidas, y dentro de cada linaje que tenga de las dos.

## Predicciones

| # | Predicción |
| --- | --- |
| D1 | Cierres por vida, todas las vidas: entre 1 y 4 |
| D2 | Al menos el 90 % de los cierres ocurre en un latido con `usar:puerta` |
| D3 | Las vidas que fracasan cierran más por vida que las que tienen éxito, con el IC de la diferencia por encima de 0 |
| D4 | Al menos la mitad de las vidas cierra alguna puerta |
| D5 | Éxito en las vidas 21-40: entre el 75 % y el 98 % |
