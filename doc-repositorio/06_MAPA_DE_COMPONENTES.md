# Mapa de Componentes

> **Generado** por `herramientas/mapa_componentes.py --escribir` desde [`componentes.toml`](componentes.toml). No se edita a mano.
> Diseño y decisiones: [`docs/DISENO_COMPONENTES.md`](../docs/DISENO_COMPONENTES.md).

Cada fila es un Componente, una estrategia o una biblioteca de un cuerpo, en el orden del latido. **Destino** es dónde debe vivir; **Hoy**, dónde está en el código (lo comprueba `tests/test_mapa_componentes.py`). Si no coinciden, **Paso** dice qué paso del plan lo lleva a su destino.

**Total:** 91 · **en su destino:** 79 · **pendientes:** 12 (103: 1, 88: 3, 90: 1, V2: 7)

**Clase:** general (todos los mundos) · opcional (general, pero solo lo monta quien lo registra) · cuerpo (familia de cuerpos) · mundo (propio de un mundo).

## 2 · Core · Sentir (en bruto)

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Interocepcion` | componente | general | ✓ |  | previo |  |
| `Propiocepcion` | componente | general | ✓ |  | previo |  |
| `Ambiente` | componente | general | ✓ |  | previo |  |
| `Exterocepcion` | componente | general | ✓ |  | previo | En bruto: emite con arousal 0; la saliencia la pone Saliencia en la preatención (D5) |
| `Repertorio` | componente | cuerpo: cuadricula | CORE.Sentir · en  | V2 | D23 | ida/cuerpos/cuadricula/core/sentir/repertorio.py: con el núcleo v2 (Cuerpo.repertorio), una pieza exenta por latido con todos los actos posibles (recorrer, ir hacia, alejarse, tocar, comer, coger, usar, abrir, golpear, soltar, esperar, dormir) y los rasgos de la situación, sin posiciones (también siento:<necesidad> cuando su déficit pasa de 0,5); los actos sobre una cosa, del Motor (actos_sobre_cosa, con las primitivas del mundo). Encargo 70: recorrer va a lo no pisado que toca lo nunca visto, y con el peligro de S1 el camino no pisa lo inmóvil peligroso y evita lo contiguo a un agente que hizo daño |
| `RepertorioGeneral` | componente | general | CORE.Sentir · en  | V2 | D23 | ida/core/sentir/repertorio_general.py (encargo 80): el Repertorio del cuerpo por defecto, con el núcleo v2, donde el cuerpo no ofrece el suyo. Una tabla para todos los mundos: mover a cada lugar (clave mover:<clase>:<relación>, con mismo, volver, conocido o nuevo), comer, atacar, coger y usar lo contiguo que no es un lugar, soltar si lleva algo, dormir y esperar. Rasgos como la cuadrícula más el rastro (sube:/baja:, fuera de la firma). Ablaciones «relaciones» y «rastro» |

## 3 · Preatención (S1 · Sentir, no paga atención, también dormido)

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Saliencia` | componente | general | ✓ |  | D5 | ida/s1/sentir/saliencia.py; antes dentro de Exterocepcion, que ahora emite con arousal 0 |
| `Amenaza` ✱ | componente | opcional (crafter) | ✓ |  | D5 | ida/s1/sentir/amenaza.py: aprende y estima el peligro en las piezas Exterocepcion (sustituyó a ida/core/peligro.py y a _peligro_aprendido); dueño de la sección «peligros» de la Memoria, que se construye con Perfil.escala (D7, A7b); atribuye la causa de cada daño cuando el mundo no la da, repartiendo el crédito entre lo percibido junto a uno según el daño que espera de cada clase (B7, D4) |
| `Valoracion` | componente | general | ✓ |  | D5 | ida/s1/sentir/valoracion.py (B12, antes ValoracionCrafter de Crafter): nutritivo y recurso de las cosas con lo que cree la memoria (proposiciones NUTRITIVO y UTIL, del manual y de la experiencia); con espacio del cuerpo, nutritivo (gradiente) y novedad de los lugares, con su memoria de visitas y la cuenta de primitivas del Motor. No toca los rasgos que el mundo declara hechos. Parámetros: VALOR_NUTRITIVO y VALOR_RECURSO (0,6), OLVIDO_NOVEDAD (50), PELIGRO_LUGAR (0,8; G4a) y Escala.alcance_gradiente. PELIGRO_LUGAR: dueño Valoracion; peligro mínimo que anota en un lugar ocupado por una clase que la memoria cree peligrosa (Memoria.peligrosa) si el mundo no declara peligro; razón: el mismo valor que PELIGRO_PREVIO de Amenaza (0,8, peligro del previo del manual a salud completa, que fija la escala), para que un lugar peligroso pese lo mismo que una cosa peligrosa sin daño medido; no se ajustó a ninguna semilla |

## 4 · Core · Memoria (solo aprende: no paga atención, también dormido y entre latidos)

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Localizacion` ✱ | componente | general | ✓ |  | D6 | Fase «vista» (ida/core/memoria/localizacion.py), antes en Organismo._aprender (paso 4, B1; fase 2, paso 0): Memoria.registrar_donde con lo que está al alcance, lo que se ve lejos y lo obtenido tras un éxito |
| `Consolidacion` ✱ | componente | general | ✓ |  | D6 | Fase «descanso» (ida/core/memoria/consolidacion.py), antes en Organismo.vivir (fase 2, paso 0): al dormirse, Memoria.consolidar y, con E2, consolidar_dia; en los mundos sin sueño, consolidar_dia al final de la vida |
| `MemoriaTrabajo` ✱ | componente | general | ✓ |  | D7 | Fase «general» (ida/core/memoria/memoria_trabajo.py; fase 2, paso 2): dueño de la sección «activo» de la Memoria (ida/nucleo/memoria/activo.py), lo que acaba de dar un efecto valioso por el id de su pieza; capacidad Regulacion.AMPLITUD_ACCION (4), la borran un efecto nulo y el sueño. La lee Valoracion (nutritivo). Ablación: MemoriaTrabajo.ACTIVA |
| `MemoriaEpisodica` ✱ | componente | general | ✓ |  | D7 | Fase «general» (ida/core/memoria/memoria_episodica.py; fase 2, paso 3): dueño de la sección «episodios» de la Memoria (ida/nucleo/memoria/episodios.py), cada suceso con su pieza, su posición, su latido y su resultado; caduca a los 150 latidos y sobrevive al sueño. La lee Valoracion, para el orden entre candidatos. Ablación: MemoriaEpisodica.ACTIVA |
| `ValorActos` ✱ | componente | general | CORE.Memoria · en  | V2 | D23 | ida/core/memoria/valor_actos.py: dueño de la sección «valor_actos» (pesos por par acto y rasgo, heredables sin demostrar; traza, cansancio y novedad de la vida). TD(λ) con la bajada del impulso de las necesidades menos el esfuerzo; el error, a soma.error_prediccion. Aprende en la fase «general» y el último acto de la vida con aprender_ultimo |

## 5 · Regulación de la Onda (Core)

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Regulacion` | componente | general | ✓ |  | D12 | Reglas instantáneas de la Onda (ida/core/regulacion.py), antes Marcapasos.ritmo; en la fase A se calcula al crear la Onda, tras la preatención es B2 |

## S1 · Sentir

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Imagen` | componente | general | ✓ |  | previo |  |

## S1 · Interpretar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Objeto` | componente | general | ✓ |  | previo |  |
| `Supervivencia` ✱ | componente | general | ✓ |  | previo | ida/s1/interpretar/supervivencia.py; con Perfil.dormir_a_salvo (D26), apagado en todos los mundos, es además el dueño de la sección «susto» de la Memoria (ida/nucleo/memoria/susto.py): cuándo y dónde percibió por última vez algo que cree peligroso. Es de esta vida y no se hereda; la leen Refugiarse, el Core (sueño ineludible) e Hipotesis. Con Perfil.riesgo_del_sitio (D27), también apagado, es el dueño de la sección «riesgo» (ida/nucleo/memoria/riesgo.py): cuántas veces estaba lo peligroso en cada clase de suelo; se hereda a la mitad y la leen Huir y Refugiarse |
| `Apetencia` ✱ | componente | opcional (crafter) | ✓ |  | D15 | Aliestesia; sustituye a Perfil.aliestesia, que desapareció en A6a. Dueño de la sección «satisface» de la Memoria (satisface, linea_base, n_base) y de su tipo Satisface (C4); aprende en la fase «efecto» (D6, D7, A7b) |
| `Recinto` | componente | mundo: crafter | ✓ |  | D16 | ida/mundos/crafter/s1/interpretar/recinto.py: emite la afordancia de protección. Lo registra Crafter (A6a, A6b) |
| `MapaLocal` ✱ | componente | cuerpo: cuadricula | ✓ |  | D10 | ida/cuerpos/cuadricula/s1/interpretar/mapa_local.py: mapa métrico, transformaciones y cierres (salió de _aprender_mapa); escribe en la sección «cuadricula» de la Memoria, del cuerpo (D7, A7b): las transformaciones son geometría del cuerpo. Las visitas (novedad) no son suyas: las lleva Valoracion (S1, general, B12). Aprende en la fase «cuerpo» (D6, C4) |

## S1 · Reaccionar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Reflejo` | componente | general | ✓ |  | previo |  |
| `Impulso` | componente | general | ✓ |  | previo |  |
| `Feedback` | componente | general | ✓ |  | previo |  |
| `Estrategia` | componente | general | ✓ |  | previo |  |
| `Peticion` | componente | general | ✓ |  | D11 |  |
| `Huir` | estrategia | general | ✓ |  | previo |  |
| `Defenderse` | estrategia | general | ✓ |  | previo |  |
| `Sobresalto` | estrategia | general | ✓ |  | previo |  |
| `QuietoOHuir` | estrategia | general | ✓ |  | previo |  |
| `Alimentarse` | estrategia | general | ✓ |  | previo | Por necesidad si Apetencia está registrada (ctx.registrado, D15); Perfil.aliestesia ya no existe (A6a). Con Perfil.saciarse_estando (D28), apagado en todos los mundos, lo que sacia por estar encima no se come: va a ponerse encima y espera |
| `SeguirEnMovimiento` | estrategia | general | ✓ |  | previo |  |
| `Afrontar` | estrategia | opcional (crafter) | ✓ |  | D15 |  |
| `Proteger` | estrategia | opcional (crafter) | ✓ |  | D16 |  |
| `SalirDelRecinto` | estrategia | mundo: crafter | ✓ |  | D16 | ida/mundos/crafter/s1/reaccionar/estrategias/salir_del_recinto.py: la registra Crafter (A6a, A6b) |
| `Defensa` | estrategia | mundo: minimo | ✓ |  | previo | plantar_cara |
| `Defensa` | estrategia | mundo: archivos | ✓ |  | previo | plantar_cara |
| `AlimentarseConPrudencia` | estrategia | mundo: archivos | ✓ |  | previo |  Sustituye a `Alimentarse`. |
| `ValorPresente` ✱ | componente | general | S1.Reaccionar · en  | V2 | D23 | ida/s1/reaccionar/valor_presente.py: con el núcleo v2, una pieza ValorActo con el valor de cada acto por lo que hay ahora (pesos del rasgo constante, percibido, contiguo, debajo y de las necesidades que aprietan). Encargo 70: dueño de la sección «peligro» (por clase, el daño esperado por contacto y las veces en contacto, con la regla de Rescorla y Wagner y ganancia 1/n del encargo 70-C; heredable); resta 2 · neuroticismo · daño a ir y a los actos sobre esa clase. Aprende en la fase «general» y al morir con aprender_ultimo |

## S1 · Actuar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Accion` | componente | general | ✓ |  | previo |  |
| `Anticipacion` | componente | general | ✓ |  | D11 | Copia eferente |

## S2 · Sentir

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Patron` | componente | general | ✓ |  | previo |  |
| `Emocion` | componente | general | ✓ |  | previo |  |
| `Recuerdo` | componente | general | ✓ |  | previo |  |

## S2 · Interpretar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Sujeto` | componente | general | ✓ |  | previo |  |
| `Valor` | componente | general | ✓ |  | previo |  |

## S2 · Reaccionar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Exteriorizacion` | componente | general | ✓ |  | previo |  |
| `Impulso` | componente | general | ✓ |  | previo |  |
| `Feedback` | componente | general | ✓ |  | previo |  |
| `Estrategia` | componente | general | ✓ |  | previo |  |
| `Peticion` | componente | general | ✓ |  | D11 |  |
| `Explorar` | estrategia | general | ✓ |  | previo |  |
| `Refugiarse` | estrategia | general | ✓ |  | previo |  |
| `RecordarComida` | estrategia | general | ✓ |  | previo |  |
| `BuscarFrontera` | estrategia | general | S2.Reaccionar · en  | 88 | D24 | ida/s2/reaccionar/estrategias/buscar.py; solo se monta con Perfil.formas_de_buscar, apagado en todos los mundos |
| `BuscarRecto` | estrategia | general | S2.Reaccionar · en  | 88 | D24 | ida/s2/reaccionar/estrategias/buscar.py; la geometría del rumbo es del cuerpo (Cuerpo.seguir_rumbo) |
| `BuscarPista` | estrategia | general | S2.Reaccionar · en  | 88 | D24 | ida/s2/reaccionar/estrategias/buscar.py; lee la sección «pistas» (dueño: Localizacion), que se hereda |
| `ValorLlevado` | componente | general | S2.Reaccionar · en  | V2 | D23 | ida/s2/reaccionar/valor_llevado.py: con el núcleo v2, una pieza ValorActo con el valor de cada acto por lo que se lleva, más la novedad (0,5 · apertura / √(1 + veces)) y menos el cansancio de lo inútil (0,15 por unidad) |

## S2 · Actuar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Accion` | componente | general | ✓ |  | previo |  |
| `Anticipacion` | componente | general | ✓ |  | D11 | Copia eferente |

## S3 · Sentir

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Comunicacion` | componente | general | ✓ |  | previo |  |

## S3 · Interpretar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Agente` | componente | general | ✓ |  | previo |  |
| `Predicado` | componente | general | ✓ |  | previo |  |
| `Proposicion` | componente | general | ✓ |  | previo |  |
| `Sentencia` | componente | general | ✓ |  | previo |  |
| `Logica` | componente | general | ✓ |  | previo |  |
| `Creencia` | componente | general | ✓ |  | previo |  |
| `Requisito` ✱ | componente | general | ✓ |  | D7 | ida/s3/interpretar/requisito.py: dueño de la sección «requisitos» de la Memoria (requisitos, intentos, claves de inventario, metas, fallos seguidos) y de sus tipos RequisitoAccion y Meta (C4); aprende en la fase «efecto» con la traza de elegibilidad (marcar_elegibilidad), sin barridos (D6, A7b, C4). Las transformaciones son del cuerpo (MapaLocal). «delante» y «cerca» los da el cuerpo; la posición relativa de lo cercano y el radio de prueba, su espacio (Contexto.espacio, C1) |
| `Prevision` ✱ | componente | general | S3.Interpretar · en  | 103 | D29 | ida/s3/interpretar/prevision.py; solo se monta con Perfil.proactiva_s3, apagado en todos los mundos, que exige Perfil.probar_hipotesis. Dueño de la sección «efectos» de la Memoria (ida/s3/interpretar/efectos.py), que se hereda con cada contexto topado a 3. Deja la pieza Plan en ef, sin coste de atención; los caminos los da el cuerpo (Cuerpo.terreno) |

## S3 · Reaccionar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Intencion` | componente | general | ✓ |  | previo |  |
| `Impulso` | componente | general | ✓ |  | previo |  |
| `Feedback` | componente | general | ✓ |  | previo |  |
| `Estrategia` | componente | general | ✓ |  | previo |  |
| `Prudencia` | componente | mundo: archivos | ✓ |  | previo |  |
| `EvitarLoPeligroso` | estrategia | general | ✓ |  | previo |  |
| `ComerLoNutritivo` | estrategia | general | ✓ |  | previo |  |
| `CogerLoUtil` | estrategia | general | ✓ |  | previo |  |
| `Estudio` | estrategia | general | ✓ |  | previo |  |
| `PerseguirMetas` | estrategia | general | ✓ |  | previo | General; resuelto en A6b: la búsqueda de material en el mapa es geometría de cuadrícula (ida/cuerpos/cuadricula/mapa.py) y la ofrece el cuerpo (Contexto.cuerpo); sin cuerpo no la hay |
| `BuscarEnOtraCarpeta` | estrategia | mundo: archivos | ✓ |  | previo |  |
| `ValorPlan` | componente | general | S3.Reaccionar · en  | V2 | D23 | ida/s3/reaccionar/valor_plan.py: con el núcleo v2, una pieza ValorActo con 0 en todos los actos. Con Perfil.proactiva_s3 (D29), apagado en todos los mundos, da a su primer acto el valor del plan de Prevision (pieza Plan) |

## S3 · Actuar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Accion` | componente | general | ✓ |  | previo |  |
| `Hipotesis` | componente | general | S3.Actuar · en  | 90 | D25 | ida/s3/actuar/hipotesis.py; solo se monta con Perfil.probar_hipotesis, apagado en todos los mundos, junto con el Repertorio del cuerpo y ValorActos en el núcleo actual. Con Perfil.proactiva_s3 (D29), también apagado, si sale el primer acto del plan de Prevision lo dirige a la cosa del plan |

## 7 · Core · Actuar

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Tribunal` | componente | general | ✓ |  | previo |  |
| `Actuador` | componente | general | ✓ |  | previo | Ejecuta primitivas del mundo (A5, D9) |
| `ModeloDirecto` ✱ | componente | cuerpo: cuadricula | ✓ |  | D10 | ida/cuerpos/cuadricula/core/actuar/modelo_directo.py: qué hace cada acción con el cuerpo (salió de _aprender_mapa); escribe en la sección «cuadricula» de la Memoria, del cuerpo (D7, A7b). Aprende en la fase «cuerpo» (D6, C4) |
| `TribunalV2` | componente | general | CORE.Actuar · en  | V2 | D23 | ida/core/actuar/tribunal_v2.py: con el núcleo v2 sustituye al Tribunal; suma las valoraciones de S1, S2 y S3 con el mismo peso y elige con probabilidad proporcional a exp(suma / 0,03); deja las tres valoraciones de cada acto en onda.notas |

## Bibliotecas de los cuerpos

| Componente | Tipo | Clase | Hoy | Paso | Decisión | Nota |
|---|---|---|---|---|---|---|
| `Geometria` | biblioteca | cuerpo: cuadricula | ✓ |  | D10 | ida/cuerpos/cuadricula/geometria.py: posición (pos_de, convención <nombre>_x_y), vecinos (DIRECCIONES), distancia, desplazamiento y radio de prueba, entorno, búsqueda en anchura. Cuadricula la ofrece al código general por la interfaz espacial de Cuerpo (C1) |
| `BuscadorPosturas` | biblioteca | cuerpo: cuadricula | ✓ |  | D10 | ida/cuerpos/cuadricula/buscador.py: qué secuencia de MOVER deja en A mirando a C |
| `Motor` | biblioteca | cuerpo: cuadricula | ✓ |  | D9 | ida/cuerpos/cuadricula/motor.py: intención → primitivas, con sinergias (máx. 2 en la fase A; 3 en MiniGrid); juzga el éxito; cuenta las primitivas ejecutadas (copia eferente). Locomoción, parámetro del cuerpo (G1): directa (Crafter) o por giro (MiniGrid: girar y avanzar, con los nombres de primitivas que declara el mundo) |
| `Odometria` | biblioteca | cuerpo: cuadricula | ✓ |  | D10 | ida/cuerpos/cuadricula/odometria.py (G2): integración de trayectoria en un marco propio (origen donde nació, ejes de la brújula) con cada avance que tuvo éxito; pasa lo visto en relativo a ese marco y corrige la deriva con lo visto (RADIO_CORRECCION 1, UMBRAL_DERIVA 0,5, MIN_REFERENCIAS 8). La usa el adaptador de cada mundo al construir la observación |

✱ Tiene plasticidad: aprende en el paso 4 del latido (D6).
