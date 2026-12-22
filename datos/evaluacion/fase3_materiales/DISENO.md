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

- **Base biológica (D18, pregunta 2):**
  - Regulación alostática anticipatoria (*allostasis*, Sterling y Eyer, 1988; Schulkin, 2003 — *por comprobar* cita exacta): los animales preparan el refugio y acopian materiales al detectar el deterioro ambiental antes de que el déficit sea crítico.
  - **Asimetría ante el empeoramiento (mecanismo b):** en biología y psicología comparada, los sistemas homeostáticos y de vigilancia reaccionan mucho más deprisa ante señales de deterioro (caída de luz, bajada de reservas, aproximación de amenaza) que ante señales de mejora o recuperación (asimetría de sesgo de negatividad / detección rápida de pérdidas; Baumeister et al., 2001 — *por comprobar* cita exacta en homeostasis animal).
- **Tres piezas separadas con sus interruptores independientes (`ida/s1/comun.py`), generales para todas las necesidades (sin nombrar mundos ni clases, D20):**
  1. **(a) Quitar la inercia de signo contrario (`SIN_INERCIA_TENDENCIA = True`, general para todas las necesidades con tendencia):**
     - Si el cambio actual del déficit `delta_d = d − prev_d` tiene signo opuesto a la tendencia acumulada `prev_t`, la EMA no arrastra la inercia del tramo anterior (`base_t = 0,0`). Es un defecto general de suavizado (como el giro o `Huir`): arrastrar una tendencia negativa cuando un déficit ya está creciendo no tiene sentido en ninguna necesidad.
  2. **(b) Detectar más rápido lo que empeora (`TENDENCIA_RAPIDA_SUBIDA = True`, general para todas las necesidades con tendencia):**
     - Cuando `delta_d > 0` (cualquier necesidad empeora), la EMA usa `VENTANA_TENDENCIA_SUBIDA = 10` latidos ($a = 0,10$), frente a `VENTANA_TENDENCIA = 50` ($a = 0,02$) cuando mejora o se mantiene.
     - *Razón de 10 (D18):* 10 latidos es lo bastante corto para reflejar el ~65 % de un cambio real de pendiente en ~10 pasos (frente a ~50 con la ventana actual, que consume un tercio del día en Crafter), pero lo bastante largo para amortiguar ruido de un solo paso o variaciones discretas de 1 unidad.
  - *Por qué (a) y (b) excluyen la necesidad de seguridad* (añadido en el encargo 54, antes de medir): su déficit no es una reserva que se agote, sino el peligro percibido en el mismo latido (`ida/s1/comun.py`, `deficits`: `d["seguridad"] = peligro`), y ya actúa sin retraso por el miedo; por eso `alostasis` le da tendencia 0 desde `main` («Seguridad (el peligro) no se anticipa»), y suavizar o acelerar una tendencia que no existe no cambiaría nada. La exclusión es la de `main`; este paso no la toca.
  3. **(c) Anticipación de `cobijo` y peticiones de `Proteger.pedir` (`ANTICIPAR_COBIJO = True`):**
     - En `alostasis`, `cobijo` anticipa `max(d, d + t · h)` en cuanto `t > 0` y `h > 0` (también desde `d = 0`).
     - En `Proteger.pedir` (`ida/s1/reaccionar/estrategias/proteger.py:75-86`), solo se silencia si hay peligro (`_cede`) o emergencia fisiológica crítica (`otras >= DEFICIT_EMERGENCIA = 0,90`), dejando que el Tribunal arbitre entre `PerseguirMetas` y `Alimentarse`.
- **Unificación de `DEFICIT_EMERGENCIA = 0,90` (con `conducta/salir-seguro`):**
  - Se unifica el umbral de emergencia fisiológica en **`DEFICIT_EMERGENCIA = 0,90`** (`ida/s1/comun.py`), idéntico al de `SalirDelRecinto` en `conducta/salir-seguro`: ambos representan exactamente la misma condición (reservas fisiológicas al borde de quitar vitalidad — ≤ 1 de 9 en Crafter/pradera — que deben anular cualquier preparación o permanencia en refugio).
- **Sobriedad (D18) y transparencia (D21):**
  - 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias de mundo nuevas, 0 parámetros por mundo.
  - 1 parámetro general nuevo (`VENTANA_TENDENCIA_SUBIDA = 10`) + 1 umbral de emergencia unificado (`DEFICIT_EMERGENCIA = 0,90`) + 3 interruptores de ablación independientes (`SIN_INERCIA_TENDENCIA`, `TENDENCIA_RAPIDA_SUBIDA`, `ANTICIPAR_COBIJO`).
- **Pieza siguiente del paso 2 (solo en diseño, fuera del código de este paso):**
  - *Recordar de día los sitios posibles para refugiarse:* memorizar durante la exploración diurna rincones naturales con pocos accesos o paredes de piedra antes de haber dormido nunca en ellos, para reducir el coste de búsqueda al atardecer cuando el entorno inmediato (`ALCANCE_SITIO = 15`) es abierto.

---

## 3. Puerta fijada antes de medir, predicciones y lista de identidad

- **Puerta (1) — Crafter humo (semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, con `REGISTRAR_RECINTO = True`, 0 cortados):**
  - **Medida de mecanismo (con el registro de `ae9eee2f`):** mayor proporción de vidas con piedra al atardecer (`piedras_paso_150 > 0`) y `primer_plan_paso` más temprano que `main`.
  - **Predicción de supervivencia:** menos muertes por zombi en la primera noche (`pasos 150–270`).
  - **Predicción de riesgo (dos signos):** al dejar que `Proteger.pedir` compita en el Tribunal con el hambre y la sed moderadas (en vez de silenciarse con `otras > cobijo`), **pueden subir las muertes por sed o por hambre en Crafter**; se medirá y se informará con el signo que salga.
  - **No inferioridad de vida:** razón de vida de Hodges–Lehmann **≥ 0,95** (`rama / main`).
  - **No inferioridad de logros:** ningún logro baja de forma significativa (herramienta D17, Holm, $\alpha = 0,05$).
- **Puerta (2) — Comprobación de identidad por mundo (verificada en el código):**
  - **Comprobado en `ida/mundos/pradera/perfil.py:23-28` y en `ida/s1/comun.py:221-228`:** la pradera 1 y 2 declaran `hambre`, `sed`, `cansancio` y `salud` (no `cobijo`); MiniGrid y la cámara declaran `hambre`. Ningún Componente de `ida/` fuera de `alostasis` lee el campo `Impulso.tendencia`, y en `alostasis` el `horizonte` es `0,0` para todas las necesidades salvo `cobijo`.
  - Por tanto, con (a) y (b) generales:
    - El campo interno `Impulso.tendencia` **sí cambia** en los mundos con necesidades (`pradera 1 y 2`, `MiniGrid`, `cámara`, `Snake`, `mundo mínimo`, `archivos`), reflejando la detección rápida de deterioro y sin inercia negativa.
    - La **conducta (intensidades de impulso, decisiones y trayectorias)** es **100 % idéntica** a `main` en todos los mundos sin `cobijo` (`pradera 1 y 2`, `MiniGrid`, `laboratorio fases 1–2`, `cámara`, `ajedrez`, `Snake`, `mundo mínimo`, `archivos`), porque `horizonte == 0,0` hace que `intensidad == deficit`. Si en el futuro alguna necesidad de la pradera o de otro mundo recibe horizonte `h > 0`, heredará automáticamente (a) y (b).
- **Puerta (3) — Equivalencia:** `EQUIVALENCIA: OK` con `SIN_INERCIA_TENDENCIA = False`, `TENDENCIA_RAPIDA_SUBIDA = False` y `ANTICIPAR_COBIJO = False`.

---

## 4. Diagnóstico tras el encargo 54 y propuesta de replanteamiento (encargo 58, sin implementar)

> Añadido en el encargo 58 (22/12/2026) a partir de los datos guardados del encargo 54 (`datos/evaluacion/fase3_materiales/analisis.json` y `con_materiales.py`) y la lectura del código. Las cifras de F **sí son válidas** (`con_materiales.py:98-107` corrigió la lectura de `Recinto` a `onda.ef("Recinto")` durante la medición).

### 4.1. Por qué la piedra no llega antes con el arreglo actual

1. **¿Se activa la anticipación del cobijo antes?** **Sí.** Con la curva de luz de Crafter (`crafter/env.py`, `_update_time`: `daylight = 1 − |cos(π·(step/300 + 0,3))|³`) y `alostasis` (`ida/s1/comun.py:205-234`, con `h = 60`):
   - En `main`, la tendencia `t` sigue negativa hasta el paso 96 y la intensidad anticipada cruza `0,50` en el paso 129 (`0,5298`).
   - En `rama`, `t` pasa a positiva en el paso 61 (`step 100`: `0,2554`) y cruza `0,50` en el paso 114 (`step 120`: `0,6187`, `step 130`: `0,8273`, `step 140`: `1,000`).
   - Que `primer_plan_paso` no cambiase (`46 → 46`) se debe a que `Recinto.reactiva` (`ida/mundos/crafter/s1/interpretar/recinto.py:432-475`) se ejecuta en `Interpretar` en todos los latidos sin consultar `Impulso("cobijo")` ni la luz: ese indicador no mide cuándo actúa `alostasis`.
2. **¿Llegan las peticiones a `PerseguirMetas`?** **Sí.** Cuando `Recinto._elegir` no halla sitio completable con lo que se lleva (`recinto.py:471-474`) y `_requisitos` emite `requiere`, `Proteger.pedir` (`ida/s1/reaccionar/estrategias/proteger.py:75-87`) emite las peticiones sin silenciarse por `otras > cobijo`, `Peticion` (`ida/sistemas/peticion.py:22-35`) las registra en `ef("Peticion")` y `PerseguirMetas._atender_peticiones` (`ida/s3/reaccionar/estrategias/perseguir_metas.py:246-259`) las lee y propone en el mismo latido.
3. **¿Las atiende o gana otra estrategia?** **Pierden en el Tribunal contra las metas propias de `PerseguirMetas` y el material conseguido se gasta en progreso:**
   - **Competencia interna en `PerseguirMetas.decidir` (`perseguir_metas.py:239-244` vs `246-259`):** en el mismo latido, `PerseguirMetas` propone tanto su meta más barata de `progresar` (`arousal = 0,50`, `confianza ≈ 1,0`) como las peticiones de `Proteger` (`arousal = cobijo`, `confianza = paso.confianza`). Entre los pasos 61 y 114, `cobijo < 0,50` y la petición pierde siempre. Entre los pasos 114 y 130, en calma (`estrés ≈ 0,15`), el Tribunal (`ida/core/actuar/tribunal.py:50`: `arousal·estrés + confianza·(1 − estrés)`) da un peso de `0,85` a la confianza y solo `0,15` al arousal: `+0,12` de arousal aporta solo `+0,018` (por debajo de `Tribunal.EMPATE = 0,02`, `tribunal.py:27,59`), y cualquier diferencia mínima de confianza a favor de una meta barata de progreso derrota a la petición incluso con `cobijo = 1,0`.
   - **Consumo del material antes del atardecer:** cuando sí se obtiene piedra antes del paso 150, `PerseguirMetas` (impulso `progresar`) no reserva los objetos pedidos por una `Peticion` activa y puede consumir la piedra en recetas baratas de progreso (en los datos de F, `make_stone_pickaxe` sube `+5,24 pp`, de `30,89 %` a `36,13 %`, mientras `piedras_150_media` baja de `0,953` a `0,764`, `collect_stone` de `66,49 %` a `63,87 %` y `place_stone` de `62,83 %` a `60,21 %`).

### 4.2. Propuesta de replanteamiento (sin implementar)

1. **Priorizar peticiones instrumentales sobre metas libres de `progresar` en `PerseguirMetas.decidir` (`perseguir_metas.py:218-244`):** cuando existan peticiones (`_peticiones`) atendibles cuya urgencia supere el umbral de progreso (o que provengan de una necesidad homeostática activa), `PerseguirMetas` debe atender las peticiones en lugar de emitir en paralelo una meta de `progresar` que compite y gana por confianza en calma.
2. **Reservar el inventario pedido:** mientras exista una `Peticion` activa de `(objeto, cantidad)`, el planificador de `progresar` no debe elegir metas que consuman `objeto` dejando el inventario por debajo de `cantidad`.
3. **Ajustar la puerta de mecanismo:** sustituir `primer_plan_paso` por el recuento de latidos antes del paso 150 en que el Tribunal ejecuta una acción originada en una `Peticion` de `Proteger`, junto a `vidas_con_piedra_al_atardecer` y `piedras_paso_150`.

---

## 5. Rediseño implementado (encargo 59) y puerta actualizada (reglas del 22/12/2026)

> Rama `conducta/materiales-a-tiempo` con `origin/main` (`eb967853`) fusionado (`08ff3ae8`). Sin mediciones en este paso.

### 5.1. Dos piezas generales en `PerseguirMetas` (S3)

- **Base biológica:** un animal que prepara el refugio/nido prioriza la obtención de los materiales instrumentales frente a actividades exploratorias o de progreso libres y no consume los materiales reunidos para el nido (*un animal que prepara el nido no se come las ramas*).
- **Piezas e interruptores (`ida/s3/reaccionar/estrategias/perseguir_metas.py`):**
  1. **`PRIORIZAR_PETICIONES = True`:** en `PerseguirMetas.decidir`, se atienden primero las peticiones instrumentales pendientes (`_atender_peticiones`); si al menos una tiene plan y se propone, no se emite en paralelo la meta libre de `progresar` en ese latido.
  2. **`RESERVAR_PEDIDO = True`:** para las metas libres de `progresar` (y lotes), se resta del inventario disponible la cantidad pedida por cualquier pieza `Peticion` activa (`inv_libre[k] = max(0, inv[k] − reservado[k])`), de modo que las recetas libres solo pueden usar el excedente por encima de lo pedido.
- **Sobriedad (D18) y pureza (D20):** 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias de mundo nuevas, 0 parámetros numéricos nuevos; 2 interruptores de ablación independientes (`PRIORIZAR_PETICIONES`, `RESERVAR_PEDIDO`), sin nombrar mundos ni clases.
- **Registro ampliado (`herramientas/evaluar_crafter.py`):** `latidos_peticion_proteger_antes_150` cuenta en solo lectura los latidos con `t < 150` en que la acción ganadora tiene motivo `proteger: pide ...`.

### 5.2. Predicción con signo y lista de identidad verificada

- **Predicción con su signo (Crafter):** al dar prioridad a la petición de materiales y reservar la piedra, **se espera menos progreso de día (el pico de piedra `make_stone_pickaxe` y la Score de Crafter pueden bajar algo) y más vida de noche (menos muertes por zombi en la primera noche, `pasos 150–270`, y más vidas con piedra al atardecer en número absoluto)**.
- **Generalidad (D20) y lista de identidad (verificada con `git grep "def pedir" ida/`):**
  - En todo `ida/`, solo dos estrategias opcionales implementan `pedir()`: `Proteger.pedir` (`ida/s1/reaccionar/estrategias/proteger.py:75`) y `Afrontar.pedir` (`ida/s1/reaccionar/estrategias/afrontar.py:155`), y ambas solo se montan en Crafter (`ida/mundos/crafter/adaptador.py:500`).
  - Por tanto, en **MiniGrid** (panel y peligro, sin las dos tareas reservadas G5), **laboratorio animal fases 1–2** (MiniGrid y cámara), **pradera 1 y 2**, **ajedrez**, **Snake**, **mundo mínimo** y **mundo de archivos**, `ef("Peticion")` está siempre vacío y la conducta es **100 % idéntica** a `main`.
  - Si otro mundo futuro monta `Proteger` o `Afrontar` (o cualquier estrategia que emita `Peticion`), heredará automáticamente la prioridad y la reserva.

### 5.3. Puerta fijada antes de medir (reglas del autor del 22/12/2026)

1. **Medidas de resultado y mecanismo en Crafter (en número absoluto, semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, `REGISTRAR_RECINTO = True`, 0 cortados):**
   - **Vidas con piedra al atardecer (`piedras_paso_150 > 0`):** mayor **en número absoluto** que `main`.
   - **Muertes por zombi en la primera noche (`pasos 150–270`):** menor **en número absoluto** que `main`.
   - **Latidos ganados por `Peticion` de `Proteger` antes del paso 150 (`latidos_peticion_proteger_antes_150`):** mayor **en número absoluto** que `main`.
2. **No inferioridad (en número absoluto o por tiempo vivido, nunca en proporciones) y Score:**
   - Vida: razón de Hodges–Lehmann **≥ 0,95** (`rama / main`).
   - Logros: ningún logro baja de forma significativa (D17 con Holm, $\alpha = 0,05$, en número absoluto / por tiempo vivido).
   - **Score de Crafter:** informada siempre con su IC 95 % para `main` y `rama`.
3. **Identidad 100 %:** MiniGrid (sin reservadas G5), laboratorio fases 1–2 (MiniGrid y cámara), pradera 1 y 2, ajedrez, Snake, mundo mínimo y archivos.
4. **Equivalencia:** `EQUIVALENCIA: OK` con `SIN_INERCIA_TENDENCIA = False`, `TENDENCIA_RAPIDA_SUBIDA = False`, `ANTICIPAR_COBIJO = False`, `PRIORIZAR_PETICIONES = False` y `RESERVAR_PEDIDO = False`.



---

## 6. Resultado del encargo 61 y propuesta (22/12/2026)

> Datos e informe: `datos/evaluacion/fase3_materiales/encargo61/` (semillas 31–33, 20 000 pasos, ~200 vidas por versión).

- **Mecanismo:** los latidos ganados por la Peticion de Proteger antes del paso 150 pasan de 393 (apagada, idéntica a
  `main`) a 1602 (+1209, IC 95 % [+907; +1542]): cambian con claridad según la regla del encargo 61.
- **Resultado:** las vidas con piedra al atardecer no cambian (70 → 69, IC [−20; +18]); las muertes por zombi en la
  primera noche tampoco (110 → 112, IC [−18; +21]).
- **Propuesta (por la regla del encargo 61):** medir las muertes por zombi en la primera noche con 600 vidas (60 000
  pasos por versión) en otra noche, rama frente a `main`, sin herencia, con la Score y su IC.
  **Nota de potencia:** solo se pueden detectar efectos grandes; un «sin diferencia» no demuestra que el arreglo no sirva.
  **Aviso:** la medida de resultado intermedia (vidas con piedra al atardecer) no se movió en estas ~200 vidas; la
  decisión de gastar la noche es del autor.

---

## 7. Diagnóstico de por qué la piedra no llega antes (encargo 62, parte A, sin implementar)

> Datos guardados: encargo 61 B.1 (`encargo61/datos/`, semillas 31–33, 194 vidas terminadas en `encendida` y 199 en
> `apagada = main`) y encargo 54 F (`datos/`, semillas 31–33, 196 vidas en `rama` y 193 en `main`).
> Instrumentación adicional de solo lectura (sin cambiar conducta): 20 vidas de Crafter en `conducta/materiales-a-tiempo`,
> semilla de desarrollo 31, `--sin-herencia --plazo-logico 40`, hasta el paso 160 (`m.env._step`).

### 7.1. Qué dicen los datos guardados (61 B.1 y 54 F)

- En `encendida` (61 B.1, 194 vidas terminadas), la petición de `Proteger` gana el Tribunal antes del paso 150 en
  **148 de 194 vidas (76,3 %)** (mediana 7,5 latidos; 1 573 latidos en vidas terminadas / 1 602 totales), frente a
  **68 de 199 (34,2 %)** (mediana 0,0; 393 latidos) en `apagada = main`.
- Sin embargo, las vidas con piedra en el inventario al paso 150 (`piedras_paso_150 > 0`) no suben: **68 de 194 (35,1 %)**
  en `encendida` frente a **70 de 199 (35,2 %)** en `apagada` (69 frente a 70 incluyendo las 3 vidas aún vivas al corte;
  68/196 frente a 70/193 en el encargo 54 F).
- Dentro de las 148 vidas de `encendida` en que la petición de `Proteger` gana antes del paso 150, **145** colocan mesa
  (`place_table`), **132 (89,2 %)** fabrican pico de madera (`make_wood_pickaxe`) y **111 (75,0 %)** pican piedra
  (`collect_stone`) en algún momento de la vida, pero solo **62 (41,9 %)** tienen piedra en el inventario al paso 150.

### 7.2. Qué ocurre latido a latido (20 vidas instrumentadas, semilla 31, pasos 0–160)

De las 20 vidas, **13** tienen al menos un latido ganado por `proteger: pide` antes del paso 150:

| Indicador (vidas con `proteger: pide < 150`, $n = 13$) | Valor medido |
|---|---|
| Paso en que empieza a ganar `proteger: pide` | Mediana **51** (rango 15–119) |
| Distancia Manhattan a la piedra más cercana al empezar | Mediana **6** casillas (media 7,8) |
| Con mesa (`place_table`) / con pico de madera (`wood_pickaxe`) al empezar | **9 / 13** con mesa; **3 / 13** con pico de madera |
| Con piedra a la vista al empezar | **6 / 13** |
| Reparto de los 109 latidos ganados por `proteger: pide < 150` | **`wood_pickaxe` 53 (48,6 %)**, **`wood` 39 (35,8 %)**, **`stone` 17 (15,6 %)** |
| Consiguen piedra antes del paso 150 (`collect_stone` o `stone > 0`) | **10 / 13 (76,9 %)** |
| Pasos desde el primer `proteger: pide` hasta la 1.ª piedra ($n = 8$ sin piedra previa) | Mediana **35,5 pasos** (rango 15–69) |
| Llegan al paso 150 con piedra en el inventario (`stone > 0`) | **7 / 13 (53,8 %)** |
| Consiguen piedra < 150 pero la **gastan** antes del paso 150 (`stone == 0` en 150) | **3 / 13** (todas con `make_stone_pickaxe=1` y `place_stone=1` antes de 150) |
| **Nunca** consiguen piedra antes del paso 150 | **3 / 13** (`g=3` inicio paso 112 sin pico, dist 4; `g=10` dist 15 sin pico; `g=12` dist 18 con pico) |

### 7.3. Cuello de botella y arreglo mínimo

El cuello de botella **no es que la petición empiece demasiado tarde** (mediana paso 51, con ~100 pasos de margen y
mediana de 35,5 pasos hasta picar la 1.ª piedra) ni que se interrumpa en el Tribunal (cuando `Peticion("stone")` está
activa, gana 17 de 26 latidos; los otros 9 son reflejo de sobresalto o hambre/sed). Hay **dos causas exactas** en las
6 de 13 vidas que llegan sin piedra al paso 150:

1. **Gasto de la piedra ya conseguida (3 de 6 vidas, el 50 % de los fallos):** `RESERVAR_PEDIDO` (`perseguir_metas.py:221-227`)
   solo reserva los objetos que figuran en `onda.ef("Peticion")` en ese latido. Pero `Recinto._requisitos` solo incluye
   en `requiere` lo que *falta* respecto al inventario actual: en cuanto IdA pica suficiente piedra para cerrar el sitio
   elegido (o se aleja y `requiere` queda vacío un solo latido), `Peticion("stone")` desaparece y `PerseguirMetas` gasta
   toda la piedra acumulada en `make_stone_pickaxe` o `place_stone` antes del paso 150.
2. **Ausencia de petición de piedra o distancia a la piedra (3 de 6 vidas):** el 84,4 % de los latidos ganados por
   `proteger: pide` piden `wood_pickaxe` o `wood` (para la cadena previa); en 2 de las 3 vidas que nunca pican piedra, la
   piedra más cercana está a 15–18 casillas (fuera de vista) y `Recinto` nunca llega a emitir `Peticion("stone")`; en la
   tercera (`g=3`) el primer `pide` llega tarde (paso 112) aún sin pico de madera.

**Arreglo mínimo propuesto (sin implementar):**
- Que `Recinto` exponga en su pieza el material **necesario para cerrar** el sitio elegido (no solo el faltante en
  `requiere`), y que `Proteger` mantenga la **reserva** de ese material mientras `cobijo` esté activo —de modo que
  `RESERVAR_PEDIDO` impida que las metas libres de `progresar` consuman la piedra ya reunida en `make_stone_pickaxe` o
  `place_stone` antes de cerrar el recinto. Solo después de cerrar esa fuga tiene sentido evaluar si hace falta buscar
  piedra cuando está a > 15 casillas.

---

## 8. Diagnóstico de fuga (B.0), arreglo mínimo v3 y puerta (encargo 64, parte B)

> Fecha: 22/12/2026. Instrumentación de solo lectura sobre las 20 vidas de Crafter (semilla 31, `--sin-herencia
> --plazo-logico 40`, hasta el paso 160), registrando cada latido en que `inv["stone"]` baja antes del paso 150.

### 8.1. Diagnóstico B.0: quién gasta la piedra antes del paso 150

- De las 20 vidas, **11** pican piedra antes del paso 150; **7** llegan con `stone > 0` al paso 150 y **4** llegan con
  `stone == 0` (todas con `dentro == False` en el paso 150).
- En total hay **30 eventos de gasto de piedra** antes del paso 150 (**39 piedras gastadas**):
  - **`S3:perseguir_metas:progresar`:** **24 latidos (80,0 %)**, **33 piedras (84,6 %)**: `place_stone` (10 latidos,
    10 piedras), `place_furnace` (3 latidos, 12 piedras), `make_stone_pickaxe` (7 latidos, 7 piedras) y
    `make_stone_sword` (4 latidos, 4 piedras).
  - **`S1:proteger:cobijo` (`place_stone` cerrando):** **6 latidos (20,0 %)**, **6 piedras (15,4 %)**.
- **Prueba directa de la fuga:** en **30 de 30 eventos (100 %)** `Peticion("stone")` estaba **vacía** (`pet={}`),
  porque `Recinto.requiere` solo contiene lo que *falta* respecto al inventario. En las 4 vidas que picaron piedra y
  llegaron con 0 al paso 150, el 100 % del gasto fue de `PerseguirMetas` (`progresar`).

### 8.2. Arreglo mínimo v3 (`RESERVAR_NECESARIO = True`)

- **`Recinto` (`ida/mundos/crafter/s1/interpretar/recinto.py`):** expone `necesita` (material total necesario para
  cerrar los accesos y cavar el sitio elegido, no solo el faltante en `requiere`).
- **`Proteger` (`ida/s1/reaccionar/estrategias/proteger.py`, interruptor `ida.s1.comun.RESERVAR_NECESARIO = True`):**
  mientras `not dentro` y `cobijo > 0`, emite también las piezas `Peticion` de `necesita`. Como `PerseguirMetas._peticiones`
  solo busca objetos con `inv < cantidad` y `RESERVAR_PEDIDO` resta todas las `Peticion` activas de `inv_progreso`, el
  material necesario queda reservado frente a `progresar` sin añadir lógica nueva en S3.
- **Sobriedad (D18) y pureza (D20):** 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias de mundo nuevas,
  0 parámetros numéricos nuevos; 1 interruptor nuevo (`RESERVAR_NECESARIO`). Identidad intacta en todos los mundos sin
  `Proteger` (MiniGrid, laboratorio, pradera 1 y 2, ajedrez, Snake, mínimo, archivos).

### 8.3. Puerta fijada antes de medir (primera etapa barata, reglas del 22/12/2026)

- **Crafter (semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, `REGISTRAR_RECINTO = True`,
  0 cortados, en número absoluto):**
  1. **Vidas con piedra al atardecer (`piedras_paso_150 > 0`):** mayor en número absoluto que `main`.
  2. **Recintos cerrados antes de la noche (`recinto_cerrado_antes_noche == True`, medida del resultado):** mayor en
     número absoluto que `main`.
  3. **Como información (no bloquean la etapa barata, pero se informan siempre):** muertes por zombi en la primera noche
     (pasos 150–270), vida (Hodges–Lehmann), logros (D17 con Holm) y **Score de Crafter con su IC 95 %**.
- **Equivalencia:** `EQUIVALENCIA: OK` con los 6 interruptores en `False` (`SIN_INERCIA_TENDENCIA`,
  `TENDENCIA_RAPIDA_SUBIDA`, `ANTICIPAR_COBIJO`, `PRIORIZAR_PETICIONES`, `RESERVAR_PEDIDO`, `RESERVAR_NECESARIO`).
