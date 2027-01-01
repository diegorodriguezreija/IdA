# Encargo 102 · Puzles de varios pasos en MiniGrid (parte pública): informe

**Fecha:** 1/1/2027. **Quién:** Claude Code (Opus 5.6). No se ha medido IdA.

**Resultado:** los 8 entornos (6 puzles; el sexto son dos escuelas y un examen) pasan las seis puertas de [`PUERTAS.md`](PUERTAS.md), fijadas antes de medir. De las 16 predicciones se cumplen 11.

## Los puzles

Se crean con `MundoMiniGrid(entorno="herramientas.puzles:<id>", contrato=2)`. Todos acaban al llegar a la meta verde.

| Puzle | Id | Qué hay que hacer | Misión |
| --- | --- | --- | --- |
| a | `IdA-Puzle-DosLlaves-v0` | Elegir la llave del color de la puerta; la otra no abre | M03 |
| b | `IdA-Puzle-DosPuertas-v0` | Abrir la primera puerta, soltar su llave, coger la segunda y abrir la otra | M03 |
| c | `IdA-Puzle-PasoTapado-v0` | Quitar la bola del hueco y soltarla para poder coger la llave; abrir | M03 |
| d | `IdA-Puzle-MetaALaVista-v0` | La meta se ve tras un cristal; hay que alejarse, coger la llave y entrar por otro lado | M03 |
| e | `IdA-Puzle-LlaveInutil-v0` | Ir a la meta por un hueco libre; la llave abre un cuarto vacío | M01 |
| f, escuela 1 | `IdA-Puzle-EscuelaPuerta-v0` | La llave, a la vista, abre la puerta | M03 |
| f, escuela 2 | `IdA-Puzle-EscuelaCaja-v0` | Abrir la caja hace aparecer la meta | M01 |
| f, examen | `IdA-Puzle-Examen-v0` | Abrir la caja, coger la llave que sale y abrir la puerta | M03 |

M01 es «get to the green goal square» y M03, «use the key to open the door and then get to the goal», las dos del manual de MiniGrid.

## Medidas

200 mapas por entorno (semillas 102000 a 102199) y 200 vidas al azar en los mismos mapas. La política al azar elige por igual entre las 7 acciones de MiniGrid. Entre paréntesis, la predicción; en negrita, las que fallan.

| Entorno | Con solución | Pasos mínimos: mediana | Máximo | Límite de pasos | Éxito al azar, IC 95 % |
| --- | --- | --- | --- | --- | --- |
| DosLlaves | 200/200 | **16** (17–22) | 26 | 160 | 0 % [0; 1,9] (0–5) |
| DosPuertas | 200/200 | 28 (27–34) | 36 | 280 | 0 % [0; 1,9] (0–1) |
| PasoTapado | 200/200 | 30,5 (28–35) | 43 | 305 | 0 % [0; 1,9] (0–1) |
| MetaALaVista | 200/200 | **21** (22–29) | 27 | 210 | 0 % [0; 1,9] (0–3) |
| LlaveInutil | 200/200 | 10 (8–12) | 17 | 100 | **1,5 %** [0,5; 4,3] (10–30) |
| EscuelaPuerta | 200/200 | 16 (13–18) | 26 | 160 | **0 %** [0; 1,9] (1–8) |
| EscuelaCaja | 200/200 | 7 (5–9) | 12 | 70 | **5 %** [2,7; 9,0] (10–35) |
| Examen | 200/200 | 17 (15–20) | 29 | 170 | 0,5 % [0,1; 2,8] (0–5) |

Además, en los 200 mapas de cada entorno:

- **El plan funciona en el mundo real:** repetido en `MundoMiniGrid` con el contrato 2, da éxito en los mismos pasos y la misión se reconoce.
- **El puzle pide lo que dice:** si se prohíbe cada interacción necesaria, no hay solución. Si se prohíbe coger la otra llave en DosLlaves, o coger y abrir cualquier cosa en LlaveInutil, sigue habiéndola.
- **La meta** está en la primera imagen siempre en MetaALaVista y nunca en EscuelaCaja.

## Lo que conviene saber antes de usarlos

- **El resolvedor ve el mapa entero;** un agente ve 7 × 7 casillas y tiene que explorar. Los pasos mínimos no son una meta alcanzable para él.
- **El manual no dice que una caja se abre.** En EscuelaCaja y en Examen hay que descubrirlo. No he comprobado si IdA llega a proponer abrir una caja.
- **El manual tampoco dice que la llave tiene que ser del color de la puerta** (su nota N02). DosLlaves y DosPuertas lo ponen a prueba.
- **En DosPuertas la misión habla de «la puerta», en singular,** y hay dos. Ninguna plantilla del manual nombra dos.
- **Abrir una caja la hace desaparecer** y deja en su sitio lo que llevaba; es la regla de MiniGrid.
- **Lo único añadido a MiniGrid es el cristal:** se percibe como pared, de color azul, y deja ver detrás.

## Repetir

```
python -m herramientas.puzles.medir resolver --salida <carpeta>
python -m herramientas.puzles.medir azar --salida <carpeta>
python -m pytest -q herramientas/puzles
```

Los datos por mapa y por vida están en [`resultados/`](resultados/). Las pruebas viven aquí porque el encargo pide todo en esta carpeta: `pytest` sin argumentos (y por tanto la CI) solo mira `tests/` y no las pasa.

**Sobriedad (D18) y generalidad (D20):** no se toca `ida/`; Componentes, piezas propias y parámetros, igual que antes.
