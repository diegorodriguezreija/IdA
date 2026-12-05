# Reglas para agentes de IA que contribuyan a IdA

Gran parte del código de IdA se escribió con agentes de IA bajo la dirección y la revisión del autor. Estas reglas valen para cualquier agente (y persona) que proponga cambios.

## Diseño de la base

Antes de cualquier cambio, lee:

- [`docs/DISENO_COMPONENTES.md`](docs/DISENO_COMPONENTES.md): la referencia de diseño (decisiones D1 a D20 y cómo se cambian). Manda sobre cualquier otro documento en el *qué* y el *cómo*.
- [`docs/MARCO_TEORICO.md`](docs/MARCO_TEORICO.md) y [`docs/VISION.md`](docs/VISION.md): horizonte exploratorio y no vinculante (marcos teóricos, puentes con la neurociencia y visión a largo plazo). Orientan las decisiones, pero no mandan: si chocan con DISENO_COMPONENTES.md, manda DISENO_COMPONENTES.md.
- [`docs/DISENO_OBSERVABILIDAD.md`](docs/DISENO_OBSERVABILIDAD.md) manda sobre la telemetría, la antesala, el Vivero, el Laboratorio y la grabación (decisiones O1–O18). Nada de esa línea puede cambiar la conducta de IdA.
- [`doc-repositorio/07_DISENO_VISUAL.md`](doc-repositorio/07_DISENO_VISUAL.md): el latido y los Componentes del núcleo y de cada mundo, en diagramas.
- [`docs/HOJA_DE_RUTA.md`](docs/HOJA_DE_RUTA.md): el orden de trabajo vigente y la referencia actual de D17. Manda sobre el orden de cualquier otro documento.
- [`docs/PENDIENTES.md`](docs/PENDIENTES.md): las tareas abiertas, con su detalle. Lo cerrado está en `docs/historico/PENDIENTES_CERRADOS.md`.

Al diagnosticar un problema o diseñar una solución, revisa las ideas del diseño original ([`docs/VISION.md`](docs/VISION.md)) por si alguna da una solución más biológica y funcional.

El rediseño anterior ([`docs/historico/REDISENO_BASE.md`](docs/historico/REDISENO_BASE.md), [`docs/historico/PLAN_IMPLEMENTACION.md`](docs/historico/PLAN_IMPLEMENTACION.md), bloques A a F) está terminado y solo sirve de contexto.

## Fase actual: MiniGrid (fase B), con Crafter como banco de regresión

El orden de trabajo está en [`docs/HOJA_DE_RUTA.md`](docs/HOJA_DE_RUTA.md). Crafter está publicado (M7, etiqueta `crafter-publicacion-v1`) y sirve de banco de regresión: todo cambio de la base se comprueba allí con la equivalencia o con D17. MiniGrid es el mundo en el que se desarrolla ahora el núcleo.

- **Reparto de trabajo:** Flash ejecuta y mide, y copia documentos ya aprobados; no redacta diseño ni interpreta resultados (si algo no cuadra, lo dice y para). Opus diseña dentro de lo fijado e implementa. El arquitecto principal redacta los documentos de diseño y los encargos y revisa los informes; un segundo arquitecto hace la revisión doble. El autor aprueba.
- **Auditoría de generalidad (D20):** todo informe de un paso que toque la base la incluye.

- **Proceso de cambio de diseño:** la especificación vive en [`docs/DISENO_COMPONENTES.md`](docs/DISENO_COMPONENTES.md) y [`doc-repositorio/componentes.toml`](doc-repositorio/componentes.toml). La pureza y los límites biológicos se vigilan con `tests/test_pureza.py` y `tests/test_criterios.py`. Los cambios de limpieza sin cambio de conducta se aceptan con `.venv\Scripts\python.exe herramientas/equivalencia.py` (`EQUIVALENCIA: OK`); los cambios de conducta, con el criterio de no inferioridad **D17**. La lista viva de tareas pendientes está en [`docs/PENDIENTES.md`](docs/PENDIENTES.md).
- **El mapa de Componentes es la especificación:** [`doc-repositorio/componentes.toml`](doc-repositorio/componentes.toml) dice dónde debe vivir cada Componente (`destino`) y dónde está hoy (`hoy`); `tests/test_mapa_componentes.py` comprueba que el código coincide con `hoy` en cada mundo.
  - Si mueves, añades o quitas un Componente o una estrategia, actualiza `hoy` (y `hoy_en`, `paso`) en el mismo cambio y regenera los documentos 06 (tabla) y 07 (diagramas): `.venv\Scripts\python.exe herramientas/mapa_componentes.py --escribir`. Nunca se editan a mano.
  - **No cambies `destino`, `clase`, `registran` ni `decision`** sin una decisión nueva o modificada en `docs/DISENO_COMPONENTES.md`, aprobada por el autor. Si el código no puede llegar al destino, para y explica por qué.
  - Nunca cambies la especificación para que pase un test.
- **Ramas de trabajo:** cada paso sale de `main` en su propia rama (`limpieza/`, `conducta/`, `mundo/`, `medicion/` o `docs/`, seguido del paso). Solo se fusiona en `main` cuando cumple su criterio (equivalencia para la limpieza, D17 para la conducta) y el autor lo autoriza. No hagas push a `main`: sube solo la rama de tu paso.
- **Implementa solo el paso que te encarguen** (C1, B1...). Cada encargo dice qué partes de la base puede tocar; ese es el permiso expreso del no negociable 5.
- **Fase B: cada cambio de conducta, por separado y medido** con el criterio de D17, fijado antes de medir. Las mediciones de conducta siguen el protocolo secuencial de D17 (`herramientas/resumen_evaluacion.py --secuencial`). Comparación pareada frente a la referencia de D17, en desarrollo (semillas 31 y 32) y, cuando el paso lo pida, en validación (41 y 42), a 100 000 pasos (`resumen_evaluacion.py --pareada-conjunta` / `--secuencial`):
  - La diferencia de Score tiene una estimación ≥ −0,3 puntos **y** el límite inferior de su IC 95 % ≥ −1,0 puntos.
  - En mínimo y archivos, `benchmark.py` pareado (N = 10) con `--plazo-logico 40`, frente a `datos/benchmark/v5_*_logico40.json`, sin empeoramiento significativo. Mínimo, archivos y ajedrez se quedan siempre en la equivalencia. Su benchmark solo se mide si su equivalencia cambia: si sale idéntica, el benchmark da Δ = 0 por construcción.
  - Se informa también de cada logro con un cambio significativo, aunque no decida.
  - Los informes de conducta dan también las constantes del sistema al que sirve el cambio (O22), como información.
  - **Ampliación de D17 (4/12/2026).** Si D17 de limpieza sale NO CUMPLE solo por el límite inferior (Δ ≥ 0 y el IC cruza el margen), se amplía una única vez con las semillas de validación de Crafter 41 y 42 (100 000 pasos cada una, en las dos versiones) y se decide con las cuatro semillas: IC 95 % pareado con la z de la última mirada del protocolo secuencial; cumple si el límite inferior es ≥ el margen; si no, resultado negativo (`resumen_evaluacion.py --ampliacion-d17`).
  - **Pasos de conducta:** D17 de conducta por paso (margen −1,5 pp, semillas 31–33) y control por fase (margen −1,0 pp, 7 semillas), según [`docs/PUERTAS_CONDUCTA.md`](docs/PUERTAS_CONDUCTA.md).
  - Si no se cumple: un diagnóstico y una ronda. Si sigue sin cumplirse, el cambio queda tras un parámetro del cuerpo o del `Perfil` con el valor de la fase A, y se documenta como resultado negativo.
- **El presupuesto de Crafter se cuenta en pasos del entorno** (`env.step`, P0), no en latidos: `evaluar_crafter.py --pasos N` da N pasos del entorno (N + 1 como mucho, por la segunda primitiva de una sinergia) y la referencia de D17 es la última medición de `main` en Crafter, anotada en [`docs/HOJA_DE_RUTA.md`](docs/HOJA_DE_RUTA.md) con el commit de cada fichero. `--contar latidos` solo sirve para comparar con los datos anteriores (`v5_*.json`, `datos/equivalencia/`).
- **Comprobar la equivalencia antes de tocar conducta:** en pasos que no cambian conducta, `.venv\Scripts\python.exe herramientas/equivalencia.py` debe terminar en `EQUIVALENCIA: OK`.
- **Componentes de mundo:**
  - se declaran en el registro del mundo (`añade` o `sustituye`), nunca por el nombre de un fichero;
  - pueden emitir y modificar piezas de un tipo de la base si son de ese tipo (propiedad por tipo);
  - solo los Componentes `Accion` proponen acciones.
- **La Observación solo la leen los sensores del Core** y los del mundo en `core/sentir/`. Los datos en bruto no llevan valoración: `nutritivo`, `peligro`, `recurso` y `novedad` los interpreta el organismo. Si un mundo los entrega hechos, lo declara en `Perfil.rasgos_declarados`.
- **Preatención:** solo modifica las piezas de los sensores, no crea piezas, no propone acciones y su coste es lineal en lo percibido.
- **Estrategias:** se activan por piezas de la Onda (nunca por el paso, el reloj ni el estado interno del mundo), pueden omitirse, compiten en el Tribunal y sus umbrales son parámetros o se aprenden. Pueden tener fases con esas condiciones.
- **Las constantes de escala** van en el `Perfil` del mundo o en los parámetros de su cuerpo, no en los Componentes generales.
- **Lo aprendido es de cada mundo:** no pasa de un mundo a otro.
- **Mecanismos de memoria (bloques E y F, `ida/nucleo/memoria/mecanismos.py`):** siguen apagados por defecto; un mundo los activa en su `Perfil` si un benchmark pareado demuestra su valor ([`docs/historico/VEREDICTO_E_F.md`](docs/historico/VEREDICTO_E_F.md)).
- Mientras se mide, en la máquina no corre ningún otro proceso de IdA (ni tests ni pruebas rápidas). Cada medición registra sus latidos cortados. **Mediciones en paralelo (5/12/2026):** se admiten solo con plazo lógico y con 0 latidos cortados en todas las mediciones del lote; si alguna tiene latidos cortados, se repite sola. pytest completo nunca se ejecuta en paralelo con mediciones (el test SSE falla con la máquina cargada).
- Los agentes no instalan paquetes sin permiso del autor.

## No negociables

1. **No debilites los tests.** No quites palabras de `PALABRAS_DE_MUNDO` ni imports de `IMPORTS_PROHIBIDOS` en `tests/test_pureza.py`, no añadas excepciones y no relajes aserciones ni umbrales para que algo pase. Si un test falla, di qué falla y por qué.
2. **No metas conocimiento de un mundo en los paquetes base (`ida/nucleo/`, `ida/core/`, `ida/sistemas/`, `ida/s1/`-`ida/s3/`)**, ni directamente ni con trucos que el test no ve (cadenas construidas en ejecución, imports dinámicos, umbrales afinados para un mundo). Va en `ida/mundos/<mundo>`.
3. **El mundo percibe; IdA piensa.** No mejores un mundo haciendo que su sensor calcule o valore por el individuo (búsquedas, planes, oráculos externos, rasgos valorados). Mejora su percepción en bruto o sus Componentes propios.
4. **Harness engineering: consistencia biológica sin atajos ni trucos rígidos.**
   - Las conductas adaptativas deben apoyarse en principios biológicos plausibles: mapas cognitivos/hipocampales, aliestesia homeostática, asimetrías lucha/huida reguladas por el estado somático y equipamiento, o aprendizaje de contingencias.
   - Prohibido parchear comportamientos mediante autómatas deterministas rígidos, "trampas" de juego, secuencias de acciones cableadas para un fin específico o saltos que ignoren el arbitraje del Tribunal.
   - Cualquier mecanismo orgánico candidato debe evaluarse empíricamente con mediciones repetibles con semilla antes y después. Si demuestra generalidad y rigor entre mundos, puede proponerse para su elevación al Core.
5. **No toques el framework base (`ida/nucleo/`, `ida/core/`, `ida/s1/`-`ida/s3/`) sin permiso expreso del autor.** Si es imprescindible, en un commit propio, explicado, y comprobando que una vida con semilla da lo mismo antes y después cuando el cambio no busca cambiar la conducta. Cuenta como permiso expreso el que concede cada encargo (un paso de [`docs/PENDIENTES.md`](docs/PENDIENTES.md)), y vale solo para ese paso y mientras dure su encargo. Ese permiso no cambia las reglas 1 a 3: la pureza de los paquetes base y sus tests se mantienen.
6. **Verifica antes de afirmar.** Cada afirmación sobre el código cita fichero y línea o la salida de un comando. Lo que no hayas comprobado, márcalo como no verificado.
7. **No inventes cifras, referencias ni mecanismos.** Toda cifra publicada lleva su comando, sus semillas, su número de vidas y su fecha, y se compara con la versión anterior en las mismas semillas. Publica también los resultados negativos.
8. **Un commit por cambio**, con mensaje descriptivo. Nada de `push` sin que el autor lo pida.
9. **Sin lenguaje enfático.** Describe con cifras y límites. **Informes y documentación, en español** (también las respuestas al autor, los mensajes de PR y los resúmenes).
10. **No importes `chess` fuera de `ida/mundos/ajedrez/`** (licencia, ver [`NOTICE`](NOTICE)).
11. **Seguridad:** el mundo de archivos solo puede tocar su bioma; no amplíes esa frontera. El panel y la pila de observabilidad escuchan solo en local.
12. **Sobriedad (D18).** Antes de crear un Componente, una estrategia o un parámetro, modifica uno existente. Las piezas propias de un mundo no pueden aumentar (`tests/test_trinquete_mundos.py`). Todo informe de conducta incluye el antes y el después de Componentes, piezas propias y parámetros nuevos.
13. **Las tres preguntas de D18.** Una mejora de Score solo entra si supera las tres preguntas de D18 y se atribuye al sistema cuyo objetivo sirve.
14. **Rebase tras conducta.** Tras fusionar un paso de conducta, la equivalencia y la invariancia se rebasan al nuevo `main`, en un paso explícito y autorizado.
15. **Conocimiento de partida (D19).** Cada hecho de un manual se clasifica como invariante del nicho o regla de tarea y lleva cita literal o no se declara. Antes de publicar una cifra con manual, su efecto se mide con una curva de ablación.
16. **Validación antes de afirmar.** Una cifra de un mundo solo se da por buena con semillas de validación que no se han usado para desarrollar. Lo medido solo con la semilla de desarrollo se presenta como tal.

## Antes de proponer un cambio

```bash
python -m pytest -q
ruff check ida tests
mypy ida
git diff --stat -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3   # ¿tocaste el framework base? justifícalo
```
