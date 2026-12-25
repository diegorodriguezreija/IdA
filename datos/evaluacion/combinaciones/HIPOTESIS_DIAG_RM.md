# Hipótesis previa · Diagnóstico de fallos en Room-Monster-15x15 (`FWB` vs. `XB`)

Fijada y subida **antes de ejecutar la medición diagnóstica** sobre `MiniHack-Room-Monster-15x15-v0` en WSL (semilla **43**, linajes **1–24**, 100 vidas, vidas **81–100**, `FWB` y `XB`, 1 proceso, plazo lógico 40, 0 latidos cortados).

## Hipótesis

1. **Cómo acaban (`81–100`):** en `FWB`, la gran mayoría de las vidas perdidas acabarán en **muerte** (~15–18 % de las vidas) y casi ninguna en **tiempo agotado** (≤ 2 %). En `XB`, al no aprender el valor de `ir:escalera`, habrá más muertes (~25–30 %) y una fracción apreciable de **tiempos agotados** (~5–8 %).
2. **Dónde está la ventaja de `FWB` sobre `XB`:** la ventaja principal vendrá de **llegar antes a la salida** (menos pasos hasta la meta) y, como consecuencia directa, sufrir **menos encuentros** por vida (~25–35 % menos encuentros que `XB`), mientras que la tasa de éxito dentro de cada encuentro resuelto será parecida entre `FWB` y `XB` porque ambos comparten la misma pieza `B`.
3. **Causas de muerte en `FWB`:**
   - Prácticamente el **100 % de las muertes** vendrán de una clase con **`dano` ya aprendido (> 0 en `Peligro`)**, porque en el adaptador de MiniHack todas las criaturas hostiles comparten la clase `monstruo` (aunque cambie la especie).
   - Una parte importante de las muertes ocurrirá o bien por **desgaste / múltiples agentes** (llegar al último encuentro con vitalidad baja o con ≥ 2 agentes cerca), o bien por **pérdida de turnos sin golpear** en los 5 últimos actos (mezcla de `alejarse:monstruo`, `recorrer`, `ir:escalera` o golpes recibidos con monstruos en diagonal, donde el cuerpo cuadrícula de 4 vecinos no ofrece `tocar:monstruo`).
4. **Encuentros que acaban bien:** en `FWB` predominará la resolución **golpeando** (por `B`) o **llegando a la salida**, con pérdida media de vitalidad moderada (~15–30 %); en `XB` habrá mayor proporción de encuentros resueltos huyendo o vagando más turnos antes de salir.
5. **Vidas perdidas evitables:** entre el **25 % y el 45 %** de las vidas perdidas de `FWB` serán objetivamente evitables bajo los dos criterios pedidos (salida a la vista más cerca que el agente más cercano al empezar el último encuentro, o entrar al último encuentro con vitalidad de sobra —≥ 80 %— frente a un solo agente).
