# Mapa de cobertura · Medidor, techos y ayudas (encargo 81)

Herramientas en `herramientas/mapa/` para medir la cobertura de IdA en cinco mundos distintos (`minimo`, `snake` simulado, `ajedrez`, `crafter` y `pradera`) sin tocar `ida/` ni `herramientas/arnes/`.

## Uso del medidor

```bash
python -m herramientas.mapa.medir \
    --mundo minimo snake ajedrez crafter pradera \
    --linajes 20 --vidas 60 --semilla 7031 \
    --condicion todas \
    --tope-latidos 1000 \
    --plazo-logico 40 \
    --salida /ruta/fuera/del/repo
```

- `--mundo`: uno o varios entre `minimo`, `snake`, `ajedrez`, `crafter`, `pradera`, o `todos`.
- `--condicion`: una o varias entre `v2`, `v2_sin_aprender`, `v2_sin_herencia`, `azar`, `anterior_con_herencia`, `anterior_sin_herencia`, `techo`, o `todas` (las 6 condiciones de IdA/azar). Todas se ejecutan **sin manual**.
- Si un mundo no ofrece actos en `Repertorio` a la v2 (hoy: `minimo`, `snake` y `ajedrez`, a la espera del repertorio general del encargo 80), el guion registra `"ofrece_actos_v2": false`, emite un aviso y no inventa ningún acto. Cuando llegue el encargo 80, el medidor funcionará sin cambios.
- Salida en `--salida`:
  - `<mundo>/<condicion>.json`: datos deterministas (sin tiempos de reloj) con cada vida (`semilla`, `latidos`, `latidos_cortados`, `pasos`, `causa_muerte`, `llego_al_tope`, `ofrece_actos_v2`, `actos_por_tipo`, `metrica_principal`, `metrica_mundo`), la primera vida informada aparte (`primera_vida`) y los linajes uno por fila (`linajes`).
  - `linajes.csv`: tabla plana con una fila por `(mundo, condicion, linaje)` para localizar linajes hundidos.
  - `tiempos.json`: duración real y `ms_por_latido` de cada bloque (fuera del JSON determinista).

## Tabla de techos

| Mundo | Métrica principal | Cómo se fija el techo | Referencia / valor |
| --- | --- | --- | --- |
| `minimo` | Latidos vividos (y bayas comidas) | Jugador guionizado en `herramientas/mapa/techos.py` (`ejecutar_techo_minimo`), con las mismas reglas de `Soma`: conoce todas las bayas y lobos, nunca come setas, ataca al lobo si está adyacente, come bayas y duerme si baja el descanso. | Alcanza el tope (`1000` latidos en 6/6 vidas de comprobación, semilla 7031). |
| `snake` (`simulado=1`) | Puntos (y pasos) | Jugador guionizado en `herramientas/mapa/techos.py` (`ejecutar_techo_snake`): BFS seguro hacia la comida comprobando que la cola sigue alcanzable tras comer; si no, sigue el espacio libre hacia la cola. | Con tope de 1000 pasos: `62,5` puntos medios (6/6 vidas vivas hasta el tope, semilla 7031). Límite teórico del tablero 21×15 sin tope de pasos: 311–312 puntos (315 casillas menos 3 iniciales). |
| `ajedrez` | Resultado (`VICTORIA`=1, `TABLAS`=0,5, `DERROTA`=0) | **Sin guion.** El adaptador (`ida/mundos/ajedrez/__init__.py:107`, `rival.py:29-65`) juega por defecto con blancas contra `RivalLocal(dificultad=2)`: negamax con poda alfa-beta a **2 ply**, evaluando solo material (P=100, N=320, B=330, R=500, Q=900) más un pequeño bono por centro, con jugadas barajadas por semilla. | Techo razonable frente a `RivalLocal(dificultad=2)`: **1,0 (100 % victorias)**; un buscador a ≥3–4 ply o con táctica básica derrota de forma sistemática a un 2-ply puramente material. |
| `crafter` | Crafter Score (`exp(mean(ln(1 + s_i))) - 1` sobre los 22 logros) | **Sin guion.** Referencias documentadas en el repositorio (`docs/historico/FASE_GENERALIZACION_CRAFTER.md:25-33` y `README.md:107-109`): | Humanos expertos: **50,5 ± 6,8 %** (Hafner, 2021). Referencias adicionales del repo: EMERALD (10M pasos) 58,1 %; SPRING (GPT-4) 27,3 %; IdA anterior con manual estricto 20,74 ± 0,60 % (`docs/RESULTADOS_VIGENTES.md:9`); DreamerV3 (1M pasos) 14,5 ± 1,6 %; DreamerV2 (1M) 10,0 ± 1,2 %; Aleatorio 1,6 %. |
| `pradera` | Pasos vividos | Jugador guionizado en `herramientas/mapa/techos.py` (`ejecutar_techo_pradera`): conoce todo el mapa 96×96, huye de los lobos cercanos, busca agua y arbustos con bayas por BFS evitando lobos y duerme cuando baja la energía. | `1000` / `1000` pasos con tope 1000 (6/6 vidas) y `2974,8` / `3000` pasos con tope 3000 (semilla 7031; techo teórico del episodio: `LONGITUD_DEFECTO = 3000`). |

## Tabla de ayudas de los adaptadores

Qué da ya resuelto cada adaptador hoy (sin modificarlos). En el núcleo v2, `ida/core/montaje.py:86-90` **no** monta opcionales ni estrategias del registro del mundo (solo el cuerpo y sensores de `CORE.Sentir`), mientras que la IdA anterior (`nucleo="actual"`) sí los monta.

| Mundo | Ayudas en la observación / rasgos declarados (llegan a v2 y anterior) | Ayudas en el registro / estrategias (solo IdA anterior) |
| --- | --- | --- |
| `minimo` (`ida/mundos/minimo/adaptador.py`) | Declara `rasgos_declarados = ("peligro", "nutritivo", "recurso", "novedad")` (L63). Entrega ya calculados: `nutritivo` de bayas/setas y gradiente `_promesa` en casillas vecinas (L114-142), `peligro` del lobo y de las casillas vecinas `_peligro` (L120, L144-152), `recurso` en piedras (L115), `novedad` por visitas propias del mundo (L129). Atribuye `causa="lobo"` en el `Efecto` (L205). | Registra la estrategia propia `Defensa` en `S1` (`registro()`, L208-209; `ida/mundos/minimo/s1/reaccionar/estrategias/defensa.py`): ataca al lobo adyacente si `vitalidad >= 30`. |
| `snake` (`ida/mundos/snake/adaptador.py`) | Declara `rasgos_declarados = ("peligro", "nutritivo")` (L103). **Oculta las casillas mortales** (`pared` y `cuerpo`) mientras exista alguna casilla libre (L234-235). En cada casilla libre calcula `peligro` mediante **relleno por inundación** (`espacio_libre`, L75-87, L226-227) para detectar encerronas, y `nutritivo` según si acerca a la comida (L228-232). Además, `_ejecutar_simulado` ignora giros de 180° (L242-243) y atribuye `causa` (`pared`/`cuerpo`) en el `Efecto`. | Ninguna estrategia ni componente propio registrado. |
| `ajedrez` (`ida/mundos/ajedrez/__init__.py`) | Declara `rasgos_declarados = ("peligro", "nutritivo")` (L103). Entrega cada jugada legal ya evaluada con búsqueda a 1-2 medias jugadas: detecta **mate en 1** (`nutritivo=1.0`), ganancia de material, **valor posicional** `_posicional` (centro, desarrollo, enroque, coronación, encerrar al rey con ventaja, buscar tablas en desventaja; L168-203) y **pérdida inmediata tras réplica rival** `perdida_inmediata` (incluyendo mate en 1 recibido → `peligro=1.0`; L45-64, L219-227). Marca piezas atacadas sin defensa y jaque recibido (L230-235), y entrega `vitales_propios=True` derivados del material. | Ninguna estrategia ni componente propio registrado. |
| `crafter` (`ida/mundos/crafter/adaptador.py`) | `rasgos_declarados = ()` (L201): no entrega rasgos valorados ni atribuye causa de daño en el `Efecto`. Sí entrega escena simbólica (no píxeles), casillas vecinas ya filtradas a transitables (`mat in walkable and obj is None`, L377), y el cuerpo `Cuadricula` con `Odometria` (y su `Repertorio` de actos para v2). | Registra `Recinto` en `S1.Interpretar` (planificador local BFS para cavar y cerrar refugios, `recinto.py`), la estrategia `SalirDelRecinto` en `S1` (`salir_del_recinto.py`), y los generales opcionales `Apetencia`, `Amenaza`, `Afrontar` y `Proteger` (`registro()`, L389-396). |
| `pradera` (`ida/mundos/pradera/adaptador.py`) | `rasgos_declarados = ()` (`perfil.py:29`): no entrega rasgos valorados ni atribuye causa de daño. Entrega escena simbólica, casillas vecinas filtradas a transitables (`es_transitable`, L250), y el cuerpo `Cuadricula` con `Odometria` (y su `Repertorio` de actos para v2). | Sin estrategias ni componentes propios; registra los generales opcionales `Apetencia` y `Amenaza` (`registro()`, L269-274). |
