# IdA – Identidad Artificial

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
| Crafter | Supervivencia y fabricación en 2D con 22 logros. IdA recibe la vista local oficial (9×7) en forma simbólica, sin píxeles ni estado oculto | `python -m ida --mundo crafter --latidos 600 --semilla 1` | `crafter` |
| Ajedrez | Contra un rival local de 1 a 3 ply o contra Stockfish | `python -m ida --mundo ajedrez --opcion dificultad=2` | `ajedrez` |

Opciones comunes: `--latidos`, `--semilla`, `--generaciones`, `--ver` (panel), `--otel` (OpenTelemetry), `--sin-experiencia` (apaga las dimensiones activa y proactiva para comparar), `--tabula-rasa` (borra el linaje), `--cada N` y `--opcion clave=valor`. Los datos se guardan en `datos/<mundo>/`.

Evaluación de Crafter con el protocolo oficial: `python herramientas/evaluar_crafter.py --pasos 100000 --semilla 31 --vista oficial --sin-herencia --manual estricto --plazo-logico 40` ([método](docs/MEDICION_OFICIAL.md), [resultados](docs/MEDICION_MATERIAL_MAPA.md); la reorganización por Componentes de v5 mantiene exactamente la misma conducta y la misma Score: [`docs/COMPARACION_MUNDOS.md`](docs/COMPARACION_MUNDOS.md)).

> **Nota sobre Snake.** Este mundo juega en [playsnake.org](https://playsnake.org/), un sitio de terceros sin relación con este proyecto, controlando un navegador con Playwright. Es un mundo de demostración: juega una partida cada vez, no usa credenciales ni recoge datos del sitio. Si lo usas, respeta sus condiciones de uso. Si el sitio cambia o deja de estar disponible, este mundo dejará de funcionar; los demás no dependen de internet.

## Lo conseguido

- **Crafter: 17,3–18,0 % de Crafter Score sin entrenamiento.** Medido con el protocolo oficial (episodios de hasta 10 000 pasos del entorno, vista local de 9×7, media geométrica de las tasas de éxito de los 22 logros) y un presupuesto de 100 000 pasos del entorno por semilla: **17,32 %** (IC 95 %: 16,0–18,5; 352 episodios) y **17,98 %** (IC 95 %: 16,8–19,1; 353 episodios), cada episodio en un mundo nuevo y con un individuo recién nacido, sin herencia. **Se confirma con dos semillas que no se usaron para desarrollar** (41 y 42): **17,23 %** (IC 95 %: 16,1–18,3; 348 episodios) y **17,18 %** (IC 95 %: 16,0–18,2; 358 episodios), a −0,4 puntos de las de desarrollo (IC 95 % de la diferencia: −1,65 a +0,71; [`docs/V1_VALIDACION.md`](docs/V1_VALIDACION.md)). Como referencia, en el artículo original de Crafter, DreamerV2 obtiene 10,0 % y PPO 4,6 % tras entrenar con 1M de pasos; el azar saca 1,6 %. Cada decisión se puede leer: qué sistema la propuso, con qué motivo («afrontar: acercarse a esqueleto (alcance 8…)») y por qué ganó en el Tribunal.

  **Qué usa IdA en Crafter, declarado pieza a pieza.** Recibe la escena en forma simbólica (no píxeles) y un manual sacado del artículo y el README de Crafter, cada hecho con su cita verificada. El núcleo general pone el planificador que encadena requisitos y aprende lo que el manual no dice (cantidades, herramientas, de dónde sale cada cosa), el aprendizaje de qué satisface cada necesidad, un refugio general que elige, cava y cierra un recinto para pasar la noche, y una defensa general que aprende cuánto daña cada cosa, desde dónde y de dónde salen los proyectiles (descubre sola que las flechas vienen de los esqueletos) y decide si luchar o huir según su salud. El mundo no le dice quién le ha hecho daño: lo atribuye el propio organismo por lo que tenía junto a sí (desde el 30/11/2026, sin cambio de Score). Además, el mundo entrega todo lo que se ve tal como se ve, y lo que importa lo decide el organismo: la valoración de lo nutritivo, los recursos y la novedad la hace `Valoracion`, general de S1. Crafter registra solo dos piezas escritas para este mundo: `Recinto` (la afordancia de protección: dónde y con qué coste se puede cerrar un recinto) y la estrategia `SalirDelRecinto`. Lo que aporta cada capa, medido igual (semillas 31 y 32, 100 000 pasos del entorno cada una):

  | Configuración | Semilla 31 | Semilla 32 |
  |---|---|---|
  | Completa | 17,32 % (16,0–18,5) | 17,98 % (16,8–19,1) |
  | Sin las dos piezas de Crafter | 15,11 % (14,1–15,9) | 16,05 % (15,1–16,9) |
  | Solo el núcleo general obligatorio (sin las piezas de Crafter ni los cuatro Componentes generales opcionales que Crafter activa: `Apetencia`, `Amenaza`, `Afrontar` y `Proteger`) | 12,06 % (11,3–12,7) | 11,55 % (10,9–12,1) |

  Las dos piezas de Crafter aportan +1,94 puntos (IC 95 %: 1,14–2,71, comparación pareada de las dos semillas) y los cuatro opcionales generales, +3,68 puntos (IC 95 %: 2,90–4,50). Las mediciones están en `datos/evaluacion/f1_*.json` y se reproducen con `herramientas/evaluar_crafter.py` (`--sin-piezas-de-mundo` y `--sin-estrategias-propias`).

  *Sobre el presupuesto:* desde el 28/11/2026 se cuenta en pasos del entorno (`env.step`). Antes se contaba en latidos, y como un latido puede ejecutar dos primitivas, los «100 000 pasos» publicados eran unos 103 000 pasos del entorno (15,86 % y 17,34 %). Con la cuenta corregida, los primeros 364 y 348 episodios son idénticos y la Score queda dentro del mismo intervalo.
- **Coste y tiempo real.** IdA decide cada paso en unos 17 ms en un PC normal, sin GPU, sin red y sin coste por consulta, con una guillotina que le obliga a actuar a tiempo. SPRING (27,3 %, GPT-4 leyendo el artículo de Crafter) encadena 9 consultas a GPT-4 por paso, con un coste estimado de hasta 270 USD por partida, y se evaluó con 5 partidas (IdA, con 714 episodios). Crafter es por turnos y no penaliza pensar despacio. En un mundo que no espera, como Snake, que IdA juega en tiempo real en una web real, o un robot, la latencia por decisión se convierte en parte del problema. Esa es la condición para la que está diseñado IdA.
- **Cómo se llegó, medido paso a paso.** El núcleo sin conducta de Crafter partía del 1,45 %, al nivel del azar. El manual y el planificador lo llevaron al 8,8 %; aprender qué satisface cada necesidad, al 11,3 %; el refugio general, al 12,8–13,6 %; la defensa general, al 14,0–15,5 %; reunir de una vez el material de cada estación de trabajo, al 14,8–16,0 %; buscar el material también en lo que recuerda del mapa, al 15,9–17,3 %; y quitar las fugas de percepción (el organismo atribuye el daño, el mundo entrega lo que se ve y la valoración es general), al 17,3–18,0 % (+1,07 frente a la versión anterior, IC 95 %: 0,15–2,01; +0,78 en validación). Dos mecanismos que no aportaron se retiraron y quedan documentados. Detalle en [`docs/historico/FASE_GENERALIZACION_CRAFTER.md`](docs/historico/FASE_GENERALIZACION_CRAFTER.md).
- **La versión anterior, con conducta escrita para Crafter, queda como referencia.** Con estrategias propias del mundo (refugio nocturno, defensa y plan tecnológico), IdA obtenía 19,2 % (IC 95 %: 17,7–20,5). Se conserva en la etiqueta `crafter-procedimental-v1` y se reproduce desde ella. La diferencia entre las dos líneas (19,2 % frente a 17,3–18,0 %) es lo que el conocimiento escrito a mano aún aporta sobre lo que el núcleo aprende por sí solo. Ninguna de las dos se presenta como comparación de igual a igual con agentes que aprenden desde píxeles: IdA recibe la escena en forma simbólica. Las dos quedan por debajo de SPRING (27,3 %, GPT-4 leyendo el artículo de Crafter) y de los mejores agentes actuales.
- **El mismo núcleo vive en cinco mundos** muy distintos, y un test con AST vigila que no aprenda palabras de ninguno.
- **Optimizando solo el código de cada mundo:**
  - Snake pasa de unos 232 a 916 puntos de media en nivel pitón (récord: 1605).
  - En el mundo de archivos, los mordiscos tóxicos bajan de 7,2 a 2,2 por vida.
  - En ajedrez gana 7 de 8 partidas al rival de 1 ply y 3 de 8 al de 2 ply.
- **La guillotina es cooperativa y fiable:** con un plazo de 0 ms, la cognición se corta y el Tribunal sigue decidiendo.
- **Repetible con semilla** en el mundo mínimo, el de archivos, Crafter y el ajedrez.
- **Lo que no funciona, también publicado:**
  - Contra el rival de ajedrez de 3 ply pierde.
  - En Crafter, los episodios duran menos de un día de juego (unos 265-278 pasos de media; un día son 300). Solo en uno de cada cuatro o cinco episodios el individuo sobrevive a la noche: la mayoría no encuentra a tiempo un sitio donde refugiarse. Siete de cada diez episodios terminan por zombis.
  - Lucha con prudencia: derriba un zombi en el 45-46 % de los episodios. Las estrategias escritas a mano llegaban al 54 % atacando siempre que había espada.
  - Los cinco logros de hierro y diamante siguen prácticamente al 0 %, y comer una planta, por debajo del 1 %, aunque la planta casi siempre.

Cifras, método y límites: [`doc-repositorio/05_METRICAS_E_HITOS.md`](doc-repositorio/05_METRICAS_E_HITOS.md). La métrica anterior de Crafter (logros por vida: 9,30 ± 1,09) y su historia siguen allí.

## Observabilidad

Todo lo que se ve de IdA sale de un único **registro del latido** versionado, que produce un observador que solo lee el organismo: la invariancia comprueba que IdA hace exactamente lo mismo con el observador encendido y apagado. Ese registro alimenta el Vivero, el Laboratorio, la consola, las grabaciones (`--grabar`) y **OpenTelemetry** (`--otel`, extra `observabilidad`), que envía trazas y métricas a la pila de **Jaeger**, **Prometheus** y **Grafana** (`docker compose up --build`), pensada para ingeniería y rendimiento:

- **Jaeger** (http://localhost:16686): cada latido con sus fases, para ver dónde corta la guillotina.
- **Grafana** (http://localhost:3000): duraciones de fase, consumo de cada sistema, decisiones, hechos y constantes vitales.

<p align="center"><img src="docs/img/jaeger_latido.png" width="760" alt="Un latido de IdA en Jaeger: el tramo latido con sus fases en cascada"></p>

El diseño de todo esto está en [`docs/DISENO_OBSERVABILIDAD.md`](docs/DISENO_OBSERVABILIDAD.md).

## Calidad

`ruff` y `mypy` en verde, más de 1 300 tests y GitHub Actions en Python 3.12 y 3.15, con y sin las dependencias de los mundos. La equivalencia y la invariancia comprueban que cada cambio que no debe tocar la conducta no la toca. Hay un [devcontainer](.devcontainer/devcontainer.json) para VS Code.

## Laboratorio IdA

Este repositorio es el framework: sirve para ejecutar y ver vivir a los individuos. La pregunta de si el diseño orgánico de IdA **supera a un diseño tradicional** en cada mundo, en qué situaciones y cuánto, se investiga en otro repositorio, el [**Laboratorio IdA**](https://github.com/diegorodriguezreija/laboratorio-ida). Allí se prueban variantes modificadas de IdA frente a líneas base tradicionales de cada mundo, con preguntas fijadas de antemano, las mismas semillas y los resultados negativos publicados. Las variantes del laboratorio no tienen por qué coincidir con la versión de este framework.

## Documentación

| | |
|---|---|
| [`MANIFIESTO.md`](MANIFIESTO.md) | Por qué existe IdA, en la voz del autor |
| [`doc-repositorio/`](doc-repositorio/README.md) | Documentación completa: filosofía, arquitectura, mundos, guía técnica, métricas e hitos |
| [`docs/DISENO_COMPONENTES.md`](docs/DISENO_COMPONENTES.md) | Especificación viva del diseño por Componentes (decisiones D1–D17 y proceso de cambio) |
| [`doc-repositorio/06_MAPA_DE_COMPONENTES.md`](doc-repositorio/06_MAPA_DE_COMPONENTES.md) | Mapa completo de Componentes del núcleo y de cada mundo generado desde la especificación |
| [`doc-repositorio/07_DISENO_VISUAL.md`](doc-repositorio/07_DISENO_VISUAL.md) | Diagramas del latido con los Componentes del núcleo y de cada mundo (generado desde `componentes.toml`) |
| [`docs/PENDIENTES.md`](docs/PENDIENTES.md) | Lista viva de trabajo pendiente: limpieza, cambios de conducta y validación |
| [`docs/COMPARACION_MUNDOS.md`](docs/COMPARACION_MUNDOS.md) | Comparativa sistemática que demuestra que v5 mantiene idéntica conducta frente a v4 |
| [`docs/METODO_MEDICION.md`](docs/METODO_MEDICION.md) | Protocolo metodológico: guillotina lógica y comparación pareada reproducible |
| [`docs/historico/README.md`](docs/historico/README.md) | Índice de documentos históricos de fases de diseño anteriores |
| [`CHANGELOG.md`](CHANGELOG.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`AGENTS.md`](AGENTS.md) | Cambios, cómo contribuir, seguridad y reglas para agentes de IA |

## Honestidad

Es un prototipo personal, no un estudio. La mayoría de las mediciones usan pocas vidas y pocas semillas. Las de Crafter siguen el protocolo oficial, pero con 100 000 pasos del entorno (unos 350–365 episodios) en lugar del millón completo, con las semillas 31 y 32, que se han usado para desarrollar, y con las 41 y 42 como validación (sin indicio de sobreajuste). Las semillas 1000–1009 quedan reservadas para la evaluación completa. Como cada episodio empieza sin legado, la cifra no depende de la duración del presupuesto; aun así, la evaluación completa con semillas reservadas se publicará al cerrar la fase de generalización. Son reproducibles con semilla. Con --plazo-logico, la guillotina cuenta operaciones en vez de milisegundos, y el resultado es idéntico aunque la máquina esté cargada. Las mediciones publicadas hasta el paso 6 se hicieron con reloj y registran sus latidos cortados (como mucho 6 de 100 000). Los nombres biológicos son inspiración, no equivalencia. Las cifras se publican tal como salieron, también cuando son malas. Gran parte del código se escribió con agentes de IA bajo la dirección y la revisión del autor.

## Licencia

[Apache-2.0](LICENSE), salvo `ida/mundos/ajedrez/`, que es [GPL-3.0-or-later](ida/mundos/ajedrez/LICENSE) porque depende de `python-chess`. Esa carpeta está aislada: nada fuera de ella importa `python-chess`, y un test lo comprueba. Detalles y licencias de terceros en [`NOTICE`](NOTICE).
