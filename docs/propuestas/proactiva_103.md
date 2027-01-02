# Encargo 103, primera tanda: diseño de la Proactiva de S3

1/1/2027. Rama `nucleo/proactiva-103`, desde `origin/main` (`e634966b`). Para A1. No hay código del núcleo todavía ni se ha usado ninguna semilla reservada.

## 1. Cuatro decisiones que necesito de A1

**1. El daño: en el prototipo no actúa.** La regla 5 (el daño conocido baja la probabilidad) y «el miedo de S1 sigue restando» leen la sección «peligro», que es de `ValorPresente`. En el núcleo actual esa sección no se registra (D25). En mi ensayo no existió en ninguna decisión de S3, así que el daño valió siempre 0.
- **Propuesta:** leer la sección «peligros» de `Amenaza`, que sí existe en este núcleo: `dano_esperado(clase) / 100`, la misma unidad y sin constantes nuevas. Solo baja la probabilidad del plan.
- **Consecuencia:** se aparta del prototipo medido. Sus cifras de Crafter y pradera son sin daño.
- **Lo que no cambia:** `ValorPresente` sigue sin restar miedo aquí. El freno de S1 es el de hoy: seguridad interrumpe a S3.

**2. El modo del prototipo.** Tiene tres: S (el valor se suma), M (además, el plan quita peso a la costumbre) y O (orden). El encargo describe S y es lo que haré, pero no dice con cuál salieron las cifras de la tabla. En el ensayo (sección 6), S y M empatan. **Confirma que es S.**

**3. El perfil de base de las puertas.** El encargo no dice si las cuatro mejoras de D24 van encendidas en los dos grupos. **Propongo que sí,** como en el encargo 90, y D26, D27 y D28 apagadas.

**4. La herencia.** Al linaje solo pasa lo demostrado, y la única excepción (D23) vale solo para «valor_actos». «Efectos» pasa también lo no demostrado, topado a 3. **D29 tiene que declarar esta segunda excepción.**

## 2. Qué se monta

Con `Perfil.proactiva_s3`, apagado por defecto. Sin `probar_hipotesis`, error al nacer.

| Pieza | Dónde | Qué hace |
|---|---|---|
| **`Prevision`** (nuevo) | S3 · Interpretar, el último | Aprende efectos, planea y elige experimentos. Emite una pieza de tipo `Plan` |
| Sección **«efectos»** | Memoria; dueño, `Prevision` | Por acto (tipo y clase) y contexto (lo que lleva, si está cerrado, si coincide): intentos, efectos y ocasiones |
| `ValorPlan` (ya existe) | S3 · Reaccionar | Da el valor del plan a su primer acto y 0 a los demás. Sin pieza `Plan`, 0 en todos, como hoy |
| `Hipotesis` (ya existe) | S3 · Actuar | Suma como hoy. Cambio único: si sale elegido el acto del plan, usa **la casilla del plan**, no la que sorteó el `Repertorio` |

**Por qué un Componente nuevo (D18).** El `Plan` de F2, escrito y apagado, sigue una cadena ya dada; no la descubre. `PerseguirMetas` encadena hacia atrás, pero no es elegible sin metas del manual; `Requisito` solo aprende de COGER y USAR, y anota si la cosa cambió, no si abre paso ni si sacia. Ampliarlos cambiaría la conducta con el interruptor apagado.

**Análogo:** la acción dirigida a metas, que usa la relación aprendida entre acto y resultado (Balleine y Dickinson, 1998). **Rasgo que lo modula:** la apertura, solo en el valor de los experimentos.

## 3. Las tres dimensiones

- **Reactiva.** Guarda lo que había antes de actuar (`marcar_elegibilidad`) y al latido siguiente anota el efecto. Lo hace en `aprender`, el gancho único de plasticidad (D6), y no en el barrido `reactiva`: ahí un latido cortado perdería el efecto. El último acto de la vida, en `aprender_ultimo`. Dormida no anota. Aprende también de lo que deciden las estrategias, con la traducción de D25 (`acto_equivalente`).
- **Activa.** Trae de «efectos» la probabilidad y las condiciones de lo que alivia cada necesidad con déficit ≥ 0,35.
- **Proactiva.** Encadena hacia atrás o, sin plan y sin susto reciente, elige un experimento. Emite el plan.

Lo imaginado vive solo en la pieza `Plan`: nada de lo que aprende la lee. Las vueltas (regla 8) se cuentan solo cuando decidió `Hipotesis` con ese plan, como en el prototipo.

**La pieza `Plan`:** `acto`, `objetivo`, `necesidad` (vacía si es un experimento), `probabilidad`, `coste`, `valor` y `cadena`. Se registra en `ef`, sin coste de atención: es una intención de acto, no algo percibido.

> **Corregido el 2/1/2027, aprobado por A1.** La primera versión la ponía en `ev`, con 1 de amplitud, y decía que perderla con la amplitud llena era un efecto pequeño. No lo es: en dos vidas de pradera (semilla 31), 24 de las 61 decisiones con plan lo perdían, y la conducta se apartaba de la referencia. Que S3 planee sin pagar atención ni potencia queda declarado como deuda en D29.

## 4. El contrato del cuerpo

Un método nuevo, `Cuerpo.terreno(ctx)`, devuelve una foto de este latido o `None`. Sin terreno no hay plan, y S3 decide como hoy. Las posiciones son opacas: S3 solo las compara y las devuelve.

| `Terreno` | Da |
|---|---|
| `cosas` | posición → clase, si es agente, si está cerrada al paso y sus datos comparables |
| `actos` | nombre y verbo de lo que el cuerpo sabe hacer sobre una cosa |
| `sitio(objetivo)` | la posición a la que iba una acción ejecutada |
| `pasos(p)` | pasos hasta ponerse junto a `p`, o `None` si no llega |
| `hacia(p)`, `sobre(p)` | el objetivo para dar el primer paso hacia `p` o para actuar sobre ella |
| `queda_por_ver()` | si puede llegar a algo sin ver |
| `esconde(p)` | si tras `p` hay sitio al que no llega |
| `estorbo(metas, abribles)` | lo primero que corta el mejor camino: una cosa, algo sin ver o nada |

- La búsqueda de caminos pasa de S3 al cuerpo. La implementa la cuadrícula con lo que su `Repertorio` ya recuerda de esta vida.
- **Datos comparables:** texto o entero, sin posición, estado ni marcas de visión (la misma lista que el prototipo).
- Los mundos sin cuadrícula devuelven `None`.

## 5. Diferencias con el prototipo

1. **Orden fijo al averiguar.** El prototipo recorre un conjunto de textos y sus empates dependen del proceso. Se ordena para que la misma semilla dé la misma vida.
2. **Dormir tras un susto.** El prototipo se salta ese filtro de `Hipotesis` (D26). Se conserva.
3. **Herencia por el legado,** no en memoria del proceso. El tope se aplica al heredar.
4. **El daño,** si A1 acepta la decisión 1.

**Constantes.** Las del prototipo, congeladas. Se reutilizan 0,97, 0,35 y el tope de 3. Nuevas en `Prevision`: 0,1, 0,9, 3, 4 y 2 (ruido, acuerdo, condiciones, sucesos, pruebas); 0,5, 20, 10 y 3 (buscar y costes); 0,02 y 0,05 (umbrales de déficit). Nuevas en el cuerpo: 4 y 3 (cruzar algo que se abre, cruzar lo no visto). No propongo cambiar ninguna.

## 6. Ensayo del prototipo y coste

Semilla de desarrollo 31, D24 encendido, plazo lógico 40 y 0 latidos cortados. Son 3 linajes × 10 vidas por celda: orienta, no mide ninguna puerta.

| Éxitos de 30 | `probar_hipotesis` | S | M | O |
|---|---|---|---|---|
| DosLlaves | 6 | 26 | 26 | 29 |
| MetaALaVista | 10 | 29 | 29 | 30 |

| Coste, apagado → S | Puzles | Pradera (1 vida, 600 latidos) |
|---|---|---|
| Elegir acto, mediana por decisión | 0,05–0,06 → 0,20–0,28 ms | 0,06 → 1,07 ms |
| Latidos por segundo | 288 → 270 | 238 → 232 |

- **Riesgo:** el prototipo planea solo cuando S3 decide; `Prevision` corre antes y no siempre lo sabe. Si planeara en cada latido, la pradera podría perder hasta una cuarta parte de la velocidad (1,07 ms sobre 4,2 ms por latido; estimado).
- **Mitigación sin cambiar la conducta:** no planear dormida, con sueño ineludible, ni con metas pendientes si S1 o S2 ya han propuesto algo, porque ahí `Hipotesis` no puede decidir.
- **El plazo lógico no ve este coste,** porque cuenta operaciones (unas 4 más por latido). Por eso el informe dará también latidos por segundo.
- **«Efectos» no tiene tope de contextos.** En el ensayo acabó con entre 17 y 28 en los puzles. El informe dará su tamaño por generación.

**Aviso sobre la puerta C.** En la única vida de Crafter que probé (232 latidos), S3 no decidió ni una vez: con metas del manual pendientes solo decide si nadie propone nada. Si es lo habitual, C comprobará que no estorba, no que ayuda. El informe dirá cuántas veces decidió S3.

## 7. Segunda tanda

- **Base:** `ida/nucleo/mundo.py` (interruptor y contrato), `ida/core/montaje.py` (comprobación), `ida/s3/` (`Prevision`, `ValorPlan`, `Hipotesis` y su montaje).
- **Cuerpo:** `ida/cuerpos/cuadricula/` (el terreno).
- **Documentos:** D29 en `DISENO_COMPONENTES.md`, `componentes.toml` y los documentos 06 y 07.
- **Pruebas:** una por regla de conducta; apagado, idéntico; la misma vida en dos procesos; lo imaginado no toca efectos, hábitos ni saber.
- **Orden:** código y pruebas, puerta A, puertas y predicciones subidas, y después las medidas B a F.
- **Sobriedad (D18):** un Componente y una sección más; ninguna estrategia ni pieza propia de un mundo.
