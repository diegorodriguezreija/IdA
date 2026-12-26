# Encargo 82 · Predicciones previas a la medición

**Fecha:** 26/12/2026 (escritas y subidas antes de medir)  
**Rama:** `nucleo/sueno`  
**Condiciones y commits:**
1. **Congelado:** etiqueta `congelado-2026-12-25` (`c77a6d26`).
2. **Arreglo sin cansancio (cambios 1 y 2):** commit `8b5cc893` (aprender siempre el sueño al despertar + contar `dormir` para la novedad una vez al empezar).
3. **Arreglo completo (cambios 1, 2 y 3):** commit con cansancio del sueño restaurado sobre `8b5cc893`.

**Protocolo (encargo 82):** Pradera sin manual, `contrato=2`, 40 linajes × 50 vidas, cuentan las vidas 31–50, plazo lógico 40, 0 latidos cortados, semilla **7033**, mismos sorteos en las tres condiciones.

**Puertas fijadas antes de medir:**
- Cambios 1 y 2: se quedan siempre (corrigen un error); si la pradera baja, se informa y se actualiza la cifra del hito 2.
- Cambio 3 (cansancio del sueño): se queda si, frente al arreglo sin cansancio, la diferencia de medias no es peor que −100 pasos (el IC 95 % se informa, pero no decide).

## Predicciones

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

## Qué refutaría estas predicciones

- Que el porcentaje de latidos durmiendo no baje (o suba) en el arreglo sin cansancio frente al congelado.
- Que el arreglo sin cansancio mueva los pasos medios más de ±150 pasos frente al congelado.
- Que añadir el cansancio del sueño empeore la media en más de 100 pasos frente al arreglo sin cansancio (sugeriría un efecto colateral, por ejemplo en interacción con el desfase conocido de despertar antes el Core que el mundo en la pradera).
