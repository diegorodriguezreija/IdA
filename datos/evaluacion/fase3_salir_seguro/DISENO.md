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

---

## 5. Diagnóstico tras el encargo 54 (las 206 salidas con poca luz) y dónde debe vivir el arreglo

> Añadido en el encargo 58 (22/12/2026) a partir de los datos guardados del encargo 54 (`datos/rama/crafter_31..33.json.gz`, medidos con el registro de `Recinto` corregido en `con_salir.py`) y la lectura del código. Sin cambios de conducta en este paso.

### 5.1. Qué muestran los datos guardados (206 salidas con `luz < 0,85` de 221 totales, 66 episodios)

- **Distribución por fase del ciclo (`paso % 300`):**
  - Atardecer (`150–199`): **95 salidas** (1 con `peligro_exterior > 0`).
  - Plena noche (`200–259`): **58 salidas** (5 con `peligro_exterior > 0`).
  - Amanecer (`260–299`): **47 salidas** (**36** con `peligro_exterior > 0`, incluidas salidas con `peligro_exterior = 1,0`, p. ej. semilla 33 ep. 22 paso 279 y semilla 31 ep. 55 paso 582).
  - Día (`0–149`, `luz < 0,85`): **6 salidas** (6 con `peligro_exterior > 0`).
  - Mediana: `paso % 300 = 200`, `luz = 0,191`, `pasos_hasta_fin = 210`.
- **Oscilador de periodo 2 pasos:** **64 de las 206 salidas** ocurren en ráfagas separadas por 2 pasos exactos (`t, t+2, t+4, ...`, p. ej. semilla 32 ep. 52 con 25 salidas entre los pasos 156 y 204; semilla 32 ep. 20 con 18 salidas entre 170 y 196; semilla 31 ep. 55 con 11 salidas entre 479 y 499). Las otras **142** son salidas aisladas (> 4 pasos de separación).

### 5.2. Por dónde sale IdA en el código aunque `SalirDelRecinto` esté en 0 latidos

El registro guardado no anota la estrategia ganadora ni `deficit_max` en cada salida (queda pendiente de añadir al registro), pero el código muestra las tres vías que siguen abiertas cuando `SalirDelRecinto.SALIR_SEGURO = True`:

1. **`Proteger.decidir` (`ida/s1/reaccionar/estrategias/proteger.py:105-111`) abre el recinto sin ninguna guarda de luz ni peligro:**
   - Mientras `cobijo > 0` (todo el atardecer, la noche y el amanecer), `Proteger` sigue activo y llama directamente a `_proponer_abrir` (línea 110) en cuanto `otras > max(cobijo, riesgo_exterior(ctx))`, sin comprobar `LUZ_MINIMA_SALIDA`, sin bloquear con `riesgo_exterior > 0` y sin exigir `DEFICIT_EMERGENCIA`.
   - Además, al estar `dentro=True`, `Recinto` emite `coste = 0,0` (`ida/mundos/crafter/s1/interpretar/recinto.py:459`), de modo que `alostasis` quita la anticipación (`cobijo = 1 − luz`). Cuando `Proteger` abre (`dentro=False`), al latido siguiente `Recinto` vuelve a ver `coste = 1` y `alostasis` vuelve a sumar la anticipación, haciendo que `cobijo` vuelva a superar a `otras` y `Proteger` vuelva a cerrar → **oscilador abrir/cerrar de periodo 2 pasos** al atardecer y de noche.
2. **Estrategias oportunistas de S3 y S2 pican una pared del recinto y derrotan a `Proteger: dentro, dormir` en el Tribunal:**
   - Cuando `Proteger` decide quedarse dentro (`proteger.py:106-109`), propone `DORMIR`/`ESPERAR` con `arousal = cobijo` y `confianza = acotar(cobijo)` (línea 108), **sin incorporar `riesgo_exterior(ctx)` ni la necesidad de esperar a luz plena**. Su puntuación en el Tribunal (`ida/core/actuar/tribunal.py:50`, `arousal·estrés + confianza·(1 − estrés)`) es simplemente `cobijo` (p. ej. `0,43` a `luz = 0,57` aunque `peligro_exterior = 1,0`).
   - Simultáneamente, las paredes del recinto (piedra, árbol, carbón) son objetos al alcance. **`PerseguirMetas`** (`ida/s3/reaccionar/estrategias/perseguir_metas.py:218-244`, impulso `progresar`: `arousal = 0,50`, `confianza = tasa_estimada ≈ 0,95`; y al servicio de una necesidad, líneas 201–208, `urgencia` hasta `0,85`), **`CogerLoUtil`** (`ida/s3/reaccionar/estrategias/coger_lo_util.py:19-27`, `arousal = 0,50`, `confianza ≈ 0,9`) y **`Explorar._util`** (`ida/s2/reaccionar/estrategias/explorar.py:72-76, 127-130`) proponen `COGER` sobre la pared adyacente. En calma (`estrés` bajo) puntúan `≈ 0,85`, y al amanecer incluso con `peligro = 1,0` (`estrés` alto) `0,50 > cobijo = 0,43`: pican la pared y rompen el recinto aunque ni `Proteger` ni `SalirDelRecinto` quieran salir. Es la única vía en el código que explica las salidas con `peligro_exterior = 1,0` (donde `max(cobijo, 1,0) >= otras` bloquea tanto a `Proteger` como a `SalirDelRecinto`).
3. **`SalirDelRecinto` con `deficit >= DEFICIT_EMERGENCIA` (`0,90`)** (`salir_del_recinto.py:54-60`): salida de emergencia permitida por diseño (no contada en `salidas_con_peligro_o_poca_luz`).

### 5.3. Dónde debe vivir de verdad el arreglo (propuesta, sin implementar)

1. **Una sola regla de permanencia y apertura en `Proteger` (`ida/s1/reaccionar/estrategias/proteger.py`) compartida con `SalirDelRecinto`:**
   - La decisión de si se puede abrir el recinto debe aplicar el mismo criterio tanto cuando `cobijo > 0` (`Proteger.decidir`, líneas 105–111) como cuando `cobijo == 0` (`SalirDelRecinto.elegible`, líneas 47–60): no abrir con `riesgo_exterior(ctx) > 0` ni con `luz < luz_minima_salida` salvo `otras >= DEFICIT_EMERGENCIA`.
   - Para mantener la pureza de `ida/s1/` (D21(2)), `luz_minima_salida` debe declararse en el `Perfil.escala` (o parámetro del cuerpo/mundo, con defecto `0.0` en mundos sin ciclo de luz), en lugar de vivir solo como constante de `SalirDelRecinto`.
2. **Fuerza de permanencia en el Tribunal (`proteger.py:108`):**
   - Cuando `Proteger` decide permanecer dentro (`max(cobijo, riesgo_exterior) >= otras`, o cuando la guarda de luz/peligro retiene al individuo dentro), la propuesta de `DORMIR`/`ESPERAR` debe llevar como arousal y confianza la fuerza efectiva de quedarse a salvo (`max(cobijo, riesgo_exterior(ctx), suelo_espera_luz)`), no solo `cobijo`. Así el Tribunal mantiene la permanencia frente a `PerseguirMetas`, `CogerLoUtil` y `Explorar` mientras haya peligro exterior o poca luz, sin necesitar reglas ad hoc ni prohibiciones de verbos.
3. **Diagnóstico antes de volver a medir:**
   - Añadir al registro `salidas_recinto` de `herramientas/evaluar_crafter.py` la acción/motivo ganador del latido de salida y `deficit_max`, para verificar que las vías (1) y (2) desaparecen por completo.

---

## 6. Rediseño implementado (encargo 59) y puerta actualizada (reglas del 22/12/2026)

> Rama `conducta/salir-seguro` con `origin/main` (`eb967853`) fusionado (`988a36f0`). Sin mediciones en este paso.

### 6.1. Los tres arreglos y sus interruptores independientes

1. **Fin del oscilador abrir/cerrar de periodo 2 (`ida/s1/comun.py`, `MANTENER_HORIZONTE_DENTRO = True`):**
   - En `alostasis`, cuando `r.carga["dentro"]` es `True` y la tendencia del cobijo sigue positiva (`t > 0`, el deterioro continúa), se conserva el `horizonte` del latido anterior (mínimo `1,0`) en lugar de ponerlo a `0,0`. Así, entrar en un refugio no borra la razón alostática para seguir dentro mientras la causa siga empeorando. Sin parámetros nuevos.
2. **Regla única de apertura compartida (`ida/s1/reaccionar/estrategias/proteger.py`, `puede_abrir_recinto`, `Proteger.SALIR_SEGURO = True` y `SalirDelRecinto.SALIR_SEGURO = True`):**
   - `Proteger.decidir` y `SalirDelRecinto.elegible` llaman a la misma función `puede_abrir_recinto`: con `deficit < DEFICIT_EMERGENCIA` (`0,90`), no se abre si `riesgo_exterior(ctx) > 0` o si `Perfil.escala.luz_minima_salida > 0` y `luz < luz_minima_salida`.
   - **Parámetro por mundo (D21(2)):** `Escala.luz_minima_salida = 0.0` por defecto en `ida/nucleo/mundo.py` y `0.85` en `MundoCrafter.perfil.escala` (`ida/mundos/crafter/adaptador.py`), manteniendo la transparencia declarada en §2 (elegido conociendo que en `crafter/env.py` el último zombi por chunk desaparece en `light > 5/6 ≈ 0,833`; heredable en la fase 4).
3. **Fuerza de permanencia dentro del recinto (`Proteger.PROTEGER_PERMANENCIA = True`):**
   - Cuando `Proteger` decide quedarse dentro (`proteger.py:143-156`), su propuesta de `DORMIR`/`ESPERAR` usa `fuerza = max(cobijo, riesgo_exterior(ctx), suelo_luz)` (reutilizando `luz_minima_salida` como `suelo_luz` cuando se espera luz plena) y `confianza = max(fuerza, 0,95)` si `fuerza > cobijo`, de modo que ninguna estrategia oportunista (`PerseguirMetas`, `CogerLoUtil`, `Explorar`) pique la pared en el Tribunal mientras tanto.
4. **Registro ampliado (`herramientas/evaluar_crafter.py`):** cada entrada de `salidas_recinto` guarda además `deficit_max`, `estrategia` y `motivo` de la acción ganadora.

- **Sobriedad (D18) y pureza (D20):** 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias de mundo nuevas; 1 parámetro de escala por mundo ya anunciado (`Escala.luz_minima_salida`, `0,0` por defecto); 3 interruptores de ablación independientes.

### 6.2. Puerta fijada antes de medir (reglas del autor del 22/12/2026)

1. **Medidas de resultado (en número absoluto, semillas de desarrollo 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, 0 cortados):**
   - **Salidas del recinto con poca luz (`luz < 0,85`) y `deficit_max < 0,90`:** reducción fuerte respecto a `main` (en número absoluto, objetivo cercano a 0; desaparecen las salidas por `Proteger` y por estrategias oportunistas).
   - **Muertes por zombi en la mañana siguiente (`pasos 271–360`):** reducción en número absoluto frente a `main`.
2. **No inferioridad en Crafter (en número absoluto o por tiempo vivido, nunca en proporciones) y Score:**
   - Vida: razón de Hodges–Lehmann **≥ 0,95** (`rama / main`).
   - Logros: ningún logro baja de forma significativa (D17 con Holm, $\alpha = 0,05$, evaluado en número absoluto / por tiempo vivido).
   - **Score de Crafter:** informada siempre con su IC 95 % para `main` y `rama`.
3. **Lista de identidad 100 % (mundos sin `cobijo` ni `Recinto`, donde `luz_minima_salida = 0,0`):**
   - Pradera 1 y 2, MiniGrid (panel y peligro, sin las dos tareas reservadas G5), laboratorio animal fases 1–2 (MiniGrid y cámara), ajedrez, Snake, mundo mínimo y mundo de archivos.
4. **Equivalencia:** `EQUIVALENCIA: OK` con `MANTENER_HORIZONTE_DENTRO = False`, `Proteger.SALIR_SEGURO = False`, `SalirDelRecinto.SALIR_SEGURO = False` y `Proteger.PROTEGER_PERMANENCIA = False`.


