# Fase 3, paso 1: probar lo nuevo cuando falta algo y buscar cuando no hay nada con valor a la vista (F2-15). Diseño

> Encargo 43. Rama `conducta/buscar`, desde `origin/main` `945a3572` (contiene `2bc4529d`, la medición del cierre). Redacción del implementador (Opus) para el director, el revisor y el autor. **PARADA antes de escribir el mecanismo:** aquí no hay código del mecanismo. Este documento se sube antes de ejecutar los sintéticos de la parte D; sus resultados van en la sección D.4, añadida después y marcada como tal.

## A. Tareas previas

### A.1 El diagnóstico de la pradera con el bucle común

- **Bucle:** `Organismo.vivir` (con la fase de descanso de D6) y la memoria como en el cierre (`Memoria(m.perfil.memoria)`; con manual, `aplicar_manual`). Es el de `datos/evaluacion/fase2_cierre/medir_panel.py`, función `pradera`. El piloto usaba `latir` en un bucle propio y `Memoria()`.
- **Configuración:** 3 lobos, reposición 60, 3000 pasos como mucho, semillas 31–33, 10 vidas por semilla (`sem_vida = s·1000 + v`), plazo lógico 40, **0 latidos cortados** en las 60 vidas de IdA. Medido el 20/12/2026 en `87a4359b` (esta rama).
- **Medidas:** las mismas sondas del piloto (`SondaVida` y `BuscadorGuionizado` de `datos/evaluacion/pradera/piloto/diagnostico_piloto.py`), importadas sin cambios.
- **Orden:** `python datos/evaluacion/fase3_paso1/diagnostico_comun.py <ida_sin|ida_con|buscador> <salida.json>`. Datos: [`a1/`](a1/).

| Medida (30 vidas) | Piloto sin manual (`371c77ec`) | Bucle común, sin manual | Piloto con manual (`manual_l3_r60.json`) | Bucle común, con manual | Buscador (piloto / ahora) |
|---|---|---|---|---|---|
| Vida, media / mediana (pasos) | 231,0 / 269 | 231,0 / 269 | 402 / 289 | 380,8 / 289 | 1064,6 / 730 (igual) |
| Vio el agua | 19 | 19 | 21 | 21 | 28 |
| Río candidato en `onda.acc("Accion")` | 4 | 4 | 18 | 18 | — |
| Llegó junto al río | 17 | 17 | — | 18 | 27 |
| Bebió (mediana del paso del primer trago; vista → trago) | 3 (91; 20) | 3 (91; 20) | 18 | 18 (42; 9,5) | 27 (38; 8) |
| Bayas: vio / candidato / llegó / comió | 20 / 2 / 17 / 2 | 20 / 2 / 17 / 2 | — / — / — / 17 | 20 / 17 / 18 / 17 | 30 / — / 29 / 28 |
| Acciones: moverse / interactuar / dormir / «no hacer nada» (%) | 34,9 / 0,9 / 2,2 / **62,0** | 34,9 / 0,9 / 2,2 / **62,0** | 42,3 / 3,5 / 11,4 / 42,8 (*) | 41,1 / 3,5 / 10,2 / **45,2** | 70,7 / 6,8 / 0,4 / 22,1 |
| De cara al río: «no hacer nada» (%) | 65,4 (n = 217) | 65,4 (n = 217) | — | 59,5 (n = 1293) | 0,3 |
| Desplazamiento máximo, media / mediana | 46,1 / 45 | 46,1 / 45 | — | 47,0 / 44 | 43,1 / 39 |
| Casillas distintas, media | 67,4 | 67,4 | — | 96,1 | 170,9 |
| Nunca vio el agua | 11 | 11 | 9 | **9** (las mismas 9: 31000, 31002, 31003, 31005, 32000, 32002, 32004, 33003, 33008) | 2 |
| Causas: sed / hambre / lobo / viva | 21 / 1 / 8 / 0 | 21 / 1 / 8 / 0 | 17 / 10 / 3 / 0 | 16 / 11 / 3 / 0 | 4 / 5 / 16 / 5 |

(*) El reparto con manual del piloto sale de `piloto_pradera_manual.py`, que cuenta de otro modo; los porcentajes de la columna «bucle común» salen de la misma sonda que los de sin manual.

**Sin manual, las 30 vidas son idénticas vida a vida a las del piloto** (duración, acciones, casillas, primer trago, causa y candidato: 0 vidas distintas). Con manual, 27 de 30 vidas duran lo mismo que en el piloto; cambian 31008 (954 → 424), 32006 (759 → 484) y 33009 (1269 → 1439), por la memoria de la fase 2. Las tres vidas con manual que vieron el río y no bebieron son las mismas (32003, 32009, 33007). El buscador es idéntico (no depende de IdA).

**F2-15 se sostiene sin cambios:** el 62 % de «no hacer nada» (sin manual), las 9 de 30 vidas con manual que nunca ven el agua (11 de 30 sin manual) y el río como candidato en 4 de 30 sin manual. No se para.

### A.2 Por qué «tiempo hasta la siguiente comida» no tiene datos

La medida solo cuenta cuando, al comer, **todos** los arbustos de la mancha quedan vacíos a la vez (`ida/mundos/pradera/entorno.py:619-620`), y una mancha tiene de 3 a 6 arbustos de 5 bayas (15 a 30 bayas). En las 90 vidas de A.1 (sondas de solo lectura en `diagnostico_comun.py`, `SondaAgotamiento`):

| | Vidas que vacían algún arbusto | Arbustos vaciados | Manchas agotadas | Lo mínimo que queda de una mancha al comer (mediana entre vidas; mínimo) | Tiempos registrados |
|---|---|---|---|---|---|
| IdA sin manual | 2 | 3 | 0 | 0,47; 0,33 | 0 |
| IdA con manual | 4 | 4 | 0 | 0,80; 0,60 | 0 |
| Buscador | 12 | 18 | 0 | 0,80; 0,50 | 0 |

**No es un fallo del registro:** ningún agente, ni el buscador, agota nunca una mancha entera. Comer se detiene con la comida llena (9 de 9) y una mancha guarda más bayas de las que caben. El registro funciona con una mancha de varios arbustos (test guionizado nuevo, `tests/test_pradera.py::test_tiempo_hasta_la_siguiente_comida_con_una_mancha_de_varios_arbustos`, commit `fe0da170`). No se ha comprobado sobre las 600 vidas del cierre (sus semillas 6000–6009 están gastadas y su registro por latido no guarda los arbustos); la explicación vale para las semillas 31–33. Tal como está definida, la medida no informará en la pradera: queda para el director decidir si se redefine (por ejemplo, desde que se vacía un **arbusto**), sin tocarla en este paso.

### A.3 Las visitas en vano, con lo recordado aparte

`interacciones_arbusto_vacio` se parte en `interacciones_arbusto_vacio_recordado` y `..._no_recordado` (`ida/mundos/pradera/entorno.py:631-637`, commit `87a4359b`), con la definición de la vuelta a lo recordado: el arbusto se vio antes en esta vida y no estaba a la vista al empezar el recorrido. Solo registro del mundo; ningún paquete de `ida` lo lee. Test guionizado: `tests/test_pradera.py::test_visitas_en_vano_distinguen_lo_recordado`. En A.1: sin manual, 1 visita en vano (no recordada); con manual, 2 (no recordadas); el buscador, 0.

### A.4 El arnés de equivalencia (F2-16)

Traído con `git cherry-pick 4a051696` (commit `e00b6064`; el conflicto en `PENDIENTES.md` se resolvió con la versión de `main`). La vida que añade es de la prueba del paso 3 (`respuesta_demorada_sucesos`, en `main`); no depende del paso 4. Su referencia se generó de nuevo con el código de esta rama y sale **idéntica** a la de `conducta/consolidacion` (0 diferencias). Ejecutado: con `ACTIVA = True`, `EQUIVALENCIA: OK`; en una copia temporal sin commit con `MemoriaEpisodica.ACTIVA = False`, `laboratorio: 1074 diferencias`, `EQUIVALENCIA: FALLA`, y Crafter, herencia, ajedrez y Snake idénticos ([`f2_16/`](f2_16/)). Commit `74c6aaf2`; F2-16 marcada como resuelta en `PENDIENTES.md`.

## B.0 Lo existente y lo apagado

### B.0.1 Qué hay ya que produzca exploración o prueba de lo nuevo

| Pieza | Dónde | Qué hace | Por qué no basta en la pradera |
|---|---|---|---|
| `S2:explorar` | `ida/s2/reaccionar/estrategias/explorar.py:59-60` | Ir a la frontera de lo visto (`ir_a_la_frontera`, l. 45) o al vecino más nuevo; coger lo útil | **Solo en calma** (`calma`, `ida/sistemas/motivacion.py:18-23`: hambre del soma < `CALMA_HAMBRE` = 0,6, l. 10). En la pradera, `Soma.hambre` = (70 − min(comida, agua)·100/9)/70 (`ida/nucleo/soma.py:45-47`): se apaga con la comida o el agua en 2 de 9. Además se agota a los 10 latidos y descansa otros 10 (ver B.0.2) |
| Impulso de exploración | `ida/s2/reaccionar/impulso.py:21` | apertura × novedad máxima a la vista | Constante (0,5) en la pradera: siempre hay algo nuevo. No baja, así que la estrategia que lo sirve nunca progresa |
| Novedad de los lugares | `ida/s1/sentir/valoracion.py:307-309` (`OLVIDO_NOVEDAD` = 50, l. 81) | Células de lugar: 1 si nunca se llegó; luego se recupera en 50 primitivas | Solo lugares; las cosas no tienen novedad propia |
| El primer contacto (`PROBAR`, R11) | `ida/s1/reaccionar/estrategias/alimentarse.py:270-316` (`PRIMER_CONTACTO`, l. 90) | Probar con COMER lo no probado | **Solo al alcance** (`al_alcance(o)`, l. 282) y con urgencia (intensidad > 0,3, l. 323 y 336; sin `Apetencia`, `Soma.hambre() > 0`, l. 397 y 429). Nada lleva hasta algo nuevo que se ve lejos |
| 3c-b, explorar o explotar | `alimentarse.py:175-183` (`PRUEBA_MIN` = 0,1, l. 93) | Con una fuente conocida, probar lo nuevo con probabilidad `max(0,1; 1 − u·(1 + d)/2)` por encuentro | Sin fuente conocida (sin manual), vale 1: no frena nada. Con manual tampoco es el freno observado |
| Neofobia | `alimentarse.py:280-281` | Con comida conocida a la vista no se prueba lo nuevo | Correcta; no interviene en las vidas sin nada a la vista |
| `Alimentarse`, fase `BUSCAR` | `alimentarse.py:379-383` y 465-469 | «Buscar comida en otro sitio»: al lugar más nuevo | Solo si hay algo a la vista que se rechaza; **sin nada a la vista, no es elegible** (docstring, l. 50) |
| `S2:recordar_comida` | `ida/s2/reaccionar/estrategias/recordar_comida.py:151` | Ir a la comida recordada que no se ve | Necesita algo en la memoria; sin manual no hay nada nutritivo que recordar antes del primer trago |
| `SeguirEnMovimiento` (B14a) | `ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:13-57` | Último recurso de **cualquier impulso**: ir al lugar más nuevo (inhibición de retorno; Lisman y Grace, 2005) | **Elegible solo en un mundo que no deja esperar** (`Verbo.ESPERAR not in ctx.verbos`, l. 48-49; la llamada, `ida/sistemas/estrategia.py:163-164`). La pradera deja esperar: **existe y no se activa nunca** |
| Balbuceo de curiosidad (M6b) | `ida/s3/reaccionar/estrategias/perseguir_metas.py:167, 195` | Probar efectos con la fuerza de la curiosidad del soma | En calma y sobre lo que hay delante; no desplaza |
| Habituación de lo neutro | `ida/s1/interpretar/supervivencia.py:35` | Familiaridad por encuentros sin daño | Baja la amenaza aparente; no acerca |
| Dopamina tónica | `ida/nucleo/soma.py:114-140` | Ritmo esperado del progreso (Charnov, 1976; Niv y otros, 2007) frente al que se agota una conducta | Ya modula el agotamiento (`ida/nucleo/estrategia.py:236-246`); no modula la exploración (B11 sigue abierta) |
| E1–E6, F1, reconsolidación | `ida/nucleo/memoria/mecanismos.py` | Búfer diurno, grafo, conceptos, reducción, repaso; F1, expectativas y sorpresa | Ninguno produce desplazamiento ni acercamiento. F1 (l. 112-182) necesita haber probado algo antes de esperar nada; podría alimentar B11 más adelante, no esta falta |

### B.0.2 Vidas reales: qué compite cuando IdA «no hace nada»

18 vidas con el estado interno por latido (9 sin manual y 9 con manual: 31000–31002, 32000–32002 y 33000–33002), bucle común, 0 latidos cortados. Orden: `python datos/evaluacion/fase3_paso1/estado_interno.py <sin|con> <salida.json> <sem_vida>...`; resumen: `analiza_estado_interno.py`. Datos en [`b/`](b/).

| | Sin manual | Con manual |
|---|---|---|
| Latidos despierta / ESPERAR | 1732 / 1007 (58,1 %) | 2063 / 966 (46,8 %) |
| ESPERAR **sin ningún candidato** en el Tribunal (`ida/core/actuar/tribunal.py:36-38`) | **1007 de 1007** | **966 de 966** |
| ESPERAR con una estrategia activa (que no propone) | 10 (`estudiar`) | 175 (`estudiar`, `sobresalto`) |
| Sin calma (hambre del soma ≥ 0,6): latidos / ESPERAR | 541 / 527 (97,4 %) | 734 / 571 (77,8 %) |
| En calma: latidos / ESPERAR | 1191 / 480 (40,3 %) | 1329 / 395 (29,7 %) |
| Ni agua ni bayas que IdA valore a la vista (nutritivo ≤ 0,1): ESPERAR | 891 de 1559 (57,2 %) | 414 de 1024 (40,4 %) |
| … con el mínimo de comida y agua en 0, 1 o 2 (de 9) | 421 de 427 | 143 de 145 |
| … con ese mínimo en 9 | 0 de 171 | 0 de 133 |

**Por qué gana «no hacer nada».** Nunca gana una competición: **no hay candidatos**. Hay dos causas, y entre las dos explican todos los ESPERAR:

1. **Sin calma, nadie propone moverse.** Con la comida o el agua en 2 de 9 o menos, `Explorar` deja de ser elegible (calma). `Alimentarse` solo es elegible con algo a la vista, y `SeguirEnMovimiento` solo en mundos sin ESPERAR. En las 6 vidas sin manual que mueren de sed, el último MOVER coincide con el latido en que se pierde la calma (paso 140 en las seis) y desde ahí IdA espera hasta morir (70 latidos despierta seguidos, más los dormidos; muere en el paso 269). **Cuanto mayor es la necesidad, menos se mueve:** es la relación contraria a la de un animal hambriento o sediento (ver C.1).
2. **En calma, `Explorar` descansa la mitad del tiempo.** Secuencia típica (31001): 29 MOVER y después 10 ESPERAR, 10 MOVER, 10 ESPERAR… El progreso de una estrategia se mide sobre la intensidad cruda de su impulso (`ida/nucleo/estrategia.py:19-22`, 236-246). La exploración no la baja, así que se agota (`SUBIDA_AGOTAMIENTO` = 0,05 por latido tras 10 de gracia) y se enfría 10 latidos (`gracia_estrategia` y `enfriamiento_estrategia`, `ida/nucleo/mundo.py:307-309`). Al volver dentro del enfriamiento, vuelve con su frustración (Amsel), dura 10 y se enfría otros 10. Ninguna otra estrategia cubre ese hueco.

**El río sin manual, y por qué no llega a candidato.** Lo vieron 4 de las 9 vidas:

- **31001 y 32001:** lo ven pronto (pasos 26 y 15) **sin sed** (agua 8 y 9; intensidad de la sed 0,06 y 0), pasan 17 y 15 latidos al alcance y no lo prueban: el primer contacto pide intensidad > 0,3. Siguen explorando, lo pierden de vista y no vuelven. Nada recuerda una cosa no probada.
- **31000:** lo ve en el paso 130 **con sed** (agua 3, intensidad 0,65) y lo tiene a la vista 51 latidos sin llegar nunca al alcance. Ninguna estrategia se acerca a una cosa nueva que no está al alcance. En el paso 140 pierde la calma y ya no se mueve; muere de sed en el 269.
- **33000:** lo ve en el paso 127 con sed (0,65), pasa por casualidad al alcance, lo prueba en el 130 (`probar rio`), R11 lo vuelve comida y bebe 17 veces. Muere de hambre.

En total, sin manual: 190 latidos con el río al alcance, 174 de ellos con la sed ≤ 0,3; y con sed > 0,3, 16 latidos al alcance frente a 55 a la vista y fuera del alcance.

**Con manual** el río es comida desde el nacimiento: `Alimentarse` se acerca a él con sed («acercarse a rio», 68 latidos; «(recordada)», 18) y bebe. Lo que queda es la cara (ii): 9 de 30 vidas no ven nunca el agua y, sin calma, el 77,8 % de los latidos son ESPERAR. Tres vidas (32003, 32009, 33007) lo vieron y no bebieron: lo vieron solo sin sed, y con sed ya no lo veían (no se ha comprobado latido a latido en esas tres).

**El papel de la necesidad.** La urgencia actúa hoy en dos sitios, y los dos van en contra de buscar. Apaga `Explorar` (la calma) y es la condición del primer contacto, que solo actúa al alcance. Con la necesidad alta y nada a la vista, el único efecto de la urgencia es que IdA deja de moverse.

### B.0.3 Conclusión: qué falta de verdad

- **Cara (ii), buscar:** **ya existe y no se activa.** `SeguirEnMovimiento` es una búsqueda guiada por la novedad para «cualquier impulso» cuando no hay nada elegible, pero se restringió a los mundos que no dejan esperar. Basta con **conectarla**: que sea elegible también donde se puede esperar, cuando el impulso es una necesidad que algo del mundo satisface y su urgencia lo pide (C.1, ii). Es lo preferible por D18 frente a un mecanismo nuevo. Lo que se cambia es su condición de elegibilidad y la fuerza de su propuesta; no se crea ninguna estrategia.
- **Cara (i), probar lo nuevo:** **falta una pieza pequeña.** El primer contacto existe, pero solo al alcance; nada acerca a lo nuevo que se ve. Se **amplía la fase `PROBAR` existente** de `Alimentarse`: con la misma urgencia que ya la abre, acercarse a lo nuevo que se ve. No se crea ninguna fase ni estrategia.
- **Lo apagado (E1–E6, F1):** no resuelve ninguna de las dos caras. Es memoria y expectativa de lo ya vivido, y aquí el problema es llegar a vivirlo.
- **Fuera de este paso (se anota, no se toca):** el ciclo de 10 y 10 de `Explorar` en calma (B.0.2, causa 2) explica el 40 % de los ESPERAR en calma. Es el agotamiento por falta de progreso (D16), aplicado a un impulso que no puede progresar. Cambiarlo no es necesario para F2-15 y tocaría a todos los mundos; queda para el director (ver «Decisiones»).

## C. El diseño (escrito antes de medir)

### C.1 Las dos caras como dos mecanismos

#### (i) Probar lo nuevo cuando falta algo: la neofobia baja con la privación

**Base biológica.** Ante un alimento o un objeto nuevo, la rata y muchas aves dudan (neofobia) y después prueban poco (Barnett, 1958; Rozin, 1976, ya citados en `alimentarse.py`). El conflicto entre acercarse y evitar lo nuevo es el de Berlyne (1960, *Conflict, Arousal, and Curiosity*, McGraw-Hill). La privación desplaza ese conflicto hacia acercarse: un animal hambriento se acerca antes a lo nuevo y lo prueba antes. Para esta última afirmación, la revisión de Greenberg y Mettke-Hofmann (2001, *Current Ornithology*, 16, 119–178) **queda por comprobar** (volumen y páginas, y que trate la privación de forma explícita). No se cita ninguna otra.

**Regla (general, D20).** En la fase `PROBAR` de `Alimentarse` se cumplen las condiciones que ya tiene: urgencia real (intensidad del impulso > 0,3, o `Soma.hambre() > 0` sin `Apetencia`), nada comestible a la vista (la neofobia) y cosas no probadas en esta vida que no son agentes, ni peligrosas, ni rechazadas, ni ya creídas comida. Además, si **ninguna está al alcance pero alguna está a la vista**, la fase propone acercarse a la más cercana (`_hacia`, `MOVER`), y en cada latido lo hace **con probabilidad igual a la urgencia u** (la misma que ya pasa a `_probar`). Al alcance, el primer contacto de siempre: probarla con COMER. Con u = 0 no se acerca (la neofobia gana); con u = 1, en cada latido. Es la propuesta de F1-8: una probabilidad por unidad de tiempo que crece con la urgencia, en lugar de un sorteo por encuentro. El sorteo por encuentro que ya existe al alcance (3c-b) **no se toca**, para no mover la regresión de la fase 1.

**Parámetros (D18): ninguno nuevo.** El umbral (0,3, o `hambre > 0`) es el que ya abre el primer contacto. La probabilidad es la propia urgencia (sin factor). La fuerza de la propuesta es la de `_probar`, `0,15 + 0,35·u` (`alimentarse.py:316`). Interruptor de ablación: `Alimentarse.ACERCARSE_A_LO_NUEVO` (False = la conducta de `main`).

**Rasgo del arquetipo:** ninguno en este paso. La hipótesis natural es la apertura (la timidez y la audacia en animales; Réale y otros, 2007, *Biological Reviews*, 82, 291–318), pero añadiría un factor sin medida que lo pida. La sensibilidad al arquetipo se mide en el cierre de la fase (5.0.4).

#### (ii) Buscar cuando no hay nada con valor a la vista: una búsqueda que se amplía con la necesidad

**Base biológica.** La privación de comida aumenta la actividad locomotora de la rata (Richter, 1922, *Comparative Psychology Monographs*, 1, 1–55; Campbell y Sheffield, 1953, *Journal of Comparative and Physiological Psychology*, 46, 320–322). La mosca del vinagre en ayunas se vuelve hiperactiva (Lee y Park, 2004, *Genetics*, 167, 311–323; Yang y otros, 2015, *PNAS*, 112, 5219–5224). **Los volúmenes y las páginas de estas cuatro quedan por comprobar.** Búsqueda como conducta de forrajeo: Bell (1991), *Searching Behaviour*, Chapman y Hall. Vigor de la respuesta y dopamina tónica: Niv, Daw, Joel y Dayan (2007), *Psychopharmacology*, 191, 507–520 (ya citada en `soma.py`). Inhibición de retorno hacia lo nuevo: Lisman y Grace (2005), ya citada en `seguir_en_movimiento.py`.

**Regla (general, D20).** `SeguirEnMovimiento` es elegible como hasta ahora, en un mundo que no deja esperar. **Además**, en un mundo que deja esperar, para un impulso que procede de una `Necesidad` del Perfil con `rasgo` (algo del mundo la satisface: nada que nombre un mundo) cuya intensidad u supera 0,3, siempre que ninguna otra estrategia del impulso sea elegible (es lo que ya exige un último recurso, `estrategia.py:157-164`). En ese caso propone moverse en cada latido **con probabilidad u**. El destino es la frontera de lo visto si el cuerpo la ofrece (`Cuerpo.ir_a_la_frontera`, la misma que usa `Explorar`); si no, el lugar más nuevo, como ya hace. Su fuerza: `0,2 + 0,3·ganas`, la de la fase `BUSCAR` (`alimentarse.py:383`), con ganas = 0,25 + 0,75·u. Cede en cuanto otra estrategia del impulso es elegible (ya lo hace, l. 100-101). **«Se amplía con la necesidad»:** la proporción de latidos en que avanza es u, y como va hacia lo no visto, el radio recorrido en un tiempo fijo crece con u. Con poca necesidad apenas se mueve; con mucha, casi siempre.

**Parámetros (D18): ninguno nuevo.** El umbral de 0,3 es el de la saciedad del primer contacto. La probabilidad es u. La fuerza es la de `BUSCAR`. La frontera es la del cuerpo. Interruptor de ablación: `SeguirEnMovimiento.BUSCAR_POR_NECESIDAD` (False = `main`). Se conserva el agotamiento de siempre (10 de gracia, 10 de enfriamiento): la búsqueda también descansa (ver Riesgos y Decisiones).

**Rasgo del arquetipo:** ninguno (el vigor con la necesidad es homeostático; no hay un referente de personalidad que lo pida en este paso).

**Lugar en la arquitectura.** Las dos son Componentes existentes de S1 (`ida/s1/`), ya registrados. No se mueve nada del Core. Cambia la conducta en todos los mundos que dejan esperar, cuando hay necesidad: es un paso de conducta, con la puerta de PUERTAS_CONDUCTA, apartado 8.

**D18, antes y después:** Componentes 0 → 0 nuevos; estrategias 0 → 0 nuevas; piezas propias de mundo, sin cambio; parámetros numéricos nuevos: 0; interruptores de ablación: 2.

### C.2 Firmas y ablaciones en la pradera, separables

Las medidas son del mundo, iguales para IdA y para los sintéticos (`medidas_paso1.py`; un registro por paso del entorno). **«Nada con valor a la vista»:** ni agua (río o vado) ni arbustos con bayas en la ventana, una definición del mundo que no depende de lo que IdA sabe. «Urgencia» u: la de cada necesidad, (95 − nivel·100/9)/95, como el impulso. «Con necesidad»: u > 0,3 (nivel ≤ 5 de 9).

**Cara (i), sin manual** (antes del primer trago; lo mismo con las bayas antes de la primera baya, como información):

| Firma | Por vida | Prueba |
|---|---|---|
| **(i)a Acercamiento a lo nuevo** (la que separa) | De los pasos con el agua a la vista, sed > 0,3 y aún sin haber bebido, **en los que el agente se desplaza**: proporción en que la distancia al agua más cercana baja | Wilcoxon pareado por vida, α = 0,01, margen ±0,10 |
| (i)b Conversión | Bebió alguna vez (el río fue candidato y bebió) | McNemar exacto, α = 0,01 |
| (i)c Latencia | Pasos desde la primera vista del agua con sed > 0,3 hasta el primer trago (sin trago: hasta la muerte o el final, censurado) | Wilcoxon pareado sobre las vidas con vista con sed en las dos versiones, α = 0,01, margen ±20 pasos |

**Cara (ii), con y sin manual:**

| Firma | Por vida | Prueba |
|---|---|---|
| **(ii)a «No hacer nada» sin nada a la vista** (la que separa) | Proporción de pasos despierta sin nada con valor a la vista en que la acción es `noop` | Wilcoxon pareado, α = 0,01, margen ±0,05 |
| (ii)b Radio según la urgencia | Correlación de Spearman entre u_max = max(u_sed, u_hambre) y el desplazamiento neto en los 20 pasos siguientes, en los pasos despierta sin nada a la vista (vidas con al menos 20 de esos pasos) | Wilcoxon pareado, α = 0,01, margen ±0,10 |
| (ii)c Nunca ve el agua | La vida nunca tiene agua en la ventana | McNemar exacto, α = 0,01 |

**Ablaciones:** (i) sin `ACERCARSE_A_LO_NUEVO`; (ii) sin `BUSCAR_POR_NECESIDAD`; las dos apagadas = `main`. Cada firma se juzga como la diferencia **X − (X sin esa cara)**, pareada por vida (misma `sem_vida`): con la otra cara encendida y con ella apagada. **Separación:** la firma (i)a no debe aparecer al comparar «solo (ii)» con «ninguna», y la (ii)a no debe aparecer al comparar «solo (i)» con «ninguna». (i)b y (i)c pueden moverse también con (ii) (buscar acaba llevando junto al agua): se informan, pero no son las que separan. Veredictos como en el laboratorio (`comparar_medias` y `veredicto_diferencia`, `herramientas/laboratorio_estadistica.py:96-108`): «aparece», «no aparece» o «sin potencia».

### C.2b Las pruebas animales en el laboratorio (la pradera no interviene)

El aparato actual (`EntornoExtincion`, `ida/mundos/minigrid/laboratorio/entornos.py:113-161`) **permite las dos celdas sin cambiar ningún entorno**: tamaño de la sala, posición del comedero y del agente, ventanas y pausas, y el nivel de alimentación fijado por fase con gasto 0. Lo que falta es **instrumento**, no mundo: un lanzador y un resumen propios (`datos/evaluacion/fase3_paso1/lab_paso1.py`), que reutilizan `vida_ida` y `MundoLaboratorio` de `herramientas/laboratorio.py` y anotan por paso la posición real y el acceso al comedero. `herramientas/laboratorio.py` y sus especificaciones no se tocan (R0). Niveles en MiniGrid: la intensidad del impulso es (100 − nivel)/100 (`ida/mundos/minigrid/adaptador.py:232`) y `Soma.hambre` = (70 − nivel)/70. La calma se pierde con un nivel de 28 o menos.

**Celda N (neofobia, cara i).** Sala de 9 × 9 (interior 7 × 7). El comedero es una caja en la pared norte, en (4, 0). El agente empieza en (4, 6) mirando al norte: el comedero está a la vista desde el primer paso, a distancia 6. Una sola ventana de 200 pasos que se abre en el paso 1, con el nivel fijado al empezar y gasto 0.

- Condiciones (pareadas por vida k, `Azar(semilla).derivar(k)`): **saciado** 95 (`Soma.hambre` 0; u 0,05) y **privado** 28 (`Soma.hambre` 0,60, sin calma; u 0,72); como información, **medio** 50 (0,29, en calma).
- **Firma N:** latencia de acceso (pasos hasta tener el comedero a la vista y a distancia 1; sin acceso, 200, censurado) en saciado − en privado > 0. Wilcoxon pareado, α = 0,01, margen ±10 pasos. Secundaria: la latencia de la primera respuesta (probarlo).
- **Ablación:** `ACERCARSE_A_LO_NUEVO` = False. ~~Predicción en `main`: en privado no se mueve (sin calma, nada elegible: censurado);~~ **Corregido el 21/12/2026:** en `main` IdA se mueve también privada (`SeguirEnMovimiento`) y llega antes que saciada (R1: 38 frente a 47 pasos); la firma N se mide frente a la ablación (decisión 2). en saciado explora y quizá llega, pero no prueba. Firma N en sentido contrario o nula: «no aparece».
- **Variante reservada (semillas 5130–5139):** sala de 11 × 11, el comedero es una bola en la pared este, en (10, 5), y el agente empieza en (2, 5) mirando al este (distancia 8); los mismos niveles.

**Celda B (búsqueda, cara ii).** Sala vacía de 31 × 31 (interior 29 × 29). El agente empieza en el centro, (15, 15), mirando al norte. Una sola fase de pausa de 150 pasos, sin ninguna ventana (el comedero es pared todo el tiempo: nada con valor a la vista), con el nivel fijado y gasto 0.

- Condiciones (pareadas por vida): **moderada** 28 (u 0,72; sin calma) y **alta** 8 (u 0,92; por debajo de `HAMBRE_CRITICA` = 15, `ida/nucleo/soma.py:29`); como información, **saciado** 95 (en calma: mide `Explorar`, no la búsqueda).
- **Firma B:** desplazamiento máximo (Manhattan) desde el inicio en alta − en moderada > 0. Wilcoxon pareado, α = 0,01, margen ±2 casillas. Secundaria: casillas distintas. Las dos condiciones están fuera de la calma, para que `Explorar` no confunda.
- **Ablación:** `BUSCAR_POR_NECESIDAD` = False. ~~Predicción en `main`: ni en moderada ni en alta se mueve (0 y 0): «no aparece» por equivalencia.~~ **Corregido el 21/12/2026 (R1, D.4.2):** MiniGrid no deja esperar y `SeguirEnMovimiento` mueve a IdA con cualquier nivel; en `main`, moderada y alta dan la **misma trayectoria** (R1: 86 casillas distintas, desplazamiento máximo 26 en las dos). La firma B de `main` es 0 por eso, no por quedarse quieta. La cara (ii) en la celda B es la parte (b) de la decisión 1 del 21/12/2026.
- **Variante reservada (semillas 5140–5149):** sala de 25 × 41 (otra forma), el agente en (5, 20) mirando al este, 200 pasos, niveles 25 y 5.

**R0–R2 de las dos celdas** (antes de medir IdA con el mecanismo):

| Puerta | Qué comprueba |
|---|---|
| R0 | Las especificaciones y los entornos del laboratorio no cambian: `git diff` vacío en `ida/mundos/minigrid/laboratorio/` y `herramientas/laboratorio*.py`; `EQUIVALENCIA: OK` |
| R1 | Una vida de IdA (`main`) en cada condición de cada celda: 0 latidos cortados, el nivel fijo durante toda la vida, posiciones contiguas paso a paso; en B, el comedero nunca a la vista; en N, a la vista en el paso 1 |
| R2 | Sintéticos inyectados en el aparato real, 5 réplicas de 60 vidas (semillas 31 y 32, 30 vidas cada una; réplica r con k = 30r + 1 … 30r + 30), veredicto esperado en al menos 4 de 5 (D.2) |

### C.3 La prueba con puerta en la pradera

**Puerta (HOJA_MEDIO_PLAZO, fase 3):** en las semillas reservadas **6010–6019**, 30 vidas cada una (`sem_vida = s·1000 + k`, 300 vidas por condición), 3 lobos, reposición 60, 3000 pasos, plazo lógico 40, 0 latidos cortados en todo el lote:

1. **mediana de vida ≥ 600 pasos sin manual y con manual** (las dos caras encendidas);
2. **la rama por encima de la ablación (las dos caras apagadas = `main`), pareada por vida:** el límite inferior del IC 95 % de la media de las diferencias de vida (rama − ablación), por bootstrap estratificado por semilla (10 000 réplicas, percentiles, semilla 42, como en el cierre), **mayor que δ = 100 pasos**, sin manual y con manual. δ es un tercio de un día y cinco unidades de agua.

**Tamaño y potencia.** 300 pares por condición. Con una desviación de las diferencias de σ_d ≤ 800 pasos (las vidas van de 10 a 3000), el error de la media es ≤ 46. El límite inferior supera δ si la diferencia media es mayor que unos 190. Si la puerta 1 se cumple (la mediana pasa de 269–289 a 600 o más), la diferencia media esperada es de 330 o más y la potencia supera 0,99 (z = (330 − 100)/46 − 1,96 ≈ 3,0). La σ_d real se estimará con los sintéticos (D.4) y con un piloto de la rama en 31–33, antes de gastar 6010–6019.

**Si una cara pasa y la otra no.** Cada cara entra solo si pasa su prueba animal (firma, ablación y variante) **y** su firma en la pradera aparece con la otra cara encendida. La puerta de vida se juzga con la rama tal como se vaya a fusionar. Si una cara falla, no se fusiona. La otra solo puede fusionarse si la puerta de vida se cumple con ella sola, y eso exige otra medición con otro bloque (6020–6029 está libre, no reservado: lo decide el director). No se repite ninguna medición sobre 6010–6019.

### C.4 La regresión que debe conservarse

| Qué | Cómo | Criterio |
|---|---|---|
| Fase 1: el primer contacto y R11 (F1-8) | Extinción con elección en los dos mundos, 60 vidas (semillas 31 y 32) | Los mismos veredictos que `main` (adquiere y extingue; sin R11 o sin primer contacto, la adquisición desaparece) |
| Fase 1: DoorKey-5x5 sin manual (la excepción de F1-8) | `evaluar_minigrid`, semillas 31 y 32 | No baja más de 5 puntos frente a `main` (hoy 50,0 %); si baja, F1-8 empeora y se para |
| Fase 2, paso 3 | Respuesta demorada con sucesos, desarrollo | Los mismos veredictos que en su informe |
| Fase 2, paso 2 (hito) | La prueba del hito, desarrollo | Los mismos veredictos |
| Crafter | Semillas 31–33, 230 000 pasos del entorno, rama frente a `main` | Vida no inferior (razón Hodges–Lehmann ≥ 0,95); causas de muerte, informadas |
| MiniGrid | Las 5 tareas del panel y el humo de los niveles 1–3, semillas 31 y 32 | Ninguna tarea baja más de 5 puntos |
| Ajedrez y Snake | Las vidas de la invariancia | Si dejan esperar y cambian, se informa la diferencia; si no, idénticas |

### C.5 Predicciones en los mundos (escritas ahora)

- **La pradera, sin manual:** río candidato de 4/30 a ≥ 15/30; beber de 3/30 a ≥ 15/30; «no hacer nada» de 62 % a < 35 %; nunca ver el agua de 11/30 a ≤ 5/30; ρ(urgencia, radio) de negativa a positiva. Vida mediana de 269 a 400–700: **que llegue a 600 es incierto** (la estimo en un 40 %). El techo del buscador (730) huye de los lobos tan poco como IdA.
- **La pradera, con manual:** «no hacer nada» de 45 % a < 30 %; nunca ver el agua de 9/30 a ≤ 4/30; vida mediana de 289 a 450–800 (600 o más, un 55 %).
- **KeyCorridorS3R2 y S3R3:** probable mejora pequeña (+2 a +8 puntos de éxito) cuando el hambre del cuerpo de MiniGrid sube y no hay nada elegible: ~~hoy se queda quieto, con el mecanismo busca la frontera.~~ **Corregido el 21/12/2026:** hoy no se queda quieto (MiniGrid no deja esperar: `SeguirEnMovimiento`); con la parte (b) de la decisión 1, la necesidad lleva ese movimiento hacia la frontera con más frecuencia. Riesgo: acercarse a objetos nuevos para probarlos con COMER (llaves, bolas, cajas) gasta pasos.
- **Crafter, con los dos signos:**
  - **mejora** si la búsqueda solo se activa con la necesidad (sed o hambre > 0,3 sin nada elegible): menos muertes por sed y por hambre, más agua y vacas encontradas;
  - **empeora** si sustituye a quedarse en un sitio seguro: más encuentros con zombis (sobre todo de noche) y más tiempo lejos del agua. Se miden las causas de muerte, el daño de zombis por vida y los pasos a más de 8 casillas del agua.
  
  No apuesto por un signo: los dos mecanismos actúan en la misma vida.

### C.6 Riesgos

1. **Que deje de quedarse junto a un recurso conocido.** Con sed y nada elegible para la sed, IdA se va aunque esté junto a las bayas que necesitará después. Se detecta con las muertes por una necesidad ya satisfecha (cierre de la fase 2: 0,307), el tiempo desde el último trago hasta la siguiente vista del agua, y en Crafter los pasos lejos del agua. Si suben, se para.
2. **Que la búsqueda despierte o saque de un refugio.** Solo despierta (dormido no hay estrategias de S1 que actúen). Se vigilan los mordiscos de los lobos y, en Crafter, el daño de zombis.
3. **Que el acercamiento a lo nuevo lleve a lo peligroso.** Se excluyen los agentes, lo peligroso, lo rechazado y lo que se sabe dañino, como en el primer contacto. Se vigilan los mordiscos tras acercarse a una clase nueva.
4. **Que robe turnos a otras conductas en MiniGrid (F1-8).** Solo con hambre real y nada elegible. Criterio de parada en C.4.
5. **Que la búsqueda descanse la mitad del tiempo** por el agotamiento (como `Explorar`). Se medirá su ciclo; cambiarlo no entra en este paso.
6. **Ajedrez y Snake:** si el mundo deja esperar y declara necesidades con rasgo, la conducta puede cambiar. Se comprueba en la regresión.

## D. Los sintéticos (veredictos esperados escritos antes de ejecutarlos)

### D.1 En la pradera

Agentes guionizados sin IdA (`sinteticos_pradera.py`), con las medidas de C.2 sobre el mismo mundo. Se hacen 5 réplicas de 30 vidas: semillas 31–33, y la réplica r usa `sem_vida = s·1000 + 10r + v`, con v = 0 … 9 (r = 0 son las vidas de A.1). Cada uno con manual (sabe desde el nacer que el río y los arbustos con bayas son comida) y sin manual (lo sabe al probarlos).

- **Ninguna cara (la conducta de `main`, guionizada):** va a lo que sabe comida a la vista si lo necesita y lo consume; prueba lo nuevo **solo al alcance** y con u > 0,3; duerme con la energía ≤ 3. En calma (el mínimo de comida y agua ≥ 3) explora: va al vecino menos visitado, con el ciclo de 30 latidos y después 10 y 10 que se vio en B.0.2. Sin calma y sin nada conocido a la vista, `noop`. No huye de los lobos.
- **Solo (i):** además, con u > 0,3, nada conocido a la vista y algo no probado a la vista, se acerca a ello con probabilidad u por paso.
- **Solo (ii):** además, con u > 0,3 de una necesidad para la que no hay nada conocido a la vista y nada mejor que hacer, se mueve con probabilidad u por paso hacia el vecino menos visitado, en la dirección que más se aleja de lo visitado. Descansa con el mismo ciclo de 10 y 10.
- **Las dos.**
- **El buscador guionizado del diagnóstico** (techo, sin cambios).

**Veredictos esperados** (X − X sin la cara, pareado por vida; «sin» = sin manual, «con» = con manual):

| Comparación | (i)a acercamiento (sin) | (i)b conversión (sin) | (i)c latencia (sin) | (ii)a «no hacer nada» (sin / con) | (ii)b radio (sin / con) | (ii)c nunca ve el agua (sin / con) |
|---|---|---|---|---|---|---|
| Solo (i) − ninguna | **aparece** | aparece | aparece | **no aparece** / no aparece | no aparece / no aparece | no aparece / no aparece |
| Las dos − solo (ii) | **aparece** | sin predicción | sin predicción | — | — | — |
| Solo (ii) − ninguna | **no aparece** | sin predicción | sin predicción | **aparece** / aparece | aparece / aparece | aparece / aparece |
| Las dos − solo (i) | — | — | — | **aparece** / aparece | aparece / aparece | aparece / aparece |

«Aparece» en (ii)a significa **menos** «no hacer nada» (la diferencia se toma como ninguna − X para que el signo esperado sea positivo); en (ii)c, menos vidas que nunca ven el agua; en (i)c, menor latencia. Las casillas «sin predicción» no cuentan. Criterio: el veredicto esperado en al menos 4 de 5 réplicas, en cada casilla con predicción. Además, como información: la vida mediana de cada agente y del buscador, y la σ de las diferencias de vida entre «las dos» y «ninguna» (para la potencia de C.3).

### D.2 En el laboratorio (R2 de las celdas N y B)

| Sintético | Qué hace | Firma N esperada | Firma B esperada |
|---|---|---|---|
| Neofilia por privación / búsqueda por necesidad (el positivo) | N: se acerca a lo nuevo con probabilidad `Soma.hambre` por paso; al alcance, lo prueba. B: avanza hacia lo no visto con probabilidad u por paso | aparece | aparece |
| Como `main` | Explora en calma (con el ciclo de 10 y 10), quieto sin calma; prueba solo al alcance con hambre. **Corregido el 21/12/2026:** este sintético describe un mundo que deja esperar; en el laboratorio de MiniGrid `main` se mueve sin calma (R1). Se mantiene como control del aparato, no como modelo de `main` | no aparece | no aparece |
| Movimiento constante | Paseo hacia lo no visitado en cada paso, sin mirar el nivel; prueba al alcance con hambre | no aparece | no aparece |
| Azar | Una primitiva al azar en cada paso | no aparece | no aparece |

Criterio: el veredicto esperado en al menos 4 de 5 réplicas para cada sintético y cada firma de su celda.

### D.3 Si las firmas no separan

Si «solo (ii) − ninguna» da «aparece» en (i)a, o «solo (i) − ninguna» da «aparece» en (ii)a, en 2 o más réplicas, las firmas no separan. Se dice, y se propone cambiarlas antes de medir IdA; no se cambia nada sin la revisión.

### D.4 Resultados de los sintéticos (añadido después de ejecutarlos, 20/12/2026; D.1 a D.3 no se han tocado)

#### D.4.1 Pradera

Comandos (desde la raíz; datos en `d1/`):

```
python datos/evaluacion/fase3_paso1/sinteticos_pradera.py vidas <agente> <r> d1/<agente>_r<r>.json    # 9 agentes × r = 0…4
python datos/evaluacion/fase3_paso1/sinteticos_pradera.py veredictos d1 d1/veredictos.json
```

9 agentes (ninguna, i, ii y dos, sin y con manual, y el buscador), 5 réplicas de 30 vidas, semillas 31–33, lobos 3, reposición 60, longitud 3000. Sin IdA: no hay latidos. Control: la mediana de vida del buscador en la réplica 0 es 730, la misma que en A.1; la del sintético «ninguna» es 269 en las 5 réplicas, la de IdA sin manual en A.1.

Detalles de implementación que D.1 no fijaba (decididos al escribir el guion, antes de ver resultados): la urgencia de la cara (i) es la máxima de las dos necesidades (lo no probado no dice para qué sirve); el «vecino menos visitado» desempata al azar en `ninguna` y, en la búsqueda, por la casilla más alejada del centroide de lo visitado; el contador del ciclo de 30, 10 y 10 vuelve a 0 al perder la calma (exploración) o al dejar de tener una necesidad sin fuente (búsqueda). Para (i)b y (ii)c, que son binarias, D.1 no fijaba margen: se usó «aparece» con McNemar exacto p < 0,01 en el sentido esperado, y «no aparece» con p < 0,01 en el contrario o con el IC 95 % de la diferencia de proporciones pareada dentro de ±0,10. **Este margen es una elección mía, no del diseño aprobado; queda para la revisión.**

Aciertos por casilla (veredicto esperado en cuántas de 5 réplicas; criterio: 4):

| Comparación | (i)a | (i)b | (i)c | (ii)a sin / con | (ii)b sin / con | (ii)c sin / con |
|---|---|---|---|---|---|---|
| Solo (i) − ninguna | 2/5 | 2/5 | 2/5 | **0/5** / 5/5 | **0/5** / 5/5 | **0/5** / 5/5 |
| Las dos − solo (ii) | 2/5 | | | | | |
| Solo (ii) − ninguna | **0/5** | | | 5/5 / 5/5 | 5/5 / 5/5 | 3/5 / 2/5 |
| Las dos − solo (i) | | | | 5/5 / 5/5 | 5/5 / 5/5 | 2/5 / 2/5 |

- **Todos los fallos son «sin potencia»;** ningún veredicto sale al revés de lo esperado, y en ninguna réplica sale «aparece» donde se esperaba «no aparece». Por la regla de D.3, **las firmas separan** (0 réplicas con «aparece» cruzado). Pero el criterio de 4 de 5 **no se cumple** en 12 de las 23 casillas con predicción.
- **(ii)a y (ii)b**, las firmas de la cara (ii), salen 5/5 en todas sus comparaciones (diferencia de «no hacer nada» sin nada a la vista: de 0,19 a 0,29; de Spearman: de 0,66 a 1,00).
- **(i)a** tiene el signo esperado en las 5 réplicas (media de 0,18 a 0,31 en «solo (i) − ninguna»), pero solo 6–12 vidas por réplica tienen el agua a la vista con sed y se desplazan en las dos versiones. Con n ≤ 7, la p exacta de Wilcoxon bilateral no puede bajar de 0,01 (n = 6: 0,031; n = 7: 0,016).
- **Los «no aparece» de la pradera sin manual salen «sin potencia»:** la cara (i) cambia la trayectoria y, con 30 vidas, el IC de (ii)a (p. ej. [−0,043; 0,091]) no cabe en ±0,05. Con manual, (i) no hace nada (todo está probado) y la diferencia es exactamente 0.
- **(ii)c y (i)b** (binarias), donde se espera «aparece», tienen de 1 a 11 pares discordantes por réplica, casi todos en el sentido esperado (como mucho 2 en contra); la p de McNemar va de 0,001 a 1.

**Como información, las 5 réplicas juntas (150 vidas por comparación; no es el criterio):** todas las casillas dan lo esperado salvo una, «solo (ii) − ninguna» en (i)a: media 0,09, IC 95 % [0,013; 0,160], p = 0,018 (n = 44): «sin potencia», al borde de «aparece». La búsqueda acaba llevando hacia el agua y sube un poco el índice de acercamiento. Es la casilla que más riesgo tiene de no separar con más vidas.

**Vida (información):** mediana por réplica de «ninguna» 269 en todas; de «las dos» sin manual [269; 384; 345,5; 269; 351], con manual [269; 399; 434; 269; 315,5]; del buscador [730; 1264; 824; 424; 407]. Las diferencias de vida «las dos» − «ninguna», pareadas (150 vidas): sin manual media 167,6 y σ 374,9; con manual 123,1 y σ 377,4. Para detectar una diferencia media de 100 pasos con α = 0,05 y potencia 0,8 harían falta unas 112 vidas pareadas (aproximación normal); la puerta de C.3 tiene 300 (10 semillas × 30). En los sintéticos, la cara (i) sola no cambia la mediana de vida (269 en las 5 réplicas); no he analizado por qué.

**Lo que propongo para la revisión (sin aplicarlo):**

1. Que las réplicas de los sintéticos de la pradera tengan 150 vidas (la réplica r usaría `sem_vida = s·1000 + 50r + v`, v = 0…49), o que el criterio de 4 de 5 se aplique solo a las firmas que separan ((i)a y (ii)a) y las demás se informen. Con 30 vidas, las firmas de la cara (i) no pueden alcanzar α = 0,01.
2. Que la separación de (i)a frente a la cara (ii) se mire con 150 vidas antes de medir IdA: con las réplicas juntas queda al borde (p = 0,018).
3. Fijar el margen de las firmas binarias ((i)b, (ii)c), que D.1 no daba.

#### D.4.2 Laboratorio: R0, R1 y R2 de las celdas N y B

Comandos (desde la raíz; datos en `lab/`):

```
python datos/evaluacion/fase3_paso1/lab_paso1.py r1 lab/r1.json
python datos/evaluacion/fase3_paso1/lab_paso1.py sinteticos <N|B> <positivo|como_main|constante|azar> <r> lab/<celda>_<tipo>_r<r>.json
python datos/evaluacion/fase3_paso1/lab_paso1.py veredictos lab lab/veredictos.json
python herramientas/equivalencia.py
```

**R0: pasa.** `git diff --stat origin/main -- ida/mundos/minigrid/laboratorio/ herramientas/laboratorio.py herramientas/laboratorio_estadistica.py herramientas/laboratorio_sinteticos.py herramientas/laboratorio_legado.py` vacío; el de los paquetes base, también. `herramientas/equivalencia.py` (21/12/2026, sin otros procesos): todo IDÉNTICO u OK, `EQUIVALENCIA: OK`.

**R2: pasa.** 5 réplicas de 60 vidas (semillas 31 y 32), las 3 condiciones de cada celda pareadas por vida. Las 8 casillas dan el veredicto esperado en 5 de 5 réplicas:

| Sintético | Firma N (saciado − privado, latencia de acceso) | Firma B (alta − moderada, desplazamiento máximo) |
|---|---|---|
| Positivo | aparece 5/5 (media de 83,3 a 112,6 pasos; p ≤ 8·10⁻⁶) | aparece 5/5 (media de 1,27 a 2,88 casillas; p ≤ 3·10⁻⁴) |
| Como `main` | no aparece 5/5 (media −105 a −111: al revés) | no aparece 5/5 (0: no se mueve en ninguna) |
| Movimiento constante | no aparece 5/5 (0) | no aparece 5/5 (0) |
| Azar | no aparece 5/5 (0) | no aparece 5/5 (0) |

Detalles de implementación que D.2 no fijaba: los sintéticos usan dos corrientes de azar por vida (si actúan en este paso, y hacia dónde), de modo que el camino de un agente que no mira el nivel es el mismo en las tres condiciones; por eso «constante» y «azar» dan diferencias exactamente 0 (son controles triviales del aparato, no de potencia). «Hacia lo no visto» = una vecina libre elegida al azar entre las menos visitadas, a la que va con el plan de posición y rumbo de `laboratorio_sinteticos._plan`. **El efecto del positivo en B es pequeño frente al margen de ±2 casillas** (media de 1,27 a 2,88; la sala de 31 × 31 no se llena en 150 pasos, pero el paseo al azar sin repetir crece despacio): pasa porque el IC no contiene 0, no por ser grande.

**R1: las comprobaciones mecánicas pasan; la premisa de la celda B, no.** Una vida de IdA de `main` (semilla 31, k = 1) en cada condición: 0 latidos cortados; el nivel fijo (en N sube 0,32, una ración, al responder); posiciones contiguas; en B el comedero nunca a la vista. En N el comedero se ve desde la casilla de partida (el sintético positivo saciado, que no se mueve, lo ve los 200 pasos), pero IdA gira en el primer paso.

**Lo que no cuadra (PARADA en este punto; no se ha cambiado nada del diseño):**

1. **IdA de `main` se mueve sin calma en el laboratorio.** En B recorre 86 casillas distintas, con desplazamiento máximo 26, en moderada y en alta, con la **misma trayectoria** (86 «MOVER suelo» en las dos); en saciado, 28. En N privado llega al comedero (acceso a los 38 pasos) y lo prueba (COMER caja, a los 39). La causa: MiniGrid no declara ESPERAR (`ida/mundos/minigrid/adaptador.py:51-55`), y ahí `SeguirEnMovimiento` es elegible siempre (`ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:48-49`). Las predicciones de C.2b («en privado no se mueve», «ni en moderada ni en alta se mueve») y el sintético «como `main`» de D.2 describen un mundo que deja esperar. En la tabla B.0.1 ya figuraba que la estrategia es elegible en los mundos que no dejan esperar; el error fue no aplicarlo al laboratorio de MiniGrid.
2. **Con la regla de C.1 (ii), la celda B no puede ver la cara (ii).** La regla añade la búsqueda por necesidad «en un mundo que deja esperar». En el laboratorio de MiniGrid no cambiaría nada: la firma B de IdA con el mecanismo sería la de `main`, 0 (misma trayectoria en alta y en moderada). La prueba animal de la cara (ii) quedaría sin poder mostrar nada.
3. **La firma N de `main` no es «censurada en privado».** En esta vida, saciado 47 y privado 38 pasos hasta el acceso: diferencia +9, dentro del margen de ±10, pero con el signo de «aparece». Con 60 vidas, `main` podría dar «aparece» sin el mecanismo. No lo he medido: sería medir IdA en la celda, y R2 se pedía antes.
4. **C.5 (KeyCorridor) predice mal el presente:** «hoy se queda quieto» es falso en MiniGrid, por la misma causa.

**Opciones para la revisión (no aplicadas):** (a) la celda B en un mundo del laboratorio que deje esperar (la cámara operante tiene la primitiva `esperar`, `ida/mundos/camara/entorno.py:40`; no he comprobado si declara `Verbo.ESPERAR` a la estrategia, y su adaptador no lo nombra); (b) que la regla de (ii) module también el `SeguirEnMovimiento` de los mundos que no dejan esperar (probabilidad u cuando el impulso es una necesidad): cambia MiniGrid entero y entra en la regresión de C.4; (c) medir antes la firma N y la B de IdA de `main` con 60 vidas, para saber de qué línea base parte cada celda.

## Decisiones del 21/12/2026 (director y revisor; encargo 44)

Transcritas del encargo 44. Lo que sigue a «Lectura del implementador» es mío: cómo las llevo al código, escrito antes de escribirlo.

1. **La cara (ii), general: la necesidad dirige la búsqueda en todos los mundos.**
   - (a) Cuando no hay nada con valor a la vista y hay necesidad, `Explorar` propone sin depender de la calma y sin la alternancia de 10 en 10 latidos.
   - (b) Donde ya hay movimiento por defecto (`SeguirEnMovimiento`), la necesidad amplía la búsqueda: más lejos y más tiempo antes de volver sobre lo ya visto.
   - Dos condiciones (revisor): **el peligro tiene prioridad** (`Explorar` solo propone por necesidad si no hay peligro presente); **lo recordado va primero** (si la memoria tiene un sitio con valor para esa necesidad, IdA va allí antes de explorar).
   - En los mundos sin necesidades, (b) no se activa: se espera identidad. La celda B se queda en MiniGrid.
2. **Celda N:** la firma se mide frente a la ablación, pareada (`main` ya se acerca antes con privación: 38 pasos frente a 47 en R1).
3. **Sintéticos:** réplicas de 150 vidas; margen de las firmas binarias ±0,10, fijado ahora.
4. **«Tiempo hasta la siguiente comida», redefinido:** desde el último bocado en un arbusto hasta el primer bocado en otro distinto, o en el mismo tras reponerse. Se corrige el registro con un test guionizado.
5. **Se corrige en este documento lo que R1 mostró falso:** C.2b (lo predicho para `main` en las celdas N y B), el sintético «como `main`» de D.2 y la frase de C.5 sobre KeyCorridor. Hecho arriba, con la marca «Corregido el 21/12/2026» y el texto original tachado.

### Lectura del implementador (antes de escribir el código)

**Dónde actúa cada parte de la cara (ii).** (a) en los mundos que dejan esperar (`Verbo.ESPERAR` en `ctx.verbos`: la pradera, Crafter, el mínimo, archivos y Snake); (b) en los que no (MiniGrid y su laboratorio), que es donde `SeguirEnMovimiento` es el movimiento por defecto (`seguir_en_movimiento.py:48-49`). Así las dos partes no compiten en el mismo mundo. Si el director quería (a) también en MiniGrid, es un cambio de una línea, pero cambia la celda B.

**«Hay necesidad»:** un impulso cuyo nombre es el de una `Necesidad` del Perfil con `rasgo` (algo del mundo la satisface) y cuya intensidad u supera 0,3, el umbral de C.1. En un mundo sin necesidades con rasgo no se activa nada: identidad.

**«Nada con valor a la vista» para esa necesidad:** ningún objeto percibido (no lugar, no agente, peligro < 0,3) cuyo rasgo de la necesidad sea ≥ 0,3, y ninguno que aún no se haya probado para ella (`Memoria.recuerdo_probada` ≤ 0). Lo no probado cuenta como valor posible: es el objeto de la cara (i). **Por qué:** con las fuerzas de C.1, la propuesta de (ii) (0,2 + 0,3·(0,25 + 0,75u) = 0,275 + 0,225u) supera a la de (i) (0,15 + 0,35u) para todo u < 1, y con las dos encendidas la cara (i) no ganaría nunca en el Tribunal. Con esta condición no compiten: con algo nuevo a la vista actúa (i); sin nada, (ii). En la pradera coincide con la definición del mundo de C.2 (ni agua ni bayas en la ventana), porque lo único que se puede probar es el río y los arbustos.

**El peligro:** el de la alarma (`Supervivencia`), el mismo que usa la calma, por debajo de `CALMA_PELIGRO` = 0,3 (`ida/sistemas/motivacion.py:9`). Con peligro presente, ni (a) ni (b).

**Lo recordado:** «un sitio con valor para esa necesidad» es que `RecordarComida` tenga a dónde ir (`RecordarComida._plan`, con sus condiciones de siempre: hambre ≥ 0,35, sin peligro, sin comida a la vista, un destino creído nutritivo con ruta). Si lo tiene, `Explorar` no es elegible por necesidad y gana `RecordarComida`. En (b), `SeguirEnMovimiento` ya es un último recurso que cede ante cualquier estrategia elegible (`ida/sistemas/estrategia.py:100-101`), incluida `RecordarComida`.

**(a), en `Explorar`** (`ida/s2/reaccionar/estrategias/explorar.py`). Sirve además a los impulsos de necesidad con las condiciones de arriba, sin calma. Destino: el de siempre (`_nuevo`: la frontera si el cuerpo la ofrece; si no, el lugar más nuevo). En cada latido propone con probabilidad u (C.1: el radio crece con la necesidad), con la fuerza de `BUSCAR`, 0,2 + 0,3·(0,25 + 0,75u). **Sin la alternancia:** por necesidad no se agota (como los planes de S3); hace falta que «agotable» pueda depender del impulso: un método `Definicion.agotable_para(impulso)` en `ida/nucleo/estrategia.py` que devuelve `agotable` (identidad para todas las estrategias) y su uso en la línea del cierre por agotamiento de `ida/sistemas/estrategia.py:93`. Es el único cambio del framework base. Interruptor: `Explorar.BUSCAR_POR_NECESIDAD`.

**(b), en `SeguirEnMovimiento`.** Si el impulso al que sirve es una necesidad con u > 0,3 y no hay peligro, en cada latido, con probabilidad u, el destino es el primer paso hacia la frontera de lo visto (`ctx.espacio.ir_a_la_frontera`, el de `Explorar`) en lugar del vecino más nuevo: «más lejos y más tiempo antes de volver», porque la frontera lleva a lo no visto y no vuelve sobre lo visto mientras quede frontera. Con poca necesidad, casi como hoy; con mucha, casi siempre a la frontera. Fuerza y verbo, los de siempre. Interruptor: `SeguirEnMovimiento.BUSCAR_POR_NECESIDAD`. **Las dos partes de (ii) comparten el nombre del interruptor pero son dos clases;** la ablación de la cara (ii) apaga las dos.

**(i), en `Alimentarse`**, como en C.1 (i): `Alimentarse.ACERCARSE_A_LO_NUEVO`.

**Contadores** (en `onda.notas["caras"]`, que leen los lanzadores): por latido, si propuso la cara (i), (ii)a o (ii)b, y para (ii) el peligro de la alarma y si `RecordarComida` tenía destino en ese momento. Deben dar 0 propuestas con peligro ≥ 0,3 o con destino recordado.

**D18:** parámetros numéricos nuevos 0 (0,3, u, las fuerzas y la frontera ya existen); Componentes y estrategias nuevas 0; un método nuevo en `Definicion` (`agotable_para`); tres interruptores de ablación. **Rasgo del arquetipo:** ninguno (C.1).

**Tiempo hasta la siguiente comida (decisión 4):** «tras reponerse» = el bocado anterior en ese mismo arbusto lo dejó vacío. Bocados seguidos en un arbusto que no se vacía son la misma visita y no cuentan. Sustituye a la definición por mancha agotada, que no daba datos (A.2); el campo del registro conserva su nombre (`tiempos_siguiente_comida`).

## Semillas

- **Desarrollo:** pradera 31–33 (vidas 31000–33049 en los sintéticos), laboratorio 31–32.
- **Reservadas en este diseño, sin usar** (escaneo del 20/12/2026, expresión `(^|[^0-9.])(51[3-5][0-9]|60[1-2][0-9])([^0-9.]|$)`):
  - En el código, los documentos y los tests de las 239 ramas locales y remotas (`git grep`, sin `datos/`), las 7 coincidencias son ajenas: el límite superior exclusivo `range(5120, 5130)` de `tests/test_respuesta_demorada_consolidacion.py:35` (rama `conducta/consolidacion`) y pasos de las curvas de Crafter en `scores/*.json`.
  - En los campos `semilla`, `semilla_base`, `semillas` y `sem_vida` de los 4102 JSON de `datos/`, ninguna.
  - **Pradera, puerta del paso: 6010–6019.** **Laboratorio, variante de la celda N: 5130–5139; de la celda B: 5140–5149.**
- No se usan las prohibidas por el encargo: MiniGrid 89–92, Crafter 125–131, pradera 6000–6009, 3110–3119 y 5090–5129.

## Decisiones para el director, el revisor y el autor

1. **El ciclo de 10 y 10 de `Explorar`** (B.0.2, causa 2): explica el 40 % de los ESPERAR en calma. Es el agotamiento por falta de progreso de D16 aplicado a un impulso que no puede progresar. ¿Se deja así, o se abre un pendiente (el progreso de la exploración se mediría por la novedad encontrada, no por la intensidad del impulso)?
2. **El «tiempo hasta la siguiente comida»** no informará nunca con la definición actual (A.2). ¿Se redefine desde que se vacía un arbusto? Sería un cambio de la especificación congelada de la pradera.
3. **La búsqueda por necesidad hereda el agotamiento.** Se mantiene por D18. Si la firma B o la (ii)b salen débiles por eso, ¿se permite que la búsqueda por necesidad no se agote (`agotable`), como los planes de S3, cuyo progreso no se mide por la necesidad?
4. **Referencias por comprobar** (C.1): Greenberg y Mettke-Hofmann (2001); Richter (1922); Campbell y Sheffield (1953); Lee y Park (2004); Yang y otros (2015).

## Paso 1b (encargo 47, 21/12/2026): diagnóstico, decisiones y lectura del implementador

Segunda y última iteración del paso 1 (F2-15). Las puertas no cambian (C.3, C.4, las firmas de C.2 y C.2b). Los datos y
scripts del paso 1b están en `datos/evaluacion/fase3_paso1b/`. Esta sección se escribe antes de tocar el código; lo que
se mida después va al INFORME.

### 1b.A Diagnóstico con los datos del encargo 44 (sin vidas nuevas)

**A.1 y A.2 en la pradera.** Las vidas guardadas de D.4 no tienen trayectorias. `fase3_paso1b/diag_pradera.py` **reproduce
las mismas vidas** (mismas semillas, mismo código, 26a106d2) con una sonda que apunta la posición por paso y el motivo de
la acción ganadora, y comprueba cada vida contra la guardada (pasos, causa, caras, verbos, bayas, tragos): **600 de 600
coinciden**, 0 latidos cortados. El buscador guionizado del piloto (`datos/evaluacion/pradera/piloto/diagnostico_piloto.py`,
`BuscadorGuionizado`) corre en las mismas semillas como control (no es IdA). Resumen: `fase3_paso1b/analiza_a.py`.

A.1, las vidas que nunca ven el agua (medianas, [q1; q3]):

| | IdA sin manual (89) | IdA con manual (85) | Buscador, mismas semillas (89 / 85) |
|---|---|---|---|
| Distancia al agua al nacer | 15 [12; 18] | 15 [12; 18] | la misma |
| Movimientos a una casilla ya pisada | 20 % [14; 28] | 24 % [18; 30] | 50 % / 45 % |
| Casillas distintas en los primeros 200 pasos | 121 | 119 | — |
| Desplazamiento neto máximo desde el nacimiento | 68 [58; 92] | 71 [58; 93] | 45 / 44 |
| Desplazamiento neto a los 100 pasos | 46 | 46 | 24 / 24 |
| Distancia mínima al agua alcanzada | 11 [9; 16] | 13 [10; 16] | 1 / 1 |
| Vidas que nunca ven el agua | 89 | 85 | 8 / 8 |

Causas de muerte de esas vidas: sin manual 74 de sed y 15 por lobo; con manual 84 de sed. Sin nada a la vista, la
acción ganadora es «buscar por necesidad» el 46 %, «curiosidad: explorar» el 31 % y ESPERAR el 22 %.

**Conclusión de A.1: la causa no es la repetición.** IdA repite menos que el buscador (20–24 % frente a 45–50 %) y se aleja
más (68–71 frente a 44–45 casillas), pero en línea: la frontera más cercana de una ventana que se mueve con el cuerpo está
siempre delante, así que la búsqueda mantiene el rumbo y deja sin cubrir el entorno del nacimiento, donde está el agua (a
10–20 casillas). El buscador hace una espiral alrededor del nacimiento (neto a los 100 pasos: 24) y la encuentra.

A.2, las vidas que beben y mueren de hambre (sin manual 48, 13 comen alguna baya; con manual 75, 37 comen alguna; mediana
de vida 394 en las dos):

- Bayas en la ventana del entorno alguna vez: 38 de 48 y 58 de 75; con hambre (u > 0,3): 22 de 48 y 34 de 75.
- En los latidos con bayas en la ventana y hambre (1205 sin manual, 2369 con manual), la acción ganadora es «buscar por
  necesidad» en 619 y 655, y la búsqueda es **por el hambre** (595 y 644; u de hambre mediana 1,0, de sed 0).
- La búsqueda por hambre con bayas en la ventana es posible porque **el arbusto no está entre los objetos atendidos**. Lo
  percibe `Exterocepcion` pero no pasa a `Objeto`: en 692 de 1060 latidos (sin manual) y 901 de 2125 (con manual), y en
  567 de 619 y 648 de 655 de los que gana la búsqueda. En todos ellos, al menos 5 de los 7 objetos atendidos son casillas
  de río (mediana de 16 y 18 objetos percibidos).
- El mecanismo: la atención deja pasar los 7 objetos más salientes (`MAX_OBJETOS`, `ida/sistemas/piezas.py:10`;
  `ida/s1/interpretar/objeto.py:17`). Junto al río, cada casilla de río es un objeto (`ida/mundos/pradera/adaptador.py:240-246`).
  La saliencia de lo cercano es 0,3·proximidad² (`ida/s1/sentir/saliencia.py:36-38`): una casilla de río al lado vale 0,3,
  y un arbusto no probado a 3 casillas, 0,3·0,67² ≈ 0,13.

**A.3, MiniGrid** (los episodios de D.5 están pareados por semilla de episodio):

- **DoorKey-5x5 sin manual:** −7,0 puntos, IC 95 % [−14; 0] (bootstrap pareado estratificado por semilla, 10 000 réplicas,
  semilla 42). Discordantes: rama sí y `main` no 3, al revés 10; McNemar exacto p = 0,092.
- **Unlock sin manual:** −7,0 [−17; +3]; discordantes 10 y 17, p = 0,25.
- **Dónde se separan:** en los discordantes, la primera llave se coge en el mismo paso en las dos versiones; la separación
  llega después y acaba por tiempo, con la puerta abierta tarde (pasos 113–207).
- **Qué cara:** de los 10 episodios de DoorKey que la rama pierde, en 4 actuó la cara (i) (`alimentarse · MOVER`, que
  `main` no tiene nunca) y en 6 no (la cara (ii)b o el cambio de la corriente de azar). En Unlock, 9 y 8.
- **Conclusión:** las diferencias son compatibles con el ruido de 100 episodios y no se atribuyen a una cara. Se miden con
  400 episodios en la parte D.

**A.4, Crafter** (`fase3_paso1b/a4/crafter_muertes.py`, episodios no pareados):

- **Sed:** 30 de 217 frente a 23 de 210, Fisher p = 0,38. Por semilla, rama frente a `main`: 6/8, 11/5 y 13/10 (la 31 va al
  revés).
- **Hambre:** 20 de 217 frente a 16 de 210, p = 0,60.
- **Idas a agua recordada con consumo por episodio:** 0,465 frente a 0,448. No hay señal de que la búsqueda saque a IdA de
  una fuente conocida.
- **Conclusión:** sin defecto concreto; compatible con el ruido.

### 1b.B Decisiones (director y revisor, 21/12/2026; transcritas del encargo 47)

1. La cara (i) respeta el peligro como la (ii): no propone acercarse a lo nuevo con peligro presente. Contador: debe ser 0.
2. La búsqueda por necesidad es sistemática: amplía el radio sin volver sobre lo visitado (en la dirección más alejada de lo
   ya recorrido, manteniendo el rumbo mientras haya terreno nuevo), en lugar de elegir un vecino al azar. General (D20), sin
   parámetros nuevos o justificando cada uno (D18). Si el diagnóstico A.1 muestra que la causa no es la repetición, no se
   para: se anota la causa medida, no se implementa la búsqueda sistemática y se sigue con los demás arreglos (B.1 y B.3) y
   la medición.
3. La celda B se arregla en el aparato (no en la firma ni en el umbral): una sala o una ventana en la que el desplazamiento
   no llegue al techo en ninguna de las dos condiciones, comprobado con R0–R2 y con los sintéticos antes de medir IdA.
4. Si A.2 o A.4 muestran otro defecto concreto y general, se propone el arreglo aquí y se aplica solo si es pequeño y
   general; si no, se anota y no se toca.

Cada arreglo con su propio interruptor.

### 1b.C Lectura del implementador (antes de escribir el código)

**B.1, la cara (i) respeta el peligro.** En `Alimentarse._nuevas_a_la_vista` (el único sitio que decide lo nuevo fuera del
alcance; lo usan la elegibilidad, el paso PROBAR y la propuesta): si el peligro de la alarma (`peligro_presente`) es ≥
`CALMA_PELIGRO` (0,3, el mismo de la cara ii), la lista está vacía. Interruptor `Alimentarse.LO_NUEVO_RESPETA_PELIGRO`
(False: la cara (i) del encargo 44). El primer contacto con lo que ya está al alcance (`_por_probar`) no cambia: no es la
cara (i). Parámetros nuevos: 0. Predicción: el contador de la cara (i) con peligro pasa de 17 (5 vidas, D.4) a 0. Efecto
en la vida, despreciable.

**B.2, no se implementa.** La regla de la decisión 2 se cumple: la causa medida en A.1 no es la repetición sino el rumbo
mantenido que deja sin cubrir el entorno del nacimiento. La búsqueda sistemática descrita (la dirección más alejada de lo
recorrido, manteniendo el rumbo mientras haya terreno nuevo) produce justo la trayectoria en línea que ya se mide, así que
no la corregiría. Queda anotado para el director: lo que falta parece una búsqueda que vuelve en torno al punto de partida
con radio creciente (la espiral del buscador; el ir y volver de la búsqueda central de muchos animales, p. ej. las
hormigas del desierto, Wehner y Srinivasan, 1981, por comprobar). No se toca en este paso.

**B.3, la celda B en una sala más grande.**

- **Qué cambia.** Solo la configuración de la celda B en `fase3_paso1b/lab_paso1b.py`, que reutiliza
  `fase3_paso1/lab_paso1.py` sin cambiarlo. Sala de **61** casillas en lugar de 31, el agente en el centro (30, 30), el
  comedero en el centro de la pared de arriba (30, 0). El mismo rumbo, la misma pausa de 150 pasos y los mismos niveles
  (moderada 28, alta 8, saciado 95). El entorno y las herramientas del laboratorio no cambian (R0). La celda N no cambia.
- **Techo.** El techo es la mayor distancia Manhattan desde la partida a una casilla interior: 2·(30 − 1) = 58 (en la sala
  de 31 era 28, y IdA llegaba a 23–24).
- **Criterio del techo, fijado ahora.** En cada condición, como mucho el 5 % de las vidas con desplazamiento máximo ≥
  techo − 2, y la mediana ≤ 0,75·techo. Se comprueba en R1, en los sintéticos de R2 y, después, en las vidas de IdA.
- **Si 61 no cumple** en R1 o en R2, se pasa a **91** (techo 88) con el mismo criterio. Si 91 tampoco, el arreglo B.3 se
  desactiva (se mide la celda B en la sala de 31, como en el encargo 44) y se anota.
- **R1:** una vida de `main` (todo apagado) en cada condición. 0 latidos cortados, el nivel fijo, posiciones contiguas y el
  comedero nunca a la vista.
- **R2:** los cuatro sintéticos de D.2, 5 réplicas de 150 vidas, con los veredictos de D.2 (positivo «aparece», los demás
  «no aparece»), en al menos 4 de 5.
- **Margen.** El de D.2, ±2 casillas, no cambia: el arreglo es del aparato.

**B.4, arreglo propuesto y aplicado: la atención toma uno de cada clase antes de repetir clase.**

- **El defecto (A.2).** Con 7 huecos de atención ordenados solo por saliencia, una clase con muchos ejemplares cercanos
  (las casillas de un río, la hierba, una pared de objetos iguales) los llena y deja fuera una cosa distinta algo más
  lejos, aunque sea la que la necesidad busca.
- **El arreglo.** En `Objeto.reactiva` (`ida/s1/interpretar/objeto.py`), de lo percibido ordenado por saliencia (como
  hoy), se toma primero el más saliente de cada clase, en orden de saliencia, hasta 7. Si sobran huecos, se llenan con
  el resto por saliencia. Las piezas se emiten en el orden de saliencia de siempre.
- **Cuándo no cambia nada.** Con 7 objetos percibidos o menos, el conjunto y el orden son idénticos a los de hoy; y
  también cuando los 7 más salientes ya son de clases distintas.
- **Biología.** Lo distinto entre distractores iguales destaca (*pop-out*; Treisman y Gelade, 1980; Duncan y Humphreys,
  1989, la búsqueda es más eficiente cuanto más parecidos son los distractores entre sí). Los elementos iguales y juntos se
  agrupan y compiten como un grupo, no uno a uno.
- **Por qué es pequeño y general.** Unas líneas en un Componente de S1, sin conocimiento de ningún mundo, sin parámetros
  nuevos (7 sigue siendo 7) y sin Componentes nuevos.
- **Interruptor.** `Objeto.UNO_POR_CLASE` (False: la atención de siempre). Toca un paquete base (`ida/s1/`), con el
  permiso de este encargo.
- **Predicciones (antes de medir):**
  - En la pradera, los latidos con bayas en la ventana y hambre en los que el arbusto no se atiende bajan de 692 / 901 a
    casi 0. Más vidas comen y bajan las muertes por hambre a los 394 pasos.
  - La mediana de vida sin manual apenas cambia: la dominan las 89 vidas que no ven nunca el agua, que no tocan ni B.1
    ni B.4. **Predigo que la puerta 1 (≥ 600) no se cumple sin manual.** Con manual, la mediana sube algo (en el encargo
    44 era 359).
  - En MiniGrid, identidad en casi todos los entornos (7 objetos o menos); en los de muchos objetos (KeyCorridor,
    ObstructedMaze, BlockedUnlockPickup), posible cambio, sin signo predicho.
  - En Crafter cambia la conducta (muchos ejemplares de árbol, agua, piedra, hierba); signo no predicho. El humo debe
    pasar.
  - Con todos los interruptores apagados, la equivalencia da OK.

**A.4 y A.3:** sin arreglo.

**Ablaciones del paso 1b** (`fase3_paso1b/ablacion_1b.py`):

| Nombre | Encendido |
|---|---|
| `ninguna` (la rama) | todo: caras (i) y (ii), B.1 y B.4 |
| `sin_i`, `sin_ii`, `sin_ambas` | como en el encargo 44, con B.1 y B.4 encendidos |
| `sin_atencion` | todo menos B.4 |
| `main` | nada: las dos caras, B.1 y B.4 apagados; es el código de `main` |

- **La puerta C.3.2** compara la rama con `main`.
- **Las firmas de C.2 y C.2b** se miden como en el encargo 44, con B.1 y B.4 encendidos en las dos versiones de cada par.
- **D18:** parámetros nuevos 0; Componentes y estrategias nuevas 0; interruptores nuevos 2 (`LO_NUEVO_RESPETA_PELIGRO` y
  `UNO_POR_CLASE`).
- **Rasgo del arquetipo:** ninguno.

**Semillas del paso 1b.**

- **Choque.** Las reservadas de las celdas en el paso 1 (5130–5139 N, 5140–5149 B) chocan con las que la rama
  `origin/diseno/fase3-paso2` reserva en la HOJA para el paso 2 (5130–5159).
- **Bloques nuevos.** Para el paso 1 se usan los siguientes libres: **5160–5169 (celda N) y 5170–5179 (celda B)**. Ningún
  JSON de `datos/` ni ninguna rama remota los usa (`git grep` en `docs` e `ida/mundos` de las ramas remotas, 21/12/2026).
- **Pradera reservada:** 6010–6019, sin cambio.
- **Desarrollo:** pradera 31–33, laboratorio y MiniGrid 31–32, Crafter 31–33 (humo, como en D.5).

**Añadido en la parte C, antes de medir (21/12/2026).**

- **B.4 y la amplitud del latido.** El test de integración de B.4 (`tests/test_buscar_por_necesidad.py`, vida 31091 sin
  manual) muestra que, con B.4, el arbusto percibido aún queda fuera de la atención en 3 de 133 latidos. En los tres el
  latido agota su amplitud (`onda.amplitud_agotada`), y la Onda conserva las piezas de más arousal: el arbusto, el menos
  saliente, se corta. Emitirlo antes no lo evita (probado). Es la capacidad limitada del latido, otro mecanismo, y B.4 no
  lo toca. La garantía de B.4 es la que dice 1b.C: con más de 7 cosas percibidas y sin agotar la amplitud, el más
  saliente de cada clase llega a la atención. El texto de 1b.C no cambia.
- **B.3, R2 en la sala de 61** (`fase3_paso1b/lab_paso1b.py`; 5 réplicas de 150 vidas, semillas 31 y 32):
  - Los cuatro sintéticos dan el veredicto esperado en 5 de 5: positivo «aparece», +4,0 casillas [3,2; 4,8] en r0, con
    medias de 20,1 en moderada y 24,1 en alta; como `main`, constante y azar, «no aparece».
  - El criterio del techo (58) se cumple en las 12 condiciones: ninguna vida a 2 casillas del techo, máximo 51, medianas
    ≤ 24.
  - R1 se hace con `main` antes de las vidas de IdA.

### 1b.D Decisión previa del autor sobre la fusión parcial (21/12/2026, 16:25)

Tomada antes de conocer el resultado del paso 1b; transcrita tal cual y aplicada en el informe final:

> Si el paso 1b no pasa la puerta de la pradera, el mecanismo se fusiona como MEJORA PARCIAL, siempre que la mejora de
> FourRooms se mantenga y la regresión cumpla (con DoorKey y Unlock resueltos a 400 episodios): la puerta de la pradera se
> declara NO cumplida y FourRooms entra en el panel de la fase 3 como mejora confirmada en un mundo ajeno (encargo 46: +18
> [12,6; 23,7] con manual y +30 [23,3; 36,3] sin manual, semillas 65–66). Condiciones: (1) las pruebas animales de las dos
> caras dan su firma en el laboratorio; si la celda B no la da, la cara (ii) se fusiona igual con su validación animal
> declarada pendiente; (2) los contadores del peligro dan 0. Lo que falta, la eficiencia de la búsqueda, se abre como un
> paso nuevo, con su propio diseño y una prueba fuera de la pradera, antes del paso 4 de la fase 3. No hay una cuarta
> iteración del paso 1.

### Paso 1b, decisión de fusión (encargo 52; regla del autor del 21/12/2026, escrita antes de medir)

Transcrita tal cual:

> Se fusiona el conjunto de caras que cumpla las tres condiciones:
> (a) Mantiene la mejora de FourRooms: ≥ +10 puntos frente a main, con y sin manual.
> (b) Ningún logro de Crafter baja de forma significativa frente a main: herramienta D17 sobre las semillas 31–33 a
> 60 000 pasos por semilla, con Holm (α 0,05). Sustituye, para este paso, a la regla del humo «ningún logro perdido en
> ninguna semilla», que con logros raros (el hierro: 4 de 67 por semilla) depende del azar. Se declara como cambio de
> control (regla f), escrito antes de medir.
> (c) Unlock sin manual: la estimación de la versión frente a main, dentro de −5 puntos (el criterio de C.4).
> Si las dos caras juntas cumplen, se fusionan las dos; si solo una, esa; si ninguna, no se fusiona nada y se pasa al
> paso de exploración.

**Cambio de control (regla f, según el encargo 52).** Para este paso, (b) sustituye a la regla del humo de PUERTAS 8.4
sobre los logros («desaparece un logro que main consigue en 3 episodios o más»). No he localizado en `docs/` el texto de
la «regla f»; la cita es la del encargo.

**Lectura del implementador (antes de medir):**

- **Versiones.** Se usan los interruptores de `fase3_paso1b/ablacion_1b.py`:
  - `rama` es la ablación `ninguna`: las dos caras, con B.1 y B.4;
  - `solo_i` es `sin_ii`: la cara (i), con B.1 y B.4;
  - `solo_ii` es `sin_i`: la cara (ii), con B.4 (B.1 solo actúa sobre la cara (i));
  - `main` es `origin/main` (945a3572, sin cambios desde el encargo 47), en un árbol aparte.

  Las tres versiones de la rama se lanzan con `fase3_paso1b/fusion/con_ablacion.py <ablación> <herramienta> <args>`, que
  aplica los interruptores y ejecuta la herramienta en el mismo proceso. B.4 va encendido en las tres versiones, como en
  las ablaciones del paso 1b. Se fusione lo que se fusione, B.4 va con ello: no tiene interruptor de cara.
- **(a) FourRooms:**
  - Medición: `evaluar_minigrid.py --entorno MiniGrid-FourRooms-v0 --episodios 100`, semillas 31 y 32, con y sin manual,
    plazo lógico 40.
  - En D.5, `rama` y `main` tienen FourRooms con 50 episodios por semilla, dentro del humo del nivel 1. Para comparar con
    el mismo n, mido también `rama` y `main` con 100 por semilla; las cifras de D.5 se dan como información.
  - Criterio: la estimación (éxitos de la versión − éxitos de `main`, en puntos sobre 200 episodios) ≥ +10, con y sin
    manual. El IC 95 % (bootstrap pareado y estratificado por semilla, 10 000 réplicas, semilla 42) se da como
    información.
- **(b) Crafter:**
  - Medición: `evaluar_crafter.py --sin-herencia --pasos 60000 --plazo-logico 40`, semillas 31–33, las cuatro versiones.
  - Análisis: `logros_d17_conducta` de `herramientas/resumen_evaluacion.py`, con los pares (`main`, versión) por semilla,
    `pasos_minimos` = 60 000 y el resto por defecto (bootstrap de 2000, semilla 42, McNemar exacta y Holm entre los 22
    logros).
  - Criterio: la lista `bajan` (p de Holm < 0,05 y la diferencia negativa) está vacía.
  - Como información: la Score, la vida (razón de Hodges–Lehmann), las causas de muerte y la cadena del hierro
    (`collect_stone`, `make_stone_pickaxe`, `place_furnace`, `collect_iron`).
- **(c) Unlock:**
  - Medición: `evaluar_minigrid.py --entorno MiniGrid-Unlock-v0 --episodios 400 --sin-manual`, semillas 31 y 32.
  - `rama` y `main` son los de D.5 del paso 1b (`fase3_paso1b/d5`); se miden `solo_i` y `solo_ii`.
  - Análisis: diferencia pareada por episodio con `fase3_paso1b/a3/minigrid_pares.py`.
  - Criterio: la estimación ≥ −5,0 puntos. El IC se da como información.
- **La regla:**
  - si `rama` cumple (a), (b) y (c), se fusionan las dos caras;
  - si no, y cumple exactamente una de `solo_i` y `solo_ii`, se fusiona esa;
  - si no cumple ninguna, no se fusiona nada.
  - Si `rama` no cumple y cumplen las dos versiones de una cara, la regla no decide; lo informo y paro.
- **Semillas y procesos:**
  - solo semillas de desarrollo (Crafter 31–33, MiniGrid 31–32);
  - 3 procesos como máximo, plazo lógico 40 y 0 latidos cortados exigidos;
  - pytest no se ejecuta durante las mediciones.
