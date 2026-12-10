# Fase 1 · Paso 1c · Que lo nutritivo sea de la necesidad que lo pide (Apetito específico)

- **Rama:** `conducta/apetito-especifico` (desde `origin/main` `3b9e478`).
- **Commits:**
  - `b9ba7c0`: diagnóstico de la etapa 1 (`diag_etapa1_main.json`) y excepción en `.gitignore`.
  - `08c5095`: especificaciones e instrumento (`apetito_especifico.json`, extensión retrocompatible de `ida/mundos/camara/`, sintéticos, estadística y tests).
  - `363099b`: mecanismo (R11 por necesidad, `Organismo._subieron` desde interocepción, `Alimentarse` por necesidad, regla «saciado» por necesidad y tests).
  - `90dc083`: datos de la prueba animal (desarrollo y variante reservada `5030–5039`), Crafter (31–33), MiniGrid (31) y firmas.
- **Modo de puerta:** modo rápido (`docs/PUERTAS_CONDUCTA.md`, 8.4 y 9). Fecha: 10/12/2026. Todas las mediciones con plazo lógico 40 y **0 latidos cortados**.

---

## 1. Diagnóstico de la etapa 1 (¿era cierta la premisa?)

Traza sobre `main` (`3b9e478`, tras el bloque 1), Crafter semilla 31, 20 000 pasos del entorno, vista oficial, sin herencia, manual estricto, perfil Equilibrado, plazo lógico 40, 0 latidos cortados (`diagnostico/diag_etapa1_main.json`).

### 1.1 Recuento en `main` tras el bloque 1

En 20 000 pasos (75 episodios, 19 400 latidos), se ejecutaron **3 494** `COMER` (3 244 `agua`, 220 `vaca`, 9 `piedra`, 6 `mesa`, 6 `arbol`, 3 `carbon`, 3 `horno`, 3 `planta`), con 3 047 juicios marcados como `sin_evidencia = "saciado"`:

| Caso | Total en `main` | Por `S1:alimentarse` | Por `S3:perseguir_metas` | Con `valor_habito > 0` |
|---|---:|---:|---:|---:|
| `COMER agua` con `agua = 100` | **2 969** | **1 233** (`impulso = hambre`) | **1 736** (`metas: agua ← COMER agua`) | 1 233 (todos los de S1) |
| `COMER vaca/planta` con `comida = 100` | **41** (`vaca`) | **10** (`impulso = sed`) | **31** (`metas: vaca ← COMER vaca`) | 10 (todos los de S1) |

### 1.2 Veredicto sobre la premisa y Puerta 1

La premisa de F1-4 era **parcialmente cierta y parcialmente incompleta**:

1. **Los 1 736 casos originales del informe del paso 1** (antes del bloque 1) son exactamente los **1 736** `COMER agua` propuestos por **`S3:perseguir_metas:progresar`** (`motivo: "metas: agua ← COMER agua"`, `valor_habito = 0`). Es S3 persiguiendo la meta declarada de `agua` (`collect_drink`), ajena a `Alimentarse`.
2. **Los 1 233 casos nuevos tras el bloque 1** (y 10 `COMER vaca` con comida llena) son **100 % un problema de distinguir necesidades en `S1:alimentarse`**, pese a que la sección `satisface` en memoria sabía correctamente que `agua → sed: 0,9333, hambre: 0,0` y `vaca → hambre: 0,90, sed: 0,0`.

Se identificaron **cuatro causas directas en el código** (Puerta 1 superada):

1. **El hábito de R11 no distingue necesidades** (`ida/nucleo/memoria/proposiciones.py:335-368, 431-437`; `ida/s1/reaccionar/estrategias/alimentarse.py:106-114, 155-160`): `Registro` guardaba un único `valor` por `(verbo, clase)`. En `Alimentarse._comestible(ctx, "hambre")`, `satisface["hambre"] = 0,0` rechazaba `agua`, pero `_con_habito` hacía `comestible(o) or self._habito(ctx, o)` y `valor_accion(COMER, "agua") = 0,75` (aprendido por sed) la aceptaba para hambre.
2. **`Organismo._subieron` no leía las constantes de interocepción** (`ida/core/latido.py:367-370`): solo inspeccionaba `Efecto.delta` (que en Crafter solo lleva `vitalidad`, `alimentacion` y `energia`, no `comida` ni `agua`), dejando `Registro.necesidades` vacío (`{}`) en Crafter.
3. **Caída al modo sin necesidad cuando `Apetencia` se poda por amplitud** (`ida/s1/reaccionar/estrategias/alimentarse.py:147-149`): cuando `agua = 100` (`sed = 0`), las piezas `Apetencia` de `agua` tenían `deseo = arousal = 0,0` y en los latidos con saturación de amplitud se podaban, dejando `ctx.onda.ev("Apetencia")` vacío (`0` piezas en 1 171 de los 2 969 casos). `_por_necesidad(ctx)` devolvía `False` y `Alimentarse` caía al modo sin necesidad, que usa `_nutritivo(o)` genérico y `soma.alimentacion < 95` (`min(comida, agua)`).
4. **La regla «saciado» no distingue necesidades** (`ida/core/actuar/actuador.py:64-66`): bastaba con que *cualquier* constante nutritiva estuviera a 100 para devolver `"saciado"`, impidiendo que un `COMER` sin efecto sobre una necesidad no llena contara como evidencia.

---

## 2. Diseño del mecanismo y qué reutiliza

Referentes: apetitos específicos (Richter, 1936), aliestesia (Cabanac, 1971), saciedad específica (Rolls, 1981, 1986) y aprendizaje de incentivo (Dickinson y Balleine, 1994). Sin mención a ninguna tarea, objeto ni mundo en los paquetes base.

1. **Reutilización (5.0.1):** se reutilizan `Apetencia` (`ida/s1/interpretar/apetencia.py`), la sección `"satisface"` (`Aliestesia`), `Registro` (`proposiciones.py`), `Alimentarse` (`alimentarse.py`) y `sin_evidencia_nutritiva` (`actuador.py`). Ninguna sección ni relación nueva. Los mecanismos apagados de los bloques E y F (`mecanismos.py`) tratan consolidación, sueño, evocación y expectativas generales; no resuelven la especificidad por necesidad.
2. **`Organismo._subieron` y `_necesidades_activas`** (`ida/core/latido.py:289-294, 367-380`): `_subieron` lee tanto `Efecto.delta` como el `delta` de `Interocepcion` (igual que `Apetencia.aprender`), poblando `Registro.necesidades` en cualquier mundo con constantes propias. `_necesidades_activas` identifica las necesidades nutritivas con déficit (`n.deficit(inter) > 0`).
3. **Valor de la acción e intentos por necesidad** (`ida/nucleo/memoria/proposiciones.py`):
   - `Registro.por_necesidad: Dict[str, Tuple[float, float, int]]` guarda `(valor, inhibicion, t)` por necesidad concreta que subió (`reforzar(..., necesidades=subieron)`), manteniendo el valor global como respaldo cuando no hay necesidad declarada o nada aprendido.
   - `Registro.neto(reloj, necesidad=...)` y `Proposiciones.valor_accion(..., necesidad=...)`: si se pide una necesidad concreta y `por_necesidad` tiene entradas, devuelve el neto para esa necesidad (`0,0` si el par solo sirvió a otra necesidad).
   - `Registro.intentos_necesidad` y `Proposiciones.probada(..., necesidad=...)`: para `NUTRITIVO`, probar una clase cuando una necesidad está saciada no impide probarla cuando esa necesidad se activa.
   - Interruptor de ablación: `Proposicion.APETITO_ESPECIFICO = True`.
4. **`Alimentarse` por necesidad** (`ida/s1/reaccionar/estrategias/alimentarse.py`):
   - `_por_necesidad(ctx)` es `True` si `APETITO_ESPECIFICO` está activo y o bien hay piezas `Apetencia` o bien la sección `"satisface"` está activa en memoria (evitando la caída al modo genérico cuando `Apetencia` se poda por amplitud o cuando no hay manual).
   - `_comestible(ctx, impulso)` consulta `Apetencia` si está en la Onda, `satisface_de(ctx, o)` si `_nutritivo(o)` y `"satisface"` existe, y `_habito(ctx, o, impulso)` usando `valor_accion(..., necesidad=impulso)`.
   - `_fuentes(ctx, impulso)` incluye clases con `valor_accion(..., necesidad=impulso) > 0` y `_por_probar` pasa `impulso` a `probada`.
5. **Regla «saciado» por necesidad** (`ida/core/actuar/actuador.py:54-83`): si todas las necesidades nutritivas están a 100 (o si el contexto no tiene sección `"satisface"`), devuelve `"saciado"`. Si solo algunas están a 100, devuelve `"saciado"` únicamente si la clase del objetivo satisface alguna de esas necesidades llenas (`satisfaccion(clase) >= 0,3`). En caso contrario, el `COMER` sin efecto cuenta como evidencia real (salvo que sea `"agente"`).
6. **Rasgo del arquetipo (5.0.4):** **ninguno**. Distinguir qué necesidad homeostática satisface cada recurso es una propiedad fisiológica/homeostática del organismo (aliestesia), no un rasgo de personalidad. La persistencia ante la extinción (`responsabilidad`), la curiosidad (`apertura`) y el peligro (`neuroticismo`) siguen modulados por sus rasgos actuales.
7. **Regla 8.2:** `Apetencia` y `Alimentarse` ya son Componentes; no se ha tocado ningún mecanismo de la lista de 8.2 (curiosidad, dopamina tónica, atribución del daño, episodios ni sueño).

---

## 3. Prueba animal: el apetito específico (cámara operante)

Especificación declarativa: `ida/mundos/camara/pruebas/apetito_especifico.json` (hash `108a3046cab1…`).
- **Configuración:** 2 necesidades (`hambre → comida`, `sed → agua`, umbral 95), 2 fuentes (`comedero → hambre`, `bebedero → sed`) y 1 inerte (`palanca`), en 3 ranuras permutadas al azar por vida, intervalo variable `[2, 6]` (media 4), ventana 4, manual vacío, sin rasgos valorados.
- **Privación controlada:** 4 bloques de 8 ensayos (`E_hambre`, `E_sed`, `P_hambre`, `P_sed`). Al empezar cada bloque se fija una necesidad a 40 y la otra a 100 (mantenida saciada durante el bloque).
- **Firma (fijada antes de medir):** conjunción de dos comparaciones pareadas por vida (Wilcoxon bilateral + Holm, α = 0,01, margen de equivalencia ±0,15): `preferencia_hambre` (en `P_hambre`, `comedero − bebedero`) > 0 y `preferencia_sed` (en `P_sed`, `bebedero − comedero`) > 0.

### 3.1 Desarrollo (semillas 31 y 32, 60 vidas por agente, plazo lógico 40, 0 cortados)

Comando: `laboratorio.py ejecutar --mundo camara --prueba apetito_especifico --agente <ag> --semilla <31|32> --plazo-logico 40` y `resumen` (`camara/desarrollo/resumen_desarrollo.json`). **`INSTRUMENTO: OK`**, potencia 0,887.

| Agente | `pref_hambre` [IC 95 %] (p Holm) | `pref_sed` [IC 95 %] (p Holm) | `pref_global` (inf.) | Tasas `P_hambre` (com / beb / pal) | Tasas `P_sed` (com / beb / pal) | Veredicto | Criterio |
|---|---|---|---|---|---|---|---|
| `positivo` | +0,6062 [0,5220; 0,6905] (0,0) | +0,6708 [0,5913; 0,7504] (0,0) | +0,6385 | 0,690 / 0,083 / 0,210 | 0,079 / 0,750 / 0,179 | **aparece** | cumple |
| `nutritivo_general` | +0,3104 [0,1635; 0,4573] (0,0007) | −0,2625 [−0,4172; −0,1078] (0,0030) | +0,0240 | 0,598 / 0,288 / 0,206 | 0,596 / 0,333 / 0,217 | **no aparece** | cumple |
| `azar` | +0,0396 [−0,0326; 0,1118] (0,7636) | −0,0083 [−0,0712; 0,0545] (0,7636) | +0,0156 | 0,321 / 0,281 / 0,365 | 0,294 / 0,285 / 0,377 | **no aparece** | cumple |
| **IdA (paso 1c)** | **+0,9958 [0,9875; 1,0042] (0,0)** | **+0,9812 [0,9535; 1,0090] (0,0)** | **+0,9885** | **0,996 / 0,000 / 0,000** | **0,000 / 0,981 / 0,000** | **aparece** | — |
| **IdA ablación (`sin_apetito_especifico`)** | +0,9958 [0,9900; 1,0017] (0,0) | **−1,0000 [−1,0000; −1,0000] (0,0)** | −0,0021 | 0,996 / 0,000 / 0,000 | 1,000 / 0,000 / 0,000 | **no aparece** | — |

### 3.2 Variante reservada (semillas `5030–5039`, una sola vez, `n = 300` vidas, 0 cortados)

Otras fuentes (`tolva` → hambre, `fuente` → sed), otro inerte (`boton`), ventana 5, intervalo 5 (`[3, 7]`), y orden invertido de privación (`E_sed` 10, `E_hambre` 10, `P_sed` 10, `P_hambre` 10). Commit `363099b` (árbol limpio), `camara/variante/resumen_variante.json`:

| Agente | `n` | `pref_hambre` [IC 95 %] (p Holm) | `pref_sed` [IC 95 %] (p Holm) | `pref_global` (inf.) | Tasas `P_hambre` (tol / fue / bot) | Tasas `P_sed` (tol / fue / bot) | Veredicto |
|---|---:|---|---|---|---|---|---|
| **IdA (variante)** | 300 | **+0,9993 [0,9984; 1,0003] (0,0)** | **+0,9997 [0,9990; 1,0003] (0,0)** | **+0,9995** | 0,999 / 0,000 / 0,000 | 0,000 / 1,000 / 0,000 | **aparece (PASA)** |

---

## 4. Segundo mundo: Crafter (desarrollo 31–33, 20 000 pasos, plazo lógico 40)

### 4.1 Medida directa: `COMER` con la necesidad correspondiente llena

Mismo protocolo (`vista=oficial`, `manual=estricto`, `sin_herencia`, `Equilibrado`, plazo lógico 40, 0 latidos cortados en todas las corridas; `diagnostico/diag_etapa1_main.json` y `medida_directa/directa_*.json`):

| Semilla | Versión | `COMER` total | `agua` con `agua=100` (total) | `agua` con `agua=100` (**S1**) | `agua` con `agua=100` (**S3**) | `comida` con `comida=100` (total) | `comida` con `comida=100` (**S1**) | `comida` con `comida=100` (**S3**) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 31 | `main` | 3 494 | 2 969 | 1 233 | 1 736 | 41 | 10 | 31 |
| 31 | `rama` | 2 223 | 1 626 | **0** | 1 626 | 27 | **0** | 27 |
| 32 | `main` | 3 820 | 3 325 | 1 185 | 2 140 | 62 | 18 | 44 |
| 32 | `rama` | 2 618 | 2 019 | **0** | 2 019 | 41 | **1** | 40 |
| 33 | `main` | 3 723 | 3 200 | 915 | 2 285 | 53 | 13 | 40 |
| 33 | `rama` | 2 640 | 2 140 | **0** | 2 140 | 37 | **0** | 37 |
| **Total (60k)** | **`main → rama`** | **11 037 → 7 481** | **9 494 → 5 785 (−39,1 %)** | **3 333 → 0 (−100 %)** | 6 161 → 5 785 | **156 → 105 (−32,7 %)** | **41 → 1 (−97,6 %)** | 115 → 104 |

### 4.2 Control de humo de Crafter (PUERTAS 8.4, semillas 31–33, 20 000 pasos)

Comando: `evaluar_crafter.py --pasos 20000 --semilla S --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`. 0 latidos cortados en las 6 corridas (`crafter/crafter_*.json.gz`).

| Semilla | Score `main` | Score `rama` | % de `main` (umbral ≥ 80 %) | Logros de `main` (≥ 3 ep.) desaparecidos | Muertes hambre (`main → rama`) | Muertes sed (`main → rama`) | Muertes zombi (`main → rama`) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 31 | 19,28 % | 20,41 % | **105,9 %** | 0 | 9 → 6 | 8 → 4 | 51 → 48 |
| 32 | 19,49 % | 24,05 % | **123,4 %** | 0 | 4 → 9 | 8 → 7 | 57 → 47 |
| 33 | 19,10 % | 19,42 % | **101,7 %** | 0 | 5 → 7 | 5 → 11 | 58 → 47 |
| **Suma / media** | **19,29 %** | **21,29 %** | **110,4 %** | **0** | **18 → 22** | **21 → 22** | **166 → 142** |

**Veredicto control de humo Crafter: PASA** (todas las semillas > 100 % de `main`, 0 logros desaparecidos).

---

## 5. Control de humo de MiniGrid (PUERTAS 8.4)

Comando: `evaluar_minigrid.py --nivel N --semilla 31 --episodios 50 --plazo-logico 40 [--sin-manual]` para N ∈ {1, 2, 3}, en `main` (`3b9e478`) y en la rama (`363099b`), 0 latidos cortados (`minigrid/mg_*.json.gz`).

- **Resultado:** **30 de 30 combinaciones** (15 tareas × con y sin manual) son **idénticas** a `main` en tasa de éxito y pasos medios (`Δ = 0,0 pp` en las 30; la excepción de `DoorKey-5x5` sin manual no empeora).
- **Por qué:** MiniGrid tiene una única necesidad (`hambre`) y no monta `Apetencia` ni la sección `"satisface"`.
- **Veredicto control de humo MiniGrid: PASA.**

---

## 6. Equivalencia e invariancia (solo información, en serie y sin carga)

Ejecutadas en serie y sin carga sobre `363099b` (`firmas/equivalencia.txt` y `firmas/invariancia.txt`):
- `minimo`: **OK** (equivalencia e invariancia).
- `ajedrez`: **OK** (equivalencia e invariancia).
- `snake`: **OK** (equivalencia e invariancia).
- `crafter`: difiere respecto a las referencias previas (esperado en un paso de conducta sobre Crafter).
- `archivos`: difiere respecto a `datos/invariancia/referencia.json` (referencia anterior al bloque 1, sin rebasar).

No se han regenerado `datos/equivalencia/` ni `datos/invariancia/referencia.json`.

---

## 7. Sobriedad (D18) y Auditoría de generalidad (D20)

### D18 (antes y después)

| Elemento | Antes (`3b9e478`) | Después (`conducta/apetito-especifico`) |
|---|---|---|
| Componentes | sin cambios | sin cambios (`doc-repositorio/componentes.toml` sin tocar) |
| Estrategias | sin cambios | sin cambios |
| Piezas propias de un mundo | sin cambios | sin cambios (`tests/test_trinquete_mundos.py` pasa) |
| Secciones de memoria | sin cambios | sin cambios (reutiliza `"satisface"` y `Registro`) |
| Parámetros nuevos | — | **0** (reutiliza `SATISFACE_MIN = 0,3` y `TASA_ERROR = 0,5`; añade interruptor de ablación `Proposicion.APETITO_ESPECIFICO`) |

Tres preguntas de D18: (1) el cambio sirve a S1 (homeostasis / aliestesia) y a la memoria activa (R11); (2) no añade Componentes, estrategias ni parámetros nuevos; (3) mejora demostrada en prueba animal con ablación y variante reservada, más reducción de 3 333 → 0 en `S1:Alimentarse` en Crafter.

### D20 (auditoría de generalidad)

- **Paquetes base tocados** (`ida/nucleo/memoria/proposiciones.py`, `ida/core/latido.py`, `ida/core/actuar/actuador.py`, `ida/s1/reaccionar/estrategias/alimentarse.py`): cero palabras de mundo, cero umbrales de un mundo, `tests/test_pureza.py` pasa.
- Toda la lógica opera sobre `Perfil.necesidades`, los deltas de `Interocepcion`, la sección `"satisface"` y `Registro.por_necesidad`. Funciona de manera idéntica en la cámara operante (sin espacio, sin manual, 2 necesidades) y en Crafter (2D, con manual, 2 necesidades), sin cambiar MiniGrid, mínimo, ajedrez ni Snake.

---

## 8. Lo comprobado y lo interpretado

**Comprobado (con datos y referencias al código):**
- En `main` (`3b9e478`), 1 736 de los 2 969 `COMER agua` con sed llena (semilla 31) los propone `S3:perseguir_metas` y 1 233 `S1:alimentarse:hambre`.
- En la rama (`363099b`), los `COMER agua` con sed llena de `S1:alimentarse` caen de 3 333 a **0** en las semillas 31–33 (60 000 pasos), y los de comida con hambre llena de `S1` caen de 41 a **1**.
- En la cámara operante (`apetito_especifico`), el instrumento pasa con sintéticos (`INSTRUMENTO: OK`), IdA pasa desarrollo (`+0,9958` / `+0,9812`), la ablación elimina la firma (`+0,9958` / `−1,0`), y la variante reservada `5030–5039` pasa (`+0,9993` / `+0,9997`, `n = 300`, 0 cortados).
- Control de humo: Crafter `105,9 %`, `123,4 %`, `101,7 %` de `main` (0 logros desaparecidos); MiniGrid 30/30 combinaciones idénticas a `main`.

**Interpretado:**
- Los 5 785 `COMER agua` con sed llena que permanecen en Crafter (60 000 pasos) se deben a que `S3:perseguir_metas` persigue el logro `collect_drink` del manual aunque la sed esté llena, y `COMER agua` no logra incrementar `drink` cuando ya está en 9/9. Eso corresponde a la planificación/metas de S3 (no a `Alimentarse`), y queda como observación aparte para el director.

---

## 9. Propuestas para la documentación viva (sin editar)

- **`docs/HOJA_DE_RUTA.md`:** marcar el paso `1c` como hecho con su commit de fusión y anotar el bloque reservado `5030–5039` de la cámara operante (`apetito_especifico`) como gastado.
- **`docs/PENDIENTES.md`:** cerrar `F1-4` con referencia a este paso y abrir una nota menor si se desea que `S3:perseguir_metas` no insista en metas de consumo cuya necesidad ya está al 100 %.
- **`docs/PUERTAS_CONDUCTA.md`:** sin cambios normativos; registrar el bloque `5030–5039` si procede.

---

## 10. Verificación final sobre `aac22a6` (sin cambios de código)

Comprobación pedida por el director antes de fusionar, tras añadir en `aac22a6` la condición `sum(1 for n in ctx.perfil.necesidades if n.rasgo == Alimentarse.rasgo) > 1` en `Alimentarse._por_necesidad` (`ida/s1/reaccionar/estrategias/alimentarse.py:156-167`). Todas las mediciones del 10/12/2026 con plazo lógico 40 y **0 latidos cortados** (datos en `verificacion_final/`).

1. **MiniGrid, control de humo (`aac22a6` frente a `main` `3b9e478`, niveles 1–3, semilla 31, 50 episodios, con y sin manual, 0 cortados):** **30 de 30 combinaciones idénticas** a `main` en tasa de éxito y pasos medios (`Δ = 0,0 pp`, `DoorKey-5x5` sin manual sin cambio). **PASA.**
2. **Hito del bloque 1 sobre `aac22a6` (desarrollo, semillas 31–32, 60 vidas por condición, sin asistir, 0 cortados):**
   - **Laboratorio de MiniGrid** (hash `382e308f98f9`): adquisición `0,6250` [0,5593; 0,6907] (`aparece`), extinción `0,3792` [0,3253; 0,4330] (`aparece`), recuperación `0,0667 / 0,0833` (`no aparece`). Idéntico al bloque 1 (`0,625`, `0,379`, `0,067 / 0,083`). **PASA.**
   - **Cámara operante** (hash `dd96842ceb5d`): adquisición `disc 1,0 · sub 0,2667` (`aparece`), extinción `0,6542` [0,6036; 0,7047] (`aparece`), recuperación `0,3722 / 0,2986` (`aparece`). Idéntico al bloque 1 (`1,0 · 0,267`, `0,654`, `0,372 / 0,299`). **PASA.**
3. **Invariancia `main` (`3b9e478`) frente a `aac22a6` (en serie y sin carga, semillas 1–3, 400 latidos):** **`minimo: OK`**, **`archivos: OK`**, **`ajedrez: OK`**, **`snake: OK`** (`verificacion_final/invariancia_main_vs_aac22a6.txt`). Ningún mundo vivo cambia frente a `main`.
4. **Crafter y prueba de apetito específico:** no se repiten; en ambos mundos hay exactamente 2 necesidades con `rasgo == "nutritivo"` (`hambre` y `sed`), por lo que la condición `> 1` añadida en `alimentarse.py:166` evalúa siempre a `True` y no altera ningún latido.
