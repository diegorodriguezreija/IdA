# Reglas para agentes de IA que contribuyan a IdA

Gran parte del código de IdA se escribió con agentes de IA bajo la dirección y la revisión del autor. Estas reglas valen para cualquier agente (y persona) que proponga cambios.

## Lee primero

1. [`docs/GUIA_DE_ENTRADA.md`](docs/GUIA_DE_ENTRADA.md): qué es IdA, qué documento manda en cada cosa y cómo se trabaja (10 minutos).
2. Tu encargo: dice qué puedes tocar, la puerta fijada antes de medir y las semillas que puedes usar. **Implementa solo el paso que te encarguen.**
3. [`docs/HOJA_DE_RUTA.md`](docs/HOJA_DE_RUTA.md) (el orden de trabajo, las semillas libres y las ramas aparcadas) y, si el paso cambia la conducta, [`docs/PUERTAS_CONDUCTA.md`](docs/PUERTAS_CONDUCTA.md), apartados 8 y 9.

En el diseño manda [`docs/DISENO_COMPONENTES.md`](docs/DISENO_COMPONENTES.md); en el orden, la hoja de ruta; en la aceptación de un cambio, PUERTAS_CONDUCTA. [`docs/VISION.md`](docs/VISION.md) y [`docs/MARCO_TEORICO.md`](docs/MARCO_TEORICO.md) orientan pero no mandan: al diagnosticar o diseñar, revisa sus ideas (VISION, sección 8) por si alguna da una solución más biológica. Lo que está en [`docs/historico/`](docs/historico/README.md) es registro: se cita, no se edita.

## Cómo se trabaja

- **Reparto:** Flash ejecuta y mide, y copia documentos ya aprobados; no redacta diseño ni interpreta resultados (si algo no cuadra, lo dice y para). Opus diseña dentro de lo fijado e implementa. El arquitecto director redacta los documentos de diseño y los encargos y revisa los informes; un segundo arquitecto hace la revisión doble. El autor aprueba.
- **Ramas:** cada paso sale de `main` en su propia rama (`limpieza/`, `conducta/`, `mundo/`, `medicion/` o `docs/`, seguido del paso). Solo se fusiona en `main` cuando cumple su puerta y el autor lo autoriza. No hagas push a `main` salvo que el encargo lo autorice expresamente.
- **Puertas:** un paso de limpieza se acepta con `.venv\Scripts\python.exe herramientas/equivalencia.py` en `EQUIVALENCIA: OK`; un paso de conducta, con el modelo ligero de [`docs/PUERTAS_CONDUCTA.md`](docs/PUERTAS_CONDUCTA.md) (apartado 8), que manda sobre cualquier otro texto en esto. Lo que falló su puerta no viaja dentro de otro paso.
- **Antes de escribir algo nuevo** ([`docs/HOJA_MEDIO_PLAZO.md`](docs/HOJA_MEDIO_PLAZO.md), 5.0): pregunta si lo resuelve un mecanismo escrito y apagado (bloques E y F de `ida/nucleo/memoria/mecanismos.py`, juzgados con su prueba animal); si el mecanismo que cambias vive en el Core, muévelo primero a un Componente sin cambiar la conducta (mismo punto del latido y exento de la guillotina); y declara qué rasgo del arquetipo lo modula, o que ninguno.
- **Auditoría de generalidad (D20):** todo informe de un paso que toque la base la incluye.
- **El mapa de Componentes es la especificación:** [`doc-repositorio/componentes.toml`](doc-repositorio/componentes.toml) dice dónde debe vivir cada Componente (`destino`) y dónde está hoy (`hoy`); `tests/test_mapa_componentes.py` lo comprueba.
  - Si mueves, añades o quitas un Componente o una estrategia, actualiza `hoy` (y `hoy_en`, `paso`) en el mismo cambio y regenera los documentos 06 y 07: `.venv\Scripts\python.exe herramientas/mapa_componentes.py --escribir`. Nunca se editan a mano.
  - **No cambies `destino`, `clase`, `registran` ni `decision`** sin una decisión nueva o modificada en `docs/DISENO_COMPONENTES.md`, aprobada por el autor. Nunca cambies la especificación para que pase un test.
  - Declarar las `entradas` de un Componente activa su filtro `activo()` y puede cambiar la conducta: se hace con la equivalencia como puerta.

## Reglas técnicas

- **Componentes de mundo:** se declaran en el registro del mundo (`añade` o `sustituye`), nunca por el nombre de un fichero; pueden emitir y modificar piezas de un tipo de la base si son de ese tipo; solo los Componentes `Accion` proponen acciones.
- **La Observación solo la leen los sensores del Core** y los del mundo en `core/sentir/`. Los datos en bruto no llevan valoración: `nutritivo`, `peligro`, `recurso` y `novedad` los interpreta el organismo. Si un mundo los entrega hechos, lo declara en `Perfil.rasgos_declarados`.
- **Preatención:** solo modifica las piezas de los sensores, no crea piezas, no propone acciones y su coste es lineal en lo percibido.
- **Estrategias:** se activan por piezas de la Onda (nunca por el paso, el reloj ni el estado interno del mundo), pueden omitirse, compiten en el Tribunal y sus umbrales son parámetros o se aprenden.
- **Las constantes de escala** van en el `Perfil` del mundo o en los parámetros de su cuerpo, no en los Componentes generales. **Lo aprendido es de cada mundo:** no pasa de un mundo a otro.
- **El presupuesto de Crafter se cuenta en pasos del entorno** (`env.step`), no en latidos.
- **Mediciones:** con plazo lógico; cada una registra sus latidos cortados. En paralelo solo con plazo lógico y 0 latidos cortados en todo el lote. pytest nunca a la vez que las mediciones. Para cancelar mediciones en paralelo, primero el lanzador. Los datos van a una carpeta temporal fuera del repositorio y se copian al final.
- **Los agentes no instalan paquetes** sin permiso del autor, ni leen o usan credenciales.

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
