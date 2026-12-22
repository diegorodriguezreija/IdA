# Diagnóstico · Por qué la memoria por necesidad hace vivir más (encargo 60, parte A)

> Rama `docs/diagnostico-memoria-necesidad` (desde `origin/main` `eb967853`). Fecha: 22/12/2026.
> Datos analizados: `datos/evaluacion/fase3_memoria_necesidad/datos/{main,rama}/pradera{1,2}_{31,32,33}.json.gz` (90 vidas pareadas en Pradera 1 y 90 vidas pareadas en Pradera 2, semillas de desarrollo 31–33, 3 000 pasos máximo por vida).

---

## 1. Resumen ejecutivo

La ganancia de vida (**+194,4 pasos [+62,8; +326,1]** en Pradera 1 y **+121,7 pasos [+1,2; +242,2]** en Pradera 2) no viene de reducir muertes tempranas en todas las vidas (56/90 pares en Pradera 1 y 57/90 en Pradera 2 tienen exactamente la misma duración), sino de **23 vidas en cada pradera** donde la activación de ambos mecanismos (`rc_desbloqueadas_otra_necesidad` y `valoracion_recordadas_multinecesidad`) rompe el bloqueo entre comer y beber, mantiene al individuo más tiempo en la zona productiva y **prolonga de forma sostenida el ciclo comida ↔ agua** (las vidas que llegan a los 3 000 pasos pasan de 2 → 6 en Pradera 1 y de 3 → 6 en Pradera 2).

Que el recuento bruto de «muertes por una necesidad ya conocida» no baje (`26 → 27` en Pradera 1; `31 → 30` en Pradera 2) se debe a **sesgo de supervivencia en horizonte finito**: los individuos que evitan morir pronto sin conocer ambos recursos (o que evitan morir a los ~550–700 pasos) viven varios cientos o miles de pasos más, pero como siguen sin ser inmortales (y la memoria episódica sigue caducando a los 150 latidos), acaban muriendo de sed o hambre **mucho más tarde** (`+271,5` pasos de media en Pradera 1; `+148,5` en Pradera 2). Medida **por tiempo vivido**, la tasa de muertes por necesidad conocida cae un **−26 %** en Pradera 1 (`0,609 → 0,449 / 1 000 pasos`) y un **−21 %** en Pradera 2 (`0,643 → 0,507 / 1 000 pasos`).

---

## 2. Comparación pareada vida a vida (`main` frente a `rama`)

### 2.1. Reparto de pares y pasos acumulados

| Métrica (90 pares por pradera) | Pradera 1 (`main` → `rama`) | Pradera 2 (`main` → `rama`) |
|---|---|---|
| Pasos totales vividos | 42 661 → 60 159 (**+17 498**, +194,4/vida) | 48 213 → 59 164 (**+10 951**, +121,7/vida) |
| Pares ganados por `rama` / empatados / ganados por `main` | **23** / 56 / 11 | **23** / 57 / 10 |
| Suma de diferencias en pares ganados por `rama` | **+20 895 pasos** (mediana 544 → 1 309) | **+15 549 pasos** (mediana 514 → 888) |
| Suma de diferencias en pares ganados por `main` | −3 397 pasos (mediana 544 → 281) | −4 598 pasos (mediana 719 → 464) |
| Vidas que alcanzan los 3 000 pasos (`viva`) | 2 → **6** | 3 → **6** |

### 2.2. Causas de muerte y cuándo ocurren (n, mediana y media en pasos)

| Causa | Pradera 1 `main` | Pradera 1 `rama` | Pradera 2 `main` | Pradera 2 `rama` |
|---|---|---|---|---|
| `sed` | 50 (med 269, media 378,8) | 49 (med 269, media **463,0**) | 42 (med 269, media 333,4) | 41 (med 269, media **423,4**) |
| `hambre` | 22 (med 394, media 514,2) | 19 (med 394, media **737,4**) | 30 (med 514, media 654,7) | 28 (med **636,5**, media 688,5) |
| `lobo` | 16 (med 309,5, media 400,5) | 16 (med 256,0, media 341,4) | 15 (med 228, media 371,3) | 15 (med 231, media 301,9) |
| `viva` (3 000 pasos) | 2 | **6** | 3 | **6** |
| **Muertes por necesidad conocida** | 26 (med 569, media 637,5; 0,609/1k) | 27 (med **629**, media **909,0**; **0,449/1k**) | 31 (med 659, media 689,2; 0,643/1k) | 30 (med **782,5**, media **837,7**; **0,507/1k**) |

- **Muertes por lobo:** el número absoluto es idéntico (`16 → 16` en Pradera 1; `15 → 15` en Pradera 2), pero por tiempo vivido bajan (`0,375 → 0,266 / 1k pasos` en Pradera 1; `0,311 → 0,254 / 1k` en Pradera 2) y los mordiscos totales por 1k pasos también bajan (`63 → 55`, de `1,48` a `0,91 / 1k` en Pradera 1; `60 → 64`, de `1,24` a `1,08 / 1k` en Pradera 2).

### 2.3. Consumo, alimentación y origen de las llegadas (absoluto y por 1 000 pasos vividos)

| Métrica | Pradera 1 (`main` → `rama`) | Pradera 2 (`main` → `rama`) |
|---|---|---|
| Bayas comidas | 677 (15,87/1k) → **1 220 (20,28/1k)** | 770 (15,97/1k) → **1 114 (18,83/1k)** |
| Tragos bebidos | 1 170 (27,43/1k) → **1 876 (31,18/1k)** | 1 529 (31,71/1k) → **1 963 (33,18/1k)** |
| Llegadas a arbustos con bayas | 319 (7,48/1k) → **555 (9,23/1k)** | 343 (7,11/1k) → **480 (8,11/1k)** |
| — de ellas: **vueltas a lo recordado** | 117 (2,74/1k) → **199 (3,31/1k)** (+70 %) | 110 (2,28/1k) → **173 (2,92/1k)** (+57 %) |
| — de ellas: **a la vista** | 107 (2,51/1k) → **249 (4,14/1k)** (+133 %) | 156 (3,24/1k) → **219 (3,70/1k)** (+40 %) |
| — de ellas: **descubrimientos** | 95 (2,23/1k) → 107 (1,78/1k) (+13 %) | 77 (1,60/1k) → 88 (1,49/1k) (+14 %) |
| Alimentación media despierta (0–9) | 6,63 → **6,90** | 6,30 → **6,62** |
| Interacciones con arbusto vacío (recordado) | 9 (1) → 10 (0) | 10 (0) → 6 (0) |

*Nota sobre los datos guardados:* los JSON registran `suma_alimentacion_despierta` y `pasos_despierta` (que muestran mayor alimentación media despierta: menos tiempo con hambre baja), pero no guardan una serie separada de pasos con sed baja ni de agua media despierta.

### 2.4. Activación de los contadores del mecanismo en los pares

| Grupo de pares | Pradera 1: `rc_desbloqueadas > 0` (latidos) | Pradera 1: `val_recordadas > 0` (latidos) | Pradera 2: `rc_desbloqueadas > 0` (latidos) | Pradera 2: `val_recordadas > 0` (latidos) |
|---|---|---|---|---|
| **Gana `rama`** (23 / 23) | **21/23** (562) | **22/23** (3 225) | **22/23** (656) | **23/23** (3 055) |
| **Empate** (56 / 57) | 4/56 (232) | 11/56 (863) | 4/57 (128) | 15/57 (617) |
| **Gana `main`** (11 / 10) | 6/11 (118) | 7/11 (344) | 9/10 (131) | 9/10 (498) |

Ejemplos de las vidas que más ganan:
- **Pradera 1, `32021`:** `269 (sed) → 3 000 (viva)` (+2 731 pasos), bayas `6 → 86`, tragos `0 → 130`, vueltas `1 → 25`, `a_la_vista 0 → 15`, `rc=28`, `val=300`.
- **Pradera 1, `32006`:** `500 (lobo) → 3 000 (viva)` (+2 500 pasos), bayas `10 → 86`, tragos `19 → 130`, vueltas `1 → 19`, `rc=100`, `val=371`.
- **Pradera 1, `31025`:** `629 (sed) → 2 919 (hambre)` (+2 290 pasos), bayas `18 → 74`, tragos `15 → 128`, vueltas `1 → 9`, `rc=42`, `val=244`.
- **Pradera 2, `31021`:** `501 (lobo) → 3 000 (viva)` (+2 499 pasos), bayas `12 → 87`, tragos `17 → 126`, vueltas `0 → 23`, `rc=61`, `val=392`.
- **Pradera 2, `32026`:** `514 (hambre) → 3 000 (viva)` (+2 486 pasos), bayas `4 → 84`, tragos `22 → 128`, vueltas `0 → 6`, `rc=49`, `val=376`.
- **Pradera 2, `33024`:** `729 (hambre) → 3 000 (viva)` (+2 271 pasos), bayas `10 → 87`, tragos `32 → 128`, vueltas `0 → 17`, `rc=36`, `val=562`.

---

## 3. Conclusión y qué predicciones del DISENO conviene reescribir

1. **Mecanismo que explica la mejora:** en casi todas las vidas que ganan (21–23 de 23 en ambas praderas), `Valoracion.recordadas` multinecesidad (~3 100 latidos por pradera) y el desbloqueo de `RecordarComida` (~600 latidos por pradera) permiten alternar entre bayas y río sin perder la zona productiva. Sube tanto el volumen absoluto como la tasa por 1 000 pasos vividos de bayas, tragos y vueltas a lo recordado, y sube la alimentación media despierta.
2. **Por qué falló la puerta de proporción de vueltas en Pradera 1 (`−0,028`):** al mantenerse cerca de las manchas y el río, las vueltas suben un **+70 %** (`117 → 199`, `2,74 → 3,31 / 1k`), pero las llegadas `a_la_vista` suben todavía más (**+133 %**, `107 → 249`), bajando el cociente `vueltas / llegadas` pese a que el organismo vuelve mucho más a menudo.
3. **Por qué no bajó el recuento bruto de muertes por necesidad conocida (`26 → 27` y `31 → 30`):** porque al sobrevivir a la fase temprana (p. ej. `32003` pasa de morir en paso 269 con 0 tragos/0 bayas a morir en paso 1 054 tras beber 40 veces y comer 20), más vidas entran en el grupo que ya conoce ambos recursos, y las que ya lo conocían mueren mucho más tarde (`+271,5` pasos de media en Pradera 1; `+148,5` en Pradera 2).
4. **Reescritura de predicciones para futuros diseños (alineado con las reglas del 22/12/2026):**
   - Sustituir la **proporción** `vueltas / llegadas` por **vueltas en número absoluto y por 1 000 pasos vividos**.
   - Sustituir el **recuento bruto** de muertes por necesidad conocida por **tasa por 1 000 pasos vividos** junto con la **vida media/mediana hasta esa muerte** y el número de vidas que alcanzan el horizonte (`viva`).
