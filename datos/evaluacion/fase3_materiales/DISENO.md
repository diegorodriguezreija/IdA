# Fase 3, paso 2 · Anticipación de materiales antes del anochecer (`conducta/materiales-a-tiempo`)

> Rama `conducta/materiales-a-tiempo` (desde `origin/main` `f388076f`, que incluye `conducta/huir-valor`). Fecha: 21/12/2026.
> Redactado antes de modificar el código de `ida/` y sin ejecutar mediciones de IdA.
> Parte del diagnóstico medido en `DIAGNOSTICO_NOCHE_CRAFTER.md` (`7de52906`): en `fase2_cierre/rama` (5 559 ep sin herencia), el **79,6 %** de las muertes por zombi ocurren en la primera noche (`pasos 150–270`), y el **56,3 %** de ellas (60,8 % en encargo 46) llegan **sin piedra** (36,7 % sin pico ni piedra; 19,6 % con pico sin piedra).

---

## 0. Por qué no termina de cerrarse el `Recinto` (análisis del código)

Lectura directa de `ida/mundos/crafter/s1/interpretar/recinto.py`, `ida/s1/comun.py`, `ida/s1/reaccionar/impulso.py` y `ida/s1/reaccionar/estrategias/proteger.py`:

- **Cuándo empieza el plan hoy:** `Impulso` (`impulso.py:22`) calcula `cobijo = max(d, d + t · h)` en `alostasis` (`ida/s1/comun.py:189-218`), donde `d = 1 − daylight` (`adaptador.py:365`), `t` es una EMA con `VENTANA_TENDENCIA = 50` (`a = 0,02`), y `h` es el coste en pasos del mejor sitio (`recinto.py:469,550`) o `coste_sin_sitio = 45` (`mundo.py:279`).
- **Cuántas piedras necesita:** un recinto de 1–3 casillas (`MAX_INTERIOR = 3`, `recinto.py:21`) requiere 1 unidad de cierre por cada acceso libre (`len(s.accesos)`, habitualmente 1–4 piedras en un rincón natural o 2–4 en llano, `recinto.py:534-535`).
- **Cuántos pasos lleva en el mejor caso:** llegar al sitio (`≤ 15` pasos, `ALCANCE_SITIO = 15`, l. 22) + cavar/cerrar (`≤ 30` acciones, `PROFUNDIDAD_PLAN = 30`, l. 23) = **~10–25 pasos** si ya tiene piedra; pero si necesita la cadena completa (`madera → mesa → pico de madera → picar piedra → ir → cerrar`), el coste total (`recinto.py:536`) sube a **~45–75 pasos**.
- **Qué pasa si aparece un zombi a la vista:** `Proteger._cede(ctx)` (`proteger.py:67-72,82`) **cancela `Proteger.pedir`** en cuanto `peligro >= umbral_miedo`; además `Recinto._reconstruir` (`recinto.py:579`) invalida el sitio si algún peligro está a distancia Manhattan ≤ 1 del interior, y `Modelo.libre` (`recinto.py:109`) bloquea casillas con peligro.

### Tabla de causas posibles según el código (a confirmar midiendo con `REGISTRAR_RECINTO`)

| Causa posible | Qué dice el código | Cómo afecta a la primera noche |
|---|---|---|
| **1. Inercia negativa de la EMA en `alostasis`** | `alostasis` (`comun.py:201-208`) usa `VENTANA_TENDENCIA = 50`. En Crafter `daylight` **sube** de `0,797` (`step=0`) a `1,0` (`step=60`), acumulando `t < 0`. Al empezar a bajar tras `step=60`, `t` tarda ~50 latidos en cruzar a positiva, y `d > 0` (l. 217) apaga la anticipación en el mediodía. | **Empieza tarde:** la intensidad anticipada de `cobijo` no despega hasta pasos `~130–150`, cuando ya solo quedan 0–20 pasos antes de la noche (insuficiente para conseguir madera→mesa→pico→piedra). |
| **2. `Proteger.pedir` silenciada por otras necesidades** | `Proteger.pedir` (`proteger.py:82`): `if otras > cobijo or self._cede(ctx): return []`. | **Se distrae / no pide:** de día, cualquier hambre o sed moderada (`0,30–0,50`) supera al `cobijo` bajo y apaga por completo las piezas `Peticion` hacia `PerseguirMetas`, impidiendo que compitan en el Tribunal. |
| **3. `Proteger._cede` ante zombis** | `proteger.py:67-72,82`: con `peligro >= umbral_miedo`, `pedir` devuelve `[]`. | Si llegó sin piedra al atardecer (`step ~150`) y aparece el primer zombi, ya no puede pedir piedra ni pico. |
| **4. Sin sitio cerrable a ≤ 15 pasos** | `ALCANCE_SITIO = 15` (`recinto.py:22`); si no hay sitio en el mapa local visto, `_requisitos` (`recinto.py:544-545`) devuelve `None` y `requiere = {}`. | No pide materiales si el entorno inmediato visto es completamente abierto sin rincones o aún poco explorado. |
| **5. Zombi junto al sitio durante el cierre** | `Recinto._reconstruir` (`recinto.py:579`) invalida el sitio si un peligro entra a distancia ≤ 1. | Explica parte del 39,2 % que coloca alguna piedra (`place_stone`) pero no termina de cerrarse (`wake_up: 0,2 %`). |

---

## 1. Lo existente: cómo decide hoy IdA cuándo buscar madera, pico y piedra

- **Metas de progreso (`PerseguirMetas`, `ida/s3/reaccionar/estrategias/perseguir_metas.py:25-69`):** bajo la intención `progresar`, elige la meta pendiente de menor coste en el grafo de `Requisitos` (`madera`, `mesa`, `pico`, `espada`, `planta`, etc.) sin saber cuáles sirven para sobrevivir a la noche; con arousal fijo de progreso, a menudo dedica la primera tarde a objetivos que no dan piedra (espada, retoños, vaca, agua) antes de picar piedra.
- **Peticiones instrumentales (`Peticion`, `ida/sistemas/peticion.py:10-35`, `Proteger.pedir`, `proteger.py:74-85`, `PerseguirMetas._atender_peticiones`, `perseguir_metas.py:246-260`):** la conexión **ya existe** — `Proteger` pide a S3 los objetos de `Recinto.requiere` con `urgencia = cobijo`, y `PerseguirMetas` busca el primer paso para conseguirlos en el mismo latido.
- **Por qué el 56 % llega sin piedra:** principalmente porque **empieza demasiado tarde** (causa 1: inercia negativa de 50 latidos en `alostasis` que retrasa la subida del `cobijo` anticipado hasta el atardecer) y porque **la petición queda silenciada de día** (causa 2: `otras > cobijo` en `proteger.py:82`). No es que no relacione la piedra con la noche — `Recinto._requisitos` ya sabe que cerrar pide piedra y cavar pide pico —, sino que la señal alostática llega cuando ya no hay tiempo.

---

## 2. Diseño general (D18, D20)

- **Base biológica:** regulación alostática anticipatoria (*allostasis*, Sterling y Eyer, 1988; Schulkin, 2003 — *por comprobar* cita exacta): los animales preparan el refugio y acopian materiales en cuanto detectan la tendencia descendente de luz o temperatura, antes de que el déficit actual sea alto.
- **Interruptor de ablación:** **`ANTICIPAR_COBIJO = True`** en `ida/s1/comun.py`. Con `ANTICIPAR_COBIJO = False`, la conducta es 100 % idéntica a `main` (`EQUIVALENCIA: OK`).
- **Dos cambios mínimos y generales (sin nombrar mundos ni clases, D20):**
  1. **Alostasis sin inercia negativa y con respuesta rápida al inicio de subida (`ida/s1/comun.py:189-218`):**
     - Cuando `ANTICIPAR_COBIJO` está activo y para `COBIJO`:
       - Al cambiar de signo el cambio de déficit (`delta_d = d - prev_d > 0` mientras `tendencia_prev < 0`), la tendencia no arrastra la inercia negativa de los 50 latidos previos de subida de luz: se reinicia a `delta_d` (solo se suaviza hacia arriba con `VENTANA_TENDENCIA_SUBIDA = 10`, $a_{\text{sub}} = 0,10$, en lugar de $1/50 = 0,02$).
       - La condición de anticipación pasa de `d > 0.0 and t > 0.0` a `t > 0.0 and h > 0.0` (si el déficit empieza a crecer desde `0`, ya se anticipa `t · h`).
     - *Efecto:* en cuanto la luz pasa el máximo (mediodía, `step ≈ 60`) y empieza a bajar (`step ≈ 65–80`), `t` refleja en ~10 latidos la velocidad real de caída ($\approx 0,006/\text{paso}$); con un horizonte $h \approx 50\text{–}70$ pasos (coste de materiales + cierre), `cobijo` anticipado sube a `0,35–0,50` ya en los pasos `75–100`, dando **50–75 pasos de margen antes de la noche**.
  2. **No silenciar `Proteger.pedir` por necesidades moderadas (`ida/s1/reaccionar/estrategias/proteger.py:74-85`):**
     - Con `ANTICIPAR_COBIJO` activo, `Proteger.pedir` solo se silencia si hay peligro (`self._cede(ctx)`) o si otra necesidad está en emergencia (`otras >= 0,80`), dejando que el Tribunal arbitre normalmente entre `PerseguirMetas` (con `urgencia = cobijo`) y `Alimentarse` (con su propio arousal).
- **Sobriedad (D18) y transparencia (D21):**
  - 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias de mundo nuevas, 0 parámetros por mundo.
  - 1 parámetro general nuevo: `VENTANA_TENDENCIA_SUBIDA = 10` latidos (ventana rápida de EMA para detectar el cambio de tendencia al alza del déficit en `alostasis`, frente a `VENTANA_TENDENCIA = 50`; fijado antes de medir por simetría con la escala de ~10–15 latidos de respuesta sin filtrar un paso aislado).
  - 1 umbral de corte en `Proteger.pedir`: `0,80` (emergencia de otra necesidad; evita pedir materiales cuando el organismo está a punto de morir de hambre o sed).
- **Pieza siguiente del paso 2 (solo en diseño, fuera del código de este paso):**
  - *Recordar de día los sitios posibles para refugiarse:* memorizar durante la exploración diurna rincones naturales con pocos accesos o paredes de piedra antes de haber dormido nunca en ellos, para reducir el coste de búsqueda al atardecer cuando el entorno inmediato (`ALCANCE_SITIO = 15`) es abierto.

---

## 3. Puerta fijada antes de medir y lista de identidad

- **Puerta (1) — Crafter humo (semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, con `REGISTRAR_RECINTO = True`, 0 cortados):**
  - **Medida de mecanismo (con el registro de `ae9eee2f`):** mayor proporción de vidas con piedra al atardecer (`piedras_paso_150 > 0`) y `primer_plan_paso` más temprano que `main`.
  - **Predicción de supervivencia:** menos muertes por zombi en la primera noche (`pasos 150–270`).
  - **No inferioridad de vida:** razón de vida de Hodges–Lehmann **≥ 0,95** (`rama / main`).
  - **No inferioridad de logros:** ningún logro baja de forma significativa (herramienta D17, Holm, $\alpha = 0,05$).
- **Puerta (2) — Identidad 100 % donde no hay necesidad `cobijo` ni refugio:**
  - MiniGrid (todas las tareas),
  - Laboratorio animal (fases 1 y 2) y Cámara operante,
  - Pradera 1 y 2,
  - Ajedrez,
  - Snake,
  - Mundo mínimo y mundo de archivos.
- **Puerta (3) — Equivalencia:** `EQUIVALENCIA: OK` con `ANTICIPAR_COBIJO = False`.
