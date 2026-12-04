# IdA: diseño por Componentes (decisiones)

**Fecha:** 22/11/2026. **Base:** `main` en `eaeadaa` (`crafter-general-v4`).
**Origen:** sección 0 y paso R1 de [`PLAN_COMPONENTES_Y_HOJA_DE_RUTA.md`](PLAN_COMPONENTES_Y_HOJA_DE_RUTA.md), con el flujo de alto nivel que dio el autor el 22/11/2026. El autor delegó las decisiones abiertas en el arquitecto; todas son revisables por él.
**Qué sustituye:** la sección 0.2 del plan (preguntas abiertas) y los pasos R1 a R7, que pasan a ser las fases A y B de este documento (sección 5).

**Especificación verificable:** el reparto de Componentes que deciden estas páginas está en [`doc-repositorio/componentes.toml`](../doc-repositorio/componentes.toml) (destino, dónde está hoy, paso y decisión de cada uno). Un test comprueba que el código coincide con ella, y [`doc-repositorio/06_MAPA_DE_COMPONENTES.md`](../doc-repositorio/06_MAPA_DE_COMPONENTES.md) se genera desde ella. Cambiar un destino exige modificar antes la decisión correspondiente aquí (sección 7).

Dos objetivos, en este orden de prioridad:
1. **Diseño coherente:** biológicamente plausible, y con Componentes coherentes entre sistemas y mundos.
2. **Score intacta:** la reorganización (fase A) da el mismo JSON. Los cambios de conducta (fase B) se aceptan solo si no empeoran, según el criterio fijado de antemano (D17).

---

## 1. Hechos del código que condicionan el diseño

Comprobados en `eaeadaa`:

| Hecho | Dónde | Consecuencia |
|---|---|---|
| Ya hay un registro de Componentes de mundo por destino (`"S1.Interpretar"`, `"CORE.Sentir"`...) | `ida/core/mundo.py:171`, `ida/core/latido.py:68-78`; lo usa archivos (`archivos.py:277`) | No hay que inventarlo: se amplía (D3) |
| La propiedad de las piezas se comprueba por **tipo**, no por nombre ni sistema | `ida/core/onda.py:225` | Componentes del mismo tipo en distintos sistemas o mundos ya pueden modificar sus piezas (D3) |
| La saliencia es interpretación: el arousal de cada pieza `Exterocepcion` sale de `peligro`, `nutritivo` y `novedad` | `ida/core/sentidos.py:57` | Sacar la valoración del adaptador cambia el arousal en el Core salvo que se reponga antes de que nadie lo lea (D5) |
| El adaptador de Crafter entrega rasgos valorados (`nutritivo`, `recurso` desde el manual, `novedad` por tiempo, gradientes de comida) | `ida/mundos/crafter.py:317-343` | No es un dato en bruto (D4) |
| El peligro aprendido se calcula antes de Sentir, escribiendo en la Observación, también dormido | `ida/core/latido.py:134`, `243-273` | La alarma que despierta depende de él (`latido.py:428-433`) |
| El Core lee la Observación fuera de los sensores (mapa, transformaciones, requisitos) | `ida/core/latido.py:300-360` | Hay lectores que no pasan por la Onda (D4) |
| En Crafter, `COMER`, `ATACAR` y `COGER` son `do` y, si no se mira al objetivo, primero se gira: dos pasos del entorno en un latido | `ida/mundos/crafter.py:404-412` | Una tecla por latido cambia la conducta (D9, fase B) |
| `Anticipacion` es F1 (bloque F, `827a6a5`, 16/11), anterior a la fase de generalización. `Peticion` sí es de la fase (`ef066cb`, 20/11) | `ida/sistemas/comun.py:59`, `115` | Corrige la sección 2.3 del plan (D11) |
| La decisión 18 de `REDISENO_BASE.md` ya fija la prioridad S1 > S2 > S3 y acepta que S3 se quede sin turno con estrés crónico | `docs/REDISENO_BASE.md`, decisión 18 | D14 |
| La comparación pareada conjunta (31 y 32, 100 000 pasos) tiene un IC 95 % de unos ±1 punto de Score | `docs/MEDICION_MATERIAL_MAPA.md` (1,08 [0,17; 2,10]) | Resolución del criterio de no inferioridad (D17) |

---

## 2. El latido (D1)

Ocho pasos. En negrita, lo que no existe hoy con ese nombre.

| Paso | Qué hace | Quién | Paga atención | Corre dormido |
|---|---|---|---|---|
| 1. Onda | Copia de la anterior: `ei` = `ef` anterior; la anterior pasa a la **memoria a corto plazo** (cola de ondas, tamaño fijo) | Core | — | Sí |
| 2. Sentir | Datos en bruto del cuerpo y del mundo (D4) | Core · Sentir (y sensores del mundo) | No | Sí |
| 3. **Preatención** | Anotación preatentiva de lo sentido: saliencia y valoración rápida (D5) | Componentes preatentivos de S1 · Sentir | No | Sí |
| 4. **Plasticidad** | Cada Componente que aprende lo hace del efecto de la acción anterior (D6) | El dueño de cada parte de la memoria | No | Sí |
| 5. **Regulación** | Reglas instantáneas que fijan frecuencia, amplitud y potencia de la Onda (D12) | Core | — | Sí |
| 6. Cognición | S1 → S2 → S3, cada uno Sentir, Interpretar, Reaccionar y Actuar; guillotina por plazo | Sistemas | Sí | No (parálisis) |
| 7. Actuar | El Tribunal acepta una Actuación y el Core ejecuta su primitiva (D9) | Core · Actuar | No | Solo lo que dicta el sueño |
| 8. Cierre | Marcar para guardar (arousal y feedback), episodios desde la memoria a corto plazo, indicadores | Core | — | Sí |

**Por qué así (biología):**
- Pasos 2 y 3: los receptores transducen; la saliencia ascendente y la valoración innata (colículo superior, la vía rápida de la amígdala) se calculan en paralelo y **antes** del cuello de botella de la atención. Por eso la preatención no paga amplitud.
- Paso 4: la plasticidad sináptica es local y no consume atención.
- Paso 5: los sistemas de activación del tronco encefálico (locus coeruleus, formación reticular) fijan la ganancia y el ritmo del procesamiento a partir del estado, sin pensar.
- Dormido: la corteza se desconecta, pero la vigilancia preatentiva sigue (pasos 2 a 5). Por eso un animal dormido despierta ante una amenaza.

**Equivalencia:** el orden 2 → 3 → 4 reproduce el de hoy (peligro aprendido y estimado antes de que nadie lea lo sentido; luego `_aprender`). La regulación (paso 5) lee lo mismo que lee hoy `Marcapasos.ritmo` (indicadores del latido anterior), así que da los mismos valores. Leer lo sentido en el propio latido es la fase B (B2).

---

## 3. Decisiones

### D2. Estructura de paquetes

La estructura del código es el diagrama de la arquitectura. Un Componente por fichero. **Estructura implantada en el paso A2.**

```text
ida/
  nucleo/            mecánica sin cognición: onda, pieza, arquitectura (Componente, Módulo, Sistema),
                     memoria/ (almacen, proposiciones, lugares, secciones, mecanismos), soma, linaje,
                     vocabulario, contrato del mundo, persistencia, azar, estrategia...
  core/
    latido.py        el latido: crea la Onda, siente, regula, lanza la Onda a los sistemas y actúa (Organismo)
    montaje.py       lo que ocurre al nacer: montaje del registro, del cuerpo y de las secciones de memoria
    sentir/          interocepcion.py, propiocepcion.py, exterocepcion.py, ambiente.py
    actuar/          tribunal.py, actuador.py
    regulacion.py    reglas de la Onda (hoy Marcapasos)
  sistemas/          circuito común de S1-S3: accion.py, anticipacion.py, peticion.py, estrategia.py (un Componente
                     por fichero); piezas.py y motivacion.py (lecturas comunes de la Onda); crear_sistemas() en __init__.py
  s1/  sentir/ interpretar/ reaccionar/ actuar/   (estrategias en reaccionar/estrategias/)
  s2/  ...
  s3/  ...
  cuerpos/
    cuadricula/      familia de cuerpos (D10), misma estructura: core/actuar/, s1/interpretar/...
  mundos/
    crafter/
      adaptador.py   observar (en bruto), ejecutar (primitivas), verbos
      perfil.py      parámetros y constantes de escala
      manual.json
      registro.py    qué Componentes añade o sustituye, y en qué módulo (D3)
      core/sentir/  s1/sentir/  s1/interpretar/  s1/reaccionar/estrategias/ ...
    minimo/ archivos/ snake/ ajedrez/   (misma forma)
```

- El paquete raíz sigue siendo `ida` (minúsculas, convención de Python). `ida/core` pasa a ser el sistema Core; la mecánica que hoy vive en `ida/core/*.py` se mueve a `ida/nucleo/`.
- **Importaciones permitidas:** `nucleo` ← `core` (que incluye el latido) ← `sistemas` ← `s1`-`s3` ← `cuerpos` ← `mundos`. Ningún paquete importa a los que van detrás de él, con una salvedad: `crear_sistemas()` (`ida/sistemas/__init__.py`) importa `s1`-`s3` dentro de la función, al llamarla, para montarlos en su orden. Lo vigila `test_pureza` (que `ida/sistemas` es base y no importa `cuerpos` ni `mundos`).
- **El circuito común** (`ida/sistemas/`, C4): los Componentes que repiten S1, S2 y S3 en sus etapas (`Accion`, `Anticipacion`, `Peticion`, `Estrategia`) y las lecturas comunes de la Onda. Cada sistema los monta con su propio catálogo; no son de ningún sistema.

### D3. Registro declarado de Componentes

Las carpetas organizan; **el registro declara**. Nada se activa por el nombre de un fichero.

```python
# ida/mundos/crafter/registro.py
REGISTRO = {
    "cuerpo": "cuadricula",
    "S1.Sentir":       {"añade": [ValoracionCrafter()]},            # preatentivo (D5)
    "S1.Interpretar":  {"añade": [Amenaza(), Apetencia(), Recinto()]},
    "S1.Reaccionar":   {"estrategias": {"añade": [Afrontar(), Proteger(), SalirDelRecinto()]}},
}
```

- **Dos verbos:** `añade` (se ejecuta después de los generales del módulo, en el orden declarado) y `sustituye` (ocupa el sitio del general con ese nombre; mismo tipo obligatorio).
- **Nombres únicos por módulo:** un Componente de mundo con el nombre de uno general solo se acepta si se declara `sustituye`. Así no hay sustituciones implícitas.
- **Propiedad por tipo** (como hoy, `onda.py:225`): un Componente de mundo puede emitir y modificar piezas de un tipo de la base si es de ese tipo. Es lo que el autor pedía con «mismo nombre»: un Componente de tipo `Interocepcion` de un mundo puede modificar las piezas `Interocepcion` del Core. Cada modificación queda en el registro de la pieza.
- **Orden determinista:** general antes que mundo; dentro de cada uno, el orden declarado.
- **Componentes generales opcionales:** viven en `ida/sN/`, pero solo se montan si un mundo los registra (`Amenaza`, `Apetencia`, `Afrontar`, `Proteger`). Son el sustituto de las activaciones condicionales (D15).
- **Una familia de cuerpos** (D10) se registra con la clave `cuerpo` y aporta sus propios Componentes con la misma forma.
- **Conocimiento del mundo, medido:** `herramientas/conocimiento_mundo.py` lista, por mundo, los Componentes registrados, sus líneas, qué sustituyen y cuántas veces modificaron piezas de la base en una vida (desde el registro de las piezas). Va en cada informe de medición: es lo que IdA sabe de ese mundo por diseño (columna «Uses» de Crafter).

### D4. Datos en bruto y la Observación

- **En bruto** es lo que mide un sensor sin valorar: constantes vitales, posición, orientación, inventario, qué clase de cosa hay y dónde, la luz.
- **Interpretación** es siempre del organismo: `nutritivo`, `peligro`, `recurso` y `novedad`.
- `proximidad`, `lugar` y `agente` se aceptan como bruto: son medidas (distancia, se puede pisar, se mueve sola), no juicios.
- **La Observación solo la leen los sensores del Core** (y los del mundo en `core/sentir/`). Todo lo demás lee piezas de la Onda. Como el Core no paga atención, cada entidad tiene su pieza y no se pierde nada.
- **Lo que R0 encontró en Crafter** (`docs/R0_INVENTARIO.md`, secciones B y H):
  - `nutritivo` lee `obj.ripe` del motor: el adaptador entregará `madura` en los `datos` de la entidad, que es una medida visible. **Desde B12**, la planta se entrega tal como se ve: la textura del juego cambia al dar fruto, así que son dos clases percibidas («planta» y «planta_madura») y `datos["madura"]` desaparece;
  - `novedad` lee `self.visitas` y `self.t` (el reloj del mundo): el organismo la calculará con su propia memoria de visitas (`ValoracionCrafter`, que las apunta al empezar su turno de preatención) y con su propia cuenta de primitivas ejecutadas (la copia eferente del `Motor`). Coincide con `self.t` porque cada primitiva es un paso del entorno. Por eso **A5 va antes que A4**;
  - en S2 y S3, la Observación solo se lee para la `ubicacion`, que pasa a leerse de la pieza `Propiocepcion`.
- **El mundo no atribuye la causa de un daño (B7).** Decir quién dañó es interpretar: el mundo da el daño en bruto (el `delta` de vitalidad del `Efecto`, con `causa=None`) y la atribución es de `Amenaza`, dentro de su aprendizaje. Los candidatos son lo que el organismo percibía junto a sí en el latido del daño y lo que estaba junto a sí en el anterior y ya no está (un proyectil); el crédito se reparte en proporción al daño por golpe que ya espera de cada clase (el previo de la memoria y lo aprendido), y lo que no se espera que dañe no recibe nada. El Core usa la clase con más crédito como causa para `Memoria.aprender` y, con la «sospecha» sobre la última acción, como causa de muerte. Un mundo puede conservar su cálculo de siempre solo como canal de diagnóstico para las herramientas de medición (Crafter: `causa_diagnostico()`), que el organismo no lee (test). Mínimo, archivos y ajedrez dan todavía su causa (B8).
- **Transición:** mínimo, archivos, snake y ajedrez entregan hoy rasgos valorados. Se declaran en su `Perfil` (`rasgos_declarados = ("peligro", "nutritivo", ...)`) como conocimiento que el mundo da hecho, y cuentan en el informe de D3. Crafter queda con `rasgos_declarados` vacío al terminar la fase A. Quitarlos en los demás mundos es M3 y cambia su conducta.

### D5. Preatención

Componentes de S1 · Sentir marcados como **preatentivos**. Corren en el paso 3, también dormido, y no pagan amplitud ni potencia.

Con límites estrictos, vigilados por test, para que no sean una puerta trasera:
1. Solo modifican piezas de los sensores del Core (`Interocepcion`, `Propiocepcion`, `Exterocepcion`, `Ambiente`) de su mismo tipo: los rasgos de la carga y el arousal (la saliencia).
2. No emiten piezas nuevas ni proponen acciones.
3. Coste acotado: lineal en las entidades percibidas. Sin búsquedas ni planes. Su tiempo se mide (`onda.tiempos_ms`) y se informa.

Contenido:
- **General:** la saliencia de `sentidos.py:57`, que pasa a calcularse aquí. `Exterocepcion` en el Core emite cada entidad en bruto, con arousal 0 (sin valorar), y la preatención le pone la saliencia con los rasgos interpretados. Valor final idéntico al de hoy.
- **Amenaza** (S1, general, D7): estima el `peligro` de cada entidad con lo aprendido.
- **`Valoracion`** (general desde B12; antes `ValoracionCrafter`, de Crafter): `nutritivo` y `recurso` de las cosas con lo que la memoria cree (proposiciones NUTRITIVO y UTIL, del manual y de la experiencia) y, con un cuerpo con espacio, el gradiente (`nutritivo`) y la `novedad` de los lugares, con su memoria de visitas. No toca los rasgos que el mundo declara hechos. Sin espacio, no toca los lugares.
- **Orden:** `Saliencia` corre siempre la última de la preatención: integra los rasgos que ponen los demás preatentivos, generales o del mundo.

Así se cumplen a la vez el punto 2 del autor (el Core no procesa), la nota B (no hay piezas nuevas que cuesten atención) y la nota D (dormido se sigue estimando el peligro, y la alarma funciona igual).

### D6. Plasticidad

Un Componente que aprende implementa un cuarto método, `aprender(ctx)`, que el Core llama en el paso 4 (después de la preatención), exento de atención y también dormido. Hoy esa lógica está repartida entre `Organismo._aprender`, `_peligro_aprendido` y `Memoria`; pasa al Componente dueño de lo aprendido. El momento es el mismo que hoy, así que el resultado también.

**Un solo gancho, por fases (C4).** `aprender(ctx)` es el único gancho de plasticidad. Cada Componente declara en qué fase aprende (`fase_plasticidad`) y el Core recorre lo montado por fases, en el orden de `Organismo.montados()`:

| Fase | Quién la declara | Cuándo corre |
|---|---|---|
| `cuerpo` | Lo que aporta un cuerpo (D10): el montaje se la pone a todos sus Componentes (en cuadrícula, `ModeloDirecto` y `MapaLocal`, que también la declaran). Ningún otro puede declararla | Dentro de `Organismo._aprender`, con experiencia y memoria activa, antes de aprender del efecto |
| `efecto` | El dueño de lo que se aprende del efecto de la acción anterior (D7): `Apetencia` y `Requisito` | Dentro de `Organismo._aprender`, solo si hubo acción y con experiencia, antes de que el Core aprenda sus proposiciones |
| `general` | Todos los demás (valor por defecto) | Después de `Organismo._aprender` y `_contrastar`, en cada latido |

**Traza de elegibilidad.** `marcar_elegibilidad(ctx)` es un gancho general (por defecto no hace nada) que el Core llama para todo lo montado justo antes de actuar, también dormido. Lo que estaba presente al actuar queda marcado para que el efecto lo refuerce en el latido siguiente (biología: la traza de elegibilidad sináptica, que deja marcada una sinapsis activa para que la modulación posterior la refuerce). Hoy la usa `Requisito` (el inventario, lo cercano y lo de delante antes de actuar).

Excepción de orden: `Amenaza` aprende (daño, emisores, eficacia) en su propio paso preatentivo, justo antes de estimar, porque hoy se aprende y se estima antes de Sentir.

### D7. Memoria

- **Un solo almacén** (decisión 22 de `REDISENO_BASE.md`) con **una sección por dueño**. Leer es libre; escribir en una sección solo puede su dueño, con una API que, como la Onda, recibe el autor y lo comprueba.
- **La Experiencia:** reactiva = la Onda y la memoria a corto plazo; activa = la Memoria (semántica y episódica); proactiva = expectativa, prospectiva, plan e imaginación (decisión 24). La Memoria es el sustrato de la dimensión activa, no un módulo.
- **Lo aprendido es de cada mundo:** el legado se guarda por mundo y linaje, y nunca pasa de un mundo a otro. Cada sección da su parte del legado (`legado()` y `heredar()`) y el almacén las junta.
- **El manual** es la dotación innata: el Core lo carga al nacer en las secciones de sus dueños.

| Sección | Dueño | Hoy |
|---|---|---|
| Proposiciones, registros (verbo × clase), expectativas | Core (aprende del efecto, paso 4) | `Memoria.saber`, `registros`, `proyectar` |
| Qué necesidad satisface cada clase (aliestesia) | `Apetencia` (S1 · Interpretar, general) | `Memoria.satisface` |
| Peligro: daño, alcance, emisores, eficacia | `Amenaza` (S1 · Interpretar, general) | `ida/core/peligro.py` |
| Requisitos, intentos y metas | `Requisito` (S3 · Interpretar, general; «delante» y «cerca» los da el cuerpo) | `Memoria.aprender_requisito`, `registrar_meta` |
| Transformaciones de casillas (qué hace cada acción con la casilla) | Cuerpo cuadrícula (`MapaLocal`): es geometría del cuerpo | `Memoria.aprender_transformacion` |
| Metas (qué verbo sobre qué objetivo cumplió un logro) | `Requisito` (S3 · Interpretar): una estrategia no tiene plasticidad (D6), así que las metas las aprende el Componente de medios y fines | `Memoria.registrar_meta` |
| Lugares, hogar y mapa topológico (lugares y rutas) | Core (como hoy) | `Memoria.lugares`, `mapa` |
| Mapa local métrico (casillas) | `MapaLocal` (cuerpo cuadrícula) | `Memoria.ver_casillas` |
| Modelo del cuerpo (si avanza, si gira) | Capa motora del cuerpo cuadrícula (modelo directo) | `Memoria.aprender_cuerpo` |

**Escrituras de quien no es el dueño** (R0, sección F). Pasan por la API del dueño con el autor, en el mismo momento que hoy, para no cambiar la conducta. Cada dueño declara qué autores admite:

| Escritura | Quién la hace hoy | Dueño |
|---|---|---|
| `ver_clase` (clases vistas, para la novedad) | `Exterocepcion`, `sentidos.py:61` | Core (plasticidad); el sensor deja de escribir |
| `recordar_lugar` (hogar) | `Recinto` (Crafter, desde A6b) | Core (lugares), autor `Recinto` |
| `olvidar_donde` (dónde estaba una clase) | `RecordarComida`, `s2.py:344` y `390` | Core (lugares), autor `RecordarComida` |
| `lectura_activa`, `ultimo_fin_lectura` | `Estudio`, `s3.py:316-459` | S3, autor `Estudio` |

### D8. Estrategias

- **Hay estrategias generales y del mundo.** Una general se expresa sobre **intenciones** («alejarse de X», «acercarse a Y», «tomar», «omitir», «buscar cobijo»), nunca sobre teclas ni casillas. Cómo se ejecuta cada intención lo resuelve la capa motora del cuerpo (D9). Es la lectura de la decisión 3 de `REDISENO_BASE.md` que conserva lo general: el qué y el porqué son del organismo; el cómo moverse, del cuerpo.
- **Biología:** la defensa (luchar, huir, quedarse quieto) se conserva entre especies en los circuitos del tronco encefálico (sustancia gris periacueductal), pero la ejecutan sistemas motores propios de cada cuerpo.
- **Las fases están permitidas** (decisión 17, patrón de acción como máquina de estados). Lo que separa una estrategia de un procedimiento escrito son los cuatro criterios de la sección 4.2 del plan, con esta precisión del primero:
  - **sí** puede disparar una transición: una pieza de la Onda (lo sentido, como la luz de `Ambiente`, o lo interpretado) y el tiempo interno del organismo (latidos que lleva la estrategia, para el agotamiento);
  - **no** puede: el paso del entorno, el reloj o la hora del mundo, ni el estado interno del mundo.
- **Prueba automática (fase A, A8):** las estrategias y los Componentes de mundo no leen `ctx.observacion` ni el mundo, y sus constantes están en el `Perfil`. El resto de criterios se revisa en cada PR.

### D9. Actuar: primitivas y capa motora

- **El Core · Actuar solo ejecuta primitivas del mundo:** las que declara su adaptador (en Crafter, las teclas: `move_left`, `do`, `place_table`, `sleep`, `noop`...; en snake, las flechas; en mínimo y archivos, sus verbos actuales, que ya son primitivas de ese mundo).
- **La Actuación** (la pieza `Accion`) lleva **la primitiva y la intención** (verbo semántico, objetivo, clase, origen). El aprendizaje sigue usando la intención (`COMER` sobre una vaca), así que no cambia.
- **La capa motora** del cuerpo traduce intención → primitiva. El Actuador del Core le pide las primitivas al ejecutar la Actuación decidida (entre la propuesta y la ejecución nada cambia, así que es equivalente y más simple).
- **Sinergias motoras:** la capa motora puede devolver una sinergia corta (orientarse y golpear) que el Core ejecuta entera. Es una unidad motora, como las sinergias de la médula espinal, no una conducta. Su longitud máxima es un parámetro del cuerpo (`max_sinergia`), con valor 2 en la fase A para reproducir el giro y golpe de hoy. Pasarla a 1 es B1.
- **El éxito de una intención** (`COMER` solo tiene éxito si sube la comida) lo juzga la capa motora del cuerpo, comparando lo pretendido con lo medido en bruto que devuelve el adaptador. Es un juicio general (comer es éxito si alimenta), no de un mundo. El adaptador deja de juzgar.
- **El plus a lo ejecutado** (punto 7 del autor) es la continuidad del Tribunal que ya existe: 0,1 × (1 − agotamiento) × (1 − progreso). Lleva el freno contra la perseveración. Se conserva tal cual.

### D10. Familias de cuerpos

`ida/cuerpos/cuadricula/` reúne lo que comparte cualquier mundo de cuadrícula 2D con orientación (Crafter, MiniGrid, la mayoría de mundos de rejilla):
- **geometría:** vecinos, distancia, «delante», orientación;
- **capa motora:** intención → primitivas, sinergias, buscador de posturas («qué secuencia de MOVER me deja en A mirando a C»);
- **modelo directo del cuerpo** (qué hace cada primitiva), que aprende de la copia eferente (función del cerebelo);
- **mapa local métrico.**

Lo que solo existe en Crafter (cavar, colocar piedra, recintos) va en `mundos/crafter/`. Un mundo de cuadrícula nuevo (V3) registra `cuerpo: "cuadricula"` y solo escribe su adaptador, su manual y su perfil.

**El espacio lo da el cuerpo (C1, aprobado por el autor el 25/11/2026).** El código general no interpreta identificadores ni calcula distancias: se lo pregunta al cuerpo con la interfaz espacial de `Cuerpo` (`ida/nucleo/mundo.py`), a través de `Contexto.espacio`: `posicion`, `distancia`, `relacion` (posición relativa opaca), `junto`, `magnitud`, `orden`, `contiguos`, `percibidas` y el parámetro `radio_prueba`. Sin cuerpo registrado, el espacio es el de `Cuerpo` por defecto, sin espacio métrico (sin posiciones; lo que está al alcance es `junto`). «Delante» y «orientación» se quedan como vocabulario general (el frente de un cuerpo bilateral), siempre que su valor lo dé el cuerpo. `tests/test_conceptos.py` vigila que el código general no use conceptos de un cuerpo concreto.

### D11. Anticipación y Petición

- **`Anticipacion` se queda en Actuar** y se documenta como **copia eferente**: la predicción de las consecuencias se genera con la orden motora y viaja con ella (Sperry, von Holst). Moverla a Reaccionar le quitaría la acción sobre la que predice, porque se propone en Actuar.
- **`Peticion` pasa a Reaccionar**, al final del módulo, después de `Estrategia`. Pedir una submeta a S3 es una señal motivacional de la estrategia, no la aceptación de una acción. Solo registra (no paga atención) y nadie de Actuar la lee, así que el resultado es el mismo. Se comprueba en A7.

### D12. Regulación de la Onda

- El punto 3 del autor: un conjunto de reglas (condición → ajuste de frecuencia, amplitud o potencia), sin búsquedas ni bucles sobre la memoria. Sustituye a `Marcapasos.ritmo`.
- **Fase A:** lee lo mismo que hoy (el soma y los indicadores del latido anterior). Mismos valores.
- **Fase B (B2):** lee también lo sentido y preatendido en el propio latido. Es un cambio de conducta (se responde un latido antes).
- Un mundo puede añadir reglas (registradas como Componentes de `core`), con los mismos límites que la preatención.
- En la fase A la regulación se calcula al crear la Onda, con los mismos datos que el Marcapasos; colocarla tras la preatención, con lo sentido en el propio latido, es B2.

### D13. Memoria a corto plazo, episodios y poda

- **Memoria a corto plazo:** cola de las últimas ondas (`ef` resumido), tamaño fijo en el `Perfil`. Solo lectura para los sistemas. En la fase A, los episodios se siguen formando como hoy, y la cola es la fuente de la que leen.
- **Poda por arousal mínimo:** solo en `ev` (lo percibido), nunca en lo registrado en `ef`. `Feedback`, `Expectativa` y `Estrategia` tienen arousal 0 por construcción y se leen en el latido siguiente. Es un cambio de conducta (B3).

### D14. Amplitud

**Modificada en G3 (2/12/2026), aprobado por el autor (2/12/2026).** IdA tiene dos límites distintos. El **plazo** (la guillotina) es tiempo: con prisa pierde quien llega tarde y mandan los sistemas rápidos, que es la conducta del estrés agudo (la corteza prefrontal se desconecta con estrés y mandan los circuitos subcorticales; Arnsten, 2009); eso no cambia. La **amplitud** es capacidad: con tiempo suficiente, el orden de llegada no decide; decide la relevancia.

- **Presupuesto por etapa (parte A).** La percepción (`ev`) y la etapa de Actuar (los candidatos de acción, `acc`) tienen presupuestos separados; un candidato nuevo solo cobra de su etapa. Dueño: `Regulacion.AMPLITUD_ACCION` = 4 (memoria de trabajo de unos 4 elementos, Cowan, 2001; selección de respuestas de una en una, Pashler, 1994), igual en todos los mundos. La potencia sigue siendo un único fondo. Precedente: los sensores del Core ya estaban exentos.
- **Admisión por relevancia (parte B).** Con una etapa llena, la pieza nueva se compara con las admitidas de esa etapa y desplaza a la menos relevante si su arousal la supera (saliencia en la percepción, urgencia en la acción); a igual arousal se queda la admitida. La desplazada sigue en `ef`, anotada.
- **Sin cuotas por sistema:** el reparto cambia con el estado (con estrés manda lo rápido), no con una reserva fija. Repartir también Sentir, Interpretar y Reaccionar queda en `PENDIENTES.md`.

Antes de G3: un único fondo de atención y prioridad S1 > S2 > S3 por orden de llegada (decisión 18). M1 deja de ser «reservar amplitud para S3» y pasa a ser **la eficiencia de S1 con amenaza**: por qué gasta 23 piezas en lugar de 12.

### D15. Activaciones, parámetros e interruptores

- **Las activaciones condicionales se sustituyen por el registro:**
  - `Perfil.aliestesia` desaparece: `Apetencia` solo existe donde se registra. `Alimentarse` también lo consulta (`s1.py:664`, `670` y `680`; R0, sección D): pasa a preguntar si `Apetencia` está registrada (`ctx.registrado("Apetencia")`), no si hay piezas de deseo en ese latido, que daría otra conducta los latidos sin nada deseable a la vista. **B6** da ese paso: `Alimentarse` reacciona a las piezas `Apetencia` del latido, no al registro;
  - el peligro aprendido solo existe donde se registra `Amenaza`. Su condición actual («el mundo no da `peligro`», `latido.py:250`) y la marca `ctx.extra["peligro_aprendido"]` que lee `Afrontar` (`s1.py:341`) se sustituyen por el registro, con los mismos valores en Crafter;
  - `Afrontar` y `Proteger`, lo mismo.

  Hoy solo Crafter los activa, así que solo Crafter los registra y los demás mundos no cambian.
- **Las constantes de escala pasan al `Perfil`** del mundo o a parámetros del cuerpo, con los valores de hoy en Crafter: `ALCANCE_SITIO`, `MAX_INTERIOR`, `CANDIDATOS_EXACTOS`, `MAX_ESTADOS`, `DANO_PREVIO`, `GOLPES_PREVIO`, `MARGEN_LUGAR`... El inventario completo es parte de A6.
- **Los interruptores de los bloques E y F** (`MecanismosMemoria`) se quedan como parámetros del `Perfil`: activan mecanismos generales por mundo, que es justo lo que debe decidir el mundo.
- **Se quedan como diseño** (decisión del 23/11/2026, tras A6a): `TASA_PREVIA` (previo pesimista del organismo, que la experiencia corrige) y `VENTANA_TENDENCIA` (ventana en latidos: memoria del propio organismo, no escala del mundo); y, tras A8, `SIN_ACERCARSE` y `APARCAR` (paciencia del organismo en su propio tiempo: intentos y latidos, no escala del mundo).

### D16. Estrategias de Crafter, una a una

| Pieza | Destino | Por qué |
|---|---|---|
| `Proteger` | S1 · Reaccionar, general; la registra quien declare la necesidad `cobijo` | Cuándo y por qué buscar cobijo, con la intensidad anticipada, vale para cualquier organismo |
| `Recinto` | Crafter, S1 · Interpretar | Produce una pieza **afordancia de protección** (sitio, coste, confianza, requisitos y plan). Cavar y cerrar accesos solo existe en Crafter |
| Geometría y buscador de `proteger.py` | `cuerpos/cuadricula` | Valen para cualquier rejilla con orientación |
| `SalirDelRecinto` | Crafter, estrategia de S1 | Depende del recinto de Crafter |
| `Afrontar` | S1, general; la registra Crafter | Luchar o huir según el daño esperado y la salud |
| `Apetencia` | S1 · Interpretar, general; la registra Crafter | Aliestesia |
| `PerseguirMetas` | S3, general | General. Resuelto en A6b: la búsqueda de material en el mapa es geometría de cuadrícula y la ofrece el cuerpo (`Contexto.cuerpo`); sin cuerpo no la hay |

### D17. Criterios de aceptación

**Fase A (reorganización):** igual que la sección 4.4 del plan, sin cambios:
- con `--plazo-logico 40`, el JSON de `evaluar_crafter.py` (3000 pasos, semillas 31 y 32) idéntico al de `main`, ignorando los campos de tiempo;
- `invariancia.py` OK en los cuatro mundos;
- ruff, mypy y pytest en verde.

Al final de la fase, la medición de 100 000 pasos repite campo a campo `mapa_31.json` y `mapa_32.json`.

**Fase B (cambios de conducta), no inferioridad fijada de antemano.** Comparación pareada conjunta de las semillas 31 y 32 a 100 000 pasos del entorno (`resumen_evaluacion.py --pareada-conjunta`) frente a la referencia `datos/evaluacion/v52_31.json` y `v52_32.json` (conducta de `crafter-general-v5.2`; aprobado por el autor (29/11/2026)). Desde P0, `evaluar_crafter.py` cuenta el presupuesto en pasos del entorno (`env.step`), no en latidos; los JSON anteriores (`v5_*.json` y los de `datos/equivalencia/`) cuentan latidos y no se comparan con los nuevos (`resumen_evaluacion.py` avisa si se mezclan):
- la diferencia de Score tiene una estimación ≥ −0,3 puntos **y** el límite inferior de su IC 95 % ≥ −1,0 puntos (la resolución de la medición, sección 1);
- en mínimo y archivos, `benchmark.py` pareado (N = 10) con `--plazo-logico 40`, frente a `datos/benchmark/v5_*_logico40.json`, sin empeoramiento significativo;
- se informa también de cada logro con un cambio significativo, aunque no decida.

Si no se cumple: un diagnóstico y una ronda. Si sigue sin cumplirse, el cambio queda tras un parámetro del cuerpo o del `Perfil` con el valor de la fase A, y se documenta como resultado negativo.

Al terminar la fase B se mide con semillas nuevas (V1: 41 y 42) para descartar el sobreajuste a 31 y 32.

**Protocolo de medición (30/11/2026):**
1. **Medición secuencial.** Solo se mide la versión nueva; la referencia ya está guardada y se empareja por episodio. Se mira al 25 %, 50 %, 75 % y 100 % de los 200 000 pasos de desarrollo (semilla 31 entera y luego la 32), con IC = Δ ± z·EE (EE por el bootstrap pareado estratificado) y z de O'Brien-Fleming para 4 miradas: 4,05 / 2,86 / 2,34 / 2,02.
   - Paso de limpieza (no inferioridad): se para y CUMPLE si Δ ≥ −0,3 y el límite inferior ≥ −1,0; se para y NO CUMPLE si el límite superior < −0,3; si no, se sigue.
   - Mejora de Score: se para y CUMPLE si Δ ≥ +0,5 y el límite inferior > 0; se para y NO CUMPLE si el límite superior < +0,5; si no, se sigue.
   - En la última mirada se decide con lo que haya. El benchmark de mínimo y archivos se mide siempre.
2. **Validación.** Pasos de limpieza: sin validación por paso; una vez al final de cada fase, sobre el conjunto (semillas 41 y 42, frente a la referencia del inicio de la fase), con el mismo protocolo. Si falla, se miden en validación los pasos intermedios para encontrar el culpable. Mejoras de Score: validación en cada paso, también secuencial.
3. **Ampliación, fijada antes de ver los datos:** si la validación de fin de fase falla SOLO por el límite inferior del IC, con Δ ≥ −0,3, se amplía una sola vez con las semillas 43 y 44. Si aun así falla, decide el autor.

### D18. Sobriedad del diseño

**D18 · Sobriedad del diseño.** (1) Primero se modifica un Componente existente; un Componente o una estrategia nuevos solo entran con un análogo biológico honesto o un papel de ingeniería justificado, su entrada en `componentes.toml` con su decisión, y una medición que demuestre lo que aportan. (2) Las piezas propias de un mundo (clases definidas en `ida/mundos/<mundo>/` y montadas en el organismo) solo pueden disminuir: en Crafter eran tres (`ValoracionCrafter`, `Recinto` y `SalirDelRecinto`) y desde B12 son dos (`Recinto` y `SalirDelRecinto`); un test de trinquete lo vigila. (3) Ningún parámetro nuevo sin un Componente dueño, un valor por defecto y una razón escrita; nada de umbrales ajustados a las semillas de desarrollo. (4) Todo informe de un paso de conducta dice el antes y el después: número de Componentes y estrategias montados en Crafter, piezas propias de Crafter y parámetros nuevos. (5) Una mejora que solo ayuda a Crafter no es general: el benchmark de mínimo y archivos (D17) y las semillas de validación lo vigilan.

**Las tres preguntas (30/11/2026):** una mejora de Score solo entra si (1) nombra el fenómeno biológico y su referencia; (2) tendría sentido en otro mundo sin nombrar nada de este (ni clases, ni tiempos, ni reglas del mundo); (3) aprende de la experiencia lo que el mundo enseña, en vez de programarlo como constante. Además, cada mejora se atribuye al sistema cuyo objetivo sirve: Core integra y mantiene el plazo; S1 sobrevive; S2 valora y extrapola lo que gusta y lo que no; S3 razona y construye lógica formal. Si falla una pregunta, no entra aunque suba la Score.

### D19. Conocimiento de partida: qué puede llevar el manual

El conocimiento de partida es biológico: los animales nacen con predisposiciones (programas motores, sesgos de atención y de aprendizaje, conocimiento nuclear: Tinbergen, 1951; Spelke y Kinzler, 2007; Seligman, 1970). La pregunta no es si debe haberlo, sino qué forma tiene, de qué trata y quién lo ha pagado.

- **Invariantes del nicho:** lo que concierne a la homeostasis y a la integridad del propio cuerpo: qué alimenta, qué daña, cómo moverse («la lava mata», «la meta alimenta»). Son candidatos a instinto: su sitio natural es el cuerpo o los previos del organismo.
- **Reglas de tarea:** las relaciones instrumentales entre objetos, es decir, medios y fines: qué abre qué, qué está detrás de qué («la llave abre la puerta», «la caja está tras la puerta con llave»), aunque se cumplan en todo el mundo. Son candidatas a cultura: lo que se enseña. Van en el manual, declaradas y con cita literal; sin cita, no se declaran y se aprenden.
- Es una convención para clasificar y medir, no una frontera biológica exacta: existe conocimiento innato de los objetos (Spelke y Kinzler, 2007) y aprendizaje social de lo que alimenta (Galef y Wigmore, 1983).
- **Forma:** todo hecho del manual es un previo que la experiencia puede corregir. Implementar la confianza revisable de los hechos del manual es un paso futuro (con D17); hasta entonces, el manual de Crafter publicado en M7 queda como está.
- **Clasificación obligatoria:** cada hecho de un manual declara si es invariante del nicho o regla de tarea. Se aplica a todo manual nuevo y al de MiniGrid (paso 2 de `HOJA_DE_RUTA.md`); el de Crafter queda como se publicó en M7.
- **Medición:** el efecto del manual se mide con una curva de ablación (100 %, 50 % y 0 % de los hechos, y un hecho falso), no solo con «con» y «sin». La métrica es cuánto rendimiento compra cada hecho y si IdA corrige uno erróneo.
- **Quién lo pagó:** un hecho del manual debería poder, al menos en principio, reconstruirse por el linaje (efecto Baldwin: Hinton y Nowlan, 1987). La medición con herencia de G5 lo pone a prueba.

### D20. Auditoría de generalidad (sustituye «cero cambios en lo general»)

El criterio de V3 («un segundo mundo de cuadrícula con cero cambios en lo general») no describe lo que ha pasado ni lo que debe pasar: un mundo nuevo saca a la luz carencias del núcleo, y lo correcto es corregirlas en la base de forma general. Desde la fusión de G1 hasta G3-b, la base ha cambiado en 7 ficheros (+350 / −44 líneas), de forma justificada y medida, y un cambio nacido en MiniGrid (el presupuesto de amplitud por etapa) mejoró Crafter entre 2,3 y 4,1 puntos en desarrollo y validación.

El criterio pasa a ser una **auditoría de generalidad** en cada informe de un paso que toque la base:

1. **Cuánto:** líneas y ficheros cambiados en `ida/nucleo`, `ida/core`, `ida/sistemas` e `ida/s1`–`s3` (`git diff --shortstat` de la rama frente a `main`).
2. **Qué fenómeno general nombra cada cambio,** con su referente biológico, y por qué no es propio de ningún mundo (las tres preguntas de D18).
3. **Su efecto en los demás mundos:** equivalencia OK, o D17 en Crafter; mínimo, archivos y ajedrez en la equivalencia. La equivalencia solo cubre vidas cortas: si el cambio toca el aprendizaje, se mide además con D17 antes de la siguiente evaluación reservada.
4. **Piezas propias del mundo:** antes y después (trinquete).

Ningún cambio de la base puede nombrar un mundo (`test_pureza`, `test_conceptos`). El objetivo ya no es tocar la base cero veces, sino que cada vez que se toque sea general, esté justificada y se mida en otro mundo.

---

## 4. Riesgos

| Riesgo | Dónde | Mitigación |
|---|---|---|
| Orden de ejecución distinto al mover piezas (preatención, plasticidad, `Peticion`) | A3, A4, A7 | Un paso por PR con su comprobación de JSON. Si difiere, se busca la diferencia de orden antes de seguir |
| Lectores de la Observación que se olvidan al cambiarlos a piezas | A4 | Test: fuera de los sensores, ningún Componente recibe la Observación (`Contexto.observacion` deja de exponerse) |
| La preatención se usa como sitio gratis para cognición cara | Todas | Los tres límites de D5, vigilados por test, y el tiempo de la preatención en cada informe |
| Sustituciones por nombre que nadie ve | Todas | Registro declarado, nombres únicos por módulo e informe de conocimiento del mundo (D3) |
| `max_sinergia = 1` baja la Score | B1 | Criterio de D17; si falla, la sinergia de 2 se queda como parámetro del cuerpo |
| El movimiento mecánico de ficheros rompe las herramientas y los informes antiguos | A2 | Un PR solo de movimiento, sin cambios de lógica. Se actualizan rutas en documentos y herramientas |

---

## 5. Plan de trabajo

Sustituye a R1-R7 del plan. R0 (auditoría) se mantiene, con esta clasificación como criterio.

**Ramas.** `main` no recibe nada hasta que la medición confirme la Score: es la referencia fija (`eaeadaa`, `crafter-general-v4`) contra la que se compara todo.
- La reorganización vive en la rama de integración **`reorg/componentes`**.
- Cada paso sale de ella en su propia rama (`reorg/r0-inventario`, `reorg/a1-registro`…) y vuelve a ella con un PR y un commit de merge, nunca *squash*.
- Las etiquetas intermedias (`reorg-a8`, `reorg-b1`…) se ponen en `reorg/componentes`.
- Solo cuando se cumpla el criterio de D17 sobre la rama completa, `reorg/componentes` se fusiona en `main` con un único PR, y entonces se etiqueta `crafter-general-v5`.

**Desde `crafter-general-v5` (24/11/2026).** La fase A está en `main` y `crafter-general-v5` es la nueva referencia fija. Cada paso posterior (limpieza C o conducta B, en el orden de [`PENDIENTES.md`](PENDIENTES.md)) sale de `main` en su propia rama y vuelve a `main` solo cuando cumple su criterio (equivalencia para la limpieza, D17 para la conducta) y el autor lo autoriza.

### Fase A: reorganización, mismo JSON (etiqueta `reorg-a8` en `reorg/componentes`)

| Paso | Qué | Notas |
|---|---|---|
| R0 | Inventario (`docs/historico/R0_INVENTARIO.md`) y correcciones a este documento | **Hecho** (`162aba6`, 23/11/2026): corrigió D4, D7, D15 y el orden A5 → A4 |
| A1 | Registro declarado (D3): `añade` y `sustituye`, nombres únicos, orden, cuerpo, informe de conocimiento | **Hecho** (`c72c2a9`, 23/11/2026): registro declarado sobre el código existente; todo idéntico |
| A3 | Pasos del latido: preatención, plasticidad y regulación (D1, D5, D6, D12); `Amenaza` sustituye a `ida/core/peligro.py` | **Hecho** (`c916f0a`, 23/11/2026). Pasos del latido introducidos; `Amenaza` como componente de preatención |
| A5a | Cuerpo cuadrícula (D10): el registro admite un cuerpo (`Registro(cuerpo=Cuadricula())`); `MapaLocal` y `ModeloDirecto` salen de `_aprender_mapa` a `ida/cuerpos/cuadricula/` y leen piezas, no la Observación | **Hecho** (`643486f`, 23/11/2026): cuerpo cuadrícula y componentes con plasticidad |
| A5b | Actuar con primitivas (D9): el `Motor` del cuerpo traduce la intención a primitivas, con `max_sinergia = 2`; el Core ejecuta primitivas; el éxito de cada intención lo juzga Crafter, no su adaptador | **Hecho** (`42e4df9`, 23/11/2026): motor y sinergias; desacoplamiento de intención y primitivas |
| A4 | La Observación, solo para los sensores (D4): los rasgos de Crafter, a `ValoracionCrafter`; los requisitos leen piezas | **Hecho** (`deb9419`, 23/11/2026): `ValoracionCrafter` en preatención; `rasgos_declarados` vacío en Crafter |
| A6 | Crafter a su carpeta (D16), con la geometría y el buscador de posturas a `ida/cuerpos/cuadricula/`; activaciones por registro y constantes al `Perfil` (D15) | **Hecho** (`e36facc` y `6deb058`, 23/11/2026): opcionales por registro, constantes a `Perfil.escala`, ficheros de Crafter y geometría a sus destinos |
| A7 | Memoria por secciones con dueño (D7); `Peticion` a Reaccionar (D11); memoria a corto plazo (D13) | **Hecho** (`6b7098a` y `33ec5f0`, 24/11/2026): secciones con dueño (`peligros`, `satisface`, `requisitos`, `cuadricula`); serialización y legado diferidos |
| A2 | Estructura de paquetes (D2) | **Hecho** (`3146da6`, 24/11/2026): estructura final de paquetes (`ida/nucleo`, `ida/core`, `ida/s1`-`s3`, `ida/sistemas_comun.py`, `ida/cuerpos/cuadricula`, mundos como paquetes); P1 (desacoplamiento de mapa y S3), P2 (eliminadas propiedades `# A2:`), P3 (tipos en núcleo), P4 (`test_pureza` con las nuevas reglas de importación) |
| A8 | Tests de criterios (D8, D5), constantes, informe de conocimiento, documentación y cierre | **Hecho** (`22160a9`, etiqueta `reorg-a8`, 24/11/2026): tests AST en `test_criterios.py`, constantes clasificadas y de escala a `Perfil.escala`, informe con `--latidos`, documentación actualizada y medición de 100 000 pasos verificada en rama `reorg/medicion-a7b` (`afc4798`) |

### Fase B: cambios de conducta (uno por PR, criterio D17)

| Paso | Qué |
|---|---|
| B1 | `max_sinergia = 1`: una primitiva por latido |
| B2 | Regulación con lo sentido en el propio latido |
| B3 | Poda por arousal mínimo en `ev` |
| B4 | Episodios formados desde la memoria a corto plazo, si su formación cambia |
| B5 | Quitar el corte de 14 entidades de `observar` en Crafter (hoy prioriza «primero los peligrosos»): elegir a qué atender es atención y valoración del organismo, no del mundo. La percepción entrega todo lo visible y la amplitud de la Onda decide; `obs.cuerpo["vista"]` desaparece |

Después: V1 a V3 y M1 a M7 del plan, con M1 reformulado (D14).

---

## 6. Qué cambia respecto al plan anterior

- **Sección 0.2, resuelta:**
  - pregunta 1: D11;
  - pregunta 2: D7;
  - pregunta 3: D4 y D5;
  - pregunta 4: D5 y D7 (`Amenaza`);
  - pregunta 5: D14;
  - pregunta 6: queda para R0, con estas decisiones como criterio.
- **Sección 2.3:** `Anticipacion` no es de la fase (sección 1).
- **R1.1 y R2:** el registro ya existía; A1 lo amplía.
- **Nuevo:** preatención, plasticidad, regulación, capa motora con sinergias, familia de cuerpos, `rasgos_declarados` e informe de conocimiento del mundo.
- **M1 reformulado** (D14).

---

## 7. Cómo se cambia este diseño

El diseño se actualiza con los resultados, pero nunca de pasada:

1. **Un resultado lo motiva** (una medición, un diagnóstico o la auditoría R0), citado por su fichero.
2. **Se modifica la decisión aquí:** se edita la D afectada (o se añade una nueva), con una línea en el registro de cambios de abajo que diga qué cambió, por qué y con qué resultado.
3. **Se actualiza `componentes.toml`** (destino, clase, registran o decisión) y se regenera el mapa.
4. **El autor lo aprueba** en un PR propio, separado de la implementación.

Mover piezas hacia su destino (actualizar `hoy`) no es un cambio de diseño: va en el PR de cada paso.

### Registro de cambios del diseño

Los `docs/*_PROGRESO.md` citados abajo se retiraron al cerrar la fase A; siguen en el historial de git (etiqueta `reorg-a8`).

| Fecha | Decisión | Cambio | Motivo |
|---|---|---|---|
| 22/11/2026 | D1–D17 | Versión inicial | Sección 0 del plan; flujo de alto nivel del autor |
| 23/11/2026 | D3, D7 | Especificación en `componentes.toml` con test; reglas de cambio (esta sección) | Que el diseño no se pervierta a la ligera y se actualice con los resultados |
| 23/11/2026 | Sección 5 | Rama de integración `reorg/componentes`; nada entra en `main` hasta confirmar la Score | Decisión del autor |
| 23/11/2026 | D5, sección 5 | `Exterocepcion` emite con arousal 0; A5 se parte en A5a (cuerpo) y A5b (primitivas); A2 pasa al final de la fase A | Resultado de A3 (`docs/A3_PROGRESO.md`) |
| 23/11/2026 | D4, D7, D15, sección 5 | Novedad con la cuenta propia de primitivas (A5 antes que A4); metas a `Requisito`; escrituras delegadas; `Alimentarse` pregunta por el registro; `invariancia` no se regenera en la fase A | `docs/R0_INVENTARIO.md`, secciones B, D, F y H |
| 23/11/2026 | D4, sección 5 | `vista` en bruto para el Motor; B5 nuevo | Bloqueo de A5b E1 (`docs/A5B_PROGRESO.md`) |
| 23/11/2026 | D9 | Primitivas al ejecutar; el éxito lo juzga el cuerpo | A5b |
| 23/11/2026 | D5 | `Saliencia` corre siempre la última de la preatención | A4 (`docs/A4_PROGRESO.md`): `ValoracionCrafter` se registra después de ella |
| 23/11/2026 | D15, sección 5 | Dos constantes, de diseño; `Peligros.escalar()` se resuelve en A7 | Resultado de A6a (`docs/A6A_PROGRESO.md`) |
| 24/11/2026 | D7 | Transformaciones al cuerpo; secciones con dueño y manual y legado diferidos | A7b |
| 24/11/2026 | D2 | El latido es del Core, no del núcleo | A2 E2: importarlo desde `nucleo` creaba un ciclo con los Componentes del Core |
| 24/11/2026 | D15 | Constantes SIN_ACERCARSE y APARCAR clasificadas como de diseño | A8 E2: mismo criterio que VENTANA_TENDENCIA |
| 24/11/2026 | Fase A | Cierre de la fase A (paso A8) | Reorganización completa con equivalencia verificada; medición a 100 000 pasos idéntica a main en semillas 31 y 32 (rama reorg/medicion-a7b) |
| 24/11/2026 | Sección 5 | Fusión en `main` como `crafter-general-v5`; los pasos siguientes salen de `main` y vuelven a `main` uno a uno | Medición final idéntica a v4 (`datos/evaluacion/v5_31.json` y `v5_32.json`) |
| 25/11/2026 | D10 | Interfaz espacial de `Cuerpo` (`Contexto.espacio`); la geometría de rejilla, solo en `ida/cuerpos/cuadricula/`; «delante» y «orientación» siguen como vocabulario general con el valor que da el cuerpo. Aprobado por el autor (25/11/2026) | C1 (rama `limpieza/c1-geometria`): equivalencia OK |
| 25/11/2026 | D17 | El benchmark de mínimo y archivos se mide con plazo lógico 40 frente a una referencia guardada de v5 | C6: con reloj, el criterio dependía de la carga de la máquina; con plazo lógico es determinista (dos ejecuciones idénticas) |
| 25/11/2026 | D2 | `ida/sistemas_comun.py` pasa al paquete `ida/sistemas/` (circuito común de S1-S3); orden de importaciones `nucleo` ← `core` ← `sistemas` ← `s1`-`s3` ← `cuerpos` ← `mundos`. Aprobado por el autor (25/11/2026) | C4 (rama `limpieza/c4-deuda`): equivalencia OK |
| 25/11/2026 | D6 | Un solo gancho `aprender` con fases declaradas (`cuerpo`, `efecto`, `general`) y la traza de elegibilidad (`marcar_elegibilidad`); desaparecen `aprende_con_efecto` y `antes_de_actuar`. Aprobado por el autor (25/11/2026) | C4: mismo punto y orden de llamadas; equivalencia OK |
| 25/11/2026 | D15 | `Perfil.escala` se mantiene: es la escala declarada del mundo, no un cajón de parámetros. Aprobado por el autor (25/11/2026) | C4 (deuda de la fase A en `PENDIENTES.md`) |
| 25/11/2026 | — | C3: montaje en `ida/core/montaje.py`; memoria por responsabilidades (paquete `ida/nucleo/memoria/`: `proposiciones`, `lugares`, `secciones`, `mecanismos` y la fachada `Memoria` en `almacen`). Sin decisión nueva | C3 (rama `limpieza/c3-ficheros`): legibilidad; equivalencia OK |
| 28/11/2026 | D17 | La medición oficial cuenta pasos del entorno; nueva referencia v52_* (`datos/evaluacion/v52_31.json` y `v52_32.json`). Aprobado por el autor (29/11/2026) | P0: con sinergias de 2 primitivas, el presupuesto contado en latidos daba más pasos del entorno de los declarados (razón 1,029–1,031 en v52) |
| 30/11/2026 | D4 | El mundo no atribuye la causa de un daño: la atribuye `Amenaza` (reparto proporcional entre lo percibido junto a uno); el Core la usa para la memoria y la causa de muerte; el cálculo de Crafter queda como canal de diagnóstico. La causa que recibe la memoria es la atribución del organismo (`Amenaza`), por la Onda; sin `Amenaza`, la del mundo. **Aprobado por el autor (30/11/2026)** | B7 (rama `conducta/b7-atribucion`): D17 cumplido en desarrollo (Δ +0,07 [−0,11; +0,28]) y en validación (Δ −0,10 [−0,43; +0,19]); benchmark de mínimo y archivos Δ 0 |
| 30/11/2026 | D18 | Sobriedad del diseño: piezas nuevas solo justificadas y medidas; las piezas propias de un mundo solo disminuyen (test de trinquete); parámetros con dueño; antes y después en cada informe | Revisión del plan antes de la fase B: evitar añadir complejidad con las mejoras de Score (Aprobado por el autor, 30/11/2026) |
| 30/11/2026 | D4, D5, D17, D18 | **B5: el mundo entrega, la saliencia decide.** Se quita el canal transitorio `vista`, el orden por `PELIGROSO` y el corte a 14 en `observar()` de Crafter (el mundo entrega todas las cosas, ordenadas solo por distancia). Se añade a `Saliencia` (`ida/s1/sentir/saliencia.py`) el término de espacio peripersonal (`saliencia = max(peligro·max(prox, 0,3), nutritivo·prox, 0,4·novedad, 0,3·prox²)`, el último solo con espacio y solo para objetos; referente: espacio peripersonal, Graziano y Gross, Rizzolatti; affordances, Cisek). D18: 0 componentes nuevos, 0 parámetros nuevos (`SUELO` nombra el 0,3 existente), piezas de Crafter 3 → 3 | B5 (rama `conducta/b5-percepcion`). D17 en desarrollo frente a b7: B5a +0,06 [−0,66; +0,74], B5c −0,08 [−0,85; +0,70]; frente a v52: B5c −0,03 [−0,79; +0,68]. Validación medida con el protocolo antiguo: B5c − b7 −0,21 [−1,18; +0,67]; B5c − v52 −0,29 [−1,27; +0,65]; pasa a la validación de fin de la fase 1. La ronda en `objeto.py` (prioridad rígida, revertida) no cumplió: −0,19 [−1,04; +0,66] y `make_wood_pickaxe` −3,53 (lo peligroso cercano quedaba fuera de `Objeto`) |
| 30/11/2026 | D4, D5, D15, D18 | **B12 + B6: la valoración pasa a ser general; `Alimentarse` reacciona a piezas.** `ValoracionCrafter` desaparece y su trabajo lo hace `Valoracion` (`ida/s1/sentir/valoracion.py`, S1 · Sentir, preatentivo general, montado en todos los mundos), con las mismas fórmulas: cosas, `nutritivo`/`recurso` = 0,6 si la memoria cree NUTRITIVO/UTIL (manual por `Memoria.aplicar_manual` y experiencia; criterio de `Memoria.peligrosa`); lugares, solo con espacio del cuerpo, gradiente y novedad por visitas con la cuenta de primitivas del Motor; no toca `rasgos_declarados`. Crafter entrega la planta como se ve («planta» / «planta_madura»; sin `datos["madura"]`) y el manual estricto nombra «planta_madura» en P03 y M11. `Alimentarse` decide por necesidad si hay piezas `Apetencia` en el latido (B6). D18: componentes montados en Crafter 55 → 55 y estrategias 17 → 17 (una pieza de mundo sustituida por una general); piezas de Crafter 3 → 2 (trinquete a 2); parámetros nuevos 0 (los cuatro existentes con dueño: `Valoracion.VALOR_NUTRITIVO` = `VALOR_RECURSO` = 0,6 y `OLVIDO_NOVEDAD` = 50; `Escala.alcance_gradiente` = 16, 4 × radio en Crafter); código quitado: `ida/mundos/crafter/s1/sentir/` y `NUTRITIVO_MANUAL`, `RECURSO_MANUAL`, `nutritivos` y `utiles` del adaptador. **Aprobado por el autor (01/12/2026)** (incluye el cambio del manual estricto: P03 y M11 nombran «planta_madura») | B12 (rama `conducta/b12-valoracion`). Mínimo, archivos y ajedrez: equivalencia OK; benchmark de mínimo y archivos idéntico a v5. Crafter cambia (la meta `eat_plant` ya no apunta a la planta sin fruto). D17 en desarrollo frente a b5c, mirada del 50 % (semilla 31): Δ +1,50 [−0,34; +3,34], CUMPLE. Validación de fin de la fase 1 frente a v52, mirada del 50 % (semilla 41): Δ +1,53 [−0,52; +3,58], CUMPLE. 0 latidos cortados. La mejora (+1,50 en desarrollo y +1,53 en validación, con parada al 50 %) es un efecto lateral honesto: al entregar la planta madura como clase percibida distinta, IdA deja de perseguir la planta sin fruto. Referente: la visión en color de los primates y la fruta madura (Regan y colaboradores, 2001). Las estimaciones con parada temprana tienden a inflarse; la cifra publicable es la medición completa de la Parte C. |
| 01/12/2026 | D9, D10, D18 | **G1: MiniGrid, segundo mundo de cuadrícula.** El cuerpo `Cuadricula` gana un parámetro, `locomocion` (`directa`, la de Crafter, o `giro`: girar y avanzar hacia donde se mira); con giro, el Motor traduce cada intención a giros más avance o más la primitiva del verbo, con los nombres de primitivas que declara el mundo, y MOVER solo es éxito si el cuerpo avanzó. Adaptador `ida/mundos/minigrid/` sin piezas propias y sin opcionales; necesidad de alimentación declarada por el mundo (decisión 3 del autor); andamio G1 (posición real del agente) marcado, que se quita en G2. D18: Crafter 55 componentes y 17 estrategias antes y después; MiniGrid 50 componentes y 14 estrategias (los generales sin los opcionales de Crafter, más los 2 del cuerpo); piezas propias de MiniGrid 0 (trinquete 0); parámetros nuevos: 2 del cuerpo (`locomocion` y `primitivas`, con dueño en `Cuadricula`) y la escala del adaptador (`MAX_SINERGIA` = 3, para dar media vuelta y avanzar en una Actuación); 0 en lo general. **Aprobado por el autor (1/12/2026)** | G1 (rama `mundo/g1-minigrid`). Crafter: equivalencia OK e invariancia OK (mínimo, archivos, crafter y ajedrez). 0 líneas cambiadas en `ida/nucleo`, `ida/core`, `ida/sistemas` e `ida/s1`-`s3`. Criterio de G1 no cumplido en Empty-16x16 (66 % con manual, 50 episodios, semilla 31); diagnóstico y propuesta B14 en `PENDIENTES.md` |
| 01/12/2026 | D5, D18 | **B14a: buscar lo que no se ve, guiado por la novedad.** `SeguirEnMovimiento` (`ida/s1/reaccionar/estrategias/seguir_en_movimiento.py`), último recurso de los mundos sin ESPERAR, elegía siempre el primer lugar entre los empatados: con hambre y sin comida a la vista, el cuerpo giraba en bucles de ≤ 4 casillas. Ahora, entre los lugares igual de buenos (`nutritivo − 1,5·peligro`), elige el de más novedad (la de `Valoracion`; inhibición de retorno, Lisman y Grace, 2005) y, a igual novedad, uno al azar (`ctx.azar`); sin novedad en los lugares (sin espacio), como antes. D18: componentes 0 nuevos, parámetros 0 nuevos (la novedad solo desempata); Crafter 55 componentes y 17 estrategias antes y después; MiniGrid 50 y 14 antes y después; piezas de MiniGrid 0 → 0. B14b (aproximación por ruta) no se hace: la hipótesis solo explica 2 de 8 fallos de FourRooms. **Aprobado por el autor (1/12/2026)** | B14 (rama `mundo/g1-minigrid`). MiniGrid, semilla 31, 50 episodios, con manual: Empty-16x16 66 % → 100 %, FourRooms 38 % → 46 %. Crafter, D17 secuencial limpieza frente a f1c (semilla 31): Δ 0,00 [0,00; 0,00], CUMPLE en la mirada del 50 % (Crafter tiene ESPERAR y no usa la estrategia). Benchmark de mínimo y archivos: Δ 0,00 |
| 01/12/2026 | D4, D10, D18 | **G2: integración de trayectoria.** El cuerpo cuadrícula gana una biblioteca, `Odometria` (`ida/cuerpos/cuadricula/odometria.py`): lleva la posición en un marco propio (origen donde nació, ejes de la brújula) sumando cada avance que tuvo éxito según la propiocepción (rumbo y `cuerpo["avance"]`), pasa lo visto en relativo a ese marco y corrige la deriva con lo visto (O'Keefe; Moser). La usan los adaptadores de MiniGrid (se quita el andamio de G1) y de Crafter (`jugador.pos` deja de llegar al organismo; queda en el sensor, el diagnóstico y la interfaz). D18: componentes 0 nuevos (Crafter 55 y 17 estrategias, MiniGrid 50 y 14, antes y después); 1 biblioteca nueva del cuerpo; parámetros nuevos 3, con dueño en `Odometria` (`RADIO_CORRECCION` = 1, `UMBRAL_DERIVA` = 0,5, `MIN_REFERENCIAS` = 8; razón en su docstring); piezas propias de los mundos sin cambios (Crafter 2, MiniGrid 0); 0 líneas en `ida/nucleo`, `ida/core`, `ida/sistemas` e `ida/s1`-`s3`. **Aprobado por el autor (1/12/2026)** | G2 (rama `mundo/g2-trayectoria`). Error de posición 0 y 0 correcciones en MiniGrid y Crafter. Crafter no es equivalente: los desempates por el id (que lleva las coordenadas) cambian con el origen del marco; primera divergencia en el latido 155 de la vida 1 (semilla 31), `Afrontar` elige el lugar con `min(..., key=(distancia, peligro, id))` (`afrontar.py:151`); otros desempates por id: `afrontar.py:91` y `:94`, `s1/comun.py:66`, `sistemas/anticipacion.py:34`. D17 secuencial limpieza frente a f1c: 31 + 32, 704 pares, Δ +0,15 [−0,15; +0,44], CUMPLE; logros con cambio significativo: `collect_wood` +0,71 [0,14; 1,42] y `place_furnace` −0,85 [−1,56; −0,14]; constante con cambio: `s3.acierto_requisitos` −0,25 [−0,44; −0,08]. Mínimo y archivos: Δ 0; ajedrez: invariancia OK |
| 02/12/2026 | D9, D18 | **G3: la misión como señal y lo que no es de la base.** (a) MiniGrid: el adaptador reconoce las plantillas fijas de `obs["mission"]` (hechos «mision» del manual, con cita literal) y declara el objetivo del episodio; cumplirlo, juzgado con el estado del mundo, sacia el hambre; con manual, la plantilla entra como meta del episodio con `necesidad` «hambre» y los pasos que nombra la documentación (USAR puerta en DoorKey, UnlockPickup y KeyCorridor, con su cita); misión sin plantilla: fallo. (b) En MiniGrid, ESPERAR gasta un paso del entorno («done»), sin declararlo como verbo (no cambia `SeguirEnMovimiento` ni ACECHAR). (c) Percepción activa del cuerpo cuadrícula (`Odometria.por_ver`): las vecinas fuera de la vista son lugares «por ver» (salvo las recordadas como pared), para girarse a mirar; `MapaLocal` no las apunta como libres. (d) Andamio «progresar» declarado por MiniGrid: usado solo para diagnosticar y quitado. D18: componentes y estrategias montados sin cambios (Crafter 55 y 17; MiniGrid 50 y 14); piezas propias de MiniGrid 0 → 0; parámetros nuevos del mundo: `ESPERA` y `NECESIDAD` del adaptador; del cuerpo: ninguno. **Aprobado por el autor (2/12/2026)** | G3 (rama `mundo/g3-objetos`). Equivalencia OK tras (b) y (c). Medición base sin cambios generales (50 episodios, semilla 31, plazo lógico 40): 0 % en las 7 tareas con y sin manual |
| 02/12/2026 | D18 | **G3, cambio de la base 1: USAR sobre una instancia** (`PerseguirMetas._ejecutar`, `ida/s3/reaccionar/estrategias/perseguir_metas.py`). Si el objetivo de USAR es la clase de una cosa que se ve o está en el mapa del cuerpo, se usa sobre la instancia (delante, al alcance o yendo hacia ella), como COGER y COMER; si no, receta como antes. D18: 0 componentes, 0 estrategias y 0 parámetros nuevos. **Aprobado por el autor (2/12/2026)** | Diagnóstico (10 episodios, tope 5): Unlock 0/10 → 6/10 (con el andamio). Equivalencia OK (Crafter, mínimo, archivos y ajedrez): no hace falta D17 |
| 02/12/2026 | D15, D18 | **G3, cambio de la base 2: S3 al servicio de una necesidad de S1.** `PerseguirMetas` sirve también al impulso de una necesidad con rasgo cuando no puede saciarse directamente: es elegible si no hay a la vista nada con el rasgo de la necesidad (≥ `COMESTIBLE` = 0,3, el umbral de S3 · Impulso; si lo hay, se encarga S1) y hay una meta pendiente que el manual dice que la sacia (`Meta.necesidad`, campo nuevo de `Requisito`) con un primer paso. Su arousal sale de la urgencia de la necesidad (la fórmula de `Alimentarse` al acercarse). Referente: Balleine y Dickinson (1998). En Crafter ninguna meta declara necesidad (test): comer y beber no pasan por S3. D18: 0 componentes, 0 estrategias, 1 constante con dueño (`PerseguirMetas.COMESTIBLE`). **Aprobado por el autor (2/12/2026)** | Diagnóstico (10 episodios, tope 5), con la percepción activa ajustada: DoorKey 3/3/5 de 10, Unlock 3/10, sin andamio. Equivalencia OK: no hace falta D17. Ajuste posterior: se quitó el filtro «solo metas con requisitos», más estrecho que la regla del arquitecto (UnlockPickup no perseguía COGER caja) |
| 02/12/2026 | D14, D18 | **G3, cambio de la base 3, parte A: presupuesto de amplitud por etapa** (`ida/nucleo/onda.py`, `ida/core/regulacion.py`). La etapa de Actuar (`acc`) tiene su propio presupuesto, `Regulacion.AMPLITUD_ACCION` = 4 (Cowan, 2001; Pashler, 1994), separado del de la percepción; la potencia sigue siendo un fondo único (D14 modificada). D18: 0 componentes, 0 estrategias, 1 parámetro con dueño. **Aprobado por el autor (2/12/2026)** | Causa: la amplitud se agotaba en los latidos con la llave o la puerta al alcance y S3, que corre el último, perdía su pieza: de los COGER/USAR que proponía llegaban al Tribunal 6 de 296 (DoorKey-5x5), 6 de 437, 11 de 386 y 6 de 418 (Unlock); con A, todos. Diagnóstico: DoorKey 10/8/8 de 10, Unlock 10/10. Crafter, D17 secuencial limpieza frente a G2 (semilla 31, mirada del 50 %): Δ +3,92 pp [1,28; 6,57], CUMPLE; `core.amplitud_agotada` 39,74 → 35,98 % (Δ −3,76 [−5,06; −2,56]); `s2.rpe_medio` −0,92 y `s2.signo_primera` −5,85, `s3.acierto_requisitos` +1,57 (los cuatro excluyen el 0) (`datos/evaluacion/g3amp_a_*`). Nota del arquitecto: la subida en Crafter (+3,92 con 3A y +3,20 con 3B, semilla 31, parada temprana) está pendiente de validar con las semillas 32, 41 y 42. Mínimo, archivos y ajedrez: mismas decisiones, objetivos, vitales y puntuación; solo cambia el campo de amplitud consumida (por eso `equivalencia.py` da FALLA en ese campo); sin benchmark (la conducta no cambia) |
| 02/12/2026 | D14, D18 | **G3, cambio de la base 3, parte B: admisión por relevancia** (`ida/nucleo/onda.py`). Con una etapa llena, la pieza nueva desplaza a la admitida menos relevante si su arousal la supera; a igual arousal se queda la admitida; la desplazada sigue en `ef`. Sin cuotas por sistema. D18: 0 componentes, 0 estrategias, 0 parámetros. **Aprobado por el autor (2/12/2026)** | MiniGrid: mismo diagnóstico que A (hay desplazamientos: 12 en 79 latidos de DoorKey-6x6, 0 rechazos). Crafter, D17 secuencial limpieza frente a G2 (semilla 31, mirada del 50 %): Δ +3,20 pp [0,78; 5,63], CUMPLE; `core.amplitud_agotada` 39,74 → 36,21 %. Informativo, B frente a A: Δ −0,72 pp [−1,76; 0,32] (no concluyente). Nota del arquitecto: la parte B (admisión por relevancia) no muestra aporte medible ni en MiniGrid ni en Crafter (B − A: −0,72 [−1,76; 0,32]). Se mantiene porque quita una arbitrariedad: que el orden de ejecución decida qué entra en la Onda (como B15). Mínimo, archivos y ajedrez: iguales salvo el campo de amplitud (`datos/evaluacion/g3amp_b_*`) |
| 03/12/2026 | D4, D18 | **G3-c: puerta cerrada y puerta cerrada con llave (MiniGrid, sin tocar la base).** La puerta cerrada con llave se ve distinta (`STATE` 2) y es otra clase percibida, «puerta_con_llave», como «planta_madura» (B12); la abierta y la cerrada siguen siendo «puerta». El requisito de la llave (R01) y los pasos de las misiones M03-M06 pasan a la cerrada con llave, cada uno con su cita literal («unlock a door», «a locked door»); de la puerta cerrada sin llave no se declara nada (sin cita: lo aprende la experiencia). D18: `registro()` sin cambios (componentes y estrategias montados iguales), piezas propias de MiniGrid 0 → 0, parámetros nuevos: ninguno (una constante con el nombre de la clase, `PUERTA_CON_LLAVE`, en el adaptador). **Aprobado por el autor (3/12/2026)** | G3-c (rama `mundo/g3c-puertas`). 0 líneas cambiadas en `ida/nucleo`, `ida/core`, `ida/sistemas` e `ida/s1`-`s3`; Crafter: EQUIVALENCIA OK. Diagnóstico (10 episodios, semilla 31, plazo lógico 40, tope de 5 latidos por paso): G1, DoorKey-5x5, 6x6, Unlock y KeyCorridor idénticos; DoorKey-8x8 8/10 igual, 2 éxitos más cortos; UnlockPickup 0/10, falla por G3-a; KeyCorridor 0/10, nada propone USAR sobre una puerta normal (cambio de la base: fuera de G3-c). Ver `docs/DISENO_MINIGRID.md`, sección 10 |
| 03/12/2026 | D7, D18 | **G3-a: aprender de los fracasos lo que estorba (cambio de la base en S3).** La sección «requisitos» (`ida/s3/interpretar/requisito.py`) aprende por contraste lo que impide una acción: tras al menos `FALLOS_BLOQUEO` (3) fallos sin causa conocida de (verbo, objetivo), los objetos que se llevaban en todos ellos y en ningún éxito del mismo verbo pasan a estorbarla (`estorbos`; inhibición condicionada, Rescorla, 1969); un éxito del verbo llevándolos los descarta. `PerseguirMetas` (`_resolver`, `_soltar`) suelta lo que estorba antes de la acción si el mundo admite SOLTAR: delante si no hay ninguna cosa y, si la hay, tras moverse a un lugar contiguo. Se aprende de la experiencia propia, no del manual. No activa `s3.refutadas` (proposiciones, no requisitos). D18: Componentes y estrategias montados iguales en los cuatro mundos y en MiniGrid; piezas propias de cada mundo sin cambios (MiniGrid 0 → 0); parámetros nuevos: ninguno (reutiliza `FALLOS_BLOQUEO`); estado nuevo de la sección: `estorbos` y `llevado_en_exito`. **Aprobado por el autor (3/12/2026)** | G3-a (rama `mundo/g3a-fracasos`, commit `ebd7bf8`). Equivalencia OK (Crafter, mínimo, archivos y ajedrez): sin D17 ni benchmark. Diagnóstico MiniGrid (10 episodios, semilla 31, plazo lógico 40, tope de 5 latidos por paso, 0 latidos cortados): UnlockPickup 0/10 → 10/10 (pasos medios 288,0 → 28,3; suelta la llave en los 10); los otros 100 episodios de G1 y G3, idénticos. Ver `docs/DISENO_MINIGRID.md`, sección 11 |
| 03/12/2026 | D4, D7, D9, D18 | **G3-b: explorar manipulando y planes parciales (dos cambios de la base en S3, medidos por separado, y una corrección de MiniGrid).** *Mundo* (`f135dc7`, sin base): la percepción activa de MiniGrid no ofrece como «por ver» una casilla vista ocupada por algo que no se puede coger (una puerta cerrada a la espalda hacía girar el cuerpo sin fin). *Cambio 1* (`6a4468c`): el balbuceo motor de `PerseguirMetas` prueba COGER y USAR (`VERBOS_PROBAR`, los verbos cuyo efecto aprende la sección «requisitos»), solo los que el cuerpo sabe hacer sobre una cosa (`Motor.actua_sobre_cosa`, método nuevo de la base con «sí» por defecto; cuadrícula directa: los de [do]; giro: los de primitiva declarada); en «progresar», lo de delante como antes; al servicio de una necesidad sin plan, `PerseguirMetas` es elegible y prueba sobre las cosas al alcance (Thorndike, 1898; Gibson, 1979). Freno: `CADA_EXPLORACION` y lo aprendido (cada (verbo, clase) una vez). `Requisito` cuenta como efecto el cambio en la cosa sobre la que se actuó (`_cambio`, `firmas`; solo USAR y COGER), para el requisito y la meta: abrir una puerta con la llave dejaba de ser un intento fallido que subía lo pedido a 2 llaves. *Cambio 2* (`ec738ab`): plan parcial en `_resolver`: si lo que falta llevar tiene plan y solo un sitio no, primero lo que se lleva; el sitio suma `Escala.coste_sin_productor`. D18, antes → después, en los dos cambios: Componentes y estrategias montados iguales en los cuatro mundos y en MiniGrid (`registro()` sin cambios); piezas propias de cada mundo sin cambios (MiniGrid 0 → 0); parámetros nuevos: cambio 1, `VERBOS_PROBAR` = (COGER, USAR) (dueño `PerseguirMetas`; razón: las acciones sobre una cosa cuyo efecto aprende S3); cambio 2, ninguno (reutiliza `coste_sin_productor`); estado nuevo: `Requisito._firmas` (traza de lo que había en el sitio de cada cosa). **Aprobado por el autor (3/12/2026)** | G3-b (rama `mundo/g3b-explorar`). EQUIVALENCIA: OK tras cada cambio (Crafter, mínimo, archivos y ajedrez): sin D17 ni benchmark. **Corrección (3/12/2026, paso 1 de `HOJA_DE_RUTA.md`):** la equivalencia cubre 3000 latidos; en vidas largas, G3-b cambia Crafter en pocos episodios (semilla 31: 4 de 350; semilla 41: 0 de 351). Atribuido a G3-b midiendo `01e6463` y `78a2ad6` hasta el paso 32 000: los dos son idénticos a la referencia anterior en 113 de 113 episodios. D17 de limpieza frente a `g3_31` y `g3_41`: CUMPLE (+0,02 y 0,00 puntos). Diagnóstico (10 episodios, semilla 31, plazo lógico 40, tope 5): cambio 1, KeyCorridorS3R1 0 → 10/10, FourRooms 4 → 3; cambio 2, DoorKey-8x8 8 → 10/10. Medición final (50 episodios): con manual DoorKey 100 / 100 / 100 %, Unlock 100 %, UnlockPickup 100 %, KeyCorridorS3R1 100 %, S3R2 2 %; G1 100 / 100 / 100 / 54 %. S3R2 queda bloqueado por el arbitraje frente al último recurso de S1 (tercer cambio, no hecho). Ver `docs/DISENO_MINIGRID.md`, sección 12 |
| 03/12/2026 | D19, D20 | **Conocimiento de partida y auditoría de generalidad.** D19: invariantes del nicho frente a reglas de tarea, previos revisables, clasificación obligatoria de los hechos del manual y curva de ablación. D20: la auditoría de generalidad sustituye a «cero cambios en lo general» (V3). **Aprobado por el autor (3/12/2026)** | Paso 0 de `docs/HOJA_DE_RUTA.md` |
| 03/12/2026 | D19 | **Corrección de D19:** invariantes del nicho = homeostasis e integridad del cuerpo; reglas de tarea = relaciones instrumentales entre objetos; es una convención, no una frontera biológica exacta. Clasificación del manual de MiniGrid. **Aprobado por el autor (3/12/2026)** | Paso 2, `docs/PROTOCOLO_MINIGRID.md` |
| 04/12/2026 | D8, D18 | **Paso 3: frustración con la dopamina** (rama `conducta/frustracion`; B11b). *Diagnóstico* (KeyCorridorS3R2 con manual, semillas 31 y 32, 95 episodios fallidos): «seguir en movimiento», último recurso de S1, se agota a los 29 latidos y se reactiva en el mismo latido con agotamiento 0 (el enfriamiento no se aplica al último recurso), 4,0 veces por episodio; el hambre no baja en ningún latido (0 de 12 842), así que el ritmo esperado no influye en esa tarea; el balbuceo de S3 tiene más puntuación base que «seguir en movimiento» en los 1843 latidos en que compiten y pierde solo por el plus de continuidad en 1646. *Cambio 1* (`f89b25c`): el ritmo esperado frente al que se agota una estrategia (decisión 16) deja de ser la constante `Perfil.ritmo_esperado_estrategia` (que queda como valor inicial) y pasa a ser la dopamina tónica de `Soma` (`dopamina_tonica`): media móvil del progreso por latido (bajada de la necesidad, decisión 16; la novedad no cuenta) de la conducta ejecutada, que actualiza el Core tras la cognición. Primer uso de la dopamina en una decisión. *Cambio 2* (`02ea869`): la frustración es un estado del organismo respecto a una conducta y un impulso: una estrategia que vuelve a activarse sin que la necesidad haya bajado desde su abandono vuelve con el agotamiento con que se cerró; si bajó o se completó, se olvida. El cierre por agotamiento exige haber pasado la gracia y el progreso alivia también en la gracia (las dos cosas, sin efecto en una estrategia nueva). Corrección tras A: la frustración dura lo que el enfriamiento, inspirado en la recuperación espontánea (Pavlov, 1927); con la versión inicial, el mundo mínimo tenía 3 muertes por hambre más de 20. (`e6b2d01`: vuelve con el agotamiento de su abandono solo si se reactiva dentro de `Perfil.enfriamiento_estrategia` latidos y sin bajada de la necesidad; la memoria de frustración empieza vacía en cada vida.) Con la corrección, semillas 1 a 50 frente a `main`: archivos, 38 muertes por hambre frente a 39 (McNemar exacta sobre las discordantes, 4 frente a 5, p = 1,00); mínimo, 8 frente a 5 (4 frente a 1, p = 0,375); por debajo del límite fijado (4 o más). *Biología:* frustración por omisión de la recompensa esperada (Amsel, 1958); abandonar un recurso cuando su rendimiento cae por debajo de la media del entorno (teorema del valor marginal, Charnov, 1976); la dopamina tónica codifica esa tasa media (Niv y colaboradores, 2007). *Hipótesis contraria, escrita antes de medir:* «si la novedad contara como progreso, en salas grandes la frustración no llegaría a tiempo y el balbuceo seguiría perdiendo». No hizo falta revisarla: el cambio cumplió en los dos intentos. *D18:* Componentes y estrategias montados, Crafter 55 y 17 y MiniGrid 50 y 14, antes y después; piezas propias de Crafter 2 → 2 y de MiniGrid 0 → 0; 1 parámetro nuevo, `Soma.TASA_TONICA` = 0,01 (dueño: `Soma`; ventana de unos 100 latidos, unas tres vidas de una conducta sin progreso). *D20:* base, 5 ficheros, +69 / −16 líneas (`ida/core/latido.py`, `ida/nucleo/estrategia.py`, `ida/nucleo/mundo.py`, `ida/nucleo/soma.py`, `ida/sistemas/estrategia.py`); no nombra nada de ningún mundo; la equivalencia cambia en Crafter y en mínimo y sale OK en archivos y ajedrez. *Cifras (segundo intento, con la corrección):* MiniGrid, validación (41 y 42, 400 episodios por tarea, `datos/evaluacion/minigrid/p3b_pareada_*.md`): con manual, KeyCorridorS3R2 6,0 % → 42,2 % (MEJORA, McNemar p < 0,0001; +36,2 pp [30,7; 41,5]), el resto NO INFERIOR (FourRooms 50,0 % → 52,2 %); sin manual, NO INFERIOR en las 11 tareas. Diagnóstico libre (semilla 31, 50 episodios): S3R2 38,0 %. Crafter, D17 secuencial limpieza frente a `g3b_31`: Δ +0,79 pp, IC secuencial [−0,86; +2,44], CUMPLE en la mirada del 50 % (338 pares, 0 latidos cortados; `datos/evaluacion/p3b_31.json`); un logro con IC pareado que excluye el 0, `make_wood_pickaxe` −1,18 pp [−2,37; −0,30]; O22: ninguna constante excluye el 0. Primer intento (`p3_*`): mismas cifras en S3R2, FourRooms 52,5 %, Crafter +0,94 pp. Benchmark (N = 10, plazo lógico 40) frente a `v5`, medido con la versión inicial: mínimo y archivos sin ningún Δ significativo. `tests/test_vivero_t4b.py::test_registro_de_cierre_con_lo_aprendido_al_morir` se reescribió para no depender de una vida concreta (muerte por el depredador provocada desde el test). **Aprobado por el autor (4/12/2026).** La mejora de S3R2 viene del cambio 2 (frustración que persiste); el efecto del cambio 1 (ritmo esperado aprendido) no se ha aislado. | Paso 3 de `HOJA_DE_RUTA.md`; diagnóstico y mediciones arriba |
| 04/12/2026 | D7, D10, D16, D18, D20 | **Paso 4: memoria de lo visto y exploración hacia la frontera** (rama `conducta/explorar`; reorientado tras el diagnóstico: el 84 % de los fallos de FourRooms con manual nunca ven la meta, 46 de 55 en las semillas 31 y 32, y los umbrales de hambre no limitaban). **Resultado negativo: la puerta de validación no se cumple tras la ampliación pre-registrada; no se fusiona.** *B1, memoria de lo visto* (`8bac231`): el latido anota dónde está lo visto lejos, en la ubicación que da el cuerpo (método nuevo de la interfaz Cuerpo `ubicacion_de`, None por defecto; la cuadrícula, con su odometría). *B2, exploración hacia la frontera* (`2d02a77`): Explorar toma el primer paso hacia la casilla conocida más cercana que linda con lo no visto (método nuevo `ir_a_la_frontera`, None por defecto; la cuadrícula, con su mapa local); si no la hay, como antes. *Biología:* memoria de la posición de los objetos (hipocampo); búsqueda de información con inhibición de retorno. *Hipótesis contraria, escrita antes de medir:* «si los fallos se debieran al plazo (100 pasos no bastan para cubrir cuatro salas) y no a la ruta de exploración, la frontera no mejorará FourRooms»; refutada con manual (la frontera mejora FourRooms). *D18:* ningún Componente, estrategia ni parámetro nuevos. *D20:* base y cuerpo, 5 ficheros, +108 / −4 líneas (`ida/core/latido.py`, `ida/nucleo/mundo.py` con los 2 métodos nuevos de la interfaz Cuerpo, `ida/s2/reaccionar/estrategias/explorar.py`, `ida/cuerpos/cuadricula/__init__.py` y `mapa.py`); no nombra ningún mundo. *C1* (desarrollo, 50 episodios, con manual): B1 anota la meta en los 9 fallos que la ven (antes 0) pero no vuelve (0 de 6; la ruta de la memoria de lugares solo llega a casillas pisadas) y FourRooms queda igual (26/50 y 19/50); con B2, 38/50 y 38/50, y los fallos que nunca ven la meta bajan de 19 y 27 a 9 y 8. *C2* (semillas 1 a 50): archivos, hambre 38 → 38; mínimo, 8 → 8; vidas idénticas (McNemar p = 1,00). *C3* (41 y 42, 400 pareados; `datos/evaluacion/minigrid/p4_pareada_*.md`): con manual, FourRooms 52,2 % → 72,0 % (MEJORA, +19,8 pp [14,1; 25,2]), KeyCorridorS3R2 −1,0 pp [−5,4; 3,4] NO CONCLUYENTE; sin manual, Empty-16x16 −4,5 pp [−9,8; 0,8] y FourRooms −1,5 pp [−6,7; 3,7] NO CONCLUYENTE; el resto NO INFERIOR. *Ampliación pre-registrada* (`827c24f`; 800 pareados; los 200 primeros episodios de cada fichero, idénticos a los ya medidos; `p4_amp_pareada_*.md`): KeyCorridorS3R2 con manual 42,9 % → 40,0 %, −2,9 pp [−6,0; 0,3]; sin manual, Empty-16x16 82,6 % → 77,9 %, −4,7 pp [−8,5; −1,0] (INFERIOR, McNemar p = 0,016) y FourRooms 19,4 % → 17,6 %, −1,8 pp [−5,4; 1,9]; ninguna NO INFERIOR. *C4* (Crafter, D17 secuencial de limpieza frente a `p3b_31`): Δ +2,62 pp, IC secuencial [−0,74; 5,97], CUMPLE en la mirada del 50 % (334 pares, 0 latidos cortados); logros con IC que excluye el 0, todos al alza (`collect_sapling`, `collect_stone`, `place_plant`, `place_stone`, `place_table`). *Diagnóstico sin manual en 31 y 32* (no repetido en validación): la rama mejora Empty-16x16 (36 → 42 y 38 → 39) y FourRooms (10 → 13 y 8 → 12); en los fallos de Empty-16x16 la rama tiene la meta al lado menos veces (1 de 8 frente a 6 de 14; 3 de 11 frente a 4 de 12), compatible con que la ruta a la frontera rodea las clases no probadas. | Encargo del paso 4 (decisión del arquitecto principal, autorizada por el autor el 4/12/2026) |
| 04/12/2026 | Protocolo de MiniGrid, apartado 6 | NO CONCLUYENTE frente a INFERIOR y ampliación única a 800 episodios pareados, escrita antes de medir la ampliación del paso 4. **Aprobado por el autor (4/12/2026).** | Las tres caídas del paso 4 en validación son de potencia: con unos 115 discordantes de 400, el IC mide unos ±5,3 pp con Δ = 0 |
| 04/12/2026 | D7, D10, D16, D18, D20 | **Paso 4b: probar lo no probado y volver a lo visto** (rama `conducta/explorar-b`, sobre el paso 4, que conserva B1 y B2). **Resultado negativo: no cumplen ni la puerta de MiniGrid (KeyCorridorS3R2 con manual, tras la ampliación) ni D17 en Crafter; sin segundo intento; no se fusiona.** *C1, probar lo no probado* (`50e7c93`): la ruta a la frontera tiene también como destino la casilla vista más cercana de una clase que el cuerpo nunca ha pisado ni ha visto cerrada al paso y que la memoria no tiene por peligrosa (`Memoria.peligrosa`); el último paso es entrar. `MapaCuadricula` anota las clases pisadas (`MapaLocal`). *C2, volver a lo visto* (`8f40ed8`): la ruta de la memoria de lugares (`ruta`, `camino`) suma a lo recorrido los vecinos que dan las secciones con dueño (`Seccion.vecinos_de_lugar`, ninguno por defecto); la de la cuadrícula da las casillas contiguas vistas de clase transitable y el destino si es contiguo. *Biología:* exploración de objetos nuevos y aprendizaje de lo que permiten (Gibson, 1979); mapa cognitivo que incluye lo visto y no recorrido. *Hipótesis contraria, escrita antes de medir:* «si la caída de Empty-16x16 sin manual no se debiera a rodear la meta, C1 no la recuperará»; refutada: C1 la recupera (desarrollo 36 y 38 → 50 y 50; validación 83,2 % → 100,0 %). *D18:* ningún Componente, estrategia ni parámetro nuevos; un método opcional nuevo en el protocolo `Seccion`. *D20:* sobre el paso 4, base y cuerpo, 6 ficheros (`ida/nucleo/memoria/lugares.py`, `ida/nucleo/memoria/secciones.py`, `ida/s2/reaccionar/estrategias/explorar.py`, `ida/cuerpos/cuadricula/mapa.py`, `memoria.py`, `s1/interpretar/mapa_local.py`); no nombra ningún mundo. *C1m* (desarrollo, 31 y 32, 50 episodios; `main` → C1 → C1 + C2): con manual, FourRooms 26 y 19 → 37 y 37 → 40 y 40, KeyCorridorS3R2 19 y 24 → 22 y 20 → 22 y 20; sin manual, Empty-16x16 36 y 38 → 50 y 50 → 50 y 50 (ningún fallo con la meta al lado), FourRooms 10 y 8 → 28 y 24 → 28 y 24; el resto, igual. Con C2, en FourRooms con manual vuelven a la meta los 48 episodios que la ven pronto y la pierden de vista (`main`: 30 de 36), 13 con una acción de recordar. *C2m* (semillas 1 a 50): archivos, hambre 38 → 38; mínimo, 8 → 8; vidas idénticas. *C3m* (41 y 42, 400 pareados; `datos/evaluacion/minigrid/p4b_pareada_*.md`): con manual, FourRooms 52,2 % → 79,8 % (MEJORA, +27,5 pp [21,9; 32,8]), KeyCorridorS3R2 −0,5 pp [−5,0; 4,1] NO CONCLUYENTE; sin manual, Empty-16x16 83,2 % → 100,0 % (MEJORA, +16,8 pp [13,3; 20,7]) y FourRooms 20,2 % → 62,0 % (MEJORA, +41,8 pp [36,3; 46,8]); el resto NO INFERIOR. *Ampliación* (800 pareados; primeros 200 episodios idénticos; referencia `p3b_amp_*` del paso 4, mismo commit de `main`; `p4b_amp_pareada_manual.md`): KeyCorridorS3R2 42,9 % → 40,6 %, −2,3 pp [−5,4; 0,9]: no es NO INFERIOR. *C4m* (Crafter, D17 secuencial de limpieza; semilla 31 frente a `p3b_31`, semilla 32 frente a `main_7e52808_32`, medida ahora con `main` porque la referencia anotada, `g3_32`, es anterior a G3-b): mirada del 50 % (31): Δ −0,73 pp [−3,44; 1,99], seguir; mirada del 100 % (683 pares, 0 latidos cortados): Δ −0,26 pp, IC secuencial [−1,57; 1,04], **NO CUMPLE** (límite inferior < −1,0). Logros con IC pareado conjunto que excluye el 0, todos a la baja en la rama: `collect_sapling` −7,5, `place_plant` −7,5, `make_wood_pickaxe` −5,6, `make_wood_sword` −5,0 pp. O22 (rama − `main`): `core.amplitud_agotada` +1,9 % de latidos, `s2.signo_primera` −4,8 %, `s3.acierto_requisitos` −1,0 %. Comparado con el paso 4 (solo B1 y B2: Crafter +2,62 pp en la 31), el coste en Crafter viene de C1 o C2; no se ha aislado. | Encargo del paso 4b (decisión del arquitecto principal, aprobada por el autor el 4/12/2026) |
| 04/12/2026 | Protocolo de MiniGrid, regla 3.2 y apartado 6 | **Tercer par de validación y coste tolerado.** Regla 3.2: el par 41–42 decidió los pasos 2, 3, 4 y 4b (límite alcanzado); el paso 4c usa el par 51–52; el 43–44 sigue reservado para M6 (paso 5). Apartado 6: una tarea NO CONCLUYENTE tras la ampliación que no sea INFERIOR (McNemar p ≥ 0,05) no bloquea un paso que da MEJORA en al menos otra tarea; se anota como coste a vigilar en `HOJA_DE_RUTA.md`; una tarea INFERIOR siempre bloquea y D17 en Crafter sigue siendo obligatoria (`resumen_minigrid.py pareada --ampliacion --mejora-previa`). Escritas antes de medir el paso 4c. **Aprobado por el autor (4/12/2026).** | Encargo del paso 4c |
| 04/12/2026 | D7, D10, D16, D18, D19, D20 | **Paso 4c: curiosidad sin tantear lo conocido** (rama `conducta/explorar-c`, sobre el 4b). **Resultado negativo: MiniGrid cumple su puerta, pero Crafter no cumple D17 (límite inferior −1,06 < −1,0); sin segundo intento; no se fusiona.** *Diagnóstico (semillas 31 y 32):* A1, Crafter 31 con la 4b sin C1 (B1 + B2 + C2) frente a `main` (`p3b_31`): `collect_sapling` +4,73, `place_plant` +4,44, `make_wood_pickaxe` +2,66, `make_wood_sword` −0,30 pp, Score +0,47 (ninguno significativo); con la 4b completa, −4,14, −4,44, −5,33 (significativo) y −4,73, Score −0,73: la bajada viene de C1. A2 (`herramientas/diagnostico_paso4c.py`; 0 discrepancias con el cuerpo, 0 latidos cortados): Crafter 31, 966 latidos de prueba de 97 106 (0,99 %), 587 (60,8 %) de clases que el manual describe (árbol 327, piedra 114, agua 62, carbón 41, hierro 28, diamante 15) y 379 de clases que no (arena 306, camino 73); KeyCorridorS3R2 con manual, 52 latidos de prueba en cada semilla (vacío 50, puerta con llave 2: 3,8 % descritas). *Regla aplicada (`4d71c9a`):* la 1, «lo que el manual describe no se prueba» (D19), porque en Crafter pasa de la mitad; `MapaCuadricula.aplicar_manual` anota las cadenas de los hechos del manual y `no_probada` las excluye. No se aplica la 2 (coste de Charnov): en S3R2 las pruebas son el 0,9 % de los latidos y casi todas del suelo al nacer, y quitaría la prueba de la meta sin manual, que es la que recupera Empty-16x16. *Biología:* el conocimiento de partida es un previo; la exploración de objetos se dirige a lo que no se conoce (Gibson, 1979). *Hipótesis contraria, escrita antes de medir (`d9ed765`):* «si las bajadas de Crafter y S3R2 no vinieran de las pruebas de C1, este cambio no las recuperará»; refutada en la semilla 31 (los cuatro logros vuelven al nivel de `main`), pero no basta para D17 con las dos semillas. *D18:* ningún Componente, estrategia ni parámetro nuevos. *D20:* sobre el 4b, un fichero del cuerpo (`ida/cuerpos/cuadricula/memoria.py`); no toca la base ni nombra ningún mundo. *C1 (desarrollo, 31 y 32, 50 episodios):* en MiniGrid idéntico al 4b en todas las tareas (con manual, FourRooms 40 y 40, S3R2 22 y 20; sin manual, Empty-16x16 50 y 50, FourRooms 28 y 24). Crafter 31 frente a `p3b_31`: Score 0,00 pp [−1,82; 1,82]; `collect_sapling` +0,89, `place_plant` +0,89, `make_wood_pickaxe` −1,18, `make_wood_sword` −3,85 pp, ninguno significativo. *C2 (semillas 1 a 50):* archivos, hambre 38 → 38; mínimo, 8 → 8; vidas idénticas. *C3 y C4 (51 y 52, 400 pareados; referencia `pref_*` medida con `main` `7e52808`; `datos/evaluacion/minigrid/p4c_pareada_*.md`):* con manual, FourRooms 52,2 % → 82,0 % (MEJORA, +29,8 pp [23,9; 35,3]), KeyCorridorS3R2 37,8 % → 40,2 % (NO INFERIOR, +2,5 pp [−2,3; 7,3]); sin manual, Empty-16x16 78,8 % → 100,0 % (MEJORA, +21,3 pp [17,4; 25,5]) y FourRooms 20,5 % → 57,5 % (MEJORA, +37,0 pp [31,5; 42,1]); el resto NO INFERIOR; ninguna NO CONCLUYENTE, sin ampliación. Puerta de MiniGrid: CUMPLE. *C5 (Crafter, D17 secuencial de limpieza; 31 frente a `p3b_31`, 32 frente a `main_7e52808_32`; `datos/evaluacion/p4c_31.json`, `p4c_32.json`; 0 latidos cortados):* mirada del 50 % (31): Δ 0,00 pp [−2,67; 2,68], seguir; mirada del 100 % (670 pares): Δ +0,22 pp, EE 0,63, IC secuencial [−1,06; 1,50], **NO CUMPLE**. Logro con IC pareado conjunto que excluye el 0: `defeat_skeleton` +2,84 pp [0,15; 5,52] (rama − `main`). O22 (rama − `main`): `core.amplitud_agotada` +1,18 % [0,15; 2,16], `core.uso_plazo` +0,005 %, `s2.signo_primera` −3,09 % [−5,58; −0,62]. | Encargo del paso 4c |
| 04/12/2026 | D17 | **Ampliación única de D17.** Ampliación única con las semillas 41 y 42 si D17 de limpieza falla solo por el límite inferior; escrita antes de medir la ampliación del paso 4c (`AGENTS.md`, fase B; `herramientas/resumen_evaluacion.py --ampliacion-d17`: cuatro pares de semillas distintas, IC = Δ ± z·EE con la z de la última mirada, 2,02, y la regla de limpieza). **Aprobado por el autor (4/12/2026).** | Decisión del arquitecto principal, aprobada por el autor (4/12/2026) |
| 04/12/2026 | D17 y protocolo de MiniGrid | Puertas de los pasos de conducta (docs/PUERTAS_CONDUCTA.md): MiniGrid en dos fases con potencia conjunta; D17 de conducta por paso (−1,5 pp, 3 semillas) y control por fase (−1,0 pp, 7 semillas, referencia ef9a235); logros con Holm; semillas reservadas por bloques. **Aprobado por el autor (4/12/2026).** | Pausa de consolidación antes de M6 (`docs/PUERTAS_CONDUCTA.md`, apartado 1) |
| 05/12/2026 | D17, D18, D19, D20 | **Paso 5 (M6): hipótesis contraria, escrita antes de medir en validación** (rama `conducta/m6`, sobre `conducta/explorar-c`; [`DISENO_M6.md`](DISENO_M6.md), apartado 4): «Si el coste de Crafter no viniera de tantear sin valor, con M6 los latidos de prueba en Crafter 31 no bajarán y las plántulas no se recuperarán. Si el nivel 2 sin manual estuviera bloqueado por algo distinto del contexto de los intentos (por ejemplo, porque nunca coge la llave), M6-1b no lo desbloqueará.» El resultado del paso irá en su propia fila. | Encargo del paso 5 |
