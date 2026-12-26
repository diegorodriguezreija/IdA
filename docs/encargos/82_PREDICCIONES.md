# Encargo 82 · Predicciones previas a la medición

**Fecha:** 26/12/2026 (escritas y subidas antes de medir)  
**Rama:** `nucleo/sueno`  
**Protocolo (encargo 82):** Pradera sin manual, `contrato=2`, 40 linajes × 50 vidas, cuentan las vidas 31–50, plazo lógico 40, 0 latidos cortados, semilla **7033**, mismos sorteos en las tres condiciones.

---

## Versión 1 (26/12/2026, antes del cambio 4 · commit `fbddcfad`)

**Condiciones y commits originales:**
1. **Congelado:** etiqueta `congelado-2026-12-25` (`c77a6d26`).
2. **Arreglo sin cansancio (cambios 1 y 2):** commit `8b5cc893` (aprender siempre el sueño al despertar + contar `dormir` para la novedad una vez al empezar).
3. **Arreglo completo (cambios 1, 2 y 3):** commit `01eb775c` (añade cansancio del sueño al despertar).

### Predicciones (v1)

1. **Congelado (`congelado-2026-12-25`):**
   - Pasos medios (vidas 31–50): entre 850 y 950 pasos.
   - Linajes por debajo de 400 pasos: entre 8 y 12 de 40.
   - Porcentaje de latidos durmiendo: más alto que en las otras dos condiciones, porque `dormir` conserva siempre el empuje máximo de novedad al no pasar nunca por `contar`.

2. **Arreglo sin cansancio (cambios 1 y 2) frente al congelado:**
   - **Latidos durmiendo:** bajarán respecto al congelado (esperado: −2 a −6 puntos porcentuales), al perder `dormir` la novedad permanente (también entre generaciones por F) y al aprenderse los sueños cuando el Core despierta y actúa en el mismo latido.
   - **Pasos medios:** efecto pequeño o neutro, entre −80 y +80 pasos respecto al congelado (en línea con M9: −20 [−290; +238] en 24 linajes × 30 vidas).
   - **Vidas al tope y linajes < 400:** similares al congelado (diferencia de ±3 linajes).

3. **Arreglo completo (cambios 1, 2 y 3) frente al arreglo sin cansancio:**
   - **Pasos medios:** cambio pequeño, entre −40 y +60 pasos (cumplirá la puerta de ≥ −100 pasos). Cuando dormir alivia el cansancio/energía, su cuenta de cansancio vuelve a 0; solo frena sueños repetidos sin alivio ni cambio de firma.
   - **Latidos durmiendo:** igual o ligeramente inferior al arreglo sin cansancio (entre 0 y −2 puntos porcentuales).
   - **Causas de muerte, vidas al tope y linajes < 400:** muy cercanos al arreglo sin cansancio.

### Qué refutaría v1

- Que el porcentaje de latidos durmiendo no baje (o suba) en el arreglo sin cansancio frente al congelado.
- Que el arreglo sin cansancio mueva los pasos medios más de ±150 pasos frente al congelado.
- Que añadir el cansancio del sueño empeore la media en más de 100 pasos frente al arreglo sin cansancio (sugeriría un efecto colateral, por ejemplo en interacción con el desfase conocido de despertar antes el Core que el mundo en la pradera).

---

## Versión 2 (26/12/2026, tras añadir el cambio 4 · con visto bueno de A2)

**Condiciones y commits a medir:**
1. **Congelado:** etiqueta `congelado-2026-12-25` (`c77a6d26`).
2. **Cambios 1, 2 y 4 (sin cansancio del sueño):** commit `17a8045e` (aprender siempre el sueño al despertar + contar `dormir` para la novedad una vez al empezar + no despertar la mente en v2 si `obs.dormido` es True).
3. **Arreglo completo (cambios 1, 2, 3 y 4):** commit `2fe76105` (y `HEAD`, mismo código en `ida/`), que añade solo el cansancio del sueño al despertar.

**Puertas fijadas antes de medir:**
- Cambios 1, 2 y 4: se quedan siempre (corrigen un error); si la pradera baja, se informa y se actualiza la cifra del hito 2.
- Cambio 3 (cansancio del sueño): se queda si, frente a los cambios 1, 2 y 4 (`17a8045e`), la diferencia de medias no es peor que −100 pasos (el IC 95 % se informa, pero no decide).

### Predicciones (v2)

1. **Congelado (`congelado-2026-12-25`):** sin cambios respecto a v1 (pasos medios ~850–950; linajes < 400: ~8–12 de 40; porcentaje de latidos durmiendo más alto).

2. **Cambios 1, 2 y 4 (`17a8045e`) frente al congelado:**
   - **Latidos durmiendo:** bajarán respecto al congelado (esperado: −2 a −6 puntos porcentuales), al perder `dormir` la novedad permanente. Además, con el cambio 4 se eliminan los cierres/aperturas repetidos del sueño y el aprendizaje de actos fantasma cuando el cuerpo sigue dormido (con hambre crítica o al superar descanso 95 / energía 85).
   - **Pasos medios:** efecto neutro o ligeramente positivo, entre −60 y +120 pasos respecto al congelado (el cambio 4 reduce ruido en Q y en el conteo de novedad de los actos elegidos en vano dormido, pero no resuelve por sí solo los linajes hundidos).
   - **Vidas al tope y linajes < 400:** similares al congelado (±3 linajes).

3. **Arreglo completo (cambios 1, 2, 3 y 4 · `2fe76105`) frente a `17a8045e` (1, 2 y 4):**
   - **Pasos medios:** diferencia pequeña, entre −40 y +60 pasos (cumplirá la puerta de ≥ −100 pasos). Con el cambio 4 activo ya no hay cierres prematuros del sueño en la pradera que pudieran disparar el cansancio de dormir por error; solo penaliza sueños realmente sin alivio ni cambio de firma.
   - **Latidos durmiendo:** igual o ligeramente inferior a `17a8045e` (entre 0 y −2 puntos porcentuales).
   - **Causas de muerte, vidas al tope y linajes < 400:** muy cercanos a `17a8045e`.

### Qué refutaría v2

- Que el porcentaje de latidos durmiendo no baje (o suba) en `17a8045e` frente al congelado.
- Que `17a8045e` empeore los pasos medios en más de 100 pasos frente al congelado.
- Que añadir el cambio 3 (cansancio del sueño) empeore la media en más de 100 pasos frente a `17a8045e`.
