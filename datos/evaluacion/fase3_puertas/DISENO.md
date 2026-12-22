# Fase 3 · Apertura general de barreras hacia lo no visto (`conducta/puertas`)

> Rama `conducta/puertas` (desde `origin/main` `daa8f4b5`). Encargo 64, parte A. Fecha: 22/12/2026.
> Redactado antes de modificar el código de `ida/`. Diagnóstico previo: `docs/diagnostico-puertas`
> (`datos/evaluacion/fase3_puertas/DIAGNOSTICO.md`, `7be9f703`).

---

## 0. Comprobación A.0 (30 episodios instrumentados en `KeyCorridorS3R2`, semilla 31)

Sobre 30 episodios de `MiniGrid-KeyCorridorS3R2-v0` en `origin/main` (semilla 31, con manual, plazo lógico 40,
1 proceso, 0 cortados):

- **Condición `ir_a_la_frontera(ctx) is None`:**
  - Con puerta cerrada al alcance (distancia 1, 1 362 latidos): `ir_a_la_frontera is None` en **1 343 / 1 362 (98,6 %)**
    y la puerta linda con casillas desconocidas en **1 362 / 1 362 (100,0 %)**.
  - Con puerta cerrada a la vista (2 842 latidos): `ir_a_la_frontera is None` en **2 167 / 2 842 (76,2 %)** y linda con
    espacio desconocido en **2 842 / 2 842 (100,0 %)**.
  - La condición `ir_a_la_frontera(ctx) is None` se da casi siempre (98,6 %) cuando hay una barrera al alcance.
- **Comparación de fuerzas en el Tribunal (`ida/core/actuar/tribunal.py:27–28, 50–56`):**
  - El Tribunal puntúa `base = arousal · estrés + confianza · (1 − estrés)`, más `PLUS_ACTIVA = 0,10` para la estrategia
    en curso y empate en `EMPATE = 0,02`.
  - En los 1 362 latidos al alcance, el `estrés` tiene mediana **0,000** (media **0,063**). Un candidato de S2 con
    `arousal = 0,35` y `confianza = 0,50` frente a `S1:seguir_en_movimiento` (`0,30 / 0,50`) gana una diferencia de
    `0,05 · estrés` (mediana **0,0000**): solo supera `EMPATE = 0,02` en **100 / 1 362 (7,3 %)** y supera `0,05` (para
    vencer `PLUS_ACTIVA`) en **0 / 1 362 (0,0 %)**.
  - **Conclusión de diseño:** no introducir un `0,35` en S2 (no vence a S1 en calma). La propuesta debe salir de la
    propia **`SeguirEnMovimiento`** (justo tras `_frontera_por_necesidad` y antes de `_mejores`), reutilizando sus
    mismas fuerzas (**`arousal = 0,30`, `confianza = 0,50`**, **0 parámetros numéricos nuevos**, D18).

---

## 1. Diseño mínimo y general (D18, D20)

Sin nombrar «puerta», «pared» ni ningún mundo concreto:

1. **Aprendizaje de apertura en el mapa del cuerpo (`ida/cuerpos/cuadricula/memoria.py` y `mapa_local.py`):**
   - `MapaCuadricula` registra, para cada `(verbo, clase)` ejecutado sobre una casilla que antes no era libre (sin cambio
     de posición del agente sobre ella), si tras actuar la casilla **pasó a ser libre** (`abrio=True`, p. ej. cambió de
     estado o de clase a transitable) o **siguió bloqueada** (`abrio=False`, p. ej. una barrera fija).
   - Esto cubre tanto mundos donde abrir cambia el estado conservando la clase como mundos donde cambia la clase.
   - Guarda también el conjunto de posiciones vistas como libres (`libres_vistas`), para distinguir una casilla abierta
     de otra cerrada de la misma clase.
2. **Búsqueda de barrera abrible en el espacio (`Cuerpo.barrera_abrible` en `ida/nucleo/mundo.py`, implementado por
   `Cuadricula` en `ida/cuerpos/cuadricula/mapa.py` y `__init__.py`):**
   - Cuando `ir_a_la_frontera(ctx)` es `None`, busca en el mapa conocido casillas `b` no transitables (`not libre`), no
     peligrosas (`not ctx.memoria.peligrosa(clase)`), que **linden con al menos una casilla desconocida** y sean
     alcanzables por casillas transitables hasta quedar al lado (distancia 1).
   - Una clase `c` es candidata con un verbo disponible `v` (`Verbo.USAR` primero; `Verbo.COGER` solo si ya se observó
     que abre) si:
     - **Aprendida que abre:** `(v, c)` tiene al menos una apertura lograda (`aperturas_ok > 0`), **o**
     - **Aún no probada:** `v == Verbo.USAR` y `(v, c)` no tiene ningún intento previo (`aperturas_ok == 0` y
       `aperturas_fallo == 0`).
     - En ambos casos, si `Requisitos` declara que `(v, c)` requiere un objeto de inventario que falta, se descarta.
   - Prioriza clases ya aprendidas que abren sobre clases aún no probadas, y a igualdad la más cercana por BFS.
   - Si ya está al lado y la entidad está en `Exterocepcion`, devuelve `(verbo, entidad.id, clase, True)`; si está más
     lejos, devuelve `(Verbo.MOVER, lugar_siguiente.id, lugar_siguiente.clase, False)`.
3. **Estrategia (`ida/s1/reaccionar/estrategias/seguir_en_movimiento.py`):**
   - Interruptor de ablación: **`SeguirEnMovimiento.ABRIR_BARRERAS: bool = True`**.
   - En `actuar`, tras `_frontera_por_necesidad` y antes de `_mejores`: si `ABRIR_BARRERAS`, `ctx.con_experiencia`,
     `peligro_presente(ctx) < CALMA_PELIGRO` y `ctx.espacio.ir_a_la_frontera(ctx) is None`, consulta
     `ctx.espacio.barrera_abrible(ctx)` y propone con las mismas fuerzas `0,30 / 0,50`.
4. **Contadores de solo lectura (en `ctx.onda.notas` y `MapaCuadricula`):**
   - `barrera_propuesta`: dict `{"tipo": "abrir"|"acercar", "verbo": ..., "clase": ...}` en `onda.notas`.
   - `barrera_resultado`: `"apertura"` o `"fallo"` (con `clase` y `verbo`) en `onda.notas`, más los contadores acumulados
     `mapa.aperturas_ok` y `mapa.aperturas_fallo` (los fallos sobre clases que no se abren deben quedar en ≤ 1 por clase
     una vez aprendida).
5. **Sobriedad (D18):** 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias de mundo nuevas, **0 parámetros
   numéricos nuevos**; 1 interruptor (`ABRIR_BARRERAS`).

---

## 2. Lista de identidad (D20) y puerta fijada antes de medir

### 2.1. Identidad 100 % esperada

- **Ajedrez, cámara operante, mundo mínimo, mundo de archivos:** no usan `Cuadricula` (`barrera_abrible` devuelve `None`).
- **Crafter, Pradera 1 y Pradera 2:** tienen `Verbo.ESPERAR`, por lo que `SeguirEnMovimiento.elegible` es siempre `False`
  (`seguir_en_movimiento.py:65`). **Identidad 100 % garantizada** en Crafter y Pradera 1 y 2.
- **Snake:** no tiene `Verbo.USAR` ni casillas cerradas abribles; **identidad 100 %**.
- **MiniGrid sin barreras cerradas (`Empty-*`, `FourRooms`, `LavaGap`, `DistShift`, `Dynamic-Obstacles`, laboratorio
  fases 1–2):** en entornos con paredes que lindan con el exterior no visto, puede darse a lo sumo 1 prueba de `USAR`
  sobre `pared` si `ir_a_la_frontera` llega a `None` (p. ej. al terminar de explorar todo); se verifica no inferioridad
  en número absoluto.

### 2.2. Puerta fijada antes de medir (reglas del 22/12/2026)

1. **Mejora (predicción: mejora clara) en `KeyCorridorS3R2` y `KeyCorridorS3R3`** (semillas 31–32, 250 ep. pareados o
   piloto de desarrollo, con manual, 0 cortados):
   - **Éxitos** en número absoluto (mayor que `main`).
   - **Medidas del resultado:** paso mediano de la **primera puerta abierta** (menor que `main`) y **episodios sin abrir
     ninguna puerta** en número absoluto (menor que `main`).
   - **Contadores de mecanismo:** propuestas de barrera > 0, aperturas logradas > 0, fallos por clase fija ≤ 1 por vida.
2. **DoorKey (5x5, 6x6, 8x8) y Unlock (con y sin manual):** no inferiores en número absoluto (predicción: mejora).
3. **Resto de MiniGrid (`FourRooms`, `LavaGap`, `Dynamic-Obstacles`, `UnlockPickup`), laboratorio fases 1–2 (MiniGrid y
   cámara), ajedrez, Snake, Pradera 2 y Crafter (con Score e IC 95 %):** identidad en los listados en §2.1 y no
   inferioridad en número absoluto en el resto.
4. **Equivalencia:** `EQUIVALENCIA: OK` con `SeguirEnMovimiento.ABRIR_BARRERAS = False`.
