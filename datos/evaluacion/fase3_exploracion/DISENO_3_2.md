# Fase 3, subpaso 3.2 · Vuelta a casa y a lo conocido (`conducta/exploracion-casa`)

> Rama `conducta/exploracion-casa` (desde `origin/conducta/exploracion-modos` `31fd0888`). Fecha: 22/12/2026 (encargo 60).
> El 3.2 se construye sobre el 3.1 sin medir. No se fusiona por delante del 3.1; si el 3.1 no pasa su puerta, el 3.2 se rehace sobre main y su puerta se vuelve a evaluar.

---

## 1. Mecanismo (doble memoria, sin caducidad de 150 latidos para el lugar por clase)

- **Dónde:** `ida/s2/reaccionar/estrategias/recordar_comida.py` (`RecordarComida._paso_a_destino` y `RecordarComida._plan`).
- **Interruptor de ablación:** `RecordarComida.VUELTA_CONOCIDO = True`.
- **Cómo actúa:**
  1. **Nivel 1 (episódico reciente, `< 150` latidos):** sigue funcionando mediante `Valoracion.recordadas` y `RecordarComida._ordenar` (ya desbloqueado por necesidad desde `conducta/memoria-necesidad`).
  2. **Nivel 2 (semántico-espacial de la vida, sin caducidad de 150 latidos):** cuando `ctx.memoria.donde_esta(clase)` recuerda dónde se vio una clase que satisface `impulso` pero `ctx.memoria.ruta(aqui, destino)` no devuelve un salto seguro (p. ej. tras excursiones largas o grafo desconectado), `_paso_a_destino` respalda la navegación mediante vector espacial (`_hacia_pos(ctx, pos_destino)`) si el cuerpo tiene espacio métrico (`ctx.espacio.con_espacio`) y el vecino elegido es seguro (`peligro < 0,6`).
  3. **Ancla de hogar (`Memoria.hogar`):** si no existe ningún destino específico válido para `impulso` y la necesidad aprieta (`intensidad >= CALMA_HAMBRE = 0,60`) en un mundo con `Perfil.hogar = True`, `RecordarComida` vuelve al hogar recordado (`ctx.memoria.hogar()`) por ruta o vector espacial.
- **Base biológica:** navegación por mapa cognitivo / integración de ruta hacia lugares de recursos y base segura (*central-place foraging* y memoria espacial de largo plazo frente a memoria episódica reciente; Orians y Pearson, 1979; Wehner y Srinivasan, 1981).

---

## 2. Contabilidad D18 y justificación de parámetros (0 nuevos)

- **Componentes nuevos:** 0.
- **Estrategias nuevas:** 0.
- **Piezas propias de mundo nuevas:** 0.
- **Interruptores de ablación:** 1 (`RecordarComida.VUELTA_CONOCIDO = True`).
- **Parámetros nuevos:** **0** — todos los umbrales se reutilizan de IdA:
  - Umbral de necesidad para volver al hogar: `CALMA_HAMBRE = 0,60` (`ida/sistemas/motivacion.py:11`), ya existente.
  - Umbral de activación de `RecordarComida`: `0,35` (ya existente en `recordar_comida.py:99`).
  - Peligro máximo permitido en el paso: `0,60` (ya existente en `recordar_comida.py:121`).
  - Confianza del retorno al hogar cuando no hay clase específica: `0,70` (misma escala que `Refugiarse.actuar`, `refugiarse.py:59`).
  - Umbral de satisfacción de necesidad: `SATISFACE_MIN = 0,30` (`ida/s1/comun.py:17`).

---

## 3. Lista de identidad (D20)

- **Identidad 100 % esperada:**
  - **Ajedrez** (sin `con_espacio`, sin `hogar`, sin necesidades nutritivas).
  - **Mundo mínimo** y **mundo de archivos** (`con_espacio = False`, `hogar = False`).
  - **Cámara operante** (`con_espacio = False`, `hogar = False`).
  - **Snake** (la comida está siempre a la vista con `nutritivo > 0`; `RecordarComida` no se activa).
- **Donde SÍ puede cambiar la conducta (mundos con `con_espacio = True` y necesidades nutritivas):**
  - **Pradera 2 (`hogar = True`)** y **Pradera 1 (`hogar = False`)**: retorno por Nivel 2 tras > 150 latidos y retorno al hogar en Pradera 2.
  - **Crafter (`hogar = True`)**: retorno por Nivel 2 al agua/comida recordada o al refugio-hogar cuando la necesidad aprieta sin recurso a la vista.
  - **MiniGrid y laboratorio MiniGrid** (solo si se vio un objeto nutritivo, se perdió la ruta en el grafo y el episodio caducó; se comprueba no regresión).

---

## 4. Puerta fijada antes de medir (reglas del autor del 22/12/2026)

1. **Medidas de resultado en Pradera 2 (`hogar = True`, semillas 31–33, 30 vidas/semilla, 3 000 pasos, 0 cortados):**
   - **Vueltas a casa (`vueltas_a_casa`):** mayores que el control (`3.1` con `VUELTA_CONOCIDO = False`) en **número absoluto y por 1 000 pasos vividos**.
   - **Segunda mancha a tiempo:** no inferior en número absoluto (y mejora esperada al combinar exploración 3.1 + retorno seguro 3.2).
   - **Vida:** mayor mediana/media de pasos vividos que el control (no inferioridad en número absoluto).
2. **Crafter (semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, 0 cortados):**
   - **Vida:** razón de Hodges–Lehmann **≥ 0,95** (`rama / control`).
   - **Logros:** ningún logro baja de forma significativa (D17 con Holm, $\alpha = 0,05$, en **número absoluto o por tiempo vivido**, nunca en proporciones).
   - **Score de Crafter:** informada siempre con su IC 95 % para el control y la rama.
3. **Regresión, identidad y equivalencia:**
   - Sin regresión en MiniGrid (panel y peligro, sin reservadas G5), laboratorio fases 1–2 (MiniGrid y cámara) y Pradera 1 (en número absoluto / tiempo vivido).
   - Identidad 100 % en ajedrez, Snake, cámara operante, mundo mínimo y mundo de archivos.
   - `EQUIVALENCIA: OK` con `MODOS_EXPLORACION = False` y `RecordarComida.VUELTA_CONOCIDO = False`.
