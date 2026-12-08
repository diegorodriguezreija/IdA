# Paso L2b: que la herencia no fije supersticiones (diagnóstico y ablación; paso detenido)

Encargo del 8/12/2026, autorizado por el autor. Rama `conducta/linaje-l2b` desde `main` (`cc99b16`). Criterios fijados antes
de medir en [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md) (`4e03fb6`). **Resultado: la regla del punto 3 manda parar.** Sin L2, la
mediana de E es < 0 en DoorKey-8x8 y en Unlock, así que no se hace el cambio L2b (puntos 4 a 6).

## 1. Diagnóstico de código

### 1.1 Por qué un intento fallido no rebaja «UTIL» y por qué el peso heredado crece

- **No hay vía de refutación de UTIL.** `Proposiciones.aprender` solo *confirma* UTIL con COGER o USAR **con éxito**
  (`ida/nucleo/memoria/proposiciones.py:387-388`). Si la acción falla, no se ejecuta ninguna rama: ni `refutar` ni nada
  más. Un COGER sobre una pared falla (el inventario no sube, `ida/cuerpos/cuadricula/motor.py:175-176`) y no deja
  evidencia en contra. Solo deja el registro S1 `COGER pared` y, en S3, un intento fallido.
- **USAR «tiene éxito» aunque no haga nada.** En la cuadrícula, `Motor.juzgar` solo exige efecto a COMER, COGER y MOVER.
  USAR es un éxito siempre que se ejecuten sus primitivas (`motor.py:182`). Un USAR sobre una pared confirma
  «pared UTIL» (`proposiciones.py:388`, `obtenido or clase`). Por inferencia, ocurre lo mismo con la llave y con la puerta
  cerrada: vidas que nunca cogen la llave terminan con `llave UTIL` y `puerta_con_llave UTIL` a 0,405, lo que exige una
  confirmación propia. Esto se ve en los linajes 201–210: el legado lleva registros `USAR pared`, y una vida con una sola
  confirmación deja `c_exp` = 0,3 + 0,15 · 0,7 = 0,405, que es la confianza heredada.
- **El peso crece en cada generación que lo confirma.** `Proposicion.evidencia_linaje` (`proposiciones.py:126-145`) solo
  atenúa lo heredado (×0,5) si la generación tocó la clase **sin confirmarla** (`:139-140`), y suma 0,5 por cada
  confirmación propia (`:141`). Una vida que hace un USAR sobre una pared suma 0,5 y no atenúa nada. La confianza queda en
  la media de 0,405 y 0,405. Medido en `main` con herencia, linajes 201–210:

  | Tarea | Peso de «pared UTIL» en el legado, g1 / g5 / g10 / g20 (media; máximo en g20) | Confianza en g20 |
  |---|---|---|
  | DoorKey-8x8 | 0,85 / 2,85 / 5,35 / 10,35 (10,5) | 0,405–0,414 |
  | Unlock | 1,15 / 3,70 / 6,33 / 12,78 (15,5) | 0,405–0,475 |

- **Lo heredado diluye lo propio.** En la hija, el previo pesa `w_her` frente a `1 + confirmaciones + refutaciones`
  (`proposiciones.py:86-91`). Con `w_her` ≈ 10, incluso una refutación propia apenas movería la confianza.
- **Consecuencia para la conducta: ninguna en estas tareas.** La confianza no llega a 0,5, que es el umbral de creencia de
  `Valoracion.cree` (`ida/s1/sentir/valoracion.py:72-76`). Por eso «pared UTIL» no da el rasgo `recurso` ni Sentencia
  (`ida/s3/interpretar/sentencia.py:24`, que exige DEMOSTRADA). Es una superstición que crece en peso sin decidir nada. La
  ablación (§2) lo confirma: E es idéntica con L2 y sin él.

### 1.2 Crafter con herencia (31h de la equivalencia): solo informa

Sí: en el legado de referencia (`datos/equivalencia/legado_herencia_31.json`, 12 legados, rebase tras T) también crecen
los pesos de hipótesis no demostradas, por el mismo mecanismo:

| Previo | g1 (confianza / peso) | Máximo de peso (generación) |
|---|---|---|
| `place_table UTIL` | 0,635 / 2,0 | 0,876 / 22,5 (g11 y g12) |
| `vaca NUTRITIVO` | 0,405 / 0,5 | 0,405 / 3,5 (g10); la confianza no se mueve en 12 generaciones |
| `place_stone UTIL` | 0,494 / 1,0 | 0,517 / 3,0 |
| `agua NUTRITIVO` | 0,494 / 1,0 | 0,918 / 14,1 (g12) |

## 2. Ablación: herencia sin L2 (`efeafe3`) frente al control de `main`

- **Comando** (worktrees desprendidos en `efeafe3` y en `cc99b16`, cada uno con su propia herramienta):
  `evaluar_minigrid.py --semilla S {--herencia | --herencia-control} --generaciones 20 --plazo-logico 40 --quiet --sin-manual --entorno MiniGrid-DoorKey-8x8-v0 --entorno MiniGrid-Unlock-v0`.
- **Semillas:** S = 201–210, 10 linajes por brazo. Se midieron 3 en paralelo el 8/12/2026.
- **Datos:** `datos/evaluacion/minigrid/linaje/l2b/ablacion/`, con el lanzador `lanzar.py` y el análisis `analizar.py`
  (scipy 1.18.1).
- **Integridad:** OK. 0 latidos cortados, 20 generaciones, árbol limpio, semillas por generación idénticas entre cada
  linaje y su control, y el control sin herencia. La g1 es igual en los brazos: 10/10 éxitos en DoorKey y 5/10 en Unlock.
- `main` con herencia (L2 encendido) se midió también, solo como información.

E por linaje en g2–20 (201 a 210), emparejado con el control de `main`:

| Brazo | Tarea | E | Suma | Mediana | Wilcoxon E < 0, p | Éxitos g2–20, herencia / control |
|---|---|---|---|---|---|---|
| Sin L2 (`efeafe3`) | DoorKey-8x8 | −16, −17, −17, −16, −13, −19, −19, −15, −18, −19 | −169 | **−17** | 0,00098 | 0 / 169 |
| Sin L2 (`efeafe3`) | Unlock | −7, −6, −10, −13, −8, −11, −6, −6, −8, −10 | −85 | **−8** | 0,00098 | 0 / 85 |
| Con L2 (`main`) | DoorKey-8x8 | idéntica a la fila de `efeafe3` | −169 | −17 | 0,00098 | 0 / 169 |
| Con L2 (`main`) | Unlock | idéntica a la fila de `efeafe3` | −85 | −8 | 0,00098 | 0 / 85 |

**Regla 3 aplicada: segunda rama.** La mediana de E es < 0 en las dos tareas con L2 apagado: **PARA**. L2 no aporta nada a
la caída en estos linajes (E es idéntica linaje a linaje).

## 3. Qué produce la caída (diagnóstico, sin cambio)

Hitos de las vidas g2–20 (190 vidas por brazo):

| Brazo | DoorKey: cogen la llave / abren la puerta | Unlock: cogen la llave / abren la puerta |
|---|---|---|
| Herencia, sin L2 o con él | 0 / 0 | 0 / 0 |
| Control | 190 / 170 | 186 / 85 |

En `efeafe3` el legado no lleva proposiciones ni previos. Lleva registros S1 y los **requisitos** que la g1 vio cumplirse:
`COGER llave` (efecto llave +1, 1 éxito, confianza 0,014) y, en DoorKey, `USAR puerta_con_llave`.

Mecanismo, por lectura de código:

1. El requisito heredado pone a 0 la incertidumbre del par (`Requisitos.incertidumbre`,
   `ida/s3/interpretar/requisito.py:244`), sea cual sea su confianza.
2. El balbuceo de curiosidad (M6b) solo prueba pares con incertidumbre > 0 (`perseguir_metas.py:541-544`).
3. Sin manual no hay metas que pidan la llave.

La hija hereda los medios sin una meta que los use, y pierde la curiosidad que en el control lleva a coger la llave, abrir
la puerta y encontrar la meta. Por tanto, la caída viene de los requisitos heredados, no de «la meta sin los medios»:
`efeafe3` no hereda ninguna meta y cae igual.

Comprobación en la semilla 31 (diagnóstico, no es puerta):

- **Configuración:** `main` con herencia, quitando del legado una sola parte al heredar.
- **Script:** `datos/evaluacion/minigrid/linaje/l2b/diag_31.py`.
- **Ejecución:** 6 linajes en paralelo, con 0 latidos cortados.

| Se quita del legado | DoorKey-8x8, g2–20: éxitos / con llave | Unlock, g2–20: éxitos / con llave |
|---|---|---|
| Nada | 0 / 0 de 19 | 0 / 0 de 19 |
| Registros | 0 / 0 | 0 / 0 |
| **Requisitos** | **14 / 19** | 1 / 17 |

**Para la revisión (no implementado):** L2b, tal como está encargado (extinción y atenuación de UTIL no demostrado), no
toca esta causa. La vía que señalan los datos es que un requisito heredado y aún no vivido no cierre la incertidumbre de
la curiosidad: lo heredado como previo, no como algo ya probado, en la línea de «lo heredado pesa menos que lo vivido».
Las dos observaciones de §1.1 (USAR sin efecto cuenta como éxito; un fallo no refuta UTIL) siguen siendo ciertas y quedan
anotadas, pero hoy no deciden conducta en MiniGrid.

## 4. Lo que no se hizo

- Puntos 4 a 6: no se hizo ni el cambio ni la puerta, y no se midieron las firmas.
- No se usaron las semillas 61–62 ni 119–121.
- No cambia el código de `ida/`, así que la equivalencia no cambia.
