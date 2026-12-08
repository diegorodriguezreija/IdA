# R1 · Revisión independiente de la evaluación M7 (Crafter)

- **Fecha:** 2/12/2026
- **Objeto:** etiqueta `crafter-m7` (`9e7abbf`) y `main` (`8a52a2f`, resultados y 20 JSON).
- **Punto de vista:** el de un revisor del ranking de Crafter, categoría *External Knowledge*.
- **Alcance:** solo lectura. No se ha cambiado código ni datos. Se ha reproducido una semilla (1003) en una copia de trabajo temporal (`F:\tmp\r1`), ya eliminada.

## Veredicto

**Publicable con cambios.** La ejecución se ajusta al protocolo y es reproducible: la semilla 1003 sale idéntica y el recálculo independiente da las mismas cifras (17,53 % ± 0,79; Reward 7,49 ± 0,18). No hay hallazgos bloqueantes. Hay cuatro importantes, y casi todos tocan lo mismo: la entrada declarada («escena simbólica + manual estricto con citas + 2 piezas propias») no recoge todo el conocimiento de Crafter que recibe el organismo. Hay que declararlo o retirarlo antes de enviar la cifra. Además, los README aún no muestran M7.

## 1. Protocolo frente a lo ejecutado

| Comprobación | Resultado | Fuente |
|---|---|---|
| Semillas 1000–1009, 100 000 pasos del entorno cada una | Sí (1 000 001 y 1 000 000 pasos en total; la semilla 1004 da N + 1 por una sinergia, permitido) | Campos `semilla_base`, `pasos`, `pasos_entorno` de los 20 JSON |
| Opciones (`vista oficial`, `manual estricto`, `Equilibrado`, `sin_herencia`, `plazo_logico 40`, `contabilidad entorno`, sin mecanismos) | Sí, en los 20 JSON; `piezas_de_mundo` es `True` en la principal y `False` en la secundaria | Recálculo, sección 3 |
| Una sola ejecución por semilla | Compatible: las horas de modificación de los 20 JSON coinciden al segundo con la tabla de M7_RESULTADOS §3, y los ficheros entran en un único commit (`8a52a2f`) | `ls -l datos/evaluacion/m7_*.json`; `git log` |
| Latidos cortados | 0 en las 20 ejecuciones | JSON |
| Commit medido = etiqueta | `crafter-m7` es una etiqueta anotada (19:53:29), anterior al inicio (20:01:51), sobre `9e7abbf` | `git for-each-ref refs/tags/crafter-m7` |
| Commit del protocolo | El §1 pide «el commit resultante de fusionar `medicion/m7-protocolo`» (`a91f59a`). Se midió `9e7abbf`, dos commits después. Entre ambos no cambia `ida/` ni `herramientas/evaluar_crafter.py`: solo documentación, `datos/equivalencia/`, `datos/invariancia/referencia.json` y `herramientas/equivalencia.py` (la referencia por defecto) | `git diff --stat a91f59a 9e7abbf` |

El protocolo se retocó tras fusionarse (aprobación, §3 «Parámetros y aprendizaje» y G2, nota sobre Docker, glob `m7_100?`, §10), pero antes de medir, y nada de eso cambia opciones ni semillas.

## 2. Reproducción (semilla 1003)

- **Comando:** el del protocolo, ejecutado sobre la etiqueta en `git worktree` (`F:\tmp\r1\wt`). La salida se escribió en `F:\tmp\r1\m7_1003_repro.json`, no en `datos/`.

  ```
  F:\code\IdA\.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1003 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida F:\tmp\r1\m7_1003_repro.json
  ```

- **Entorno:** Python 3.15.1, numpy 2.5.4, crafter 1.8.3. No corría ningún otro proceso de IdA.
- **Resultado:** **idéntica.** Comparé el JSON entero, campo a campo y episodio a episodio, sin contar los tiempos de reloj (`tiempo_segundos`, `ms_por_*`, `t_segundos`): **0 diferencias**.

  | Medida | Publicado | Reproducido |
  |---|---|---|
  | Episodios | 345 | 345 |
  | Score | 17,97 % | 17,97 % |
  | Reward media | 7,5606 | 7,5606 |
  | Logros y Reward por episodio | — | iguales en los 345 |
  | Tiempo | 1493,13 s | 1607,86 s (solo cambia el reloj) |

## 3. Recálculo independiente

Script propio (`F:\tmp\r1\recalculo.py`, fuera del repositorio), sin `resumen_m7.py`. Usa los logros de cada episodio (`por_episodio[].logros`) y la definición de Hafner, $S=\exp(\frac{1}{22}\sum\ln(1+t_i))-1$ con $t_i$ en %.

| Medida | Principal: M7_RESULTADOS | Principal: R1 | Sin piezas de mundo: M7_RESULTADOS | Sin piezas de mundo: R1 |
|---|---|---|---|---|
| Episodios | 3523 | 3523 | 3966 | 3966 |
| Score (todos los episodios) | 17,53 % | 17,534 % | 15,63 % | 15,627 % |
| Desviación típica entre semillas (n − 1) | 0,79 | 0,786 (con n: 0,746) | 0,64 | 0,638 (con n: 0,605) |
| IC 95 % bootstrap estratificado | [17,13, 17,93] | [17,13, 17,94] (otra semilla del generador) | [15,28, 15,97] | [15,28, 15,95] |
| Reward media por episodio | 7,4947 | 7,4947 | 7,1844 | 7,1844 |
| Desviación típica de las medias por semilla | 0,1790 | 0,1790 | 0,1441 | 0,1441 |

Las 22 tasas por logro y las Scores por semilla coinciden. La única diferencia está en el JSON de cada semilla, de hasta 0,01 puntos (por ejemplo, 1008: 18,761 recalculado frente a 18,77). Viene de que `evaluar_crafter.py` redondea las tasas a dos decimales antes de calcular la Score (`herramientas/evaluar_crafter.py:375-380`). `resumen_m7.py` no hereda ese redondeo: su cifra global coincide con la mía.

## 4. Hallazgos

### Importantes

**I1. El manual estricto dice de dónde salen la madera y el retoño, y ninguna fuente lo cita.**
- **Dónde:** `ida/mundos/crafter/crafter_manual.json:392` (M05: `collect_sapling` → `COGER hierba`), `:410` (M07: `collect_wood` → `COGER arbol`) y `:652` (`nota_metas`, que lo reconoce como «interpretación del adaptador»).
- **Contraste:** el propio inventario lo atribuye al código, no al artículo (`docs/historico/INVENTARIO_CONOCIMIENTO_CRAFTER.md:93`: «El retoño sale de la hierba … Código (`data.yaml:64`). El artículo dice "saplings" pero no de dónde salen»). Además, son los hechos A15 y A16 del manual *ampliado* (código), no del estricto. Revisé el artículo (arXiv 2109.06780v2, versión HTML) y el README de `danijar/crafter`: ninguno dice que el retoño salga de la hierba ni la madera del árbol. Esto lo comprobó un lector web sobre el texto del artículo; la tabla F.1 no se pudo leer literal.
- **Por qué importa:** es conocimiento del código dentro de la configuración que se presenta como «estricta, con citas verificadas» (M7_PROTOCOLO §3), y contradice el README («aprende lo que el manual no dice (cantidades, herramientas, de dónde sale cada cosa)», `README.md:107`, `README.en.md:113`). Afecta a dos logros con tasa alta (`collect_sapling` 63,36 %, `collect_wood` 95,40 %) y a los que dependen de ellos (`place_plant`, toda la cadena de la madera).
- **Propuesta:** o la meta se queda solo con el logro y el objetivo se aprende (cambio de conducta: D17), o se declaran M05 y M07 en la entrada como «hechos sin cita, del código» y se corrige la frase del README. Sin uno de los dos, un revisor puede discutir el apelativo «estricto».

**I2. La observación dice qué casillas vecinas se pueden pisar, con la regla del código, y excluye la lava.**
- **Dónde:** `ida/mundos/crafter/adaptador.py:462-470`: solo se entregan como lugares (`suelo`) las vecinas cuyo material está en `constants.walkable` (`grass`, `path`, `sand`, `crafter/data.yaml:34-37`).
- **Contraste:** en Crafter el jugador sí puede entrar en la lava (`crafter/objects.py:96-97`: `walkable + ['lava']`), y ese movimiento lo mata (`objects.py:178`). Ni el artículo ni el README dicen qué materiales se pisan ni que se pueda entrar en la lava. La tabla F.1 solo dice «Flat ground …», y eso no está verificado literalmente. El inventario del proyecto lo clasifica como «Percepción» en una fila (`docs/historico/INVENTARIO_CONOCIMIENTO_CRAFTER.md:32`) y como «Código (`data.yaml:34-37`); percepción» en otra (:55).
- **Por qué importa:** es una regla del juego que llega en la observación, fuera del manual y de la entrada declarada. En particular, el organismo nunca recibe una casilla de lava como lugar al que moverse, y eso es un dato de seguridad. (En M7 murieron por lava 5 episodios de 3523, así que la lava aún mata por otra vía.)
- **Propuesta:** declararlo en la entrada, o entregar todas las vecinas sin criatura y dejar que el cuerpo aprenda con `avance` cuáles se pisan (cambio de conducta: D17).

**I3. `Perfil.escala` lleva constantes del código de Crafter que valen también con el manual estricto.**
- **Dónde:** `ida/mundos/crafter/adaptador.py:230`, `dano_previo = 100 · 2/9` («un golpe desconocido quita 2 de 9»).
- **Contraste:** 2 es el daño del zombi y de la flecha en el código (manual ampliado AN03 y AN04: `crafter/objects.py:308` y `:377`). Ni el artículo ni el README dan cifras de daño. El resto de `Escala` (`reserva`, costes) es diseño.
- **Por qué importa:** es un previo que viene del código y entra en la configuración estricta sin declararse.
- **Propuesta:** declararlo en la entrada como previo del código, o fijar un valor neutro y medirlo (D17).

**I4. Los README no muestran M7, y alguna frase de la entrada no se sostiene.**
- **Cifra principal:** sigue siendo «17,3–18,0 % … semillas 31 y 32» (`README.md:105`, `README.en.md:111`), y la sección de límites dice que la evaluación con 1000–1009 «se publicará» (`README.md:172`, `README.en.md:167`). Para enviar M7 hay que publicar 17,53 % ± 0,79 (IC 95 %: 17,13–17,93; 3523 episodios; 10 semillas reservadas) y la Reward 7,49 ± 0,18, con enlace a `docs/historico/M7_RESULTADOS.md`.
- **Tabla de mundos:** dice «IdA recibe la vista local oficial (9×7) en forma simbólica, sin píxeles ni estado oculto» (`README.md:94`). Con I1–I3 esa frase no se sostiene. Tampoco con estos detalles menores (ver M5): la luz del día llega como número exacto (`adaptador.py:476`, `ambiente["luz"]`) y no como brillo con ruido, y cada criatura lleva una identidad estable entre latidos (`adaptador.py:398-403`).
- **Propuesta:** reemplazar «sin estado oculto» por la lista de lo que recibe (ver la propuesta de entrada declarada, al final).

### Menores

**M1. Las comparaciones con otros agentes van en la misma frase que «sin entrenamiento», sin la diferencia de entrada al lado.** `README.md:105` compara con DreamerV2 (10,0 %), PPO (4,6 %) y el azar (1,6 %); son las cifras del artículo de Crafter. La aclaración de que IdA recibe la escena simbólica y conocimiento escrito a mano está cinco líneas más abajo (`README.md:120`). «Sin entrenamiento» es literal (no hay pesos aprendidos ni herencia), pero los parámetros se ajustaron a mano sobre Crafter con las semillas 31 y 32 (M7_PROTOCOLO §3). Propuesta: poner en esa misma frase «con escena simbólica, manual del artículo y parámetros ajustados a mano en el desarrollo». El README no compara con DreamerV3 ni con otros agentes actuales del ranking, salvo con la mención genérica de `README.md:120`. Me parece correcto no citar cifras sin fuente.

**M2. Cifras del README sin fuente o desfasadas.**
- **SPRING:** «hasta 270 USD por partida» y «5 partidas» (`README.md:118`) no tienen fuente en el repositorio; no verificado. Propuesta: citar el artículo de SPRING (Wu et al., 2023) con la página, o quitarlo.
- **Episodios:** «IdA, con 714 episodios» (`README.md:118`) viene de un grupo antiguo (`docs/historico/V1_VALIDACION.md:49`) y no cuadra con los 352 + 353 de la cifra principal. Con M7 serían 3523.
- **Duración de los episodios:** «unos 265-278 pasos de media» (`README.md:130`). En M7 son 283,85.
- **Logros de hierro y diamante:** «Los cinco logros de hierro y diamante» (`README.md:132`): son cuatro (`collect_iron`, `collect_diamond`, `make_iron_pickaxe`, `make_iron_sword`). En esa misma línea, la frase «aunque la planta casi siempre» está incompleta.
- **Tiempo por paso:** «unos 17 ms» por paso; en M7, 14,9–15,6 ms por paso del entorno (`tiempo_segundos` / 100 000).
- **README.en.md:** las mismas frases, en las líneas correspondientes.

**M3. Los JSON no guardan el commit ni las versiones.** `datos/evaluacion/m7_*.json` no lleva commit, versión de `crafter` ni de `numpy`; eso solo está en M7_RESULTADOS §1. `pyproject.toml:25` pide `crafter>=1.8` y no fija `numpy`. El `.venv` usa los paquetes del sistema (`pyvenv.cfg`: `include-system-site-packages = true`), y la imagen Docker no se probó (M7_PROTOCOLO §8). Propuesta: fijar `crafter==1.8.3` y `numpy==2.5.4` para reproducir M7, y que `evaluar_crafter.py` escriba commit y versiones en el JSON. Esto último es un cambio de herramienta sin cambio de conducta.

**M4. El entorno se parchea, aunque el protocolo dice «sin modificar».** `adaptador.py:278-285` sustituye `world.reset` para que `_chunks` sea un conjunto con orden de inserción, que hace falta para que sea repetible. La criatura que se retira se elige con un índice uniforme (`crafter/env.py:176`), así que la distribución del entorno no cambia. Aun así, M7_PROTOCOLO §2 dice «sin modificar». Propuesta: declararlo en una línea.

**M5. Rasgos de la observación que la imagen oficial no da tal cual.**
- **Luz:** la luz exacta (`adaptador.py:476`) y el cobijo derivado de ella (`:365`).
- **Identidad:** cada criatura lleva una identidad estable (`:398-403`).
- **Rasgo `agente`:** depende del tipo de objeto (`:458`; vale 1 para vaca, zombi, esqueleto y flecha).
- **De noche, menos:** la vista se reduce a la mitad (`:374-376`). Es más restrictivo que la imagen oficial, que de noche se oscurece con ruido, y lo respalda el artículo: «At night, the agent's view is restricted and noisy», 3.1.

Nada de esto es grave, pero hay que listarlo en la entrada.

**M6. Los nombres de los logros entran en la Onda.** `Efecto.mensaje` lleva «logro: …» (`adaptador.py:577`), y el actuador lo copia en la pieza `Accion` (`ida/core/actuar/actuador.py:81`). Ningún Componente lee esa clave: lo comprobé con `grep` sobre `ida/` y solo la escriben el actuador y `telemetria`. Pero ningún test lo impide, a diferencia de `causa_diagnostico` y `recompensa_diagnostico`, que vigila `tests/test_atribucion.py:127-143`. Los logros son `info`, no observación. Propuesta: no mandar el mensaje al organismo, o añadir un test como el de la atribución.

**M7. Lo que vigila `test_pureza`.** `tests/test_pureza.py` solo mira las constantes de texto de `nucleo`, `core`, `sistemas` y `s1`–`s3` (`:18`, `:44-60`). No mira identificadores, comentarios ni números, y en `ida/cuerpos` solo vigila los imports. Mi búsqueda propia de términos de Crafter fuera de `ida/mundos/crafter` encuentra:
- `ida/cuerpos/cuadricula/motor.py:40-43`: los nombres de las acciones de Crafter (`move_left`…, `do`, `sleep`, `noop`), y la locomoción `directa` «(Crafter)». Con `giro`, MiniGrid declara sus propios nombres.
- `ida/historico.py:27`: `mundo == "crafter"`, en la aptitud del linaje. No interviene con `--sin-herencia`.
- Solo comentarios en `odometria.py` y `proteger.py`.

No encontré nombres de criaturas ni materiales de Crafter en el código general. El recuento de piezas es correcto: el adaptador registra exactamente `Recinto` y `SalirDelRecinto` (`adaptador.py:483-484`). El cuerpo `Cuadricula` añade `ModeloDirecto` y `MapaLocal` (`ida/cuerpos/cuadricula/__init__.py:108`), compartidos con MiniGrid. Además, el adaptador monta los opcionales generales `Apetencia`, `Amenaza`, `Afrontar` y `Proteger`. Propuesta: declarar que el cuerpo de rejilla trae por defecto los nombres de las acciones de Crafter, o pasarlos como primitivas declaradas por el mundo, igual que con `giro`.

**M8. Verificación de las citas del manual.**
- `herramientas/verificar_manual.py` solo comprueba que la cita aparezca literalmente en el PDF o en el README. Necesita el PDF fuera del repositorio y no corre en los tests. Así no detecta una cita que no respalde el hecho, ni una que esté en otra fila de la tabla (`Stone in inventory.` sale en dos filas de la F.1). Su docstring da rutas antiguas (`ida/mundos/crafter_manual.json`, `:3-6`).
- No ejecuté esa herramienta porque el encargo no la pide y el PDF no está en el repositorio.
- Contraste semántico de los hechos estrictos con el artículo (versión HTML; la tabla F.1 llegó resumida, no literal):
  - P01–P07, P09–P14, R01–R12, N01–N04 y N06–N14: la cita respalda el hecho. R03 («Place Furnace: Stone in inventory.») es fiel al artículo, que no pide mesa; el juego sí la pide, así que el manual se queda corto, no se pasa.
  - P08 (`arbol` UTIL): cita la lista de recursos («saplings, wood, stone…»), que no habla de árboles. La relación árbol → madera es la de I1.
  - N05: la cita solo respalda la parte de los zombis; la de la vista está en la frase anterior del artículo. Basta con ampliar la cita.
  - Las metas M01–M22 citan el nombre del logro (figura 4). La correspondencia logro → (verbo, objetivo) es del adaptador; ver I1.

**M9. Episodios cortados por el presupuesto.**
- **Principal:** 11 episodios terminan vivos y cuentan en el denominador de la Score. 9 son el último episodio de una semilla, cortado por el presupuesto (`evaluar_crafter.py:247-252`). El análisis no separa los otros 2 (semillas 1006 y 1008), que pueden haber llegado al límite de 10 000 pasos.
- **Sin piezas de mundo:** también 11.
- **Efecto:** conservador (baja la Score muy poco). Propuesta: declararlo en una línea.

### Lo que se comprobó y está bien

- La posición absoluta no llega al organismo. `jugador.pos` solo se lee en `_real` (`adaptador.py:340-343`), y `tests/test_trayectoria_crafter.py` fija quién llama a `_real` y que nada de `ida` fuera de `mundos` lea el error de posición.
- La recompensa y la causa diagnóstica solo van a la herramienta de medición (`tests/test_atribucion.py:127-168`).
- Sin herencia: cada episodio crea una `Memoria` nueva con el manual y no hereda legado (`evaluar_crafter.py:228-243`). No revisé exhaustivamente si algún estado global persiste entre episodios; queda como no verificado, aunque la reproducción idéntica lo hace improbable para una misma secuencia.
- La fórmula de la Score es la de Hafner (`evaluar_crafter.py:112-118`, tasas en %).
- Las piezas propias registradas son 2, como se declara.
- La comparación pareada (+1,80 puntos por las 2 piezas, IC [1,42, 2,17]) no se recalculó; queda como no verificada por R1.

## 5. Propuesta de entrada declarada para el envío

> Escena simbólica de la vista local oficial (9×7; de noche, 5×5), con la clase de cada casilla y criatura, identidad estable de cada criatura, luz del día como número, inventario y vitales. Sin posición absoluta (integración de trayectoria propia). Casillas vecinas transitables según `constants.walkable` de Crafter (excluye la lava). Manual de 62 hechos del artículo y el README con citas, más la correspondencia logro → acción del adaptador (incluye «retoño de la hierba» y «madera del árbol», sin cita). Previo de daño de 2/9 tomado del código. Nombres de las acciones del entorno. 2 piezas escritas para Crafter (`Recinto`, `SalirDelRecinto`). Parámetros ajustados a mano con las semillas 31 y 32; sin entrenamiento ni herencia entre episodios. Entorno `crafter` 1.8.3 con el orden de `_chunks` fijado para que sea repetible (misma distribución).
