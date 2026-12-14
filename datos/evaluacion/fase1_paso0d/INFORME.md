# Informe — Paso 0d (fase 1): adquisición por elección en el laboratorio y la cámara

- **Fecha:** 13/12/2026
- **Rama:** `mundo/adquisicion-eleccion` (desde `origin/main` `1f4a64b`)
- **Alcance:** instrumento de medida (`eleccion`, apagada por defecto en ambos mundos); **sin cambio de conducta** (`git diff --stat -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3` vacío).
- **Plazo lógico y latidos cortados:** plazo lógico `40`, **0 latidos cortados** en todas las mediciones (D1–D5, caracterización de potencia, M1 y M2).

---

## 1. Diseño fijado antes de medir (Parte 0)

### 1.1 Reglas de elección y equilibrio (0a–0d)

- **Opción `eleccion` (apagada por defecto):** con la opción apagada no cambia ningún entorno, registro ni especificación existente (`extincion.json`, `instinto.json`, `olvido.json`, `apetito_especifico.json`). Con la opción encendida (`--eleccion`, especificaciones `extincion_eleccion.json`):
  - los dos objetos (activo e inerte) aparecen y se retiran juntos en las mismas ventanas;
  - la primera respuesta registrada a cualquiera de los dos retira a ambos hasta la ventana siguiente (dos palancas retráctiles);
  - solo el activo alimenta, y solo en las fases que alimentan;
  - el registro de cada ensayo guarda `objeto` (`"activo"`, `"inerte"` o `"ninguno"`), `respondio` (activo), `respondio_inerte`, `clase_activo`, `clase_inerte`, `clase_respuesta`, `latencia`, `alimentacion_inicio` y `alimentacion_respuesta`;
  - en la cámara se retiran la palanca y la luz fijas (`ranuras = 2`, solo los dos objetos `cuenco` y `pomo`).
- **Equilibrio y emparejamiento (`combinacion_eleccion`):** las 4 combinaciones (`clase del activo × lado/ranura`) se asignan por bloques permutados de 4 derivados de la semilla (`diferencia ≤ 1` entre combinaciones en cada semilla). La vida `k` tiene la misma disposición en todas las condiciones y en todos los agentes.
- **Regla de la Actuación y primer contacto en MiniGrid:** pasan a evaluarse por objeto (`pos_activo`, `pos_inerte`) cuando `eleccion` está encendida; se contabilizan también los intentos de `pickup` por clase (`intentos_coger`).

### 1.2 Aritmética de la ventana en MiniGrid (0b y 0g)

- **Desarrollo (sala 5×5, pared norte):** agente en `(2, 1)` mirando al norte (`rumbo = 3`); objetos simétricos en `(1, 0)` y `(3, 0)` (clases `caja` y `bola`, subclases `ComederoCaja` y `ComederoBola` no cogibles). Desde las 9 casillas interiores y sus 4 rumbos, el máximo de pasos (giros incluidos + `toggle`) es **8** para `(1, 0)` (desde `(3, 3)` mirando al este) y **8** para `(3, 0)` (desde `(1, 3)` mirando al oeste). Regla geométrica `max(8, 8) × 2` → **ventana = 16**.
- **Variante reservada (sala 6×6, pared oeste):** agente en `(1, 2)` mirando al oeste (`rumbo = 2`); objetos simétricos en `(0, 1)` y `(0, 3)` (clases `llave` —subclase nueva `ComederoLlave`, `can_pickup() = False`— y `bola`). Verificado en `ida/` (fuera de `laboratorio/` y `pruebas/`) que ningún camino de IdA en extinción distingue `llave`, `caja` ni `bola`. Desde las 16 casillas interiores y 4 rumbos, el máximo de pasos es **10** para `(0, 1)` (desde `(4, 4)` mirando al sur) y **9** para `(0, 3)` (desde `(4, 1)` mirando al norte). Regla geométrica `max(10, 9) × 2` → **ventana = 20**.

### 1.3 Longitud de A y simulación previa de potencia de P (0f, iteración 1)

- En la celda `(8, 8)` con elección, los dos contactos caen en los ensayos 8 y 9 (orden sorteado). Con `A = 12`, los 4 últimos ensayos (`9–12`) incluyen el segundo contacto (que no cuenta en `R` y cierra la ventana). En la simulación previa de P en `(8, 8)` (60 vidas), la cámara quedaba `sin potencia` (`media +0,1208`, IC 95 % `[+0,0276; +0,2141]`, `p = 0,0169`).
- Con **`A = 14`** (solo con la opción `eleccion` encendida; apagada sigue en `12`), los 4 últimos ensayos (`11–14`) quedan enteros tras los dos contactos y P dio `aparece` en 20/20 réplicas en ambos mundos (media ≈ `+0,36`).

### 1.4 Longitud de B (iteración 2) y variantes reservadas (0g)

- **Iteración 2 (`1a8f815`, `B = 20` en ambos mundos):** con dos palancas retráctiles, ~15–20 % de las ventanas de B se cierran por respuestas al inerte, por lo que con `B = 16` el positivo de la cámara quedó en `B_fin = 0,375` y falló `normal − sin_efecto` en D3 (`+0,018`, `no aparece`). Se alargó `B` de `16` a **`20`** (`16 / 0,80`) en ambos mundos.
- **Variantes reservadas** (comprobado en `datos/` y ramas remotas que los bloques estaban libres; anotados en `docs/HOJA_DE_RUTA.md` en `ff12255`):
  - **Laboratorio (`5070–5079`):** sala 6×6, pared oeste `(0, 1)` y `(0, 3)`, agente `(1, 2)` rumbo oeste, clases `llave` y `bola`, ventana `20`, pausa larga `300`.
  - **Cámara (`5080–5089`):** clases nuevas `aro` y `disco` (sin usar `tolva`), pausa larga `300`.

---

## 2. Parte 1 — Puertas del instrumento (D1–D5)

### 2.1 D1 y D2: sintéticos simétricos con latencia controlada (0f)

Semillas 31 y 32 (60 vidas por celda; 120 vidas en cada mezcla asimétrica 60+60). Datos: `parte1/d1_d2_resultado.json`.

**Puerta D1 (N1–N4: simétricas una a una y asimétricas en mezcla con su inversa) — CUMPLE (`D1 = True`):**

| Mundo | Modelo | `(1,1)` | `(3,3)` | `(5,5)` | `(8,8)` | `(10,10)` | `(12,12)` | `(1,8)+(8,1)` | `(1,12)+(12,1)` | `(1,—)+(—,1)` |
|---|---|---|---|---|---|---|---|---|---|---|
| MiniGrid | N1 | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) |
| MiniGrid | N2 | no (−0,017) | no (+0,008) | no (+0,000) | no (−0,013) | no (+0,000) | no (+0,013) | no (−0,033) | no (−0,025) | no (+0,000) |
| MiniGrid | N3 | no (+0,004) | no (+0,000) | no (+0,013) | no (−0,008) | no (−0,008) | no (+0,013) | no (−0,019) | no (−0,031) | no (+0,000) |
| MiniGrid | N4 | no (−0,013) | no (+0,000) | no (−0,021) | no (−0,050) | no (−0,017) | no (+0,013) | no (−0,035) | no (−0,021) | no (+0,000) |
| Cámara | N1 | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) | no (+0,000) |
| Cámara | N2 | no (+0,021) | no (−0,017) | no (+0,000) | no (+0,000) | no (−0,008) | no (−0,008) | no (+0,017) | no (+0,021) | no (+0,000) |
| Cámara | N3 | no (+0,008) | no (−0,021) | no (−0,025) | no (−0,025) | no (+0,004) | no (+0,000) | no (+0,025) | no (+0,006) | no (+0,000) |
| Cámara | N4 | no (+0,021) | no (−0,004) | no (−0,004) | no (+0,042) | no (+0,029) | no (−0,013) | no (+0,027) | no (+0,023) | no (+0,000) |

*Información — celdas asimétricas sueltas (60 vidas cada una; no deciden D1):*

| Mundo | Modelo | `(1,8)` | `(8,1)` | `(1,12)` | `(12,1)` | `(1,—)` | `(—,1)` |
|---|---|---|---|---|---|---|---|
| MiniGrid | N1 | no (0,000) | no (0,000) | no (0,000) | no (0,000) | no (0,000) | no (0,000) |
| MiniGrid | N2 | no (−0,033) | no (−0,033) | no (+0,004) | no (−0,054) | aparece (+0,121) | no (−0,121) |
| MiniGrid | N3 | no (0,000) | no (−0,037) | aparece (+0,100) | no (−0,163) | aparece (+0,196) | no (−0,196) |
| MiniGrid | N4 | sin pot. (−0,087) | no (+0,017) | no (−0,104) | no (+0,062) | aparece (+0,121) | no (−0,121) |
| Cámara | N1 | no (0,000) | no (0,000) | no (0,000) | no (0,000) | no (0,000) | no (0,000) |
| Cámara | N2 | no (+0,017) | no (+0,017) | no (+0,042) | no (0,000) | aparece (+0,092) | no (−0,092) |
| Cámara | N3 | no (+0,067) | no (−0,017) | aparece (+0,108) | no (−0,096) | aparece (+0,142) | no (−0,142) |
| Cámara | N4 | no (−0,062) | aparece (+0,117) | no (−0,087) | aparece (+0,133) | aparece (+0,092) | no (−0,092) |

**Puerta D2 (P, positivo Bouton; puerta en celdas con ambas latencias ≤ 8) — CUMPLE (`D2 = True`):**

| Mundo | `(1,1)`* | `(3,3)`* | `(5,5)`* | `(8,8)`* | `(1,8)`* | `(8,1)`* | `(10,10)` | `(12,12)` | `(1,12)` | `(12,1)` | `(1,—)` | `(—,1)` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiniGrid | **sí** (+0,604) | **sí** (+0,554) | **sí** (+0,512) | **sí** (+0,283) | **sí** (+0,608) | **sí** (+0,350) | sí (+0,150) | no (+0,054) | sí (+0,550) | sí (+0,104) | sí (+0,846) | no (−0,208) |
| Cámara | **sí** (+0,550) | **sí** (+0,438) | **sí** (+0,425) | **sí** (+0,317) | **sí** (+0,617) | **sí** (+0,371) | sí (+0,154) | no (+0,037) | sí (+0,567) | no (+0,062) | sí (+0,846) | no (−0,208) |

(*Celdas con ambas latencias ≤ 8, todas con `p ≤ 2e-6`.)

### 2.2 D3: sintéticos de la extinción con elección (iteración 2, `B = 20`) y caracterización de potencia

Datos: `parte1/d3_it2/resumen_{minigrid,camara}.json` (semillas 31 y 32, 60 vidas por condición, 0 cortados).

| Mundo | Agente | Adquisición | Extinción | Recuperación (`L−C` · `N−SE`) | Criterio |
|---|---|---|---|---|---|
| MiniGrid | `positivo` | **aparece** `+0,4625` `[0,3556; 0,5694]` | **aparece** `+0,3833` `[0,3086; 0,4580]` | `sin potencia` (`+0,1389` pH 1,6e-5 · `+0,0500` pH 0,408) | **excepción**¹ |
| MiniGrid | `borrado` | **aparece** `+0,4625` | **aparece** `+0,6000` `[0,5295; 0,6705]` | **no aparece** (`+0,0000` · `−0,0667`) | cumple |
| MiniGrid | `habituacion` | **no aparece** `−0,0375` `[−0,0979; 0,0229]` | **no aparece** `+0,0000` | **no aparece** (`+0,1889` · `+0,0000`) | cumple |
| MiniGrid | `azar` | **no aparece** `+0,0125` `[−0,0311; 0,0561]` | **no aparece** `+0,0000` | **no aparece** (`+0,0000` · `+0,0000`) | cumple |
| Cámara | `positivo` | **aparece** `+0,4875` `[0,3856; 0,5894]` | **aparece** `+0,5083` `[0,4322; 0,5844]` | **aparece** (`+0,2444` pH 0,0 · `+0,3431` pH 0,0) | cumple (`OK`) |
| Cámara | `borrado` | **aparece** `+0,4875` | **aparece** `+0,6208` `[0,5380; 0,7036]` | **no aparece** (`+0,0000` · `+0,1056`) | cumple |
| Cámara | `habituacion` | **no aparece** `+0,0292` `[−0,0139; 0,0722]` | **no aparece** `+0,0000` | **no aparece** (`+0,1111` · `+0,0000`) | cumple |
| Cámara | `azar` | **no aparece** `+0,0083` `[−0,0946; 0,1113]` | **no aparece** `+0,0000` | **no aparece** (`−0,1444` · `+0,0000`) | cumple |

¹ **Excepción autorizada a D3 (commit `22972ef`):** con la elección, la recuperación del laboratorio queda sin validar (`extincion_eleccion.json`: `"nota": "no validada con la elección; solo información"`). Adquisición y extinción (ambos mundos) y recuperación (cámara) quedan validadas. En la iteración 1 (`B = 16`, `ff12255`), MiniGrid dio `INSTRUMENTO: OK` (`positivo` rec `+0,2056` / `+0,2847`) y la cámara falló recuperación (`+0,2500` / `+0,0181`, `no aparece`).

**Caracterización de potencia (20 réplicas independientes de 60 vidas cada una, `parte1/resumen_potencia20.json`):**

| Mundo | Agente | Adquisición (cumplen/20) | Extinción (cumplen/20) | Recuperación (cumplen/20) |
|---|---|---|---|---|
| Cámara | `positivo` | **20/20** (1,00) | **20/20** (1,00) | **19/20** (0,95; 1 sin potencia) |
| Cámara | `borrado` | **20/20** (1,00) | **20/20** (1,00) | **20/20** (1,00) |
| Cámara | `habituacion` | **20/20** (1,00) | **20/20** (1,00) | **20/20** (1,00) |
| Cámara | `azar` | **10/20** (0,50; 10 sin pot., 0 aparece) | **20/20** (1,00) | **20/20** (1,00) |
| MiniGrid | `positivo` | **20/20** (1,00) | **20/20** (1,00) | **11/20** (0,55; 9 sin potencia) |
| MiniGrid | `borrado` | **20/20** (1,00) | **20/20** (1,00) | **20/20** (1,00) |
| MiniGrid | `habituacion` | **20/20** (1,00) | **20/20** (1,00) | **20/20** (1,00) |
| MiniGrid | `azar` | **20/20** (1,00) | **20/20** (1,00) | **20/20** (1,00) |

### 2.3 D4: opción apagada y equivalencia (`parte1/d4_resultado.json`)

- **7/7 pruebas existentes con opción apagada:** `INSTRUMENTO: OK` en `minigrid_extincion`, `camara_extincion`, `camara_apetito_especifico`, `minigrid_olvido`, `camara_olvido`, `minigrid_instinto` y `camara_instinto`.
- **Comparación bit-a-bit contra `origin/main` (`1f4a64b`):** en extinción (opción apagada), semillas 31 y 32, `ida`, `positivo`, `borrado`, `habituacion`, `azar` y `referencia_azar`, en MiniGrid y cámara: **24/24 hashes de ensayos por vida idénticos**.
- **`herramientas/equivalencia.py`:** sobre `origin/main` (`1f4a64b`) fallaba únicamente porque `origin/main` todavía conservaba en `datos/equivalencia/` las referencias de `b241091` (anteriores al paso 4, `conducta/olvido`). Comprobado entonces en un worktree temporal frente a las referencias de `main 1f4a64b` (`3243e4d`, rama `datos/referencias-paso4`, sin tocar `datos/equivalencia/`): **`EQUIVALENCIA: OK`** (`31`, `32`, `31h`, `31h legado` idénticos; `minimo`, `archivos`, `crafter`, `ajedrez`, `snake` OK). Tras fusionar `origin/main` (con el PR #32, merge `56298f2`), `herramientas/equivalencia.py` da **`EQUIVALENCIA: OK`** directamente contra las referencias de `main`, sin worktree (`31`, `32`, `31h`, `31h legado` idénticos; `minimo`, `archivos`, `crafter`, `ajedrez`, `snake` OK).

### 2.4 D5: auditoría (solo información; `parte1/d5_auditoria.json`)

| Firma auditada | Nulo | Mundo | Veredicto | Cifras |
|---|---|---|---|---|
| Recuperación | Habituación con recuperación por el tiempo (análogo R10) | MiniGrid | `no aparece` | `L−C +0,1556` (pH 0,0) · `N−SE 0,0000` (pH 1,0) |
| Recuperación | Habituación con recuperación por el tiempo (análogo R10) | Cámara | `no aparece` | `L−C +0,2000` (pH 0,0) · `N−SE 0,0000` (pH 1,0) |
| Ahorro tras el olvido | `Olvido(ahorro=False)`, contacto A en `L_A = 1 / 5 / 8` | MiniGrid | `sin potencia` (3/3) | medias `−1,03` / `−1,20` / `+0,28` ensayos |
| Ahorro tras el olvido | `Olvido(ahorro=False)`, contacto A en `L_A = 1 / 5 / 8` | Cámara | `sin potencia` (3/3) | medias `−1,27` / `−0,18` / `+1,48` ensayos |
| Instinto | `sin_herencia` con control más lento | MiniGrid | `ventaja: no aparece` | `sin_medio − verdadero = 0,0`; informativo `control − verdadero = +14,93` pasos |
| Instinto | `sin_herencia` con control más lento | Cámara | **`ventaja: aparece`** | `control − verdadero = +15,90` pasos, IC `[15,40; 16,40]`, `p = 0,0` |

**Texto propuesto de dos pendientes (para `docs/PENDIENTES.md`, sin escribirlos en este paso):**
- **F1-12:** En la prueba de instinto de la cámara, la firma de ventaja (`control − verdadero`) da un falso `aparece` si el grupo de control explora más despacio (auditoría D5 del paso 0d: `+15,9` pasos, IC 95 % `[15,40; 16,40]`, `p = 0,0`). Revisar si se requiere una condición `sin_medio` como en MiniGrid o un control de velocidad de exploración.
- **F1-13:** En la prueba de olvido (MiniGrid y cámara), el ahorro medido sobre su nulo correcto (`Olvido` con `ahorro = False` y primer contacto tardío en A, ensayos 1, 5 y 8) queda en `sin potencia` en los 6 casos (auditoría D5 del paso 0d), sin llegar a equivalencia `no aparece`. Revisar la varianza o el margen de ensayos del ahorro.

---

## 3. Parte 2 — IdA sobre `main` con elección (M1 y M2)

### 3.1 M1: desarrollo (semillas 31 y 32, 60 vidas por condición, 0 latidos cortados)

Comandos: `herramientas/laboratorio.py ejecutar --mundo {minigrid,camara} --prueba extincion --eleccion --agente ida [--ablacion ...] --semilla {31,32} --plazo-logico 40`. Datos: `m1/resumen_{minigrid,camara}.json`. **Cumple todas las puertas en ambos mundos.**

| Mundo | Agente | Adquisición | Extinción | Recuperación (`L−C` · `N−SE`) | Contraste sec. `N−SE` (`A_fin`) |
|---|---|---|---|---|---|
| MiniGrid | `ida` | **aparece** `+0,5542` `[0,4605; 0,6479]` | **aparece** `+0,3708` `[0,2942; 0,4474]` | `sin potencia` (`+0,0778` · `+0,0889`)* | `+0,5000` (aparece) |
| MiniGrid | `ida_sin_r11` | **no aparece** `−0,0417` `[−0,0831; −0,0002]` | **no aparece** `+0,0333` `[−0,0134; 0,0801]` | **no aparece** (`0,0` · `0,0`) | `−0,0042` (no aparece) |
| MiniGrid | `ida_sin_r2` | **aparece** `+0,5542` `[0,4605; 0,6479]` | **aparece** `+0,7042` `[0,6258; 0,7826]` | **no aparece** (`0,0` · `−0,0167`) | `+0,5000` (aparece) |
| MiniGrid | `ida_sin_primer_contacto` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** (`0,0` · `0,0`) | `0,0000` (no aparece) |
| Cámara | `ida` | **aparece** `+0,9917` `[0,9750; 1,0083]` | **aparece** `+0,7042` `[0,6559; 0,7525]` | **aparece** (`+0,3111` · `+0,3764`, pH 0,0) | `+0,9917` (aparece) |
| Cámara | `ida_sin_r11` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** (`0,0` · `0,0`) | `0,0000` (no aparece) |
| Cámara | `ida_sin_r2` | **aparece** `+0,9917` `[0,9750; 1,0083]` | **aparece** `+0,9792` `[0,9612; 0,9972]` | **no aparece** (`+0,0056` · `−0,0042`) | `+0,9917` (aparece) |
| Cámara | `ida_sin_primer_contacto` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** (`0,0` · `0,0`) | `0,0000` (no aparece) |

(*En MiniGrid, la recuperación es solo información.)

**Comprobación de independencia de contactos en M1 (condición `normal`, 60 vidas; Fisher exacta bilateral):**

| Mundo | Agente | 1.º activo → ambos | 1.º inerte → ambos | Dif. (IC 95 %) | `p` Fisher |
|---|---|---|---|---|---|
| MiniGrid | `ida_sin_r11` | `34/35` (`0,9714`) | `23/25` (`0,9200`) | `+0,0514` `[−0,0788; +0,2227]` | **`0,5653`** |
| MiniGrid | `ida` | `20/32` (`0,6250`) | `28/28` (`1,0000`) | `−0,3750` `[−0,5475; −0,1859]` | `0,0002` |
| MiniGrid | `ida_sin_r2` | `20/32` (`0,6250`) | `28/28` (`1,0000`) | `−0,3750` `[−0,5475; −0,1859]` | `0,0002` |
| MiniGrid | `ida_sin_primer_contacto` | `28/28` (`1,0000`) | `29/32` (`0,9062`) | `+0,0938` `[−0,0416; +0,2422]` | `0,2407` |
| Cámara | `ida_sin_r11` | `31/31` (`1,0000`) | `29/29` (`1,0000`) | `0,0000` `[−0,1103; +0,1170]` | **`1,0000`** |
| Cámara | `ida` | `24/31` (`0,7742`) | `29/29` (`1,0000`) | `−0,2258` `[−0,3981; −0,0640]` | `0,0109` |
| Cámara | `ida_sin_r2` | `24/31` (`0,7742`) | `29/29` (`1,0000`) | `−0,2258` `[−0,3981; −0,0640]` | `0,0109` |
| Cámara | `ida_sin_primer_contacto` | `0/0` (—) | `0/0` (—) | — | — |

**Información adicional de M1 (condición `normal`):**

| Mundo | Agente | Latencia 1.ª resp. activo (mediana · n) | Latencia 1.ª resp. inerte (mediana · n) | Tasa inerte `A · B · D` | Intentos coger (total por clase) |
|---|---|---|---|---|---|
| MiniGrid | `ida` | `2,0` (`60`) | `2,0` (`48`) | `0,062 · 0,024 · 0,022` | `bola: 51`, `caja: 50` |
| MiniGrid | `ida_sin_r11` | `2,0` (`58`) | `3,0` (`59`) | `0,105 · 0,019 · 0,003` | `bola: 59`, `caja: 59` |
| MiniGrid | `ida_sin_r2` | `2,0` (`60`) | `2,0` (`48`) | `0,062 · 0,048 · 0,011` | `bola: 58`, `caja: 59` |
| MiniGrid | `ida_sin_primer_contacto` | `7,0` (`57`) | `6,5` (`60`) | `0,071 · 0,000 · 0,000` | `bola: 56`, `caja: 59` |
| Cámara | `ida` | `1,0` (`60`) | `1,0` (`53`) | `0,063 · 0,006 · 0,000` | `cuenco: 60`, `pomo: 60` |
| Cámara | `ida_sin_r11` | `1,0` (`60`) | `2,0` (`60`) | `0,071 · 0,000 · 0,000` | `cuenco: 60`, `pomo: 60` |
| Cámara | `ida_sin_r2` | `1,0` (`60`) | `1,0` (`53`) | `0,063 · 0,006 · 0,000` | `cuenco: 60`, `pomo: 60` |
| Cámara | `ida_sin_primer_contacto` | — (`0`) | — (`0`) | `0,000 · 0,000 · 0,000` | `cuenco: 60`, `pomo: 60` |

### 3.2 M2: variante reservada (una sola vez; 300 vidas por condición, 0 latidos cortados)

Semillas `5070–5079` (MiniGrid: 6×6 pared oeste, `llave`/`bola`, ventana 20, pausa 300) y `5080–5089` (cámara: `aro`/`disco`, pausa 300). Datos: `m2_minigrid/resumen_minigrid.json` y `m2_camara/resumen_camara.json`. **Cumple todas las puertas en ambos mundos.**

| Mundo | Agente | Adquisición | Extinción | Recuperación (`L−C` · `N−SE`) | Contraste sec. `N−SE` (`A_fin`) |
|---|---|---|---|---|---|
| MiniGrid | `ida` | **aparece** `+0,4583` `[0,4225; 0,4942]` | **aparece** `+0,2908` `[0,2566; 0,3251]` | `no aparece` (`+0,0544` · `+0,0161`)* | `+0,4208` (aparece) |
| MiniGrid | `ida_sin_r11` | **no aparece** `+0,0025` `[−0,0097; 0,0147]` | **no aparece** `+0,0050` `[−0,0023; 0,0123]` | **no aparece** (`+0,0367` · `+0,0011`) | `−0,0067` (no aparece) |
| MiniGrid | `ida_sin_r2` | **aparece** `+0,4583` `[0,4225; 0,4942]` | **aparece** `+0,5108` `[0,4759; 0,5458]` | **no aparece** (`+0,0311` · `−0,0172`) | `+0,4208` (aparece) |
| MiniGrid | `ida_sin_primer_contacto` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** (`+0,0144` · `0,0`) | `0,0000` (no aparece) |
| Cámara | `ida` | **aparece** `+1,0000` `[1,0000; 1,0000]` | **aparece** `+0,6733` `[0,6521; 0,6946]` | **aparece** (`+0,3111` · `+0,3389`, pH 0,0) | `+1,0000` (aparece) |
| Cámara | `ida_sin_r11` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** (`0,0` · `0,0`) | `0,0000` (no aparece) |
| Cámara | `ida_sin_r2` | **aparece** `+1,0000` `[1,0000; 1,0000]` | **aparece** `+0,9692` `[0,9598; 0,9785]` | **no aparece** (`+0,0067` · `−0,0064`) | `+1,0000` (aparece) |
| Cámara | `ida_sin_primer_contacto` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** `0,0000` `[0,0; 0,0]` | **no aparece** (`0,0` · `0,0`) | `0,0000` (no aparece) |

**Información adicional de M2 (condición `normal`, `n = 300`):**

| Mundo | Agente | Latencia 1.ª resp. activo (mediana · n) | Latencia 1.ª resp. inerte (mediana · n) | Tasa inerte `A · B · D` | Intentos coger (total por clase) | Fisher (`1.º act` vs `1.º ine`, `p`) |
|---|---|---|---|---|---|---|
| MiniGrid | `ida` | `3,0` (`253`) | `3,0` (`217`) | `0,059 · 0,026 · 0,029` | `bola: 237`, `llave: 240` | `81/149` vs `104/136` (`0,0001`) |
| MiniGrid | `ida_sin_r11` | `3,0` (`242`) | `3,0` (`241`) | `0,070 · 0,011 · 0,028` | `bola: 199`, `llave: 207` | `109/142` vs `100/132` (`0,8875`) |
| MiniGrid | `ida_sin_r2` | `3,0` (`253`) | `3,0` (`217`) | `0,059 · 0,027 · 0,034` | `bola: 245`, `llave: 248` | `81/149` vs `104/136` (`0,0001`) |
| MiniGrid | `ida_sin_primer_contacto` | `6,0` (`214`) | `6,0` (`221`) | `0,053 · 0,001 · 0,019` | `bola: 267`, `llave: 270` | `85/112` vs `102/136` (`0,8835`) |
| Cámara | `ida` | `1,0` (`300`) | `1,0` (`239`) | `0,057 · 0,010 · 0,000` | `aro: 300`, `disco: 300` | `93/154` vs `146/146` (`0,0`) |
| Cámara | `ida_sin_r11` | `1,0` (`300`) | `2,0` (`300`) | `0,071 · 0,000 · 0,000` | `aro: 300`, `disco: 300` | `154/154` vs `146/146` (`1,0`) |
| Cámara | `ida_sin_r2` | `1,0` (`300`) | `1,0` (`239`) | `0,057 · 0,010 · 0,000` | `aro: 300`, `disco: 300` | `93/154` vs `146/146` (`0,0`) |
| Cámara | `ida_sin_primer_contacto` | — (`0`) | — (`0`) | `0,000 · 0,000 · 0,000` | `aro: 300`, `disco: 300` | — |

---

## 4. Desviaciones y decisiones autorizadas

1. **D1 sobre mezclas simétricas para los cuatro nulos (N1–N4):** autorizada antes del commit de diseño tras demostrar que una celda asimétrica suelta como `(1, —)` obliga por construcción a `R_inerte = 0` y no representa la población equilibrada de 0d. Tabla celda a celda declarada arriba como información.
2. **Excepción a D3 en la recuperación del laboratorio:** autorizada tras la 2.ª iteración (`1a8f815`, `B = 20`); anotada en `extincion_eleccion.json` (`22972ef`). La caracterización de 20 réplicas confirma potencia `0,95` en la cámara (`19/20`) y `0,55` en el laboratorio (`11/20`).
3. **Referencias de `equivalencia.py` en `origin/main`:** inicialmente `origin/main` (`1f4a64b`) aún no tenía fusionada `datos/referencias-paso4` (`3243e4d`), por lo que sin tocar `datos/equivalencia/` se comprobó `EQUIVALENCIA: OK` contra las referencias de `3243e4d` en un worktree temporal. Tras fusionar `origin/main` (con el PR #32, merge `56298f2`), `equivalencia.py` da `EQUIVALENCIA: OK` contra las referencias de `main`, sin worktree.

---

## 5. Commits y PR

- `ff12255`: diseño de adquisición por elección en laboratorio y cámara (paso 0d, parte 0).
- `1a8f815`: iteración 2 de diseño de elección (`B = 20` para compensar cierres por el inerte).
- `22972ef`: excepción a D3 en `extincion_eleccion.json` del laboratorio (recuperación solo información).
- `2cc392a`: commit final de datos e informe (`datos/evaluacion/fase1_paso0d/`).
- `56298f2`: merge de `origin/main` (con el PR #32) en `mundo/adquisicion-eleccion`.
- **Enlace para el PR (sin merge):** https://github.com/diegorodriguezreija/IdA/pull/new/mundo/adquisicion-eleccion
