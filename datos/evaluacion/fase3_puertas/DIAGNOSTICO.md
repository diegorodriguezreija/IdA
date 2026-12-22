# Fase 3 · Diagnóstico: por qué IdA no abre las puertas en KeyCorridor

> Rama `docs/diagnostico-puertas` (desde `origin/main` `daa8f4b5`). Encargo 62, parte B. Fecha: 22/12/2026.
> Solo diagnóstico; sin implementar cambios en `ida/`.
> Datos guardados: pilotos de `fase2_panel` (`datos/evaluacion/fase2_panel/datos/s3r2_main_{31,32}.json.gz`, 250 ep.) y
> encargo 61 A (`conducta/exploracion-modos`, `medicion_3_1/datos/main/mg_KeyCorridorS3R2-v0_{31,32}.json.gz`, 60 ep.).
> Instrumentación adicional de solo lectura (sin cambiar conducta): 30 episodios de `MiniGrid-KeyCorridorS3R2-v0` en
> `origin/main`, semilla de desarrollo 31, con manual, plazo lógico 40 (3 538 latidos totales; 0 cortados).

---

## 1. Datos guardados (el síntoma)

| Conjunto (`MiniGrid-KeyCorridorS3R2-v0`, `main`, con manual) | Episodios | Éxitos | Sin abrir ninguna puerta | 1.ª puerta abierta (mediana, pasos) | 1.ª llave (mediana, pasos) |
|---|---:|---:|---:|---:|---:|
| `fase2_panel` (semillas 31 + 32) | 250 | 94 (37,6 %) | 39 (15,6 %) | 169 | 173 ($n = 99$) |
| Encargo 61 A (semillas 31 + 32) | 60 | 24 (40,0 %) | 13 (21,7 %) | 169 | 175 ($n = 25$) |

En los 250 episodios del piloto, la mediana de casillas visitadas es solo **5,0** (el pasillo central sin entrar en las
habitaciones) y el **62,4 %** agotan los 270 pasos. Una vez cogida la llave, IdA resuelve el resto en solo **21,4 pasos**
de media (`INFORME_PILOTOS.md`, §2): casi todo el episodio se pierde **antes** de abrir las puertas sin llave.

---

## 2. Qué pasa en los latidos con puerta a la vista o al alcance (30 ep., semilla 31)

En 30 episodios instrumentados de `KeyCorridorS3R2` (3 538 latidos totales):
- Puerta cerrada sin llave (`puerta`, `estado == "cerrada"`): a la vista en **2 842 latidos** (3 828 observaciones), al
  alcance (distancia Manhattan 1) en **1 362 latidos**.
- Puerta con llave (`puerta_con_llave`): a la vista en **1 624 latidos**, al alcance en **784 latidos**.

### 2.1. Valor de la puerta para las estrategias

| Rasgo en `Exterocepcion` | Puerta cerrada ($n = 3\,828$ obs.) | Puerta con llave ($n = 1\,624$ obs.) |
|---|---:|---:|
| `novedad` | **0,000** (0 > 0) | **0,000** (0 > 0) |
| `nutritivo` | **0,000** (0 > 0) | **0,000** (0 > 0) |
| `recurso` | **0,000** (0 > 0) | **0,000** (0 > 0) |
| `peligro` | **0,000** (0 > 0) | **0,000** (0 > 0) |
| `arousal` (solo por `proximidad`) | mediana 0,192 (máx. 0,300) | mediana 0,192 (máx. 0,300) |

**Una puerta cerrada tiene valor exactamente 0 en todos los rasgos valorativos para todas las estrategias.**

### 2.2. Qué propone cada estrategia y qué gana en el Tribunal (puerta cerrada al alcance, $n = 1\,362$ latidos)

| Estrategia y motivo | Propuesta (veces) | Ganadora (veces) | % ganadora |
|---|---:|---:|---:|
| `S1:seguir_en_movimiento:hambre` · `MOVER` (`sin opción mejor: seguir en movimiento`) | 1 241 | **882** | **64,8 %** |
| `S2:explorar:exploracion` · `MOVER` (`curiosidad: explorar`) | 1 145 | **320** | **23,5 %** |
| `S3:perseguir_metas:hambre` · `COGER` (`probar a coger puerta (sin plan)`) | 69 | 29 | 2,1 % |
| `S3:perseguir_metas:hambre` · `USAR` (**`probar a usar puerta (sin plan)`**) | **63** | **25** | **1,8 %** |
| `S1:alimentarse:hambre` · `COMER` (`probar puerta` / `probar puerta_con_llave`) | 88 | 45 | 3,3 % |
| `S3:perseguir_metas:hambre` · `COGER`/`USAR` sobre `pared` (`sin plan`) | 117 | 30 | 2,2 % |
| Plan dirigido hacia puerta cerrada (`USAR` o `MOVER` hacia puerta) | **0** | **0** | **0,0 %** |

En el **88,3 %** de los latidos con una puerta cerrada justo al alcance (1 202 de 1 362), IdA da vueltas por el pasillo
(`seguir_en_movimiento` o `explorar`). **Ninguna estrategia propone abrir una puerta cerrada de forma dirigida ni ir
hacia ella.** Solo se abre por accidente cuando el balbuceo motor de S3 (`probar a usar puerta (sin plan)`) coincide
con tenerla delante y gana el desempate en el Tribunal (25 de 1 362 latidos, **1,8 %**).

---

## 3. El defecto concreto en el código

1. **La puerta cerrada no es lugar ni tiene valor (`adaptador.py`, `valoracion.py`):**
   - `ida/mundos/minigrid/adaptador.py:9–16, 25`: una puerta cerrada se percibe como cosa (`puerta`, `estado="cerrada"`),
     no como lugar (`can_overlap` solo incluye puerta abierta).
   - `ida/s1/sentir/valoracion.py:278–296, 345–347`: `Valoracion` solo asigna `nutritivo` / `recurso` a cosas creídas
     `NUTRITIVO` / `UTIL`, y solo calcula `novedad` para lugares. En KeyCorridor la puerta sin llave no es `NUTRITIVO`,
     no es `UTIL` y no figura como requisito de la misión (`COGER bola`), así que todos sus rasgos valorativos son `0,0`.
2. **La exploración solo mira lugares transitables (`seguir_en_movimiento.py`, `explorar.py`):**
   - `ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:54, 67–93` y `ida/s2/reaccionar/estrategias/explorar.py`:
     ambas eligen exclusivamente entre `lugares(ctx)` (casillas transitables). En cuanto IdA recorre las ~5 casillas del
     pasillo, no existe ninguna frontera transitable (`ctx.espacio.ir_a_la_frontera(ctx)` devuelve `None`) y ambas
     proponen `MOVER` entre las mismas casillas del pasillo con `arousal = 0,3`, `confianza = 0,5`.
3. **El balbuceo motor es ciego, poco frecuente y empata en el Tribunal (`perseguir_metas.py`):**
   - `ida/s3/reaccionar/estrategias/perseguir_metas.py:163, 657–663`: `_explorar_efectos` solo actúa 1 de cada
     `CADA_EXPLORACION = 4` latidos, sortea entre todas las parejas `(verbo, objeto)` no probadas al alcance (paredes
     incluidas) y propone con `arousal = 0,3`, `confianza = 0,5` —empatando con `SeguirEnMovimiento` (`0,3`, `0,5`), que
     suele imponerse por continuidad de estrategia en curso.
   - Además, `USAR puerta` no añade ningún objeto al inventario (`efecto = {}`), así que `Requisitos` no lo incorpora a
     ningún plan hacia `bola` ni hacia `llave`. Aunque `Cuadricula.transformaciones` **sí** aprende tras la primera
     apertura que `USAR puerta` transforma una casilla no transitable en transitable, **ninguna estrategia de exploración
     consulta esas transformaciones** para abrir barreras que separan el espacio conocido de lo no visto.

---

## 4. Arreglo mínimo propuesto (sin implementar, D18 y D20)

Sin nombrar «puerta» ni MiniGrid, y sin añadir Componentes ni estrategias nuevas:

- **Frontera detrás de una barrera abrible (en `Explorar` / `SeguirEnMovimiento`, apoyándose en el mapa del cuerpo):**
  cuando no haya frontera transitable alcanzable (`ir_a_la_frontera(ctx)` es `None`) y existan casillas no transitables
  del mapa que linden con espacio **desconocido** (aún no visto) y cuya clase:
  1. se haya observado en `transformaciones` del cuerpo que pasa a transitable con un verbo disponible (`USAR` o `COGER`),
     **o**
  2. aún no se haya probado con `USAR` (para el primer contacto, antes de saber qué barreras ceden y cuáles —como
     `pared`— no),
  proponer acercarse (si no está al alcance) o ejecutar ese verbo sobre esa barrera con fuerza ligeramente superior a
  seguir revisando casillas ya visitadas (por ejemplo `arousal = 0,35` frente a `0,30` de `SeguirEnMovimiento`,
  `confianza = 0,5`).
- **Comportamiento esperado:** en el primer contacto, IdA prueba las clases no transitables junto a lo no visto, descarta
  `pared` tras observar que no abre, aprende que `USAR puerta` abre espacio nuevo y pasa a abrir las puertas cerradas
  dirigidamente en cuanto agota el pasillo, en vez de esperar ~169 pasos al azar del balbuceo.
