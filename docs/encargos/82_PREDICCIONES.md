# Encargo 82 · Predicciones previas a la medición (actualizadas con el cambio 4)

**Fecha:** 26/12/2026 (escritas y subidas antes de medir)  
**Rama:** `nucleo/sueno`  
**Condiciones y commits:**
1. **Congelado:** etiqueta `congelado-2026-12-25` (`c77a6d26`).
2. **Cambios 1, 2 y 4 (sin cansancio del sueño):** commit `17a8045e` (aprender siempre el sueño al despertar + contar `dormir` para la novedad una vez al empezar + no despertar la mente en v2 si `obs.dormido` es True).
3. **Arreglo completo (cambios 1, 2, 3 y 4):** commit siguiente sobre `17a8045e` (añade solo el cansancio del sueño al despertar).

**Protocolo (encargo 82):** Pradera sin manual, `contrato=2`, 40 linajes × 50 vidas, cuentan las vidas 31–50, plazo lógico 40, 0 latidos cortados, semilla **7033**, mismos sorteos en las tres condiciones.

**Puertas fijadas antes de medir:**
- Cambios 1, 2 y 4: se quedan siempre (corrigen un error); si la pradera baja, se informa y se actualiza la cifra del hito 2.
- Cambio 3 (cansancio del sueño): se queda si, frente a los cambios 1, 2 y 4, la diferencia de medias no es peor que −100 pasos (el IC 95 % se informa, pero no decide).

## Predicciones

1. **Congelado (`congelado-2026-12-25`):**
   - Pasos medios (vidas 31–50): entre 850 y 950 pasos.
   - Linajes por debajo de 400 pasos: entre 8 y 12 de 40.
   - Porcentaje de latidos durmiendo: más alto que en las otras dos condiciones, porque `dormir` conserva siempre el empuje máximo de novedad al no pasar nunca por `contar`.

2. **Cambios 1, 2 y 4 (`17a8045e`) frente al congelado:**
   - **Latidos durmiendo:** bajarán respecto al congelado (esperado: −2 a −6 puntos porcentuales), al perder `dormir` la novedad permanente (también entre generaciones por F). El cambio 4 evita además que la mente despierte en falso mientras el cuerpo sigue dormido (con hambre crítica o al llegar a descanso ≥ 95 y energía ≥ 85), eliminando cierres/aperturas repetidos del sueño y aprendizaje de actos fantasma que el mundo ignoraba.
   - **Pasos medios:** efecto neutro o ligeramente positivo, entre −60 y +120 pasos respecto al congelado (en M9, sin el cambio 4, fue −20 [−290; +238] en 24 linajes × 30 vidas; quitar el aprendizaje de actos fantasma dormido debería reducir ruido pero no resolver por sí solo los linajes hundidos).
   - **Vidas al tope y linajes < 400:** similares al congelado (diferencia de ±3 linajes).

3. **Arreglo completo (cambios 1, 2, 3 y 4) frente a los cambios 1, 2 y 4 (`17a8045e`):**
   - **Pasos medios:** cambio pequeño, entre −40 y +60 pasos (cumplirá la puerta de ≥ −100 pasos). Cuando dormir alivia el cansancio/energía, su cuenta de cansancio vuelve a 0; solo frena sueños repetidos sin alivio ni cambio de firma. Con el cambio 4 ya activo, el sueño nunca se cierra a mitad con hambre crítica, así que el cansancio de dormir solo se dispara en sueños realmente inútiles.
   - **Latidos durmiendo:** igual o ligeramente inferior a `17a8045e` (entre 0 y −2 puntos porcentuales).
   - **Causas de muerte, vidas al tope y linajes < 400:** muy cercanos a `17a8045e`.

## Qué refutaría estas predicciones

- Que el porcentaje de latidos durmiendo no baje (o suba) en `17a8045e` frente al congelado.
- Que `17a8045e` empeore los pasos medios en más de 100 pasos frente al congelado (indicaría que la novedad permanente de dormir o los despertares en falso de la mente tenían un efecto beneficioso inesperado en la pradera).
- Que añadir el cambio 3 (cansancio del sueño) empeore la media en más de 100 pasos frente a `17a8045e`.
