# IdA – Identidad Artificial

**[Proyecto en pausa desde el 27/12/2026](docs/CIERRE_2026-12-27.md)**

**Un framework bioinspirado en Python para crear agentes con cuerpo, carácter y linaje que viven en distintos mundos.**

[![CI](https://github.com/diegorodriguezreija/IdA/actions/workflows/ci.yml/badge.svg)](https://github.com/diegorodriguezreija/IdA/actions/workflows/ci.yml)
[![Licencia: Apache-2.0 (ajedrez: GPL-3.0-or-later)](https://img.shields.io/badge/licencia-Apache--2.0%20%2F%20GPL--3.0%20(ajedrez)-blue)](NOTICE)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)

English summary: [README.en.md](README.en.md).

IdA es un **framework**: un núcleo genérico, inspirado en cómo resuelven los seres vivos el problema de seguir vivos, al que se conectan mundos como adaptadores. Está hecho para **ejecutarlo y ver vivir** a sus individuos; ese es su objetivo principal, no batir marcas. Pero compararse también importa: cuando un mundo tiene un protocolo público de evaluación, IdA se mide con él y publica el resultado, para que sus cifras se puedan situar junto a las de otros agentes. La pregunta de fondo, si el diseño orgánico **supera** a un diseño tradicional y en qué condiciones, se investiga aparte, en el [Laboratorio IdA](#laboratorio-ida).

Cada individuo de IdA tiene un **cuerpo** que se gasta (constantes vitales, estrés, placer y valencia) y un **latido**. En cada latido, el núcleo siente el mundo (interocepción, propiocepción, **exterocepción** y ambiente) y crea una **Onda** con frecuencia (el plazo; si se pasa, una guillotina corta), amplitud (cuántas piezas caben en la atención) y potencia (cuánto arousal se puede dar o cambiar), que fija la Regulación del Core a partir del estado del cuerpo. Cada sistema (Core, S1, S2, S3) se organiza en Componentes por etapas (Sentir, Interpretar, Reaccionar, Actuar), declarados en [`doc-repositorio/componentes.toml`](doc-repositorio/componentes.toml) y mostrados en [`doc-repositorio/06_MAPA_DE_COMPONENTES.md`](doc-repositorio/06_MAPA_DE_COMPONENTES.md), y el mundo solo aporta su cuerpo y sus Componentes propios. Tres sistemas trabajan sobre la Onda en orden: S1 (supervivencia), S2 (valor) y S3 (verdad). Cada uno interpreta (imagen y **objetos**; valor de cada sujeto; proposiciones, lógica y **creencias**), siente sus **impulsos** (las necesidades del cuerpo y la seguridad, la exploración, intenciones como saber), elige **estrategias** con fases, progreso y agotamiento, y las traduce en **acciones**. Un **Tribunal** elige una según cómo esté el cuerpo, con un pequeño plus por seguir la estrategia en curso. Cada componente solo produce y cambia piezas de su tipo. Lo vivido se recuerda, se convierte en conocimiento legible («la seta hace daño») y, al morir, pasa al **linaje**.

### Un latido

Cada latido es una **Onda** que recorre siempre el mismo camino. El Core siente y regula sin pagar atención, también dormido. Los tres sistemas piensan por turnos sobre la misma Onda, cada uno en cuatro módulos. El Core actúa al final.

```mermaid
flowchart TB
  subgraph PRE["Antes de pensar: sin pagar atención, también dormido"]
    direction LR
    O["1 · Onda<br/>copia de la anterior"] --> CS["2 · Sentir<br/>en bruto"] --> PA["3 · Preatención<br/>saliencia y valoración"] --> PL["4 · Plasticidad<br/>aprende del efecto"] --> RG["5 · Regulación<br/>frecuencia · amplitud · potencia"]
  end
  subgraph COG["6 · Cognición: paga atención; la guillotina corta si se agota el plazo"]
    direction LR
    S1["S1 · supervivencia"] --> S2["S2 · valor"] --> S3["S3 · verdad"]
  end
  subgraph POS["Core"]
    direction LR
    CA["7 · Actuar<br/>Tribunal y primitiva"] --> CI["8 · Cierre<br/>qué guardar"]
  end
  PRE -->|"la Onda"| COG
  COG -->|"Actuaciones"| POS
  classDef core fill:#ede9fe,stroke:#7c3aed,color:#0f172a
  classDef sis fill:#dbeafe,stroke:#2563eb,color:#0f172a
  class O,CS,PA,PL,RG,CA,CI core
  class S1,S2,S3 sis
```

Cada sistema pasa por **Sentir → Interpretar → Reaccionar → Actuar**. Las estrategias viven en Reaccionar, cada una con su Actuación. Un mundo no cambia este flujo: solo registra su cuerpo y sus Componentes propios. El diagrama completo, con cada Componente del núcleo y de cada mundo, está en [`doc-repositorio/07_DISENO_VISUAL.md`](doc-repositorio/07_DISENO_VISUAL.md).

La mente no sabe en qué mundo está. Cada mundo traduce su realidad a un vocabulario común de rasgos (`nutritivo`, `peligro`, `lugar`…) y verbos (`MOVER`, `COMER`…), y el mismo núcleo, sin cambios, vive en cinco: uno mínimo para tests, un **mundo de archivos** en disco, **Snake** en una web real, **Crafter** y **Ajedrez**. El mundo percibe; IdA piensa: ningún sensor calcula por el individuo.

<p align="center">
  <img src="docs/img/t4b_vivero_crafter.png" width="780" alt="El Vivero de IdA en Crafter: la escena en directo, el cuerpo y el ánimo, la acción en frase, lo que sabe, el diario, los logros, el carácter y la estirpe">
</p>

## Pruébalo en 1 minuto

Necesitas **Python 3.12 o posterior**. Comprueba la versión antes de nada:

```bash
python --version          # Windows: si no dice 3.12 o más, mira la nota de abajo
```

```bash
git clone https://github.com/diegorodriguezreija/IdA.git
cd IdA
python -m venv .venv
source .venv/bin/activate                 # Windows: .venv\Scripts\activate (mira la nota de abajo)
python -m pip install --upgrade pip
pip install -e ".[todos]"                 # los cinco mundos; sin «[todos]», solo mínimo y archivos
python -m playwright install chromium     # el navegador que usa Snake
python -m ida                             # abre la aplicación en http://127.0.0.1:8000
```

**Windows: «la ejecución de scripts está deshabilitada».** PowerShell bloquea por defecto el script de activación. Permite los scripts locales para tu usuario una sola vez con `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y vuelve a activar. Sin cambiar la política: en `cmd`, `.venv\Scripts\activate.bat`, o sin activar, llamando al Python del entorno (`.venv\Scripts\python.exe -m ida`).

**Windows con varios Python.** Si `python --version` dice una versión antigua, el `python` del PATH no es el bueno. Con el gestor de instalación de Python para Windows: `py list` enseña los que tienes y `py install 3.12` instala uno. Crea el entorno con ese Python, por ejemplo `py -V:3.12 -m venv .venv`, o con su ruta completa (`& "C:\...\python.exe" -m venv .venv`). Con un Python antiguo, pip falla con un mensaje engañoso («File 'setup.py' not found»).

`python -m ida` abre la aplicación, en español o en inglés según tu navegador:

- **Antesala:** eliges el mundo (los que no estén instalados se instalan con un botón), el carácter de IdA y las opciones del mundo, en tres pasos. Por defecto, cada opción vale lo que da más puntuación.
- **Vivero:** ves vivir a tu IdA: el mundo dibujado en directo, su cuerpo y su ánimo, qué hace y por qué, lo que va aprendiendo, su diario y sus logros. Cada mundo tiene un **compañero**, una estirpe que crece de generación en generación aunque cierres la aplicación, y una **colección** donde guardar, exportar e importar individuos. «Ver más» en cada tarjeta da el detalle.
- **Laboratorio:** cómo funciona IdA por dentro, latido a latido: la Onda pasando por los ocho pasos del latido y los tres sistemas, cada Componente con su análogo biológico, lo que sabe y cómo lo llegó a saber, su cuerpo y su química en el tiempo, y la comparación de vidas y estirpes. Las vidas se pueden grabar y volver a ver.

<p align="center">
  <img src="docs/img/t3_antesala_1_mundo_es.png" width="380" alt="Antesala: elegir el mundo">
  <img src="docs/img/t5a_latido_es.png" width="380" alt="Laboratorio: el latido paso a paso">
</p>

Para ejecutar los tests: `pip install -e ".[todos,dev]"` y `python -m pytest -q`.

Con Docker no hace falta instalar nada: `docker compose up --build` levanta IdA viviendo en el mundo de archivos junto con la pila de observabilidad (abajo).

## Los mundos

| Mundo | Qué es | Ejemplo | Extra |
|---|---|---|---|
| Mínimo | Una pradera de 9×9 con bayas, setas y un lobo; sirve para los tests | `python -m ida --mundo minimo --semilla 3` | — |
| Archivos | El mundo original: las carpetas son biomas y los archivos, comida o veneno con la misma apariencia de bytes. Todo ocurre dentro de su sandbox | `python -m ida --mundo archivos --ver` | — |
| Snake | Juega en playsnake.org a través de un navegador real, en tiempo real | `python -m ida --mundo snake --opcion dificultad=piton` | `snake` |
| Crafter | Supervivencia y fabricación en 2D con 22 logros. IdA recibe la vista local oficial (9×7; de noche, 5×5) en forma simbólica, casillas transitables, manual de 62 hechos con citas (más correspondencia logro → acción) y previo de daño 2/9 ([entrada declarada](docs/historico/M7_PROTOCOLO.md#entrada-declarada-completa-tras-r1)) | `python -m ida --mundo crafter --latidos 600 --semilla 1` | `crafter` |
| Ajedrez | Contra un rival local de 1 a 3 ply o contra Stockfish | `python -m ida --mundo ajedrez --opcion dificultad=2` | `ajedrez` |

Opciones comunes: `--latidos`, `--semilla`, `--generaciones`, `--ver` (panel), `--otel` (OpenTelemetry), `--sin-experiencia` (apaga las dimensiones activa y proactiva para comparar), `--tabula-rasa` (borra el linaje), `--cada N` y `--opcion clave=valor`. Los datos se guardan en `datos/<mundo>/`.

Evaluación de Crafter con el protocolo oficial: `python herramientas/evaluar_crafter.py --pasos 100000 --semilla 31 --vista oficial --sin-herencia --manual estricto --plazo-logico 40` ([método](docs/MEDICION_OFICIAL.md), [resultados](docs/historico/MEDICION_MATERIAL_MAPA.md); la reorganización por Componentes de v5 mantiene exactamente la misma conducta y la misma Score: [`docs/historico/COMPARACION_MUNDOS.md`](docs/historico/COMPARACION_MUNDOS.md)).

> **Nota sobre Snake.** Este mundo juega en [playsnake.org](https://playsnake.org/), un sitio de terceros sin relación con este proyecto, controlando un navegador con Playwright. Es un mundo de demostración: juega una partida cada vez, no usa credenciales ni recoge datos del sitio. Si lo usas, respeta sus condiciones de uso. Si el sitio cambia o deja de estar disponible, este mundo dejará de funcionar; los demás no dependen de internet.

## Lo conseguido

> Todas las cifras vigentes, en una página: [`docs/RESULTADOS_VIGENTES.md`](docs/RESULTADOS_VIGENTES.md).

- **Crafter, versión 2 (10/12/2026): 20,74 % ± 0,60 de Crafter Score y 8,18 ± 0,19 de Reward sin entrenamiento**, con el mismo protocolo y la misma entrada declarada que M7 (vista oficial simbólica, manual de 62 hechos y las dos piezas de Crafter; 10 semillas reservadas, 2000–2009, de 100 000 pasos; 3445 episodios). Es la media de las Scores por semilla, el método del ranking; con todos los episodios juntos, 20,80 %. La mejora viene de mecanismos generales desarrollados en MiniGrid: el adaptador de Crafter no cambia salvo una cita del manual. Código medido: etiqueta `crafter-publicacion-v2` (commit `2c0313a`); puntuaciones en [`scores/crafter_noreward-ida_v2.json`](scores/crafter_noreward-ida_v2.json). La ablación de abajo es de M7 y no se ha repetido. Lo que sigue es la primera publicación (M7).

- **Crafter: 17,53 % ± 0,79 de Crafter Score y 7,49 ± 0,18 de Reward sin entrenamiento.** Evaluación publicable M7 sobre el presupuesto oficial de **1 M de pasos del entorno** (10 semillas reservadas, 1000–1009, 100 000 pasos por semilla, 3523 episodios de hasta 10 000 pasos, vista local de 9×7, cada episodio en un mundo nuevo y sin herencia): Score **17,53 % ± 0,79** (desviación típica entre semillas; IC 95 % bootstrap estratificado: **17,13–17,93 %**), Reward **7,49 ± 0,18** ([protocolo](docs/historico/M7_PROTOCOLO.md), [resultados](docs/historico/M7_RESULTADOS.md), [revisión independiente R1](docs/historico/R1_REVISION.md)). En comparación, mientras que los agentes de RL del ranking del [README de `danijar/crafter`](https://github.com/danijar/crafter) —DreamerV3 (14,5 ± 1,6 %), Curious Replay (19,4 ± 1,6 %) y PPO ResNet (15,6 ± 1,6 %)— aprenden desde píxeles entrenando con 1 M de pasos, y [SPRING (arXiv 2305.15486)](https://arxiv.org/abs/2305.15486) (27,3 ± 1,2 %, Reward 12,3 ± 0,7; DreamerV3 Reward 11,7 ± 1,9) consulta a GPT-4 leyendo el artículo de Crafter, IdA no entrena y recibe la escena simbólica y conocimiento escrito —con parámetros fijados a mano en desarrollo sobre las semillas 31 y 32—. Cada decisión se puede leer: qué sistema la propuso, con qué motivo («afrontar: acercarse a esqueleto (alcance 8…)») y por qué ganó en el Tribunal.

  *Método de cálculo:* la cifra del ranking es **17,49 % ± 0,79**, media de las Scores por semilla (método de `danijar/crafter`, `analysis/common.py`); con todos los episodios juntos sale 17,53 %. Cada semilla usó 100 000 pasos del entorno (1 M en total), no 1 M por semilla como en el ranking: como IdA no aprende entre episodios, la cifra media no depende de eso, pero la desviación entre semillas es más ancha de lo que sería con 1 M por semilla (conservadora).

  *Por qué la Reward es menor que en DreamerV3 y SPRING:* la Reward de Crafter se suma por episodio y premia vivir mucho; IdA consigue unos 8,4 logros por vida, pero vive poco (284 pasos de media; el zombi causa el 71 % de las muertes). La Score mide la variedad de logros sobre todos los episodios.

  **Qué usa IdA en Crafter (entrada declarada completa).** Recibe la escena en forma simbólica (9×7; de noche, 5×5), la clase y una identidad estable de cada criatura, luz del día como número, inventario y vitales; sin posición absoluta (integración de trayectoria propia). El sensor entrega solo las casillas vecinas transitables según `constants.walkable` de Crafter (excluye la lava). Recibe un manual estricto de 62 hechos del artículo y el README con citas verificadas, más la correspondencia logro → acción del adaptador (incluye «retoño de la hierba» y «madera del árbol» sin cita), previo de daño de 2/9 del código, los nombres de las acciones del entorno en el cuerpo de rejilla y el parche de `world.reset` para repetibilidad con la misma distribución ([detalle completo](docs/historico/M7_PROTOCOLO.md#entrada-declarada-completa-tras-r1)). El núcleo general pone el planificador que encadena requisitos y aprende cantidades y herramientas, el aprendizaje de qué satisface cada necesidad, un refugio general que elige, cava y cierra un recinto para pasar la noche, una defensa general que atribuye el daño por sí misma y decide si luchar o huir, y `Valoracion` general de S1. Crafter registra solo dos piezas propias (`Recinto` y `SalirDelRecinto`) junto con los cuatro opcionales generales (`Apetencia`, `Amenaza`, `Afrontar` y `Proteger`). Lo que aportan las 2 piezas propias en M7 (semillas 1000–1009):

  | Configuración | Score (IC 95 %) | Episodios | Reward |
  |---|---|---|---|
  | Completa | **17,53 % ± 0,79** (17,13–17,93) | 3523 | 7,49 ± 0,18 |
  | Sin las dos piezas de Crafter (`--sin-piezas-de-mundo`) | **15,63 % ± 0,64** (15,28–15,97) | 3966 | 7,18 ± 0,14 |

  Las dos piezas de Crafter aportan **+1,80 puntos [1,42; 2,17]** en comparación pareada conjunta (3523 episodios), casi todo por sobrevivir a la noche (`wake_up` pasa del 4,7 % al 26,1 %). Las mediciones están en `datos/evaluacion/m7_100*.json` y se reproducen con `herramientas/evaluar_crafter.py` y `herramientas/resumen_m7.py`.

  *Sobre el presupuesto:* desde el 28/11/2026 se cuenta en pasos del entorno (`env.step`). Antes se contaba en latidos, y como un latido puede ejecutar dos primitivas, los «100 000 pasos» de versiones anteriores eran unos 103 000 pasos del entorno.

  Versión publicada: etiqueta `crafter-publicacion-v1.1` (código medido: `crafter-m7`).

  Enviado al ranking oficial de Crafter (categoría External Knowledge): [PR #39](https://github.com/danijar/crafter/pull/39), 2/12/2026.

  **Evaluación reservada tras la fase B (`main`, 6/12/2026, semillas 2000–2009, 1 M de pasos del entorno, 3445 episodios, 0 latidos cortados):** Score **20,74 % ± 0,60 %** por semilla (std entre semillas; **20,80 %** con todos los episodios, IC 95 % bootstrap estratificado: **20,31–21,26 %**), Reward **8,18 ± 0,19** ([`docs/historico/CIERRE_FASE.md#evaluación-reservada`](docs/historico/CIERRE_FASE.md#evaluación-reservada)).
- **MiniGrid (cierre de la fase B, niveles 1 y 2, semillas 81–84, 800 episodios por tarea):** con manual, 100 % en Empty ×3, DoorKey ×3, Unlock, UnlockPickup y KeyCorridorS3R1, 77,8 % en FourRooms y 41,4 % en KeyCorridorS3R2; sin manual (curiosidad y juego con objetos, M6), Empty-16x16 100 %, FourRooms 54,2 %, DoorKey 5x5/6x6/8x8 69,8 / 84,8 / 86,5 % y Unlock 43,9 % (frente a 0 % en DoorKey y Unlock antes de M6). Detalle en [`docs/historico/CIERRE_FASE.md`](docs/historico/CIERRE_FASE.md).
- **Coste y tiempo real.** IdA decide cada paso en unos 15 ms (M7) en un PC normal, sin GPU, sin red y sin coste por consulta, con una guillotina que le obliga a actuar a tiempo. [SPRING](https://arxiv.org/abs/2305.15486) (27,3 %, GPT-4 leyendo el artículo de Crafter) encadena 9 consultas a GPT-4 por paso (IdA se evaluó en M7 con 3523 episodios). Crafter es por turnos y no penaliza pensar despacio. En un mundo que no espera, como Snake, que IdA juega en tiempo real en una web real, o un robot, la latencia por decisión se convierte en parte del problema. Esa es la condición para la que está diseñado IdA.
- **Cómo se llegó, medido paso a paso.** El núcleo sin conducta de Crafter partía del 1,45 %, al nivel del azar. El manual y el planificador lo llevaron al 8,8 %; aprender qué satisface cada necesidad, al 11,3 %; el refugio general, al 12,8–13,6 %; la defensa general, al 14,0–15,5 %; reunir de una vez el material de cada estación de trabajo, al 14,8–16,0 %; buscar el material también en lo que recuerda del mapa, al 15,9–17,3 %; y quitar las fugas de percepción, al 17,3–18,0 % en desarrollo (semillas 31 y 32: 17,32 % y 17,98 %; +1,07 frente a la versión anterior, IC 95 %: 0,15–2,01), confirmado en validación previa (semillas 41 y 42: 17,23 % y 17,18 %; [`docs/historico/V1_VALIDACION.md`](docs/historico/V1_VALIDACION.md)) antes de la evaluación final M7 sobre las semillas reservadas 1000–1009 (17,53 % ± 0,79). Posteriormente, el presupuesto de amplitud por etapa (G3), la frustración con la dopamina y la motivación intrínseca (M6) en la fase B llevaron a **20,80 % ± 0,60 %** en la evaluación reservada `2000–2009` ([`docs/historico/CIERRE_FASE.md`](docs/historico/CIERRE_FASE.md)). Dos mecanismos que no aportaron se retiraron y quedan documentados. Detalle en [`docs/historico/FASE_GENERALIZACION_CRAFTER.md`](docs/historico/FASE_GENERALIZACION_CRAFTER.md).
- **La versión anterior, con conducta escrita para Crafter, queda como referencia.** Con estrategias propias del mundo (refugio nocturno, defensa y plan tecnológico), IdA obtenía 19,2 % (IC 95 %: 17,7–20,5). Se conserva en la etiqueta `crafter-procedimental-v1` y se reproduce desde ella. La diferencia entre las dos líneas (19,2 % frente a 17,53 %) es lo que el conocimiento escrito a mano aún aporta sobre lo que el núcleo aprende por sí solo. Ninguna de las dos se presenta como comparación de igual a igual con agentes que aprenden desde píxeles: IdA recibe la escena en forma simbólica y conocimiento escrito. Las dos quedan por debajo de SPRING (27,3 %, GPT-4 leyendo el artículo de Crafter) y de los mejores agentes actuales.
- **El mismo núcleo vive en cinco mundos** muy distintos, y un test con AST vigila que no aprenda palabras de ninguno.
- **Optimizando solo el código de cada mundo:**
  - Snake pasa de unos 232 a 916 puntos de media en nivel pitón (récord: 1605).
  - En el mundo de archivos, los mordiscos tóxicos bajan de 7,2 a 2,2 por vida.
  - En ajedrez gana 7 de 8 partidas al rival de 1 ply y 3 de 8 al de 2 ply.
- **La guillotina es cooperativa y fiable:** con un plazo de 0 ms, la cognición se corta y el Tribunal sigue decidiendo.
- **Repetible con semilla** en el mundo mínimo, el de archivos, Crafter y el ajedrez.
- **Lo que no funciona, también publicado:**
  - Contra el rival de ajedrez de 3 ply pierde.
  - En Crafter, los episodios duran menos de un día de juego (284 pasos de media; un día son 300). Solo en uno de cada cuatro episodios el individuo sobrevive a la noche (`wake_up` 26,1 %): la mayoría no encuentra a tiempo un sitio donde refugiarse. El zombi causa el 71 % de las muertes.
  - Lucha con prudencia: derriba un zombi en el 45,5 % de los episodios. Las estrategias escritas a mano llegaban al 54 % atacando siempre que había espada.
  - Los cuatro logros de hierro y diamante siguen prácticamente al 0 % (`collect_iron` 1,48 %, `make_iron_pickaxe` 0,06 %, `collect_diamond` y `make_iron_sword` 0 %), y comer una planta, por debajo del 1 % (0,26 %), aunque planta un retoño en el 61,5 % de los episodios.

Cifras, método y límites: [`doc-repositorio/05_METRICAS_E_HITOS.md`](doc-repositorio/05_METRICAS_E_HITOS.md). La métrica anterior de Crafter (logros por vida: 9,30 ± 1,09) y su historia siguen allí.

## Observabilidad

Todo lo que se ve de IdA sale de un único **registro del latido** versionado, que produce un observador que solo lee el organismo: la invariancia comprueba que IdA hace exactamente lo mismo con el observador encendido y apagado. Ese registro alimenta el Vivero, el Laboratorio, la consola, las grabaciones (`--grabar`) y **OpenTelemetry** (`--otel`, extra `observabilidad`), que envía trazas y métricas a la pila de **Jaeger**, **Prometheus** y **Grafana** (`docker compose up --build`), pensada para ingeniería y rendimiento:

- **Jaeger** (http://localhost:16686): cada latido con sus fases, para ver dónde corta la guillotina.
- **Grafana** (http://localhost:3000): duraciones de fase, consumo de cada sistema, decisiones, hechos y constantes vitales.

<p align="center"><img src="docs/img/jaeger_latido.png" width="760" alt="Un latido de IdA en Jaeger: el tramo latido con sus fases en cascada"></p>

El diseño de todo esto está en [`docs/DISENO_OBSERVABILIDAD.md`](docs/DISENO_OBSERVABILIDAD.md).

## Calidad

`ruff` y `mypy` en verde, más de 1 700 tests y GitHub Actions en Python 3.12 y 3.15, con y sin las dependencias de los mundos. La equivalencia y la invariancia comprueban que cada cambio que no debe tocar la conducta no la toca. Hay un [devcontainer](.devcontainer/devcontainer.json) para VS Code.

## Laboratorio IdA

Este repositorio es el framework: sirve para ejecutar y ver vivir a los individuos. La pregunta de si el diseño orgánico de IdA **supera a un diseño tradicional** en cada mundo, en qué situaciones y cuánto, se investiga en otro repositorio, el [**Laboratorio IdA**](https://github.com/diegorodriguezreija/laboratorio-ida). Allí se prueban variantes modificadas de IdA frente a líneas base tradicionales de cada mundo, con preguntas fijadas de antemano, las mismas semillas y los resultados negativos publicados. Las variantes del laboratorio no tienen por qué coincidir con la versión de este framework.

## Documentación

| | |
|---|---|
| [`docs/GUIA_DE_ENTRADA.md`](docs/GUIA_DE_ENTRADA.md) | **Empieza aquí:** qué es IdA, qué documento manda en cada cosa y cómo se trabaja |
| [`MANIFIESTO.md`](MANIFIESTO.md) | Por qué existe IdA, en la voz del autor |
| [`doc-repositorio/`](doc-repositorio/README.md) | Documentación completa: filosofía, arquitectura, mundos, guía técnica, métricas e hitos |
| [`docs/DISENO_COMPONENTES.md`](docs/DISENO_COMPONENTES.md) | Especificación viva del diseño por Componentes (decisiones D1–D17 y proceso de cambio) |
| [`doc-repositorio/06_MAPA_DE_COMPONENTES.md`](doc-repositorio/06_MAPA_DE_COMPONENTES.md) | Mapa completo de Componentes del núcleo y de cada mundo generado desde la especificación |
| [`doc-repositorio/07_DISENO_VISUAL.md`](doc-repositorio/07_DISENO_VISUAL.md) | Diagramas del latido con los Componentes del núcleo y de cada mundo (generado desde `componentes.toml`) |
| [`docs/HOJA_MEDIO_PLAZO.md`](docs/HOJA_MEDIO_PLAZO.md) | Rumbo a medio plazo: fases, reglas del conocimiento y pruebas animales |
| [`docs/HOJA_DE_RUTA.md`](docs/HOJA_DE_RUTA.md) | Orden de trabajo vigente |
| [`docs/RESULTADOS_VIGENTES.md`](docs/RESULTADOS_VIGENTES.md) | Las cifras que valen hoy, en una página |
| [`docs/PENDIENTES.md`](docs/PENDIENTES.md) | Lista viva de trabajo pendiente: limpieza, cambios de conducta y validación |
| [`docs/historico/COMPARACION_MUNDOS.md`](docs/historico/COMPARACION_MUNDOS.md) | Comparativa sistemática que demuestra que v5 mantiene idéntica conducta frente a v4 |
| [`docs/METODO_MEDICION.md`](docs/METODO_MEDICION.md) | Protocolo metodológico: guillotina lógica y comparación pareada reproducible |
| [`docs/historico/README.md`](docs/historico/README.md) | Índice de documentos históricos de fases de diseño anteriores |
| [`CHANGELOG.md`](CHANGELOG.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`AGENTS.md`](AGENTS.md) | Cambios, cómo contribuir, seguridad y reglas para agentes de IA |

## Honestidad

Es un prototipo personal, no un estudio. La mayoría de las mediciones en los demás mundos usan pocas vidas y pocas semillas. En Crafter, las cifras de desarrollo usaron 100 000 pasos del entorno con las semillas 31 y 32 (validadas con las 41 y 42), la evaluación completa M7 (1 M de pasos del entorno, 3523 episodios) sobre las 10 semillas reservadas 1000–1009 está publicada ([`docs/historico/M7_RESULTADOS.md`](docs/historico/M7_RESULTADOS.md), [`docs/historico/R1_REVISION.md`](docs/historico/R1_REVISION.md)) y la evaluación reservada tras el cierre de la fase B (1 M de pasos del entorno, 3445 episodios, semillas 2000–2009) está en [`docs/historico/CIERRE_FASE.md`](docs/historico/CIERRE_FASE.md). Son reproducibles con semilla. Con --plazo-logico, la guillotina cuenta operaciones en vez de milisegundos, y el resultado es idéntico aunque la máquina esté cargada. Las mediciones publicadas hasta el paso 6 se hicieron con reloj y registran sus latidos cortados (como mucho 6 de 100 000); M7 y el cierre de la fase B tienen 0 latidos cortados. Los nombres biológicos son inspiración, no equivalencia. Las cifras se publican tal como salieron, también cuando son malas. Gran parte del código se escribió con agentes de IA bajo la dirección y la revisión del autor.

## Licencia

[Apache-2.0](LICENSE), salvo `ida/mundos/ajedrez/`, que es [GPL-3.0-or-later](ida/mundos/ajedrez/LICENSE) porque depende de `python-chess`. Esa carpeta está aislada: nada fuera de ella importa `python-chess`, y un test lo comprueba. Detalles y licencias de terceros en [`NOTICE`](NOTICE).
