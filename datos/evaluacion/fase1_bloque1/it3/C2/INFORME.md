# Fase 1 · Bloque 1 · Iteración 3 · Etapa C2: variantes reservadas

- **Fecha:** 10/12/2026 (17:06 a 17:33).
- **Rama y commit medido:** `conducta/ley-efecto`, commit `0707c69` (código de IdA en `416818b`, sin ningún cambio tras la autorización de la excepción de `DoorKey-5x5` sin manual).
- **Ejecución única:** cada bloque reservado se ejecutó **una sola vez**, con `--variante-reservada`, sin mirar previamente ninguna semilla y sin repetir ninguna.
- **Condiciones:** IdA sin asistir y `referencia_azar`, plazo lógico 40, 4 procesos en paralelo, **0 latidos cortados** en las 40 ejecuciones (300 vidas por condición en cada mundo).
- **Especificaciones:**
  - Laboratorio de MiniGrid: iteración 10, hash `382e308f98f9` (variante reservada: sala de 6×6, comedero como `bola` en `(0, 3)`, ventana 18, pausa larga 300; semillas `5000–5009`).
  - Cámara operante: iteración 7, hash `dd96842ceb5d` (variante reservada: fuente como `tolva` en ranura sorteada por vida, pausa larga 300; semillas `5020–5029`).

## Veredicto: **PRUEBA ANIMAL PASADA EN LOS DOS MUNDOS**

Criterio fijado por el director antes de medir: aparecen en la variante reservada las mismas firmas que en desarrollo (adquisición y extinción en los dos mundos, y recuperación espontánea en la cámara).

| Mundo | Semillas | Vidas / cond. | Adquisición | Extinción | Recuperación | Criterio C2 |
|---|---|---|---|---|---|---|
| MiniGrid (variante) | 5000–5009 | 300 | **aparece** | **aparece** | no aparece | **PASA** |
| Cámara (variante) | 5020–5029 | 300 | **aparece** | **aparece** | **aparece** | **PASA** |

---

## 1. Laboratorio de MiniGrid — Variante reservada (`5000–5009`, `n = 300`)

Comando:
```
python herramientas/laboratorio.py ejecutar --prueba extincion --mundo minigrid --variante-reservada --plazo-logico 40 --quiet --semilla <5000..5009> --agente <ida|referencia_azar> --salida ...
```

- **Adquisición:** `0,3733`, IC 95 % `[0,3454; 0,4013]`, `p = 0,0` → **aparece**.
- **Extinción:** `0,2450`, IC 95 % `[0,2162; 0,2738]`, `p = 0,0` → **aparece**.
- **Recuperación espontánea:**
  - pausa larga frente a corta: `0,0178`, IC 95 % `[−0,0178; 0,0533]`, `p Holm = 0,294` (dentro de ±0,15);
  - normal frente a sin efecto: `−0,0306`, IC 95 % `[−0,0633; 0,0022]`, `p Holm = 0,0027` (dentro de ±0,15);
  - veredicto: **no aparece** (igual que en desarrollo).
- **Tasas medias (`A_fin · B_fin · D_ini`):**
  - `normal`: `0,4158 · 0,3092 · 0,3100`
  - `efecto_continuo`: `0,4158 · 0,5542 · 0,3667`
  - `pausa_corta`: `0,4158 · 0,3092 · 0,2922`
  - `sin_efecto`: `0,0392 · 0,0008 · 0,0322`
- **Controles de calidad:**
  - Saciedad (`efecto_continuo − normal` en B): `1,158` puntos, IC 95 % `[1,104; 1,212]` (dentro del margen de 10).
  - Alimentación al empezar D: `49,84` en las cuatro condiciones.
  - Primer contacto (normal): `288/300` vidas, paso medio `73,36` (mediana `34,0`), alimentación media `57,92` (hambre `0,173`), actos: `toggle: 231`, `pickup: 57`.
  - Latidos cortados: **0**.

---

## 2. Cámara operante — Variante reservada (`5020–5029`, `n = 300`)

Comando:
```
python herramientas/laboratorio.py ejecutar --prueba extincion --mundo camara --variante-reservada --plazo-logico 40 --quiet --semilla <5020..5029> --agente <ida|referencia_azar> --salida ...
```

- **Adquisición:**
  - discriminación (`tolva` frente a `palanca`): `0,9950`, IC 95 % `[0,9881; 1,0019]`, `p Holm = 0,0`;
  - subida en A (`A_fin − A_ini`): `0,2683`, IC 95 % `[0,2388; 0,2978]`, `p Holm = 0,0`;
  - frente al azar (información): `0,6600`, IC 95 % `[0,6327; 0,6873]`, `p = 0,0`;
  - veredicto: **aparece**.
- **Extinción:** `0,6942`, IC 95 % `[0,6716; 0,7167]`, `p = 0,0` → **aparece**.
- **Recuperación espontánea:**
  - pausa larga frente a corta: `0,3744`, IC 95 % `[0,3500; 0,3989]`, `p Holm = 0,0`;
  - normal frente a sin efecto: `0,3864`, IC 95 % `[0,3557; 0,4171]`, `p Holm = 0,0`;
  - veredicto: **aparece**.
- **Tasas medias (`A_fin · B_fin · D_ini`):**
  - `normal`: `0,9950 · 0,3058 · 0,6922`
  - `efecto_continuo`: `0,9950 · 1,0000 · 1,0000`
  - `pausa_corta`: `0,9950 · 0,3058 · 0,3178`
  - `sin_efecto`: `0,0000 · 0,0000 · 0,0000`
- **Controles de calidad:**
  - Saciedad (`efecto_continuo − normal` en B): `2,397` puntos, IC 95 % `[2,390; 2,403]` (dentro del margen de 10).
  - Alimentación al empezar D: `49,845` en las cuatro condiciones.
  - Primer contacto (normal): `300/300` vidas, paso medio `4,22` (mediana `5,0`), alimentación media `60,01` (hambre `0,143`), actos: `morder: 300`.
  - Latidos cortados: **0**.

---

## 3. Comprobado frente a interpretado

- **Comprobado:** todas las cifras, IC 95 %, valores `p` / `p Holm`, tasas medias, controles de saciedad, primer contacto y 0 latidos cortados proceden directamente de `resumen_mg_variante.json` y `resumen_cam_variante.json` en esta misma carpeta (resumidos con `estadistica.firmas_extincion` sobre las 40 ejecuciones `.json.gz`).
- **Interpretado:** la consistencia entre desarrollo (semillas 31–32) y las variantes reservadas con otro objeto (`bola` en sala 6×6 con pausa 300; `tolva` con pausa 300) confirma que adquisición y extinción en los dos mundos, y la recuperación espontánea en la cámara, no dependen de la geometría, del objeto ni de la longitud de pausa usados durante el desarrollo.

## 4. Ficheros en esta carpeta

- `extincion_var_ida_5000..5009.json.gz` y `extincion_var_referencia_azar_5000..5009.json.gz` (20 ficheros)
- `camara_extincion_var_ida_5020..5029.json.gz` y `camara_extincion_var_referencia_azar_5020..5029.json.gz` (20 ficheros)
- `resumen_mg_variante.json` y `resumen_cam_variante.json`
