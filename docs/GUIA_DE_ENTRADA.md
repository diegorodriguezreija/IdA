# Guía de entrada a IdA

> Para quien llega al proyecto, persona o agente de IA. En diez minutos de lectura sabrás qué es IdA, qué documento manda en cada cosa y cómo se trabaja. Redacción del arquitecto director (8/12/2026), aprobada por el autor.

## 1. Qué es IdA, en cinco frases

1. IdA es una arquitectura cognitiva de inspiración biológica. Su objetivo es reunir, como mecanismos generales, los que en la biología hacen florecer la inteligencia de los mamíferos ([`MANIFIESTO.md`](../MANIFIESTO.md), [`VISION.md`](VISION.md)).
2. Cada individuo tiene un cuerpo que se gasta y un **latido**. En cada latido, el Core siente y regula, tres sistemas piensan por turnos sobre la misma **Onda** (S1 supervivencia, S2 valor, S3 verdad) y un **Tribunal** elige la acción ([`README.md`](../README.md#un-latido)).
3. La Experiencia tiene tres dimensiones: **reactiva** (el presente), **activa** (el pasado, dentro de la vida y entre vidas por el **linaje**) y **proactiva** (el futuro). Hoy la reactiva es fuerte y la proactiva casi no existe ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), sección 2).
4. El mismo núcleo vive en varios mundos sin saber en cuál está: el mundo percibe; IdA piensa. MiniGrid es el laboratorio; Crafter, el control de que nada se rompe.
5. El objetivo es el mecanismo, no la cifra. Un mecanismo se demuestra con una **prueba animal** (la conducta aparece, desaparece al quitar el mecanismo y se repite en una variante reservada) y se vigila con los bancos.

## 2. Qué leer, en este orden

| # | Documento | Para qué | Tiempo |
|---|---|---|---|
| 1 | Esta guía | El mapa | 10 min |
| 2 | [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md) | Dónde estamos, las reglas del conocimiento (R1–R10) y las fases | 15 min |
| 3 | [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md) | El paso de ahora, las semillas libres y las ramas aparcadas | 5 min |
| 4 | [`ARQUITECTURA_ACTUAL.md`](ARQUITECTURA_ACTUAL.md) | El código de verdad: Componentes, latido, memoria y lo que está apagado | 20 min |
| 5 | [`DISENO_COMPONENTES.md`](DISENO_COMPONENTES.md) | Las decisiones de diseño (D1–D21) y cómo se cambian | Según el paso |
| 6 | [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) | Cómo se acepta un cambio (apartados 8 y 9: modelo ligero y pruebas animales) | Antes de medir |
| 7 | [`RESULTADOS_VIGENTES.md`](RESULTADOS_VIGENTES.md) | Las cifras de hoy y los defectos conocidos | 5 min |

Si eres un agente con un encargo, lee también [`AGENTS.md`](../AGENTS.md) entero: son las reglas que no se negocian.

## 3. Qué documento manda en cada cosa

La documentación tiene tres capas:

| Capa | Dónde | Qué contiene | ¿Manda? |
|---|---|---|---|
| **Visión** | [`VISION.md`](VISION.md), [`MARCO_TEORICO.md`](MARCO_TEORICO.md), [`MANIFIESTO.md`](../MANIFIESTO.md) | El horizonte, los referentes biológicos y las ideas de diseño (VISION, sección 8, ideas a–l) | No: orienta. Las ideas se consultan al diagnosticar y diseñar |
| **Guía viva** | `docs/` | Lo que rige el trabajo de hoy | Sí, cada uno en lo suyo (tabla siguiente) |
| **Registro** | [`historico/`](historico/README.md) | Informes de pasos cerrados, protocolos ya medidos y hojas anteriores | No: es la evidencia. Se cita, no se edita |

Dentro de la guía viva:

| En qué | Manda |
|---|---|
| El orden de trabajo | [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md) |
| El rumbo, las fases y las reglas del conocimiento | [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md) |
| El *qué* y el *cómo* del diseño | [`DISENO_COMPONENTES.md`](DISENO_COMPONENTES.md) y [`componentes.toml`](../doc-repositorio/componentes.toml) |
| Cómo se acepta un cambio de conducta | [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) |
| Cómo se mide en MiniGrid y en el linaje | [`PROTOCOLO_MINIGRID.md`](PROTOCOLO_MINIGRID.md), [`PROTOCOLO_LINAJE.md`](PROTOCOLO_LINAJE.md), [`METODO_MEDICION.md`](METODO_MEDICION.md) |
| El mundo MiniGrid y la observabilidad | [`DISENO_MINIGRID.md`](DISENO_MINIGRID.md), [`DISENO_OBSERVABILIDAD.md`](DISENO_OBSERVABILIDAD.md) |
| Las tareas abiertas | [`PENDIENTES.md`](PENDIENTES.md) |
| Las cifras de hoy | [`RESULTADOS_VIGENTES.md`](RESULTADOS_VIGENTES.md) |
| Las reglas para agentes | [`AGENTS.md`](../AGENTS.md) |

Si dos documentos chocan: en el orden, manda la hoja de ruta; en el diseño, DISENO_COMPONENTES; en la aceptación de un cambio, PUERTAS_CONDUCTA.

## 4. Cómo se trabaja

**Papeles.** El **autor** aprueba todo. El **arquitecto director** diseña y escribe los encargos; un **arquitecto revisor** hace la revisión doble. **Opus** diseña dentro de lo fijado e implementa. **Flash** ejecuta, mide y copia documentos aprobados, sin diseñar ni interpretar; si algo no cuadra, para y lo dice.

**El ciclo de un paso:**
1. El director escribe el **encargo**: el agente, si es conversación nueva o continuación, el tiempo aproximado, los adjuntos, qué hacer, la **puerta** fijada antes de medir y las semillas que puede usar.
2. El agente trabaja en **su propia rama** (`conducta/`, `mundo/`, `medicion/`, `limpieza/` o `docs/`).
3. Mide con la puerta del encargo y escribe un **informe** con las cifras, su comando y sus semillas, también si son malas.
4. El director revisa, el revisor hace la revisión doble y el autor decide.
5. Si se aprueba, se fusiona en `main`. Si no, la rama se aparca con su motivo en la hoja de ruta. Lo que falló no viaja dentro de otro paso.

**Tipos de paso:**
- **Limpieza:** no cambia la conducta. Puerta: `herramientas/equivalencia.py` termina en `EQUIVALENCIA: OK`.
- **Conducta:** cambia lo que IdA hace, a propósito. Puerta: el modelo ligero ([`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md), apartado 8): desarrollo libre (dos iteraciones como mucho), una prueba dirigida (la prueba animal o una pareja de semillas de validación en la tarea objetivo), y las firmas deciden qué más se mide.
- **Cierre de fase:** validación completa de MiniGrid, control de Crafter con semillas nuevas y sensibilidad al arquetipo.

**Antes de escribir código nuevo,** tres preguntas ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), 5.0): ¿lo resuelve un mecanismo que ya está escrito y apagado? ¿El mecanismo que voy a cambiar vive en el Core (entonces, primero se mueve a un Componente sin cambiar la conducta)? ¿Qué rasgo del arquetipo lo modula?

## 5. Semillas: la regla de oro

Una semilla de validación o reservada **decide una sola vez** y nunca se mira episodio a episodio. Hay semillas de desarrollo (libres), de validación (una pareja por paso, en orden), de fin de fase y reservadas (evaluaciones que se publican). Qué bloque toca ahora está en [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md); las reglas y las gastadas, en [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md), apartados 5, 7 y 9. Las herramientas rechazan las semillas gastadas.

## 6. Vocabulario mínimo

| Término | Qué es |
|---|---|
| **Latido** | Un ciclo completo: sentir, regular, pensar y actuar |
| **Onda** | El espacio de trabajo de cada latido, con plazo (frecuencia), amplitud (cuántas piezas caben en la atención) y potencia |
| **Pieza** | Lo que circula por la Onda: un objeto, un valor, una creencia, una acción… Cada pieza tiene dueño, origen y confianza |
| **Componente** | Una unidad de procesamiento que lee y escribe piezas de su tipo; se declara en `componentes.toml` |
| **Guillotina** | Corta la cognición cuando se agota el plazo; el Tribunal decide con lo que haya |
| **Tribunal** | Elige la acción entre las que proponen los sistemas, según el estado del cuerpo |
| **Manual** | Conocimiento escrito de partida de un mundo, con cada hecho citado y clasificado (D19) |
| **Linaje** | Lo que un individuo deja al morir y hereda su descendencia |
| **Arquetipo** | El carácter del individuo (rasgos de personalidad) |
| **Equivalencia** | Comprobación de que un cambio no altera la conducta (`EQUIVALENCIA: OK`) |
| **Firmas** | Huella de cada episodio, para saber si dos versiones hacen exactamente lo mismo |
| **D17** | El criterio de no inferioridad en Crafter |
| **Prueba animal** | Un mundo diminuto que mira una sola conducta con un referente en la psicología animal |
| **Plazo lógico** | La guillotina cuenta operaciones en lugar de milisegundos: resultado idéntico aunque la máquina esté cargada |

## 7. Para empezar a ejecutar

Instalación y primera vida: [`README.md`](../README.md#pruébalo-en-1-minuto). Entorno de desarrollo y comprobaciones: [`CONTRIBUTING.md`](../CONTRIBUTING.md). Antes de proponer un cambio: `python -m pytest -q`, `ruff check ida tests` y `mypy ida`.
