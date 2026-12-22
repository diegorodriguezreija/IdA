# Fase 3 · Diseño del paso de exploración (repertorio de modos, vuelta a casa y rasgos predictivos)

> Rama `diseno/exploracion` (desde `origin/main` `945a3572`). Fecha: 21/12/2026.
> Principio rector (decisión del autor, 21/12/2026): el éxito es **sobrevivir más en sus mundos**; lo que se construye se decide pensando en la **supervivencia generalista** en el conjunto de los mundos del panel, no a la medida de uno.
> Este documento se redacta antes de modificar `ida/` y antes de ejecutar ninguna medición nueva. Los análisis de la sección A.0 proceden exclusivamente de datos ya guardados en el repositorio (`analiza_a0.py` → `resultados_a0.json`).

---

## A.0. El fallo medido en los mundos (datos guardados)

Guion de análisis de solo lectura: [`analiza_a0.py`](analiza_a0.py); salida completa: [`resultados_a0.json`](resultados_a0.json).

### A.0.1. KeyCorridor S3R2 y S3R3 (`fase2_panel` y `fase2_cierre`)

Datos de `main` en `datos/evaluacion/fase2_panel/datos/s3r{2,3}_main_{31,32}.json.gz` (250 episodios por tarea) y `datos/evaluacion/fase2_cierre/datos/minigrid/rama/` (800 episodios por tarea):

| Conjunto | Episodios | Éxitos | Fallos antes de llave | Casillas visitadas (mediana, fallos antes llave) | `casillas_ultimas_60` (mediana) | Repetición `pasos / casillas` (mediana; media) | Abren ≥ 1 puerta | Paso 1.ª puerta (mediana) | `seguir_en_movimiento` + `explorar` (% latidos) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S3R2 (`fase2_panel`, `main`) | 250 | 94 (37,6 %) | **151 / 156** (96,8 %) | **5,0** (rango 3–5) | 5,0 | **54,0** (63,8) | 74,2 % (112/151) | **166,0** / 270 | 72,0 % + 22,2 % = **94,2 %** |
| S3R3 (`fase2_panel`, `main`) | 250 | 63 (25,2 %) | **185 / 187** (98,9 %) | **7,0** (rango 5–7) | 7,0 | **38,6** (39,7) | 93,0 % (172/185) | **154,5** / 270 | 68,0 % + 26,5 % = **94,5 %** |
| S3R2 (`fase2_cierre`) | 800 | 277 (34,6 %) | **501 / 523** (95,8 %) | **5,0** (rango 3–5) | 5,0 | **54,0** (52,6) | 89,0 % (todos) | **170,0** / 270 | 67,6 % + 21,8 % = **89,4 %** |

**Lectura del fallo:**
1. Más del **96 %** de los fallos ocurren **antes de encontrar la llave**.
2. En S3R2 el organismo queda atrapado en **3 a 5 casillas** durante 270 pasos (54 pasos por casilla de mediana); en S3R3, en **5 a 7 casillas** (38,6 pasos por casilla).
3. El **94 % de los latidos** se consumen en `seguir_en_movimiento · MOVER` y `explorar · MOVER` oscilando en el pasillo inicial: en el 25,8 % de los fallos de S3R2 ni siquiera abre una puerta, y cuando la abre tarda **155–166 pasos** de mediana (más de la mitad del presupuesto de 270 pasos), y aun abierta la puerta vuelve a rebotar en el pasillo sin recorrer las salas adyacentes.

### A.0.2. La pradera 1 (`origin/conducta/buscar`, encargo 44 A.1, y `fase2_cierre`)

Datos de `origin/conducta/buscar:datos/evaluacion/fase3_paso1/a1/ida_{sin,con,buscador}.json` (30 vidas por agente, semillas 31–33) y `datos/evaluacion/fase2_cierre/datos/pradera/rama/pradera_600*.json.gz` (300 vidas con manual):

| Agente (Pradera 1) | Vidas | Nunca ven el agua | Pasos (mediana, sin ver agua) | Casillas distintas (mediana) | Desplaz. máx. (mediana) | Dist. agua inicial (mediana) | Repetición `pasos/casillas` | `noop` (% acciones) | `moverse` (% acciones) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| IdA `main` sin manual | 30 | **11 (36,7 %)** | 269,0 | 60,0 | 37,0 | 16,0 | 3,54 | **66,7 %** | 33,0 % |
| IdA `main` con manual | 30 | **9 (30,0 %)** | 269,0 | 69,0 | 37,0 | 15,0 | 3,90 | **66,8 %** | 31,7 % |
| Buscador guionizado | 30 | **2 (6,7 %)** | 201,5 | **176,0** | 39,0 | 17,0 | **1,15** | 7,9 % | **90,3 %** |
| IdA `fase2_cierre` (con manual) | 300 | 135 sin trago (**45,0 %**) | 269,0 (vs 424,0 con trago) | — | — | — | — | — | — |

**Lectura del fallo:**
1. Un tercio de las vidas de IdA **nunca ve el agua** aunque el río esté a **15–16 casillas** de mediana al nacer.
2. En esas vidas, el **66,8 %** de las acciones son `noop` (`ninguna` ganadora) porque `Explorar` se apaga en cuanto `hambre >= 0,6` (comida o agua ≤ 2 de 9) y descansa 10 de cada 20 latidos por agotamiento; cuando se mueve, repite 3,5–3,9 pasos por casilla.
3. En la rama `conducta/buscar` (encargo 44), activar búsqueda sin calma redujo `noop` (0,53 → 0,23 sm; 0,45 → 0,21 cm) y bajó las vidas sin ver agua (124 → 89 sm; 114 → 85 cm sobre 300), pero la mediana de vida siguió en **269 / 359 pasos** (< 600) porque la búsqueda sin rumbo persistente ni vuelta a casa dispersa al organismo lejos de los recursos conocidos cuando aprieta la otra necesidad.

### A.0.3. FourRooms (`origin/diseno/fase3-paso2`, encargo 46, semillas 65–66)

200 episodios pareados por condición entre `main` (`945a3572`) y `conducta/buscar` (`26a106d2`):

| Condición | Éxito `main` | Éxito `buscar` | Diferencia pareada (ganados / perdidos) | `seguir_en_movimiento` (`main` → `buscar`) | `alimentarse · MOVER` (`main` → `buscar`) | Casillas en episodios ganados (`main` → `buscar`, mediana) |
|---|---:|---:|---:|---:|---:|---:|
| Con manual (`cm`) | 72,0 % (144/200) | **90,0 %** (180/200) | **+18,0 pp** (37 / 1) | 34,4 % → **24,7 %** | 10,7 % → **14,6 %** | 53,0 (fallo en 100 p.) → 49,0 (éxito en 84 p.) |
| Sin manual (`sm`) | 48,0 % (96/200) | **78,0 %** (156/200) | **+30,0 pp** (61 / 1) | 47,2 % → **34,2 %** | 0,0 % → **3,6 %** | — |

**Qué explica la mejora:**
- **Con manual (+18,0 pp):** la parte (b) de la cara (ii) en `SeguirEnMovimiento` (`origin/conducta/buscar:ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:55-68`) sustituye el paseo local por novedad (que volvía a salas recién visitadas al caducar `OLVIDO_NOVEDAD = 50`) por pasos hacia `ir_a_la_frontera` con probabilidad `u` cuando `hambre > 0,3`. El agente cruza puertas entre salas y alcanza la meta antes del límite de 100 pasos.
- **Sin manual (+30,0 pp):** a lo anterior se suma la cara (i) (acercamiento a objetos no probados bajo privación), que hace que IdA se acerque a la meta verde y la pruebe con `COMER` (sube `alimentarse · MOVER` de 0,0 % a 3,6 %).

### A.0.4. Diagnóstico común

En los tres mundos aparecen tres carencias distintas pero acopladas:
1. **Exploración sin estructura temporal ni espacial:** `Explorar` solo corre en calma y se corta por agotamiento; `SeguirEnMovimiento` elige localmente por novedad que caduca cada 50 primitivas sin rumbo persistente ni modulación por el estado interno.
2. **Falta de vuelta a casa / a lo conocido cuando la necesidad aprieta:** alejarse para explorar sin poder volver de forma fiable a un recurso conocido mata al organismo por la segunda necesidad (sed tras comer, o comida tras beber).
3. **Ceguera a señales visibles que predicen recursos o zonas nuevas:** puertas cerradas en MiniGrid, orilla junto al río en la pradera, arena junto al agua en Crafter.

---

## A. Lo existente y la comprobación sobre beber en la memoria episódica

### A.1. Inventario de lo existente en `main` (`945a3572`) y en `origin/conducta/buscar`

| Pieza | Ubicación exacta | Qué hace hoy | Limitación frente a los fallos de A.0 |
|---|---|---|---|
| `Explorar` (S2) | `ida/s2/reaccionar/estrategias/explorar.py:14-73` | En `calma(ctx)` (`hambre < 0,6`, peligro < 0,3), propone `MOVER` hacia `ctx.espacio.ir_a_la_frontera(ctx)` (l. 45) o, si no hay, hacia el vecino con mayor `novedad - peligro + valor_lugar` (l. 36-50). | Apagada en cuanto cualquier necesidad pasa de 0,6 (`ida/sistemas/motivacion.py:18-23`); sometida al ciclo de agotamiento de estrategia (30 latidos + 10/10); no distingue modos (patrulla local vs excursión vs dispersión). |
| `SeguirEnMovimiento` (S1) | `ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:13-56` | Último recurso en mundos sin `Verbo.ESPERAR` (MiniGrid, lab; l. 49). Elige el vecino con mejor `(orden_lugar - 1,5·peligro, novedad)` y desempata al azar (l. 33, 55). | No tiene rumbo persistente ni memoria de frontera: cuando `novedad` se iguala o caduca (50 primitivas), oscila en 3–7 casillas (KeyCorridor). En `conducta/buscar` se le añadió `ir_a_la_frontera` con prob. `u` si `u > 0,3`, que mejoró FourRooms (+18/+30 pp) pero bajó KeyCorridor (−2,5/−3,0 pp) y falló Celda B por techo del aparato. |
| `Valoracion.novedad` | `ida/s1/sentir/valoracion.py:81,270-273,307-309` | `novedad = 1,0` si nunca visitada, o `min(1, (t - ultima) / OLVIDO_NOVEDAD)` con `OLVIDO_NOVEDAD = 50,0` primitivas. | 50 primitivas es corto para excursiones largas: en un pasillo o una pradera, una casilla visitada hace 50 pasos vuelve a valer 1,0, induciendo bucles. |
| `MapaLocal` y `ir_a_la_frontera` | `ida/cuerpos/cuadricula/s1/interpretar/mapa_local.py:33-85`; `ida/cuerpos/cuadricula/mapa.py:67-168` | Mantiene `MapaCuadricula` (`casillas`, transitables, no probadas, transformaciones) y BFS hasta la frontera más cercana o casilla no probada (`MAX_RUTA_MAPA = 40`). | BFS siempre elige la frontera más cercana (en orden fijo `VECINAS = ((1,0), (-1,0), (0,1), (0,-1))`, l. 9), sin rumbo persistente ni preferencia por alejarse/volver; `ir_por_el_mapa` (l. 20-64) tiene tope `MAX_RUTA_MAPA = 40` pasos. |
| `Localizacion` (CORE) | `ida/core/memoria/localizacion.py:27-61` | Registra `Memoria.donde[clase] = ubicacion` (el último lugar donde se vio cada clase, sin caducidad de 150 latidos). | Solo guarda **una** ubicación por clase (la más reciente) y solo navega con `Memoria.ruta(aqui, destino)` sobre el grafo de transiciones (`RecordarComida`, l. 95). |
| `RecordarComida` (S2) | `ida/s2/reaccionar/estrategias/recordar_comida.py:16-172` | Con `hambre >= 0,35`, peligro `< 0,4` y **ningún objeto con `nutritivo >= 0,3` a la vista** (l. 76), navega hacia `donde_esta(clase)` para clases `Relacion.NUTRITIVO` (confianza ≥ 0,55) y ordena con `Valoracion.recordadas` (l. 38-69). | **Bloqueo crítico:** en l. 76, cualquier objeto nutritivo a la vista (p. ej. un arbusto con bayas cuando la necesidad es **sed**) apaga `RecordarComida` entera. Además, en `Valoracion._fuentes` (l. 189) y `Valoracion._lugares` (l. 298), `_nutritivo_sin_ambiguedad(ctx)` (l. 238) es `False` en mundos con 2+ necesidades nutritivas (pradera, Crafter), así que las piezas recordadas fuera de vista nunca entran en el gradiente. |

### A.2. Comprobación concreta: ¿entra beber en la memoria episódica, o solo COMER?

Comprobado directamente en el código (no supuesto):

1. **¿Entra beber en `MemoriaEpisodica`?** **Sí, pero de forma indirecta y con tres limitaciones graves:**
   - Ni la pradera (`ida/mundos/pradera/adaptador.py:298`) ni Crafter (`ida/mundos/crafter/adaptador.py:505`) tienen `Verbo.BEBER`: ambos modelan beber con `Verbo.COMER` sobre la clase `rio` o `agua`.
   - Al beber, ambos adaptadores elevan `delta["alimentacion"]` además de `delta["agua"]` (`ida/mundos/pradera/adaptador.py:345-349`; `ida/mundos/crafter/adaptador.py:586-587`).
   - En `Memoria.aprender` (`ida/nucleo/memoria/proposiciones.py:758-761`), `nutre = delta.get("alimentacion", 0.0) > 0.0 or delta.get("energia", 0.0) > 0.0`; al ser `verbo == Verbo.COMER`, `exito=True` y `nutre=True`, llama a `valioso(clase, verbo)` (l. 740-745) y añade `(clase, Verbo.COMER)` a `ap.valiosos`.
   - `MemoriaEpisodica.aprender` (`ida/core/memoria/memoria_episodica.py:79-84`) lee `ap.valiosos` y registra `Episodio(objetivo, clase, Verbo.COMER, Relacion.NUTRITIVO, pos, ctx.latido, VALIOSO)`.
2. **Qué NO entra en `MemoriaEpisodica` (y por qué lo visto por Opus en fase 2, paso 4, `INFORME_PREVIO.md` §1 —«Solo COMER»— expone un límite general):**
   - **Cualquier acción sin pieza objetivo de `Exterocepcion`** (`memoria_episodica.py:72-73`: `if not objetivo or not clase: return`): **`Verbo.DORMIR`** (satisface `cansancio` / `energia`) nunca entra en la memoria episódica, por lo que no se recuerda dónde se descansó o refugió con éxito.
   - **Acciones `COGER` y `USAR` que no suben una necesidad nutritiva** (`proposiciones.py:787-788`): confirman `Relacion.UTIL`, pero **no** entran en `ap.valiosos` ni en `MemoriaEpisodica` (salvo si además `sacia=True` en l. 773). Llaves, puertas abiertas, mesas de trabajo o recursos de refugio quedan fuera.
   - **Pérdida de identidad de la necesidad en el episodio:** `memoria_episodica.py:84` etiqueta **todo** episodio con `Relacion.NUTRITIVO`, sin guardar qué necesidades concretas subieron (`subieron`, ya calculado en `ida/core/latido.py:288` y pasado a `Memoria.aprender`, `proposiciones.py:712`).
   - **Caducidad a los 150 latidos:** `Episodios.caducar` (`ida/nucleo/memoria/episodios.py:75-78`) borra todo episodio con más de `Proposicion.TAU_OLVIDO = 150` latidos.
3. **Qué haría falta para recordar en general todo lo que satisface una necesidad:**
   - **En `Aprendizaje` (`proposiciones.py:740-778`):** añadir a `ap.valiosos` (o a un campo general `ap.satisfacciones: List[Tuple[str, Verbo, Tuple[str, ...]]]`) cualquier acción con `subieron` no vacío (cualquier necesidad declarada en `Perfil.necesidades` que haya subido, sea `hambre`, `sed`, `cansancio`, `salud` o `cobijo`, independientemente de que el verbo sea `COMER`, `DORMIR`, `USAR` o `COGER`).
   - **En `Episodio` (`episodios.py:33-42`) y `MemoriaEpisodica.aprender` (`memoria_episodica.py:72-84`):** permitir que la clave sea la ubicación propia si la acción no tiene pieza objetivo (p. ej. `DORMIR` en un refugio: `objetivo = ctx.ubicacion()`), y guardar `necesidades: Tuple[str, ...]` en el `Episodio` en lugar de fijar siempre `Relacion.NUTRITIVO`.
   - **En la lectura (`RecordarComida` / futura `VolverAConocido`):** filtrar los episodios y `Memoria.donde` por la necesidad activa del impulso (`impulso in e.necesidades` o `Aliestesia.satisfaccion(clase)[impulso] >= SATISFACE_MIN`), y **no apagar** la vuelta al recurso de la necesidad `X` solo porque haya a la vista un recurso de la necesidad `Y` (corrigiendo `recordar_comida.py:76`).

---

## B. El diseño

### B.1. Repertorio de modos de exploración (sin nombrar mundos ni clases)

La selección de modo depende únicamente de dos señales internas y perceptivas disponibles en todo organismo:
- **`peligro`**: máximo rasgo `peligro` percibido (`_peligro(ctx)`).
- **`u_max`**: máxima intensidad entre las necesidades declaradas sin recurso elegible a la vista (`intensidades(ctx)`).
- **`t_hallazgo`**: latidos transcurridos desde la última satisfacción de una necesidad o hallazgo de un objeto útil/nutritivo (`ap.valiosos` o confirmación de `UTIL`).

Se definen **cinco modos** (un único selector general `ModoExploracion` que modula el desplazamiento exploratorio tanto en `Explorar` como en `SeguirEnMovimiento`, sustituyendo el apagado binario de `calma`):

| Modo | Condición (estado interno + percepción) | Patrón de movimiento | Base biológica |
|---|---|---|---|
| **M0 · No explorar (seguridad)** | `peligro >= 0,3` (o dormido) | No propone exploración; ceden `Huir` / `Sobresalto` / `Refugiarse`. | Prioridad defensiva / congelación o huida ante depredador (Blanchard y Blanchard, 1989; Fanselow, 1994 — *por comprobar* cita exacta). |
| **M1 · Patrulla cerca de casa (saciado y tranquilo)** | `peligro < 0,3` y `u_max < 0,30` (calma real) y `t_hallazgo > W_ARS` | Recorrido corto alrededor del ancla conocida (`hogar` o última posición con recurso), prefiriendo vecinos no visitados recientemente dentro de un radio `R_PATRULLA` (escala del mundo o `alcance_gradiente / 2`), sin alejarse indefinidamente. | Patrulla territorial y actualización del mapa local en animales saciados; comportamiento de base segura (*home-base behavior*, Eilam y Golani, 1989). |
| **M2 · Búsqueda local tras hallazgo (ARS)** | `peligro < 0,3` y `t_hallazgo <= W_ARS` (tras comer, beber o hallar algo útil/nutritivo) | Giros cerrados y cobertura densa en la vecindad inmediata del hallazgo (alta tasa de giro, bajo desplazamiento neto) para agotar o descubrir el parche local. | *Area-Restricted Search* (ARS): tras capturar una presa o hallar comida, los animales aumentan la tasa de giro y reducen la velocidad de desplazamiento para explotar recursos agregados en parches (Tinbergen, Impekoven y Franck, 1967; Kareiva y Odell, 1987; Hills, 2006). |
| **M3 · Excursión en bucles con rumbo persistente (necesidad moderada sin pista)** | `peligro < 0,3` y `0,30 <= u_max < 0,70` y sin recurso elegible a la vista | Mantiene un **rumbo persistente** (`heading` elegido hacia frontera no visitada, con baja probabilidad de cambio de dirección mientras avance por terreno nuevo, inhibición de retorno real sobre las últimas `W_MEM` casillas) durante una excursión acotada (`L_BUCLE` pasos), evitando repetir casillas ya visitadas. Al acabar el bucle o subir la necesidad a un recurso conocido, enlaza con B.2 (vuelta). | Caminata aleatoria correlacionada (*correlated random walk*, Kareiva y Shigesada, 1983) y exploración en bucles desde la base (*looping excursions* / *central-place foraging*, Orians y Pearson, 1979; Wehner y Srinivasan, 1981). |
| **M4 · Dispersión en recorridos largos casi rectos (necesidad alta o escasez)** | `peligro < 0,3` y `u_max >= 0,70` y sin recurso elegible a la vista | Abandona el bucle local: rumbo casi recto con persistencia máxima hacia la frontera más lejana del centro de masas visitado (penalizando volver atrás), maximizando área nueva por paso. Si hay un recurso conocido para la necesidad crítica, B.2 compite con M4 (y gana si es alcanzable). | Transición de búsqueda intensiva a extensiva / huida de parche agotado (*giving-up time* y *marginal value theorem*, Charnov, 1976; recorridos balísticos bajo privación severa, Viswanathan et al., 1999 — *por comprobar* detalle de Lévy vs balístico en mamíferos). |

**Integración con `Explorar` y `SeguirEnMovimiento`:**
- En mundos con `Verbo.ESPERAR` (pradera, Crafter, mínimo, archivos, Snake), `Explorar` deja de exigir `calma(ctx)` para los modos M3 y M4 (solo exige `peligro < 0,3` y no tener recurso elegible para la necesidad activa), eliminando el 66,8 % de `noop` observado en A.0.2.
- En mundos sin `Verbo.ESPERAR` (MiniGrid, laboratorio), `SeguirEnMovimiento` aplica el mismo selector de modo (M1–M4) sobre los vecinos transitables y la frontera del `MapaCuadricula`, sustituyendo el desempate puramente local de `OLVIDO_NOVEDAD = 50`.

### B.2. Vuelta a casa (o a lo conocido) cuando la necesidad aprieta

**Problema predicho para la pradera 2 (`docs/HOJA_DE_RUTA.md`, nota del 21/12/2026):**
Los episodios de `MemoriaEpisodica` caducan a los **150 latidos** (`Proposicion.TAU_OLVIDO`, `episodios.py:77`) y la consolidación está aparcada. Una excursión de ida y vuelta con una noche de por medio supera fácilmente los 150 latidos.

**Diseño de la vuelta a casa (general, sobre `RecordarComida` existente — D18):**
1. **Separar la navegación por necesidad (corregir el bloqueo de `recordar_comida.py:76`):** `RecordarComida` es elegible para un impulso `I` (p. ej. `sed`) siempre que **no haya a la vista ningún objeto que satisfaga `I`** (`satisface_de(ctx, o)[I] >= SATISFACE_MIN`), aunque sí haya a la vista objetos que satisfagan otra necesidad `J` (p. ej. `hambre`).
2. **Doble respaldo de memoria (jerarquía biológica hipocampo episódico → mapa espacial por clase):**
   - **Nivel 1 (episódico / trabajo, < 150 latidos):** posición exacta de la pieza recordada cuya satisfacción incluye `I` (o `Episodio` de `I`, una vez generalizado A.2). Ventaja: distingue instancias (p. ej. arbusto lleno frente a arbusto vacío recién agotado).
   - **Nivel 2 (semántico-espacial de la vida, sin caducidad de 150 latidos):** `Memoria.donde[clase]` (`Localizacion`, `localizacion.py:45-61`) y `MapaCuadricula.casillas` (`ir_por_el_mapa`, `mapa.py:20-64`, ampliando o encadenando con el grafo de lugares si la distancia supera `MAX_RUTA_MAPA = 40`, mediante orientación hacia el vector del destino recordado cuando no cabe en el BFS de 40 pasos). Así, aunque el episodio concreto caduque tras 150 latidos durante una excursión con noche, el organismo sigue sabiendo **en qué dirección y lugar** vio la clase que satisface `I` (el agua o la mancha de casa).
   - **Ancla de hogar (`Memoria.hogar`, ya existente en `ida/nucleo/memoria/lugares.py`):** si una necesidad sube por encima de un umbral de retorno (`u >= U_RETORNO`, p. ej. 0,55) durante M3 y no hay un destino específico mejor para `I`, el organismo retorna hacia el ancla donde satisfizo necesidades anteriormente (`hogar` o centro de recursos conocidos) antes de arriesgarse a una excursión sin retorno.
3. **Relación con la consolidación:** si la medida en la pradera 2 muestra que el Nivel 2 (`donde` + vector al destino) no basta para distinguir arbustos vacíos de llenos tras > 150 latidos (visitas en vano recordadas altas), entonces la evidencia empírica pedirá retomar la consolidación antes del paso 4.

### B.3. Aprender rasgos visibles que predicen un recurso (y dirigirse a ellos)

**Problema común:** en la pradera, `orilla` linda con `rio`; en Crafter, `arena` linda con `agua`; en MiniGrid (KeyCorridor), `puerta_cerrada` separa el pasillo de salas con frontera/llave. Ninguna de estas clases satisface una necesidad directamente, pero **predicen** encontrar un recurso o territorio nuevo al acercarse o interactuar.

**Mecanismo general (condicionamiento de segundo orden / prominencia de señales, sin nombrar mundos ni clases):**
1. **Aprendizaje de contigüidad espacial y transición (`Predictivo`, sección nueva o extensión ligera de `Aliestesia`/`MapaCuadricula` — D18):**
   - Cada vez que el organismo percibe una clase `R` que cree valiosa (`NUTRITIVO`, `UTIL`, o satisface una necesidad) —o descubre una frontera nueva tras `USAR` una clase `C`—, anota para cada clase visible `C` en su vecindad inmediata (distancia ≤ 2 casillas, o la clase sobre la que acaba de ejecutar `USAR`) un conteo de co-ocurrencia frente a su tasa base de aparición:
     $$\Delta P(R \mid C) = P(R \text{ cerca} \mid C \text{ presente}) - P(R \text{ cerca} \mid C \text{ ausente})$$
     con el mismo esquema de contingencia de Rescorla (1968) ya implementado en `Satisface` (`ida/s1/interpretar/apetencia.py:18-51`), con previo nulo y peso `PREVIO = 3,0` (sin parámetros nuevos de forma).
   - Una clase `C` no peligrosa y no refutada se considera **señal predictiva** de `R` (o de novedad/frontera) si $\Delta P > \theta_{\text{pred}}$ (`SATISFACE_MIN = 0,3`, mismo umbral ya existente).
2. **Uso en la exploración (solo en M3 y M4, cuando no hay recurso directo `R` a la vista):**
   - Si existe una clase `C` a la vista (o en el mapa local) con $\Delta P(\text{necesidad activa} \mid C) \ge 0,3$, `C` actúa como **submeta exploratoria** (atrae el movimiento hacia `C` en lugar de una frontera genérica).
   - Si además `C` ha demostrado que `USAR` sobre ella abre paso a casillas no vistas (`MapaCuadricula` aprende transformaciones de `USAR`, `mapa_local.py:46-48`), en M3/M4 el organismo prioriza acercarse y `USAR` `C` cuando las casillas transitables locales están ya exploradas.
3. **Base biológica:** condicionamiento de segundo orden y atribución de saliencia incentiva a señales predictivas (*sign-tracking* / aprendizaje de indicios ambientales, Rescorla, 1980; Berridge y Robinson, 1998 — *por comprobar* cita exacta de *sign-tracking* en navegación).

### B.4. Generalidad (D18, D20, D21(2)) y contabilidad de sobriedad

- **D20 (sin nombrar mundos ni clases):** ninguna regla de B.1, B.2 ni B.3 nombra `pradera`, `minigrid`, `crafter`, `rio`, `orilla`, `arena`, `puerta`, `llave` ni ninguna clase de ningún mundo. Todo se expresa en términos de `Perfil.necesidades`, `Verbo`, `MapaCuadricula`, `Exterocepcion`, `Aliestesia` y `MemoriaEpisodica`.
- **D18 (sobriedad):**
  - **Componentes nuevos:** 0 (se modifican `Explorar`, `SeguirEnMovimiento`, `RecordarComida`, `MemoriaEpisodica`, `Valoracion` y `MapaCuadricula`).
  - **Piezas propias de mundo nuevas:** 0 en todos los mundos del panel (trinquete intacto).
  - **Parámetros generales nuevos (mínimos, fijos antes de medir):**
    1. `U_MODO_MEDIO = 0,30` (ya existe en `motivacion.py` / `conducta/buscar` como umbral de necesidad sin pista).
    2. `U_MODO_ALTO = 0,70` (umbral de transición M3 → M4, dispersión).
    3. `W_ARS = 12` latidos (ventana de búsqueda local tras hallazgo, M2).
    4. `L_BUCLE = 25` pasos (longitud máxima de excursión antes de girar/volver en M3).
    5. `P_GIRO_M3 = 0,15` y `P_GIRO_M4 = 0,05` (persistencia direccional en M3 y M4).
  - **Parámetros por mundo según D21(2):** ninguno nuevo inicialmente; la escala espacial ya existe en `Perfil.escala.alcance_gradiente` (16 por defecto). Si en la implementación hiciera falta escalar `R_PATRULLA` o `L_BUCLE`, se derivará de `alcance_gradiente` (ya declarado por cada mundo con razón ecológica), nunca ajustado midiendo.
- **D18.4 y D18.5 (versión del panel entero, `mundo/pradera2`):** cada subpaso informará el antes y el después de Componentes, estrategias, piezas propias y parámetros en todo el panel, y demostrará mejora (o no empeoramiento) en al menos un mundo no usado para diseñarlo (p. ej. Crafter / FourRooms / MiniGrid respecto a la pradera).

### B.5. Firmas y ablaciones separables

Cada una de las tres piezas lleva su propio interruptor de ablación y su firma independiente:

| Pieza | Interruptor | Firma medible (qué demuestra que la pieza actúa) | Qué debe pasar con la ablación (`False`) |
|---|---|---|---|
| **1. Modos de exploración** (M1–M4) | `MODOS_EXPLORACION = True` | En el aparato de laboratorio (parte C): (a) desplazamiento neto y rectitud crecen monótonamente `saciado (M1) < moderada (M3) < alta (M4)`; (b) tras un hallazgo (M2), la tasa de giro sube y el desplazamiento en los 20 pasos siguientes cae frente a sin hallazgo. | Desaparece la separación entre condiciones (rectitud y desplazamiento iguales en moderada y alta; sin ARS tras hallazgo). |
| **2. Vuelta a casa / a lo conocido** | `VUELTA_CONOCIDO = True` | Tras vaciar o alejarse de un recurso conocido de necesidad `I`, al subir `I` (incluso con un recurso de otra necesidad `J` a la vista y tras > 150 latidos), la tasa de retorno directo al recurso `I` supera significativamente a la ablación. | El organismo queda bloqueado junto al recurso `J` o busca al azar sin volver a `I`; la ventaja de retorno desaparece. |
| **3. Rasgos predictivos** | `RASGOS_PREDICTIVOS = True` | En un entorno donde una señal neutra `C` precede/linda sistemáticamente con un recurso `R` (o abre acceso a territorio nuevo), tras exposición previa el organismo se dirige a `C` (o ejecuta `USAR` sobre `C`) significativamente más que hacia una señal control `C'` no correlacionada. | Preferencia por `C` frente a `C'` cae al nivel de azar (0,50). |

### B.6. Orden de implementación por ganancia esperada (añadido de revisor y director)

Las tres piezas se implementan, miden y fusionan **por separado**, cada una en su propia rama desde `main` y con su propia puerta, de modo que si una falla no frene a las demás:

1. **Subpaso 3.1 · Modos de exploración con rumbo persistente y sin repetir (M0–M4):**
   - *Ganancia esperada:* mayor impacto inmediato en el conjunto del panel — elimina el 66,8 % de `noop` y la repetición en la pradera 2, reproduce y supera la ganancia de FourRooms (+18/+30 pp), y reduce la oscilación en KeyCorridor tras abrir puerta.
   - *Puerta propia:* (i) firma de modos en el aparato de laboratorio de la parte C (sin techo) + desaparición en ablación; (ii) FourRooms no inferior a `conducta/buscar` (con y sin manual); (iii) pradera 2: más vidas encuentran segunda mancha y menos `noop`, sin regresión en Crafter ni fases 1–2.
2. **Subpaso 3.2 · Vuelta a casa y memoria general de necesidades (A.2 + B.2):**
   - *Ganancia esperada:* permite volver al agua/hogar tras excursiones de > 150 latidos y desbloquea `RecordarComida` cuando hay otro recurso a la vista; esencial para supervivencia larga en la pradera 2 y en Crafter.
   - *Puerta propia:* (i) firma de retorno en laboratorio/pradera con distractor de otra necesidad y demora > 150 latidos + ablación; (ii) en pradera 2, aumento de vueltas a casa y de mediana de vida; (iii) no regresión en MiniGrid, Crafter ni fases 1–2.
3. **Subpaso 3.3 · Rasgos visibles que predicen un recurso o frontera (B.3):**
   - *Ganancia esperada:* ataca el atasco previo a la primera puerta en KeyCorridor S3R2/S3R3 (hoy 155–166 pasos de mediana hasta abrir la 1.ª puerta), y acelera el hallazgo del río (`orilla → rio`) y del agua en Crafter (`arena → agua`).
   - *Puerta propia:* (i) firma de señal predictiva `C` vs control `C'` + ablación; (ii) mejora en KeyCorridor S3R2/S3R3 (menos pasos hasta la 1.ª puerta y mayor tasa de éxito); (iii) no regresión en pradera 2, FourRooms, Crafter ni fases 1–2.

---

## C. La prueba animal de la cara (ii) y de los modos (sin techo)

### C.1. Comprobación en el código del entorno y del adaptador

- **Por qué falló la Celda B del paso 1:** `origin/conducta/buscar:datos/evaluacion/fase3_paso1/lab_paso1.py:55` usó `EntornoExtincion` con `tamano=31`, `agente=[15, 15]` y `pausa=150`. La pared está a 14 casillas en cada eje (distancia Manhattan máxima = 28). En 150 pasos, incluso un agente moderado alcanza la pared (26–28) en todas las condiciones → **techo geométrico**.
- **Qué permite el código hoy (verificado, no supuesto):**
  - `EntornoExtincion` (`ida/mundos/minigrid/laboratorio/entornos.py:113-160`) acepta cualquier entero `tamano` en `grid_size=int(tamano)` (l. 160), cualquier `agente=(x, y)` (l. 155) y cualquier bloque `{"fase": ..., "pausa": T, "nivel": nivel}` en `fases` (`programa` y `fijaciones`, l. 81-110).
  - `MundoLaboratorio` (`ida/mundos/minigrid/laboratorio/adaptador.py:29-46`) hereda `MundoMiniGrid`: declara `Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo")` (`adaptador.py:232`), no declara `Verbo.ESPERAR` (`adaptador.py:457`), y usa `nivel` del entorno como alimentación (`laboratorio/adaptador.py:92-96`).
  - La observación en MiniGrid (`MiniGridEnv.gen_obs`) recorta una vista fija de 7×7 alrededor del agente, por lo que el coste por paso es $O(1)$ aunque `tamano=125`.

### C.2. Aparato propuesto: Arena Abierta Sin Techo (`Celda M`) y Prueba ARS (`Celda ARS`)

1. **Celda M (modos M1 / M3 / M4 según privación, sin techo geométrico):**
   - **Entorno:** `ID_EXTINCION` (`MundoLaboratorio(..., comer="toggle")`), sin cambios en `ida/`.
   - **Geometría:** `tamano = 125`, `agente = [62, 62]`, `rumbo = 3`, `comedero = [62, 0]` (nunca visible ni alcanzable), `gasto = 0,0`, `fases = [{"fase": "M", "pausa": 60, "nivel": nivel}]`.
   - **Imposibilidad matemática de techo:** la distancia mínima a cualquier pared es **61 casillas > 60 pasos**. Ni siquiera un agente que ejecute 60 `forward` seguidos sin girar llega a tocar la pared.
   - **Condiciones (3 niveles de privación fija):**
     - `saciado` (`nivel = 95,0`, $u = 0,05$ → M1 patrulla local),
     - `moderada` (`nivel = 40,0`, $u = 0,60$ → M3 bucles con rumbo persistente),
     - `alta` (`nivel = 8,0`, $u = 0,92$ → M4 dispersión casi recta).
   - **Métricas por vida (60 pasos):**
     - `desplazamiento_max`: distancia Manhattan máxima desde `[62, 62]` (techo físico = 60, nunca alcanzado por la pared).
     - `desplazamiento_final`: distancia Manhattan al inicio en el paso 60.
     - `rectitud`: `desplazamiento_final / max(1, pasos_avance)` $\in [0, 1]$.
     - `cobertura`: `casillas_distintas / max(1, pasos_avance)` $\in (0, 1]$.
   - **Firma (doble contraste, $\alpha = 0,01$, margen $\pm 3,0$ casillas en desplazamiento y $\pm 0,10$ en rectitud):**
     1. `alta − moderada > 3,0` casillas en `desplazamiento_max` (y `rectitud` mayor en `alta`).
     2. `moderada − saciado > 3,0` casillas en `desplazamiento_max` (y `cobertura` mayor en `moderada` que en `saciado`).
   - **Ablación (`MODOS_EXPLORACION = False`):** ambos contrastes caen a `no aparece` (en `main`, `moderada` y `alta` producen trayectorias idénticas o indistinguibles).

2. **Celda ARS (búsqueda en la zona tras hallazgo, M2):**
   - **Entorno:** `ID_EXTINCION`, `tamano = 125`, `comedero = [62, 0]`, `agente = [62, 1]`, `rumbo = 3` (mirando al comedero), `nivel = 40,0`, `gasto = 0,0`, `racion = 10,0`, con el alimento conocido en ambas condiciones (manual de 1 hecho: `forma` es `NUTRITIVO` para `hambre`, porque ARS mide búsqueda tras hallar comida conocida, no primer contacto).
   - **Dos condiciones (corregidas en el encargo 58 tras ver en `PILOTO.md` que con `intervalo = 1`, `ventana = 5` y sin alimento conocido solo 15/30 vidas comían):**
     - `con_hallazgo`: 1 ensayo con `intervalo = 0`, `ventana = 2`, `alimenta = True` (comedero presente delante desde `t = 0`; come en `t = 1`, `nivel: 40 → 50`, y en `t = 2` vuelve a `nivel = 40,0`) seguido de `pausa = 30` pasos.
     - `sin_hallazgo`: `pausa = 30` pasos sin comedero (control pareado desde la misma posición y con el mismo manual mínimo).
   - **Sin techo:** en 30 pasos desde `[62, 1]`, las tres direcciones libres (oeste, este, sur) tienen 61–123 casillas libres; ningún agente toca la pared en 30 pasos.
   - **Firma ($\alpha = 0,01$, margen $\pm 2,0$ casillas en desplazamiento y $\pm 0,10$ en tasa de giros):** en los 20 pasos posteriores al hallazgo (`t = 1..20`), `desplazamiento_20(sin_hallazgo) − desplazamiento_20(con_hallazgo) > 2,0` y `tasa_giros(con_hallazgo) > tasa_giros(sin_hallazgo) + 0,10`.

### C.3. Bloque de variantes reservado (sin usar)

- Comprobado libre en todas las ramas remotas el 21/12/2026: `5090–5129` (fase 2), `5130–5159` (fase 3, paso 2 en `diseno/fase3-paso2`), `5160–5179` (fase 3, paso 1 en `conducta/buscar`).
- **Bloque reservado para este paso:** **`5180–5189`** (anotado en `docs/HOJA_DE_RUTA.md`, sin usar; reservado para la variante con `forma="bola"` y orientación inicial rotada `rumbo=1` de las celdas M y ARS).

---

## D. Predicciones por mundo (escritas antes de implementar)

### D.1. Tabla de necesidades declaradas por cada mundo (verificada en el código y en `origin/conducta/buscar`)

| Mundo | Necesidades declaradas (`Perfil.necesidades`) | ¿Declara `Verbo.ESPERAR`? | Cómo evoluciona la necesidad durante el episodio | Modo que puede actuar |
|---|---|---|---|---|
| **MiniGrid (KeyCorridor, FourRooms, etc.)** | `hambre` (`alimentacion`, umbral 100, rasgo `"nutritivo"`) (`ida/mundos/minigrid/adaptador.py:232`) | **No** (`adaptador.py:457`) | `alimentacion = 100 · (1 − step / max_steps)` (`adaptador.py:346`): $u = \text{step}/\text{max\_steps}$ sube linealmente de `0,0` a `1,0`. | **M1** ($0 \le u < 0,30$), **M3** ($0,30 \le u < 0,70$), **M4** ($u \ge 0,70$). No hay peligro en KeyCorridor/FourRooms. |
| **Pradera 2** | `hambre` (`comida`, 95, `"nutritivo"`), `sed` (`agua`, 95, `"nutritivo"`), `cansancio` (`energia`, 60), `salud` (`vitalidad`, 100) (`ida/mundos/pradera/perfil.py:23-28`) | **Sí** (`adaptador.py:298`) | Comida y agua bajan continuamente; nace junto al hogar (5 arbustos) y agua. Al vaciar el hogar, `hambre` sube sin pista; de noche/lobos aparece `peligro`. | **M0** (lobos), **M1** (saciado cerca del hogar), **M2** (tras hallar baya/agua), **M3** (excursión a 2.ª mancha), **M4** (escasez severa) + **B.2** (vuelta a casa/agua) + **B.3** (`orilla → rio`). |
| **Crafter** | `hambre` (`comida`, 95, `"nutritivo"`), `sed` (`agua`, 95, `"nutritivo"`), `cansancio` (`energia`, 60), `salud` (`vitalidad`, 100), `cobijo` (`cobijo`, 100) (`ida/mundos/crafter/adaptador.py:224-226`) | **Sí** (`adaptador.py:505`) | Comida, agua y energía bajan; `cobijo` cae al anochecer; zombis/esqueletos generan `peligro`. | **M0** (zombis/noche), **M1–M4** de día + **B.2** (vuelta a agua/vaca/refugio) + **B.3** (`arena → agua`). |
| **Ajedrez** | Sin necesidades nutritivas (`Perfil` sin `comida`/`agua`) | **No** | No hay exploración espacial. | **Sin cambio** (no actúa). |
| **Snake** | `hambre` (`alimentacion`) | **Sí** (`adaptador.py:256`) | La comida está siempre a la vista (`nutritivo > 0`). | **Sin cambio** (siempre hay recurso elegible a la vista; M3/M4 no se activan). |

### D.2. Predicciones detalladas, elección que cambia y contador de solo lectura

1. **KeyCorridor S3R2 y S3R3 (`max_steps = 270`, 1 necesidad `hambre`, sin `ESPERAR`):**
   - **Qué modo actúa:** M1 en los primeros ~81 pasos ($u < 0,30$); M3 entre pasos ~81 y ~189 ($0,30 \le u < 0,70$); M4 en pasos ~189–270 ($u \ge 0,70$).
   - **De dónde viene la mejora (distinguiendo subpasos):**
     - Con **Subpaso 3.1 (modos)** solo: ganancia **pequeña a moderada (+3 a +10 pp)**, porque mientras las puertas estén cerradas el pasillo solo tiene 3–7 casillas transitables; la ganancia viene de que, en el 74–93 % de los episodios fallidos donde ya abre al menos una puerta, el rumbo persistente y la no repetición hacen que **entre en la sala recién abierta** en vez de volver a oscilar en el pasillo.
     - Con **Subpaso 3.3 (rasgos predictivos)** añadido: ganancia **grande (+15 a +30 pp)**, porque aprende `puerta_cerrada → frontera/sala nueva` al ejecutar `USAR`, reduciendo el tiempo hasta la primera puerta (hoy 155–166 pasos) y eliminando los episodios que mueren sin abrir ninguna puerta.
   - **Elección que cambia:** en `SeguirEnMovimiento` (tras abrir puerta), elegir el paso que cruza hacia la sala nueva en vez de retroceder al pasillo; en 3.3, elegir `USAR puerta_cerrada` en vez de rebotar en el pasillo.
   - **Contadores de solo lectura:** `elecciones_cambiadas_modo`, `casillas_visitadas_antes_llave`, `paso_primera_puerta`, `pct_fallos_antes_llave`, `repeticion_pasos_por_casilla`.

2. **FourRooms (`max_steps = 100`, 1 necesidad `hambre`, sin `ESPERAR`):**
   - **Qué modo actúa:** M1 en pasos 0–30; M3 en pasos 30–70; M4 en pasos 70–100. No hay puertas cerradas ni peligro.
   - **Predicción:** **no inferior a `conducta/buscar`** ($\ge 90\%$ con manual, $\ge 78\%$ sin manual; mejora $\ge +15$ pp sobre `main`), y con menor varianza porque el rumbo persistente evita re-entrar a la sala recién recorrida.
   - **Elección que cambia:** al cruzar un vano entre salas, continuar en el rumbo de la sala nueva en vez de girar de vuelta hacia la sala anterior al caducar `OLVIDO_NOVEDAD`.
   - **Contadores:** `elecciones_cambiadas_modo`, `salas_distintas_visitadas`, `reentradas_sala`, `pasos_a_meta`.

3. **Pradera 2 (`hogar=True`, 4 necesidades, con `ESPERAR`):**
   - **Qué modo actúa:** M1 cerca del hogar mientras quedan bayas y agua; M2 al encontrar una segunda mancha (explotarla antes de irse); M3 en excursiones en bucle cuando se vacía el hogar o falta agua; M4 si la privación llega a $\ge 0,70$; M0 ante lobos.
   - **Predicción:**
     - **Subpaso 3.1 (modos):** mayor porcentaje de vidas que comen de una **segunda mancha** antes de morir y fuerte bajada de `noop` (de ~66 % a < 25 %); riesgo de que sin 3.2 mueran por sed al alejarse demasiado del agua.
     - **Subpaso 3.2 (vuelta a casa):** aumento claro de `vueltas_a_casa` (al agua/hogar) y **aumento de la mediana de vida** (objetivo: acercarse al rango > 600 pasos).
     - **Subpaso 3.3 (rasgos predictivos):** aprendizaje de `orilla → rio`, menor tiempo hasta el primer trago en vidas que se alejan del río.
   - **Elección que cambia:** sustituir `noop` por desplazamiento en bucle (3.1); en sed con bayas a la vista, elegir `MOVER` hacia el río recordado en vez de quedarse en el arbusto o esperar (3.2); acercarse a `orilla` cuando hay sed sin río a la vista (3.3).
   - **Contadores:** `elecciones_cambiadas_modo`, `pct_noop_con_necesidad`, `pct_segunda_mancha`, `vueltas_a_casa_exitosas`, `paso_primer_bocado_otra_mancha`, `muertes_por_necesidad_conocida`.

4. **Crafter (5 necesidades, con `ESPERAR`):**
   - **Dos signos explícitos (no se apuesta por un único signo sin medir):**
     - **Signo positivo:** en día y con hambre/sed sin recurso a la vista, M3/M4 y B.2 reducen las muertes por sed/hambre y facilitan encontrar vacas/agua; B.3 (`arena → agua`) acelera el acceso al agua.
     - **Signo negativo:** mayor exploración sin buena vuelta a casa o cerca del anochecer aumenta la exposición a zombis/esqueletos (como se vio en el encargo 45: ~70 % de las muertes en Crafter son por zombis de noche). Por eso M0 debe respetar `peligro >= 0,3` y no explorar con `cobijo` bajo (noche).
   - **Elección que cambia:** en día con sed/hambre sin recurso a la vista, moverse en bucle (M3) o volver al agua recordada (B.2) en vez de `ESPERAR`.
   - **Contadores:** `elecciones_cambiadas_modo`, `muertes_sed_hambre`, `muertes_zombi_noche`, `pasos_lejos_agua`, `vida_mediana_pasos`, `score`.

---

## E. Sintéticos y presupuesto de tiempo de máquina (noche completa)

### E.1. Sintéticos escritos (sin ejecutar)

En [`sinteticos/`](sinteticos/):
- [`entorno_sintetico.py`](sinteticos/entorno_sintetico.py): simuladores ligeros de las tres firmas (1) Arena abierta sin techo (`tamano=125`, `T=60`, `saciado`/`moderada`/`alta` + ARS `T=30` con/sin hallazgo); (2) Retorno con distractor y demora > 150 pasos; (3) Señal predictiva `C` frente a control `C'`.
- [`agentes_sinteticos.py`](sinteticos/agentes_sinteticos.py): agentes guionizados para calibrar cada firma (`azar`, `local_como_main`, `modos_completo`, `solo_m1_m3`, `vuelta_completa`, `sin_vuelta`, `predictivo_completo`, `sin_predictivo`).
- [`evaluar_sinteticos.py`](sinteticos/evaluar_sinteticos.py): ejecuta 5 réplicas de 60 vidas por agente y condición, calcula diferencias pareadas con IC 95 % ($\alpha = 0,01$) y emite veredictos (`aparece` / `no aparece` / `sin potencia`).
- [`test_sinteticos.py`](sinteticos/test_sinteticos.py): test unitario rápido de invariantes (sin techo, determinismo por semilla, formato de salida; **sin ejecutar** en este encargo).

**Veredictos esperados (escritos antes de ejecutar):**

| Prueba | Agente | Contraste principal | Veredicto esperado |
|---|---|---|---|
| **Celda M** (modos) | `modos_completo` | `alta − moderada > 3,0` y `moderada − saciado > 3,0` (desplaz.) | **aparece** en ambos (5/5 réplicas); 0 toques de pared |
| **Celda M** | `local_como_main` (ablación) | `alta − moderada` | **no aparece** (5/5) |
| **Celda M** | `azar` | `alta − moderada` y `moderada − saciado` | **no aparece** (5/5) |
| **Celda ARS** (M2) | `modos_completo` | `desplaz_20(sin) − desplaz_20(con) > 2,0` y `giros(con) > giros(sin) + 0,10` | **aparece** (5/5) |
| **Celda ARS** | `local_como_main` / `azar` | ídem | **no aparece** (5/5) |
| **Firma 2** (vuelta) | `vuelta_completa` | tasa de retorno a `I` con distractor `J` y demora > 150 > `sin_vuelta` + 0,25 | **aparece** (5/5) |
| **Firma 2** | `sin_vuelta` (ablación) | tasa de retorno vs `azar` | **no aparece** (5/5) |
| **Firma 3** (predictivo) | `predictivo_completo` | preferencia `C` vs `C'` > 0,50 + 0,15 | **aparece** (5/5) |
| **Firma 3** | `sin_predictivo` (ablación) | preferencia `C` vs `C'` | **no aparece** (5/5) |

### E.2. Estimación del tiempo de máquina (planificación de una noche con cola de reserva)

Suponiendo 3 procesos paralelos (plazo lógico 40, 0 latidos cortados, sin `pytest` simultáneo):

| Bloque | Qué se mide | Volumen | Tiempo estimado (wall-clock, 3 proc.) | Prioridad / Cola |
|---|---|---|---:|---|
| **1. Sintéticos (Parte E)** | `evaluar_sinteticos.py` (3 firmas × 5 réplicas × 60 vidas) | ~3 600 vidas simuladas | **~1–2 min** | Obligatorio primero (valida los instrumentos) |
| **2. Piloto `main` en Celda M y ARS** | `MundoLaboratorio` (`tamano=125`, 60 pasos), 30 vidas × 5 cond. | 150 vidas IdA | **~4–6 min** | Obligatorio antes de implementar 3.1 |
| **3. Puerta Subpaso 3.1 (Lab + FourRooms + Pradera 2)** | Celda M + ARS (60 vidas × 5 cond. × 2 ver.) + FourRooms (200 ep × 2 cond. × 2 ver., sem. 31–32) + Pradera 2 (90 vidas × 2 ver., sem. 31–33) | 600 lab + 800 FR + 180 pradera | **~35–50 min** | Bloque principal noche |
| **4. Regresión 3.1 (Crafter humo + KeyCorridor + fases 1–2)** | Crafter humo (31–33, 20 000 pasos × 2) + KeyCorridor S3R2/S3R3 (250 ep × 2) + extinción/RD regresión | 6 Crafter + 1000 KC + lab reg. | **~60–80 min** | Bloque principal noche |
| **5. Cola de reserva (Subpaso 3.2 y 3.3)** | Piloto y puerta de 3.2 (vuelta a casa en pradera 2 + Crafter) y 3.3 (rasgos predictivos en KeyCorridor + pradera 2) | ~1 500 vidas/ep | **~90–120 min** | Cola de reserva si 3.1 pasa limpio |
| **Total planificado (3.1 completo)** | Bloques 1–4 | — | **~1,8–2,3 horas** | Cabe con holgura en una noche |
| **Total con cola de reserva (3.1 + 3.2/3.3)** | Bloques 1–5 | — | **~3,5–4,5 horas** | Noche completa |
