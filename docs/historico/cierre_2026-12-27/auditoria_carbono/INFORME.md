# Auditoría del núcleo v2 (`origin/nucleo/sueno-ineludible`, `17714b5a`)

**Fecha:** 26/12/2026. **Sospechas previas a leer `ESTADO.md` y D23:** `auditoria/00_sospechas_previas.md`.
**Pruebas mínimas (9/9 en verde, 2,6 s, 1 proceso):** `..\IdA\.venv\Scripts\python.exe -m pytest -q auditoria/test_hallazgos_v2.py`.
**Diagnóstico corto ejecutado (54,4 s, 1 proceso, semilla 7050, plazo lógico 40, 0 latidos cortados):** `..\IdA\.venv\Scripts\python.exe auditoria/medir_coste_7050.py` (`auditoria/resultados_7050.json`).

---

## 1. Fallos del núcleo v2 (ordenados por gravedad)

### F1 · Despertar ciego: `_dormir` despierta al soma después de omitir S1, S2 y S3, y choca en bucle con el sueño ineludible
- **Dónde:** `ida/core/latido.py:165-185` y `380-392`; `ida/core/actuar/tribunal_v2.py:42-79`; `ida/core/memoria/valor_actos.py:221, 276, 295`.
- **Qué ocurre (comprobado):** Cuando `obs.dormido` es `None` (`minimo`, `archivos`), el latido entra en `if soma.dormido: self._dormir(ctx)`. Si `_dormir` despierta por alarma (`peligro >= 0.6` o `alimentacion <= 15.0`) o por descanso (`descanso >= 95` y `energia >= 85`), pone `soma.dormido = False` y retorna **sin ejecutar la rama `else:` donde laten S1, S2 y S3**. En el paso 6, `TribunalV2.reactiva` ve `not ctx.soma.dormido`, lee `onda.ev("ValorActo")` (**vacío**), asigna `[0.0, 0.0, 0.0]` a todos los actos del `Repertorio` y **elige al azar uniforme**, ignorando `Q`, miedo, novedad y cansancio justo en el latido de alarma. *(Nota: `tests/test_nucleo_v2.py:1148` solo pasaba con `dormir|sesgo = 2.0` gracias a este fallo; con `T = 0,03`, si S1 corriera, elegir otro acto tendría probabilidad $< 10^{-27}$).*
- **Agravante con encargo 84 y discrepancia con D23:** (1) Con `min(energia, descanso) <= 5.0` y alarma activa, despierto `ineludible` obliga a `dormir`, y al latido siguiente `_dormir` despierta por alarma y sortea a ciegas en bucle. (2) En el latido siguiente, `_cerrar_sueño` modifica `sec.pesos` (`valor_actos.py:295`) **antes** de que `_fuera_de_politica` evalúe el acto elegido al despertar (`valor_actos.py:276`), contradiciendo su propio invariante (`línea 221`).
- **Prueba mínima:** `test_fallo2_despertar_por_alarma_omite_s1_s2_s3_y_sortea_a_ciegas_en_bucle`.
- **Dato medido y coste estimado:** En `minimo` (semilla 7050, 3 linajes × 6 vidas = 18 vidas, 746 latidos), **155 de 746 latidos (20,8 %)** son despertares ciegos con valoración `[0, 0, 0]`. **Coste estimado** *(no medido con arreglo)*: 15–35 % de supervivencia en `minimo` y `archivos` (explica que `minimo` caiga de 102 latidos en vida 1 a 81 en `ESTADO.md`). Nulo donde el mundo fija `obs.dormido` o no duerme.

### F2 · Ceguera al daño recibido al dormirse o durante el sueño, y trampa mortal `ineludible` junto al depredador
- **Dónde:** `ida/s1/reaccionar/valor_presente.py:163-177`; `ida/mundos/pradera/adaptador.py:199-216`; `ida/core/latido.py:184`.
- **Qué ocurre (comprobado):** Contrasta con D23 (`docs/DISENO_COMPONENTES.md:353`: todo daño sin necesidad agotada actualiza `Peligro`, incluida la muerte):
  1. **Al entrar al sueño (`valor_presente.py:163-167`, general):** si un agente en `cerca` daña al cuerpo en el mismo paso en que elige `dormir`, el latido siguiente entra con `ctx.soma.dormido == True`: `ValorPresente.aprender` salta `sec.contacto` **y en la línea 167 sobreescribe `sec.previo[0]` con la vitalidad ya reducida**, borrando ese daño para siempre.
  2. **Durante el sueño en `Pradera` (`pradera/adaptador.py:199-216`):** mientras `env.dormido` es `True`, `observar()` entrega `entidades=[]`. Si un lobo estaba a distancia $\ge 3$ al dormirse (`cerca=[]`), se acerca durmiendo y muerde (`-66,7 %` de vitalidad, despertándola o matándola), al despertar `Repertorio` ya ve `"lobo"` en `cerca`, pero `ValorPresente` consulta `sec.previo` (`cerca=[]`, `acto=None`), llama a `sec.contacto([], ...)` y **aprende `dano["lobo"] = 0,0`** (incluso si muere devorada durmiendo).
  3. **Trampa con `ineludible` (`latido.py:184` + `entorno.py:768, 871`):** si el lobo despierta de un mordisco a IdA antes de cumplir 10 pasos dormida (`energia` sigue en `0 <= 5`), `ineludible` le prohíbe `alejarse:lobo` y la obliga a volver a dormirse a los pies del lobo, que la remata 5 pasos después (`ESPERA_MORDISCO = 5 < 10`).
- **Pruebas mínimas:** `test_fallo1a_dano_al_dormirse_se_pierde_en_valor_presente` y `test_fallo1b_pradera_mordisco_durmiendo_no_ensena_peligro_y_repite_sueno_ineludible_hasta_morir`.
- **Dato medido y coste estimado:** En `minimo` (semilla 7050, 18 vidas) se pierden **55 mordiscos de lobo** al dormirse (3,1 por vida). En `pradera` (8 vidas cortas, semilla 7050) los 9 mordiscos ocurrieron despierta; en lotes largos (40 × 50) **estimamos** *(sospecha razonada)* que cuesta 80–200 pasos medios en `Pradera` (y muertes nocturnas en `Crafter` y `minimo`), sobre todo en linajes tempranos que mueren durmiendo sin legar `dano["lobo"]`.

### F3 · Desalineación de escalas del sueño (`confort = 60`, despertar en `100`, `APRIETA = 0,5` y sin `_cansancio` en `_cerrar_sueño`)
- **Dónde:** `ida/core/memoria/valor_actos.py:73-78, 251-258`; `ida/cuerpos/cuadricula/core/sentir/repertorio.py:72, 162, 279`; `ida/mundos/pradera/perfil.py:24`; `ida/mundos/crafter/adaptador.py:226`.
- **Qué ocurre (comprobado):** `Repertorio` ofrece `"dormir"` siempre (incluso con `energia` entre 60 y 89, donde `deficit("cansancio") == 0`), `_cerrar_sueño` no aplica `_cansancio` cuando dormir no alivia nada (contradiciendo D23: *"lo que no hace efecto pierde fuerza"*), `"siento:cansancio"` solo aparece por debajo de `energia = 30` (`deficit > 0,5`), y el mundo retiene al cuerpo dormido hasta `energia = 100` (`9/9`). Los últimos 30 pasos obligatorios (`60 → 100`) dan **0 alivio de cansancio** mientras suben hambre y sed. Esto crea dos regímenes patológicos (explicando M12 y las 18 974 peticiones del 84): o `dormir|sesgo > 0` provoca decenas de micro-siestas inútiles con `energia >= 6`, o las pérdidas de hambre/sed durante esas siestas sin `siento:cansancio` hunden `dormir|sesgo < 0` y el linaje deja de dormir hasta `energia = 0`.
- **Prueba mínima:** `test_fallo3_dormir_con_energia_sobre_confort_da_recompensa_negativa_y_envenena_sesgo`.
- **Dato medido y coste estimado:** En `pradera` (semilla 7050, 2 × 4 = 8 vidas, 303 sueños), el **95,4 % de los sueños (289/303)** se iniciaron con `energia >= 6` (`deficit == 0`), el **97,0 % (294/303)** sin `siento:cansancio`, y el **26,4 % (80/303)** tuvieron recompensa neta negativa. **Coste estimado:** 150–300 pasos en `Pradera` y pérdida directa de vigilia útil en `Crafter`.

### F4 · En `Crafter` con v2: constantes vitales tratadas como objetos en la mano, `cobijo` solar en `impulso` y defensa innata empujando sin golpear
- **Dónde:** `ida/mundos/crafter/adaptador.py:227, 345, 456, 527`; `ida/cuerpos/cuadricula/core/sentir/repertorio.py:217-218`; `ida/cuerpos/cuadricula/motor.py:111, 218`; `ida/s1/reaccionar/valor_presente.py:124-129, 183`.
- **Qué ocurre (comprobado):**
  1. `obs.inventario` pasa `player.inventory` sin filtrar, por lo que `Repertorio` crea en casi todo latido cuatro falsos objetos llevados (`llevo:health`, `llevo:food`, `llevo:drink`, `llevo:energy`) que entran en S2, fragmentan `contexto` de novedad, falsean `firma` de cansancio y diluyen `ALFA / len(rasgos)`.
  2. `Perfil.necesidades` incluye `cobijo` (`daylight * 100`, sin `Recinto` montado en v2): cada atardecer resta `-0,98` exógeno al retorno de cualquier acto y cada amanecer suma `+0,98`. Además, `_efecto.delta` omite `comida`, `agua` y `cobijo`, desajustando `ValorActos.aprender_ultimo` (`valor_actos.py:331`).
  3. Como `Verbo.ATACAR in MundoCrafter.verbos()`, `ValorPresente` **sí suma `+0,25` (`empuje_defensa`) a `tocar:zombi`**, pero `tocar:zombi` es `Verbo.MOVER` (`[move_*]` sin `"do"`), que en Crafter **no ataca: acerca/empuja contra el zombi**, mientras `MotorCuadricula.actos_sobre_cosa` no ofrece `atacar:zombi`.
- **Prueba mínima:** `test_fallo4_crafter_v2_contamina_llevo_impulso_cobijo_y_empuja_tocar_zombi_sin_atacar`.
- **Coste estimado:** Muy alto en `Crafter` (explica que en M6/`ESTADO.md` la v2 quede en 0,85 % de Score, por debajo del azar 1,27 %, y muera por zombis la primera noche).

### F5 · Mapa del `Repertorio` (`puerta` abierta/cerrada, `bloqueadas` fantasma, giro dinámico), traza congelada en pausas y deriva del `Arquetipo`
- **Dónde:** `ida/cuerpos/cuadricula/core/sentir/repertorio.py:113-121, 266, 283`; `ida/cuerpos/cuadricula/motor.py:173-180`; `ida/core/memoria/valor_actos.py:238`; `ida/core/latido.py:394-410`.
- **Qué ocurre (comprobado):**
  1. En `MiniGrid`, puerta abierta y cerrada sin llave comparten `clase = "puerta"`: junto a una abierta, `"puerta"` entra en `pasables` (tratando puertas cerradas a distancia $\ge 2$ como pasillo libre en el BFS) y se sigue ofreciendo `usar:puerta` con iguales rasgos (volviendo a cerrarla). En `KeyCorridorS3R2` (semilla 7050, 18 vidas), `puerta` contamina `pasables` en **18/18 vidas (100 %)** y cierra puertas ya abiertas **39 veces (2,2/vida)**.
  2. `bloqueadas` solo se limpia a distancia 1 (`lugares`): una casilla vista despejada a distancia $\ge 2$ tras apartarse un agente sigue bloqueada en el BFS (**2/8 vidas = 25 %** en `Pradera`, semilla 7050).
  3. Si `MapaLocal` (aún montado en v2) activa `dinamico = True` con `locomocion="giro"`, `MotorCuadricula` gira sin avanzar (`exito=True`), pero `firma` ignora `orientacion` y `ValorActos._cansancio` castiga el giro.
  4. `sec.traza` no decae en latidos sin acto (`actos == []` en `Camara`, o durante $K$ pasos de sueño); y en mundos sin `rasgos_declarados`, `_indicadores` mide siempre `peligro = 0.0` (`contadores["miedo"] = 0`), haciendo que `Arquetipo.mutar` derive `neuroticismo` hacia `0,15` y `apertura` hacia `0,85`.
- **Pruebas mínimas:** `test_fallo5a_...`, `test_fallo5b_...`, `test_fallo5c_...`, `test_fallo5d_...`.

---

## 2. La pregunta de fondo: por qué el linaje pierde la mesa en Crafter (50 % → 8 %, y 79 % con premio + sin novedad heredada)

Son **cuatro mecanismos acoplados**, y las cifras que ya tenéis en `ESTADO.md` (semilla 7035) separan los dos primeros:

1. **Motivo (`r <= 0` real):** En Crafter, `place_table` (y el pico/piedra/horno) da **alivio homeostático nulo** (comer vacas en 3 golpes a mano, beber y dormir no requieren mesa; incluso `wood_sword` ahorra solo 1 golpe decenas de pasos después, barrido por el desgaste metabólico y la deriva solar de `cobijo`). En la vida 1 se fabrica (50 %) únicamente porque la novedad de S2 (`+0,25` = `8,33` unidades de `T = 0,03`, $\times 4154$ en odds) vence a `Q = 0`.
2. **Herencia doble (`Q < 0` + `familiaridad` sin tope):** Al heredar sin premio, `SECCION` pasa un $Q(\text{place\_table}) < 0$ aprendido del desgaste de los pasos invertidos (eso explica **53 % sin herencia → 29 % sin `familiaridad`**), y `SECCION_VECES` suma `veces` sin techo apagando el `+0,25` de S2 (**29 % → 8 %**).
3. **Asignación de mérito rota en cadenas de descubrimiento (`W` + corte de traza):** Aunque un acto posterior a la mesa diera $r > 0$, los eslabones intermedios (`make_wood_pickaxe`/`sword`, `recorrer`) también se eligen por novedad ($Q$ no máximo), por lo que **Watkins (`W`) borra la traza de `place_table` a cero**. En `KeyCorridorS3R2` (semilla 7050), `W` corta el **78,5 %** de los pasos TD ($(1 - 0,785)^5 = 0,046\text{ \%}$ de sobrevivir 5 pasos); y sin `W`, `TRAZA_MINIMA = 0,01` borra la traza en el paso 19 ($0,776^{19} = 0,008$).
4. **Forma lineal aditiva de `Q(acto, rasgo)`:** Que el premio directo en $k=0$ (`place_table`) sin `familiaridad` suba al **79 %** demuestra que para $k=0$ la representación lineal **sí retiene** la conducta. Su límite aparece en $k \ge 1$ (bootstrapping TD(0) $\gamma \max_{a'} Q(s', a')$): `place_table` añade `junto:mesa` pero suele apagar `llevo:wood`, y `ALFA / len(rasgos)` reparte el peso entre ~10–14 rasgos activos (incluidos `sesgo`, `veo:*` y los 4 falsos `llevo:*`).

**Qué dato separa limpiamente (3) de (4):** En el prototipo de Crafter con fabricar (`nucleo_sin=("familiaridad",)`), mover el premio artificial `+0,5` **un solo eslabón adelante** ($k = 1$: dar `+0,5` la primera vez que fabrica `wood_pickaxe` o `wood_sword`, que exigen `junto:mesa`, dando `0` a `place_table`), y medir `place_table` en vidas 41–60 con y sin `"trazas"` (semilla 7054, 16 × 60):
- Si con `W` activo cae a ~29 % y al apagar `"trazas"` sube $\ge +20$ puntos, domina **el corte de mérito de Watkins (3)**.
- Si aun sin `"trazas"` y con $Q(\text{make\_wood\_pickaxe}) > 0$ ya aprendido, $\max_a Q(s_{\text{post-mesa}}, a) \le \max_a Q(s_{\text{pre-mesa}}, a)$, domina **la interferencia de `Q` lineal sin conjunciones (4)**.

---

## 3. Tres cambios propuestos (por orden)

### 1. Valorar al despertar y registrar en `Peligro` el daño recibido entrando o estando en sueño (corrige F1 y F2)
- **Cambio:** En `Organismo.latir`, si `_dormir` despierta al soma, ejecutar a continuación `S1 → S2 → S3` (y no imponer `ineludible` sobre una alarma activa); en `ValorPresente`, no sobreescribir `sec.previo[0]` mientras `soma.dormido` sea `True` y atribuir el daño sufrido durante/al entrar al sueño a la unión de `cerca` previo y `cerca` al despertar (percibiendo contacto en mordisco en `Pradera`).
- **Por qué es general:** Ningún animal actúa despierto sin valorar ni ignora la nocicepción de un ataque recibido durmiendo; cero nombres de mundos o criaturas.
- **Qué se rompería:** Cambia la huella de `minimo` y `pradera` (en `test_nucleo_v2.py:1148` habrá que bajar `dormir|sesgo` de `2.0` a `0.1`, pues el test dependía del bug `[0,0,0]`). Mundos sin sueño, idénticos acto a acto.
- **Prueba más barata que lo refute:** Semilla `7052`, plazo 40, 16 linajes × 40 vidas (cuentan 21–40) en `minimo` y `pradera` (`contrato=2`, sin manual). **Refutado** si `minimo` no sube al menos **+12 %** en latidos medios (IC 95 % inf. $> 0$) o si `pradera` cae más de **−50 pasos**.

### 2. Inhibir `dormir` sin déficit de descanso e higienizar rasgos físicos en `Repertorio` (corrige F3, F4a y F5.1–2)
- **Cambio:** (a) Ofrecer `dormir` solo cuando alguna necesidad de energía/descanso del `Perfil` tenga `deficit > 0` (elimina el 95,4 % de sueños parásitos sobre `confort` sin constantes nuevas). (b) Excluir de `llevo:` las claves que sean constantes vitales (`obs.vitales`), limpiar `bloqueadas` a cualquier distancia cuando la casilla vista sea `pasable` y sin cosa encima, y distinguir `datos["estado"]` en la clase percibida cuando el sensor lo entregue (puerta abierta vs cerrada).
- **Por qué es general:** Opera solo sobre `Perfil.necesidades`, `obs.vitales`, `pasables`, `cosas` y `datos["estado"]`.
- **Qué se rompería:** Regenera `huella_cuadricula.json` en tareas con puertas o sueño; en `MiniGrid` separa los pesos de `puerta` abierta y cerrada.
- **Prueba más barata que lo refute:** Semilla `7053`, plazo 40, 16 × 40 vidas (cuentan 21–40) en `pradera` y `MiniGrid-KeyCorridorS3R2-v0`. **Refutado** si en `pradera` los sueños con $r < 0$ no bajan al **`< 10 %`** o no gana **`+100` pasos**, o si en `KeyCorridorS3R2` los cierres de puertas abiertas no caen a **`0`** o el éxito baja más de **`−3,0` puntos**.

### 3. Traza asimétrica de descubrimiento: propagar a trazas previas solo la mejora sobre $\max_a Q(s_t, a)$ en actos fuera de política
- **Cambio:** En `ValorActos._td` (sin parámetros nuevos y decayendo `sec.traza` también en pasos sin acto): cuando el acto $a_t$ no era `mayor_q`, actualizar $(s_t, a_t)$ con su error completo $\delta_t = r_t + \gamma V(s_{t+1}) - Q(s_t, a_t)$, pero si $r_t + \gamma V(s_{t+1}) > \max_a Q(s_t, a)$, **no borrar `sec.traza`**, sino actualizar las trazas previas con el excedente real $\delta_t^{\text{prev}} = r_t + \gamma V(s_{t+1}) - \max_a Q(s_t, a) > 0$; si no supera el máximo previo, cortar `sec.traza.clear()` como Watkins. (Combinable con curiosidad no heredada, encargo 83).
- **Por qué es general:** Conserva íntegra la protección de Watkins contra castigos exploratorios (tocar lava corta la traza porque $\delta_t^{\text{prev}} \le 0$), pero deja pasar hacia atrás los descubrimientos genuinos que elevan $V(s_t)$ a través de cadenas guiadas por curiosidad.
- **Qué se rompería:** En entornos muy estocásticos donde una recompensa fortuita infle puntualmente $r_t + \gamma V(s_{t+1}) > \max Q$, propagará optimismo hacia atrás (riesgo clásico de *maximization bias*).
- **Prueba más barata que lo refute:** Semilla `7055`, plazo 40, 16 × 60 vidas (cuentan 41–60) en `MiniGrid-KeyCorridorS3R2-v0` y `MiniHack-Room-Monster-15x15-v0` (para vigilar que no pierda la protección de `W`), más la prueba de $k=1$ en Crafter. **Refutado** si `Room-Monster` cae más de **`−4,0` puntos**, o si en la prueba $k=1$ de Crafter no sube `place_table` al menos **`+15` puntos** frente a Watkins `W`.
