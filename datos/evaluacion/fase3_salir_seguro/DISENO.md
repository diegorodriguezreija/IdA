# Fase 3 · Diseño de `conducta/salir-seguro` (encargo 55)

> Rama `conducta/salir-seguro` (desde `origin/main` `f388076f`). Fecha: 21/12/2026.
> Redactado antes de modificar `SalirDelRecinto` y sin ejecutar mediciones de IdA.

---

## 1. Causa del defecto (verificada en el código y en `DIAGNOSTICO_NOCHE_CRAFTER.md`)

- **Dónde:** `ida/mundos/crafter/s1/reaccionar/estrategias/salir_del_recinto.py:34-40` y `ida/s1/reaccionar/estrategias/proteger.py:19-24`.
- **Regla actual:** `SalirDelRecinto.elegible` devuelve `deficit > max(cobijo, riesgo_exterior(ctx))`, donde `riesgo_exterior(ctx)` devuelve `peligro` solo si `peligro >= ctx.arquetipo.umbral_miedo` (`0,30`) y `0,0` por debajo.
- **Por qué mata por la mañana en Crafter:**
  - Según `crafter/env.py` (`Env._balance_chunk`), los zombis solo desaparecen por completo cuando `int(3.5 - 3 * light) == 0`, es decir, **`light > 5/6 ≈ 0,833`** (`step ≥ 305`).
  - Entre `light = 0,50` y `light = 0,833` (pasos `270–305`, toda la primera mañana), **sobrevive 1 zombi por chunk** y `cobijo` cae de `0,50` a `0,17`.
  - Si tras pasar la noche el organismo tiene `deficit ≈ 0,40–0,60` y el zombi del chunk está fuera del campo visual (o a distancia con `peligro < 0,30`), `deficit > max(cobijo, 0)` se cumple y `SalirDelRecinto` abre el refugio. En `fase2_cierre/rama`, **415 muertes por zombi (10,8 %)** ocurren en esa franja (`pasos 271–360`), con mediana en el **paso 291 (`daylight = 0,711`)** y 68 % con `place_stone`/`wake_up`.

---

## 2. Opción elegida: (b) parámetro ecológico de luz mínima según D21 (2) + prudencia ante peligro

- **Por qué (a) sola no basta:**
  1. En una sola vida IdA sale por la mañana 1–2 veces y si sale mal muere: aprender el umbral por experiencia no sirve.
  2. El zombi superviviente de la mañana suele estar fuera del campo visual o detrás de la pared del recinto (`peligro` visto y recordado = `0`), así que «no salir con peligro visto o recordado cerca» no bloquea la salida prematura.
  3. «Esperar más cuanto menos luz haya» sin umbral explícito de luz plena es lo que ya hace `cobijo = 1 − luz`: a `luz = 0,71`, cualquier hambre/sed moderada supera `0,29`.
- **Opción (b) elegida (D21 (2), escrita en términos generales en `SalirDelRecinto`):**
  - **Parámetro por mundo (D21 (2)):** `LUZ_MINIMA_SALIDA = 0.85` (luz mínima para abandonar un refugio).
    - *Razón ecológica:* muchas presas permanecen en el refugio hasta luz plena, cuando los depredadores crepusculares/nocturnos ya se han retirado.
    - *Transparencia sobre el valor:* El valor se eligió conociendo la regla interna de Crafter (un zombi por zona sobrevive hasta luz > 5/6 ≈ 0,833, `crafter/env.py`). Es un parámetro por mundo según D21 (2), de Crafter y en una pieza de Crafter, fijado antes de medir: representa conocimiento heredado del nicho (cuándo se retiran sus depredadores), no algo que IdA aprenda en una vida. En la fase 4 debe pasar a rasgo heredable y comprobarse que el linaje llega a un valor parecido por sí solo.
  - **Razón de `DEFICIT_EMERGENCIA = 0.90` (D18):**
    - *Qué evita:* que el organismo quede encerrado en el refugio hasta morir de hambre o sed si un peligro permanece a la vista todo el día o si entra en el refugio con las reservas casi agotadas.
    - *Por qué 0,90 y no otro valor:* no tiene una derivación exacta más allá de ser un umbral **alto** de emergencia fisiológica (en Crafter corresponde aproximadamente a comida o agua en ≤ 1 de 9, a pocos pasos de empezar a perder salud por inanición o deshidratación). Con un valor **más bajo** (p. ej. 0,60–0,70), el hambre/sed normales tras pasar la noche superarían el umbral al amanecer y anularían la espera de `LUZ_MINIMA_SALIDA`; con un valor **más alto** (p. ej. 0,98–1,00), el organismo ya estaría perdiendo vitalidad antes de intentar abrir la pared y salir a buscar agua o comida.
  - **Regla general (sin nombrar Crafter ni zombis):** con `SALIR_SEGURO = True` (interruptor de ablación en `SalirDelRecinto`), estando dentro de un refugio:
    1. Si `deficit >= DEFICIT_EMERGENCIA` (`0,90`): se aplica la regla original (emergencia vital: no morir de hambre/sed encerrado).
    2. Si hay peligro percibido (`riesgo_exterior(ctx) > 0`): no abrir.
    3. Si el canal `Ambiente` entrega `luz` y `luz < LUZ_MINIMA_SALIDA`: no abrir (esperar a luz plena).
    4. En otro caso: `deficit > max(cobijo, riesgo_exterior(ctx))`, igual que `main`.
- **Sobriedad (D18):** `SalirDelRecinto` es una pieza propia ya existente de Crafter (`trinquete` intacto: 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias nuevas; 1 parámetro ecológico por mundo D21(2) fijado antes de medir + 1 interruptor de ablación).

---

## 3. Puerta fijada antes de medir y lista de identidad

- **Puerta (1) — Contador del defecto a 0:** `salidas_con_peligro_o_poca_luz` (salidas del recinto con `deficit < 0,90` y (`riesgo_exterior > 0` o `luz < 0,85`)) pasa a **0** en Crafter.
- **Puerta (2) — Crafter (humo, semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, 0 cortados):**
  - **Predicción:** menos muertes por zombi en la mañana siguiente (`pasos 271–360`).
  - **No inferioridad de vida:** razón de Hodges–Lehmann **≥ 0,95** (`rama / main`).
  - **No inferioridad de logros:** ningún logro baja de forma significativa (herramienta D17, Holm, $\alpha = 0,05$).
- **Puerta (3) — Regresión con identidad 100 % (mundos donde no hay refugio ni `SalirDelRecinto`):**
  - MiniGrid (todas las tareas del panel y peligro),
  - Laboratorio animal (fases 1 y 2: extinción y respuesta demorada) y Cámara operante,
  - Pradera 1 y 2,
  - Ajedrez,
  - Snake,
  - Mundo mínimo y mundo de archivos.
  - Además, **equivalencia:** `EQUIVALENCIA: OK` con `SALIR_SEGURO = False`.

---

## 4. Registro de diagnóstico del Recinto (punto 4, sin cambiar conducta)

En `herramientas/evaluar_crafter.py` (`DiagnosticosCrafter`), controlado por el interruptor **`REGISTRAR_RECINTO = False`** (y opción CLI `--diagnostico-recinto`, por defecto apagado para no alterar salidas previas), se registra en modo solo lectura por episodio:
1. `primer_plan_paso`: primer paso del entorno en que `Recinto` emite un plan (`accion is not None`) o `requiere` no vacío.
2. `piedras_paso_150`: bloques de piedra (`stone`) en inventario al llegar al atardecer (`paso >= 150`, primera observación).
3. `sitio_valido_15_pasos_al_atardecer`: si al atardecer (`paso >= 150`) `Recinto` reporta un sitio con `coste is not None and coste <= 15`.
4. `accesos_por_cerrar_al_morir`: si el episodio acaba fuera de recinto (`dentro=False`), número de accesos pendientes estimado del último plan de `Recinto` (`requiere` de cierres o pasos de cierre/cavar pendientes), o `0` si estaba dentro.
5. `salidas_recinto`: lista de transiciones `dentro: True → False` con `paso`, `luz` (`daylight`), `peligro_exterior`, `deficit_max` y `pasos_hasta_fin`.
6. Identidad verificada en test unitario: una vida corta de Crafter con `REGISTRAR_RECINTO = False` y `REGISTRAR_RECINTO = True` produce la **misma trayectoria bit a bit**.
