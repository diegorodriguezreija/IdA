# Fase 2 · Panel de rendimiento (F2-12): diseño de los pilotos de `main` en KeyCorridor

> **Encargo 41 · Parte A (escrito antes de medir).**
> **Rama:** `datos/panel-pilotos`, salida desde `origin/main` (`5dd8b485`, posterior a `f7afe4e1`).
> **Documentos que mandan:** `docs/HOJA_MEDIO_PLAZO.md` (5.0, punto 6: panel de rendimiento), `docs/PROTOCOLO_MINIGRID.md` y `docs/PENDIENTES.md` (F2-12).
> **Alcance:** este diseño fija las medidas, la configuración y las reglas de decisión del piloto de `main` en `MiniGrid-KeyCorridorS3R2-v0` y `MiniGrid-KeyCorridorS3R3-v0` **antes** de ejecutar ninguna medición. Las predicciones del cierre de fase no se fijan aquí: se redactarán con el piloto delante y requerirán la aprobación del autor y del revisor.
> **Nota de validez del piloto:** el `main` medido (`5dd8b485`) no incluye el arreglo del giro entre dos lugares (F2-19, en curso en otra rama, aún sin fusionar). Por tanto, este piloto sirve para comprobar techo, suelo, actuación de la fase 2 y variabilidad, **no** como línea base del cierre de fase.

---

## 1. Medidas específicas de memoria en KeyCorridor (S3R2 y S3R3)

La tabla del panel (`docs/HOJA_MEDIO_PLAZO.md`, línea 123) asigna a `MiniGrid-KeyCorridorS3R2-v0` y `MiniGrid-KeyCorridorS3R3-v0` dos medidas específicas de memoria —**volver a explorar lo ya visto** y **buscar lo ya visto**— y deja el **éxito** como medida secundaria. Todas las definiciones operativas abajo salen exclusivamente de campos que el adaptador de MiniGrid (`ida/mundos/minigrid/adaptador.py`, `_anotar_hitos` en líneas 538–558 y `diagnostico()` en líneas 560–577) y la herramienta de evaluación (`herramientas/evaluar_minigrid.py`, `HITOS` en líneas 97–98 y `fila` en líneas 271–276) ya registran por episodio, sin modificar código de `ida/`.

### 1.1. Volver a explorar lo ya visto (`M1`)

- **Definición operativa:**
  - **Medida principal (`revisita`):** razón de pasos del entorno por casilla distinta visitada en el episodio:
    $$\text{revisita} = \frac{\text{pasos}}{\text{casillas\_visitadas}}$$
    donde `pasos` es el contador de pasos del entorno (`adaptador.py:480, 569`; `evaluar_minigrid.py:272`) y `casillas_visitadas` es el cardinal del conjunto de posiciones reales visitadas (`adaptador.py:285, 556, 577`; `evaluar_minigrid.py:98`). Como `visitadas` se inicializa con la posición de nacimiento, `casillas_visitadas >= 1` siempre.
  - **Medida diagnóstica complementaria (`casillas_ultimas_60`):** número de casillas distintas visitadas en los últimos 60 pasos (`adaptador.py:557, 577`; `evaluar_minigrid.py:98`), que detecta bucles o reexploración local al final del episodio.
- **Qué memoria refleja:**
  - IdA ya dispone antes de la fase 2 de un mapa local de casillas vistas (`MapaCuadricula.casillas`, `ida/cuerpos/cuadricula/memoria.py:16`), un mapa topológico de lugares (`ida/nucleo/memoria/lugares.py`) y memoria espacial de visitas con inhibición de retorno (`Valoracion.visitas`, `OLVIDO_NOVEDAD = 50` primitivas en `ida/s1/sentir/valoracion.py:81, 85, 301–303`, usada por `SeguirEnMovimiento` en `ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:33`).
  - La fase 2 añade la memoria de trabajo (`MemoriaTrabajo`, sección `activo`, capacidad 4, `ida/core/memoria/memoria_trabajo.py`) y la memoria episódica (`MemoriaEpisodica`, sección `episodios`, horizonte 150 latidos, `ida/core/memoria/memoria_episodica.py`), que registran sucesos por pieza (`id`) tras el juicio de `Memoria.aprender` (`valioso`, `sin_valor`, `peligroso`) y sesgan la competición en `Valoracion` solo para `Relacion.NUTRITIVO` (`ida/s1/sentir/valoracion.py:119, 126, 140`).
  - Por tanto, `M1` refleja primariamente la memoria espacial previa (mapa local + novedad espacial) y solo recogería efecto de la fase 2 si los recuerdos de piezas concretas redujeran las vueltas por salas ya visitadas.
- **Sentido esperado con la fase 2 (si actúa):** **bajada** de `revisita` (menos pasos invertidos en repasar casillas ya vistas) y, en episodios que agotan el tiempo, **subida** de `casillas_ultimas_60`.

### 1.2. Buscar lo ya visto (`M2`)

- **Definición operativa:**
  - **Medida principal (`pasos_a_llave_cens`):** pasos del entorno hasta coger la llave por primera vez, censurados en el tope del episodio (`max_pasos = 270` en S3R2 y S3R3, `minigrid/envs/keycorridor.py:89`):
    $$\text{pasos\_a\_llave\_cens} = \begin{cases} \text{primera\_llave} & \text{si } \text{primera\_llave} \neq \text{None} \\ \text{max\_pasos} & \text{en otro caso} \end{cases}$$
    donde `primera_llave` es el paso en que `carrying.type == "key"` por primera vez (`adaptador.py:546–547, 575`; `evaluar_minigrid.py:97`). Se informa junto con la proporción de episodios en que se coge la llave (`tasa_llave`) y la media condicional en quienes la cogen (`pasos_a_llave`).
  - **Medida complementaria del retorno a la puerta con llave (`pasos_tras_llave`):** sobre los episodios con `primera_llave is not None`, los pasos desde que coge la llave hasta el final del episodio (`pasos - primera_llave`, censurados en `max_pasos - primera_llave` si no logra el objetivo; y aparte solo en los episodios con `exito == True`).
- **Qué memoria refleja:**
  - IdA ya dispone antes de la fase 2 de **un lugar por clase** (`Memoria.donde`, `ida/nucleo/memoria/almacen.py:41` y `ida/nucleo/memoria/lugares.py:99–104`), que guarda la última ubicación donde se vio cada clase (`llave`, `puerta_con_llave`, `bola`) y permite planificar rutas con `Memoria.ruta` y `MapaCuadricula.vecinos_de_lugar` desde `PerseguirMetas` (`ida/s3/reaccionar/estrategias/perseguir_metas.py`).
  - Como la fase 2 (`MemoriaTrabajo` y `MemoriaEpisodica`) solo registra sucesos juzgados por `Memoria.aprender` y solo sesga `Relacion.NUTRITIVO` en `Valoracion`, mientras que en KeyCorridor el único suceso que sacia el hambre es cumplir el objetivo final (`COGER bola`, que termina inmediatamente el episodio en `adaptador.py:492–498`), `M2` refleja sobre todo `Memoria.donde` y el mapa de lugares. El piloto comprobará empíricamente (apartado 3.2) si la fase 2 llega a activarse o cambiar alguna decisión en estas tareas.
- **Sentido esperado con la fase 2 (si actúa):** **bajada** de `pasos_a_llave_cens` y de `pasos_tras_llave` (y **subida** de `tasa_llave`).

### 1.3. Medida secundaria: éxito

- **Definición operativa:** `tasa_exito` (% de episodios con `exito == True`, es decir `causa_fin == "objetivo"`, `adaptador.py:568`; `evaluar_minigrid.py:293`), con IC 95 % de Wilson (`evaluar_minigrid.py:163–170`).
- **Sentido esperado con la fase 2 (si actúa):** **subida** de `tasa_exito` (o no inferioridad si la celda pasa a «no inferior»).

---

## 2. Configuración del piloto

Según `docs/PROTOCOLO_MINIGRID.md`:

- **Manual:** **con manual** (configuración principal de `docs/PROTOCOLO_MINIGRID.md`, líneas 11 y 69: «Tres configuraciones: **con manual**, **sin manual** (`--sin-manual`) y **azar** (`--azar`)»; «**Regla, por tarea y con manual**»). En KeyCorridor, la misión (`pick up the {color} {obj_type}`, plantilla `M06` de `ida/mundos/minigrid/minigrid_manual.json:156–174`, válida para S3R2 y S3R3 por `PROTOCOLO_MINIGRID.md`, regla 4.2, líneas 55–58) solo entra como meta del organismo con manual (`adaptador.py:63–64`). Sin herencia y con el arquetipo Equilibrado (`PROTOCOLO_MINIGRID.md`, línea 11).
- **Tareas:** `MiniGrid-KeyCorridorS3R2-v0` y `MiniGrid-KeyCorridorS3R3-v0` (esta última es tarea reservada en `evaluar_minigrid.py:93`, por lo que requiere `--reservada`, sin usar semillas reservadas).
- **Semillas y episodios por semilla:** solo semillas de desarrollo (`docs/PROTOCOLO_MINIGRID.md`, líneas 15–19 y 25; encargo 41):
  - **Semilla 31:** 50 episodios (`PROTOCOLO_MINIGRID.md`, línea 17).
  - **Semilla 32:** 200 episodios (`PROTOCOLO_MINIGRID.md`, línea 18).
  - **Total por tarea y versión:** 250 episodios pareados (50 + 200).
  - Quedan **prohibidas** las semillas de fin de fase (MiniGrid 89–92, Crafter 125–131), las de validación ya gastadas (41, 42, 51, 52), el linaje 3110–3119, 5090–5129 y desde 6000.
- **Duración por episodio:** `max_steps = 30 * 3**2 = 270` pasos del entorno (`minigrid/envs/keycorridor.py:89`), con tope de **20 latidos por paso** (`LATIDOS_POR_PASO = 20`, `herramientas/evaluar_minigrid.py:109`, `docs/PROTOCOLO_MINIGRID.md`, línea 11), es decir, hasta 5 400 latidos por episodio.
- **Plazo lógico:** `--plazo-logico 40` (`docs/PROTOCOLO_MINIGRID.md`, línea 11), con requisito estricto de **0 latidos cortados** en todos los episodios y procesos.

---

## 3. Qué debe decir el piloto y reglas de decisión (fijadas antes de medir)

### 3.1. Techo y suelo

Para cada celda (`KeyCorridorS3R2`, `KeyCorridorS3R3`) se evalúa si `main` está en el techo o en el suelo de cada medida sobre los 250 episodios de desarrollo (semillas 31 + 32). Si una medida cae en techo o suelo, **no sirve tal cual** para exigir mejora:

| Medida | Criterio de suelo (sin margen o sin señal) | Criterio de techo (ya saturada al máximo) |
|---|---|---|
| `M1`: `revisita` (`pasos / casillas_visitadas`) | Mediana de `casillas_visitadas <= 3` **o** `>= 90 %` de los episodios agotan `max_pasos` con desviación estándar `sd < 0,05 * media` | Media `revisita <= 2,5` **o** `>= 90 %` de los episodios con `revisita <= 2,5` |
| `M2`: `pasos_a_llave_cens` (pasos, rango `[1, 270]`) | `tasa_llave <= 5 %` (`>= 95 %` de episodios censurados en 270 pasos) | `tasa_llave >= 95 %` **y** media de `pasos_a_llave <= 15` pasos |
| `M2` comp.: `pasos_tras_llave` | `< 15` episodios con `primera_llave is not None` (insuficiente para estimar `sd`) | Media `<= 15` pasos con `tasa_exito >= 95 %` |
| Secundaria: `tasa_exito` (%) | `tasa_exito <= 5 %` | `tasa_exito >= 95 %` |

### 3.2. Si la fase 2 actúa (`main` frente a `main` sin memorias de fase 2)

Se comparan, de forma pareada en los mismos 250 episodios (semillas 31 y 32):
- **`main` (`5dd8b485`):** con `MemoriaTrabajo.ACTIVA = True` y `MemoriaEpisodica.ACTIVA = True`, instrumentado en solo lectura con los contadores de los pasos 2 y 3 (combinando en un guion auxiliar de solo lectura los ganchos de `datos/evaluacion/fase2_paso2/opcionB/medicion/contadores.py` y `datos/evaluacion/fase2_paso3/contadores.py`, sin alterar ningún valor devuelto).
- **`main` apagado:** el mismo código ejecutado con un envoltorio temporal en memoria (sin editar ni commitear `ida/`) que fija `MemoriaTrabajo.ACTIVA = False` y `MemoriaEpisodica.ACTIVA = False` antes de lanzar `evaluar_minigrid.py`.

**Contadores que se registran en `main`:**
- **Paso 2 (`MemoriaTrabajo`):** `comparacion`, `orden_lugares`, `destino_cambiado`, `orden_cosa`, `lector_gradiente`, `lector_necesidad`, `propuestas_recordada`, `rc_ordena`, `reaferente`, `entradas_borradas_reaferente`, más `registros_mt` (entradas escritas en `activo`).
- **Paso 3 (`MemoriaEpisodica`):** `lugares`, `destino`, `cosa`, `recordadas`, `compite_nulo`, `umbral` (debe ser 0), `suceso_valioso`, `suceso_nulo`, `suceso_danino`, `caducados_o_desplazados`, `maximo_guardados`, `latidos`.

**Definición de «casi no actúa» y regla de paso a «no inferior» (`HOJA_MEDIO_PLAZO.md`, línea 123):**
- Sea `latidos_efecto` el número de latidos distintos en los que cualquiera de las dos memorias cambia una lectura de valoración, competición o destino (unión de los conjuntos de latidos de `comparacion`, `orden_lugares`, `destino_cambiado`, `orden_cosa`, `lector_gradiente`, `lector_necesidad`, `rc_ordena` del paso 2 y `lugares`, `destino`, `cosa`, `recordadas` del paso 3), y sea `pct_latidos_efecto = 100 * latidos_efecto / latidos_totales`.
- Sea `ep_distintos` el número de episodios (sobre 250 pareados) en los que `main` y `main` apagado difieren en `pasos`, `exito`, `casillas_visitadas` o `primera_llave`.
- **Regla:** se declara que la memoria de fase 2 **casi no actúa** en una celda si:
  1. `pct_latidos_efecto < 0,1 %` (menos de 1 latido de cada 1 000 en que alguna de las dos memorias cambia algo), **o**
  2. `ep_distintos < 3` sobre 250 episodios (`< 1 %` de los episodios cambian).
- **Consecuencia:** toda celda en la que se cumpla la regla pasa automáticamente de **«mejora»** a **«no inferior»** para el cierre de la fase 2.

### 3.3. Variabilidad, mejora mínima detectable (MMD) y tamaño para el cierre

Para cada medida en cada celda (sobre los 250 episodios de desarrollo de `main`, y desglosado por semilla 31 y 32):
- Se calcula media, desviación estándar (`sd`), mediana e IQR (`Q1`–`Q3`).
- Para un diseño pareado bilateral con $\alpha = 0{,}05$ y potencia $1 - \beta = 0{,}80$ ($z_{0{,}975} + z_{0{,}80} = 2{,}802$):
  - **Medidas continuas (`M1`, `M2`):** usando como estimación conservadora de la desviación estándar de diferencias pareadas $s_d = \text{sd}_{\text{main}}$ (cota superior cuando la correlación pareada $\rho \ge 0{,}5$, o bien la `sd` pareada empírica si es mayor):
    $$\text{MMD}(N) = 2{,}802 \cdot \frac{s_d}{\sqrt{N}}, \qquad N(\Delta) = \left\lceil \left(\frac{2{,}802 \cdot s_d}{\Delta}\right)^2 \right\rceil$$
    Se informará la MMD alcanzable con $N = 800$ episodios (4 semillas de fin de fase 89–92 × 200 episodios, siguiendo `PROTOCOLO_MINIGRID.md`, línea 19) y con $N = 400$ (2 semillas × 200), así como el tamaño $N$ necesario para detectar un cambio relativo del 10 % de la media de `main`.
  - **Proporción (`tasa_exito`, y criterio de no inferioridad de `PROTOCOLO_MINIGRID.md`, línea 81):** para el margen de no inferioridad de −5 pp en proporción pareada (límite inferior del IC 95 % de Newcombe > −5 pp), se estima la semiamplitud esperada del IC 95 % con $N = 800$ (y con $N = 400$) bajo tasa $p$ de `main` y correlación pareada conservadora ($\rho = 0$ como cota máxima y $\rho = 0{,}5$ como referencia), comprobando si $N = 800$ (4 semillas × 200 episodios) basta para tener potencia ≥ 80 % frente al margen de −5 pp.

---

## 4. Salida que entregará el piloto para el cierre

Al concluir la parte B, el informe del piloto (`datos/evaluacion/fase2_panel/INFORME_PILOTOS.md`) entregará para cada celda (`KeyCorridorS3R2` y `KeyCorridorS3R3`):

1. **Tabla de techo y suelo** por medida (`M1`, `M2`, `pasos_tras_llave`, `tasa_exito`), aplicando los criterios del apartado 3.1.
2. **Tabla de actuación de la fase 2:** todos los contadores de los pasos 2 y 3, `latidos_efecto`, `pct_latidos_efecto`, `ep_distintos` frente a `main` apagado, y veredicto de la regla 3.2 (si permanece en «mejora» o pasa a «no inferior»).
3. **Tabla de variabilidad y diseño del cierre:** por celda y medida, la media y `sd` en desarrollo (31, 32 y 31+32), la MMD con $N = 800$ (y $N = 400$), el tamaño propuesto en episodios × semillas para las semillas de fin de fase (89–92), y el rol final de la celda («mejora» o «no inferior»).
4. **Sin predicciones fijadas todavía:** las predicciones concretas del cierre (y cualquier actualización de la tabla del panel) quedarán para después de revisar el piloto, pendientes de aprobación del autor y del revisor.
