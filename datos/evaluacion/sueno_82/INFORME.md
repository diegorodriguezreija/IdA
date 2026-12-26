# Encargo 82 · Informe del arreglo del sueño en el núcleo v2

**Fecha:** 26/12/2026  
**Rama:** `nucleo/sueno` (desde `congelado-2026-12-25`, `c77a6d26`)  
**Guion y datos:** `datos/evaluacion/sueno_82/medir_82.py`, `congelado.json`, `sin_cansancio_124.json`, `completo_1234.json`  
**Predicciones previas:** `docs/encargos/82_PREDICCIONES.md` (v1 en `fbddcfad`, v2 en `620d281b`)

## 1. Qué se arregla (posterior a la congelación)

En `congelado-2026-12-25` había tres errores en el sueño del núcleo v2:

1. En `ida/core/memoria/valor_actos.py`, el acto que llevaba a dormir nunca pasaba por `contar`, así que dormir siempre parecía nuevo.
2. En `ValorActos._sueño`, si el organismo despertaba y actuaba en el mismo latido (acto propio del repertorio), `dormido_desde` se descartaba sin aprender el sueño.
3. En `ida/core/latido.py` (`Organismo._dormir`), con hambre crítica o al superar descanso ≥ 95 y energía ≥ 85, la mente despertaba y elegía actos aunque el mundo informara `obs.dormido = True` (cuerpo dormido): esos actos no ocurrían en el mundo pero se aprendían, y el sueño se cerraba y abría en cada latido.

**Cambios que se quedan (1, 2 y 4):**
- Cambio 1: el sueño se aprende siempre al despertar (también si despierta y actúa en el mismo latido; si vuelve a dormir, cierra el primero y abre el segundo).
- Cambio 2: dormir cuenta para la novedad una vez por sueño, al empezar.
- Cambio 4: en `Perfil.nucleo = "v2"`, si el mundo informó `obs.dormido = True`, `Organismo._dormir` sigue el ciclo de sueño sin despertar por su cuenta (`obs.dormido = None` y `Perfil.nucleo = "actual"` sin cambios).

**Cambio retirado (3):**
- El cambio 3 (cansancio del sueño al despertar si el impulso no bajó y la firma no cambió) se midió por separado (`2fe76105`) y se retiró con `git revert 2fe76105` (`bb6b5e92`) por no superar la puerta fijada antes de medir (−115,5 < −100 pasos frente a los cambios 1, 2 y 4).

**Nota sobre el defecto conocido de la pradera:** el defecto documentado en el encargo 78 (el Core despertaba antes que el mundo: 868 de 60 823 actos en la auditoría del cuerpo) queda arreglado en el encargo 82 (cambio 4) solo para `Perfil.nucleo = "v2"`. **La IdA anterior (`Perfil.nucleo = "actual"`) conserva este defecto, incluida la comparación del hito 2 (888 frente a 441).**

## 2. Medición en la pradera (semilla 7033)

- **Protocolo:** Pradera sin manual, `contrato=2`, 40 linajes × 50 vidas, cuentan las vidas 31–50 (800 vidas por condición), plazo lógico 40, 2 procesos, mismos sorteos en las tres condiciones (`Azar(7033).derivar(10000 * linaje + vida)`).
- **Latidos cortados:** **0** en las 6000 vidas (3 × 40 × 50).
- **Comando:**
  ```powershell
  .venv\Scripts\python.exe datos\evaluacion\sueno_82\medir_82.py --todo <salida_tmp> <wt_congelado> <wt_17a8045e> <wt_2fe76105>
  ```

### Tabla principal (vidas 31–50, N = 40 linajes, 800 vidas por condición)

| Condición | Commit | Pasos medios | IC 95 % | Vidas al tope (3000) | Linajes < 400 | Latidos durmiendo (Core / mundo) | Latidos cortados |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| Congelado | `c77a6d26` | 784,3 | [650,6; 918,1] | 115 / 800 (14,4 %) | 13 / 40 | 18,85 % / 20,27 % | 0 |
| Cambios 1, 2 y 4 (sin cansancio) | `17a8045e` | 599,9 | [487,2; 712,7] | 75 / 800 (9,4 %) | 21 / 40 | 17,12 % / 17,14 % | 0 |
| Arreglo completo (1, 2, 3 y 4) | `2fe76105` (`620d281b`) | 484,4 | [369,1; 599,7] | 44 / 800 (5,5 %) | 31 / 40 | 14,12 % / 14,14 % | 0 |

### Causas de fin en las vidas 31–50 (800 vidas por condición)

| Condición | Sed | Agotamiento | Lobo | Vivo (tope 3000) | Hambre |
| --- | ---: | ---: | ---: | ---: | ---: |
| Congelado (`c77a6d26`) | 258 | 133 | 248 | 115 | 46 |
| Cambios 1, 2 y 4 (`17a8045e`) | 262 | 213 | 211 | 75 | 39 |
| Arreglo completo (`2fe76105`) | 277 | 248 | 201 | 44 | 30 |

### Diferencias emparejadas por linaje (IC 95 % t de Student, N = 40)

| Comparación | Δ pasos | IC 95 % | Puerta |
| --- | ---: | --- | --- |
| `17a8045e` (1, 2 y 4) − congelado | −184,4 | [−365,9; −2,9] | Se quedan siempre (corrigen error) |
| `2fe76105` (completo) − congelado | −299,9 | [−473,7; −126,2] | Informativo |
| `2fe76105` (completo) − `17a8045e` (1, 2 y 4) | **−115,5** | [−288,6; +57,5] | **NO CUMPLE** (listón: ≥ −100 pasos) → retirado |

### Cifra nueva de la pradera

Con la semilla 7033 (40 linajes × 50 vidas, vidas 31–50, plazo lógico 40): **784 pasos** el congelado y **600 pasos** con el arreglo (cambios 1, 2 y 4). La cifra anterior del hito 2 (888 pasos) incluía el error de novedad permanente de `dormir` (que actuaba como apoyo accidental para dormir en la pradera) y el despertar de la mente con el cuerpo dormido.

## 3. Contraste con las predicciones previas (`docs/encargos/82_PREDICCIONES.md`)

- **Falló (congelado):** se predijo 850–950 pasos y 8–12 linajes < 400; salió 784,3 pasos y 13/40 linajes < 400.
- **Falló (`17a8045e` vs congelado):** se predijo un efecto neutro o ligeramente positivo (−60 a +120 pasos); salió −184,4 [−365,9; −2,9] pasos, activando la condición de refutación (> 100 pasos de bajada), con más muertes por agotamiento (133 → 213) y más linajes < 400 (13 → 21).
- **Falló (`2fe76105` vs `17a8045e`):** se predijo un cambio pequeño (−40 a +60 pasos) cumpliendo la puerta; salió −115,5 [−288,6; +57,5] pasos, fallando la puerta (agotamiento 213 → 248, linajes < 400: 21 → 31).
- **Se cumplió:** el porcentaje de latidos durmiendo bajó del congelado (20,27 %) a `17a8045e` (17,14 %, −3,13 pp) y volvió a bajar con el cambio 3 (14,14 %, −3,00 pp adicionales). La brecha entre `dormido_mundo` y `dormido_core` pasó de 1,42 pp a 0,02 pp con el cambio 4.

## 4. Auditoría de sobriedad (D18) y generalidad (D20)

- **D18 (antes → después):** Componentes montados sin cambios; estrategias sin cambios; piezas propias de cada mundo sin cambios; parámetros nuevos: 0.
- **D20:** toca la base en 2 ficheros (`ida/core/memoria/valor_actos.py` e `ida/core/latido.py`), más citas de líneas en `ida/telemetria/web/lab/biologia.js`. No nombra ningún mundo. En mundos sin `dormir` (KeyCorridorS3R2, UnlockPickup, Room-Monster-15x15) es idéntico acto a acto y en el legado al congelado; en `Perfil.nucleo = "actual"`, `equivalencia.py` en verde.
