# Diagnóstico: legado sin proposiciones en los linajes de MiniGrid

Fecha: 7/12/2026. Rama `diag/herencia-minigrid` (desde `main`, 42ef0e5). Diagnóstico **solo por lectura** de código y de
ficheros ya guardados: no se ejecutó ninguna medición, test ni script de IdA (había mediciones de G5 en marcha). Las únicas
órdenes fueron de lectura (`git`, `grep`, `sed`, y `gzip -dc` / `python -I` para leer los JSON guardados).

## Síntoma

Cuatro linajes de G = 20, semilla 31, `--plazo-logico 40`, guardados en `datos/evaluacion/minigrid/g5_preparacion/`
(commit de la medición 6213953, `arbol_limpio: false`): FourRooms sin manual, DoorKey-8x8 sin manual, LavaGapS7 sin manual
y LavaGapS7 con P02 invertido (`ablacion_falso`). Los cuatro terminan con `legado_final.proposiciones = []`.

## 1. Camino de `--herencia` en MiniGrid

| # | Eslabón | Fichero y función | ¿Se ejecuta en MiniGrid? |
|---|---|---|---|
| 1 | Linaje en un directorio temporal | `herramientas/evaluar_minigrid.py:205-206` (`evaluar_entorno`) | Sí |
| 2 | Memoria nueva, manual (si lo hay) y legado anterior | `evaluar_minigrid.py:214-220` → `Memoria.aplicar_manual` (`ida/nucleo/memoria/almacen.py:166`), `Memoria.heredar` (`almacen.py:206`) | Sí: `heredados` = 1 (FourRooms, Lava), 5–7 (DoorKey) desde la generación 2 |
| 3 | Vida | `evaluar_minigrid.py:236` → `Organismo.vivir` (`ida/core/latido.py:434`) | Sí |
| 4a | Fin por **lava** | El adaptador da `Efecto(muerte=True, causa=None)` y vitalidad 0 (`ida/mundos/minigrid/adaptador.py:438-455`; `ida/core/actuar/actuador.py:62-63`). `vivir` ve `not esta_vivo` → `_causa_de_muerte` y `_aprender_de_la_muerte` (`latido.py:449-451`, `326-337`) → `Memoria.aprender(..., causa=self._causa(c, onda, "sospecha"), mortal=True)` | Sí, pero **`causa` sale `None`** (ver §4) |
| 4b | Fin por **meta** u **objetivo** | `vivir` corta con `if self.mundo.terminado(): break` (`latido.py:453-454`) sin aprender de la última acción | El último efecto (llegar a la meta) no llega a `Memoria.aprender` |
| 4c | Fin por **tiempo** | Igual que 4b (`terminado()` con `truncado`, `adaptador.py:447-448`) | Ídem |
| 5 | «Consolidación» | No hay eslabón de consolidación en el camino del legado. `Memoria.consolidar` solo corre al dormirse (`latido.py:439-443`) y solo olvida (`almacen.py:143-160`); el legado se lee directamente de `memoria.saber` | — (igual en Crafter) |
| 6 | Escritura del legado | `evaluar_minigrid.py:242-245` → `Memoria.legado(org.ciclo)` (`almacen.py:187-204`) → `Linaje.registrar` (`ida/nucleo/linaje.py:84-90`), que escribe `linaje.json` | Sí |
| 7 | Carga en la generación siguiente | `evaluar_minigrid.py:219-220` (`linaje.legado()`) | Sí |

El filtro decisivo está en el eslabón 6: `Memoria.legado` solo pasa las proposiciones en estado `DEMOSTRADA`
(`almacen.py:192-196`); los registros con `n ≥ 2` y lo que da cada sección (p. ej. requisitos con un éxito) pasan sin ese filtro.

## 2. Camino de Crafter con herencia («31h» de la equivalencia) y dónde se separan

`herramientas/equivalencia.py:182-205` llama a `evaluar_crafter.py` con herencia y compara el legado. El camino de
`herramientas/evaluar_crafter.py` es el mismo en estructura:

- Memoria nueva → `aplicar_manual` (siempre) → `heredar(linaje.legado())` (`evaluar_crafter.py:250-253`).
- `org.vivir` (`:291`) → `memoria.legado(org.ciclo)` → `linaje.registrar` (`:323-324`).
- Diferencias que no afectan a las proposiciones: el arquetipo muta (`:245`), hay `Persistencia` en SQLite (`:217`, `:269`, `:298`),
  que no alimenta el legado.

**Dónde se separan:** no en la herramienta, sino en el organismo montado.

1. **Amenaza no está montada en MiniGrid.** Es un general `opcional` (`doc-repositorio/componentes.toml:131-138`,
   `hoy_en = ["crafter"]`); Crafter la pide en `opcionales=["Apetencia", "Amenaza", "Afrontar", "Proteger"]`
   (`ida/mundos/crafter/adaptador.py:486`) y el registro de MiniGrid no pide ninguno (`ida/mundos/minigrid/adaptador.py:401-404`);
   `ida/core/montaje.py:107-117` quita los opcionales no pedidos. Amenaza es el único que escribe `onda.notas["sospecha"]`
   y `onda.notas["atribucion"]` (`ida/s1/sentir/amenaza.py:589`, `595`; no hay otro escritor en `ida/`). En los dos mundos el
   adaptador da `causa=None` (Crafter: `ida/mundos/crafter/adaptador.py:576`), así que la causa del daño solo sale de ahí
   (`Organismo._causa`, `latido.py:471-481`).
2. **Las vidas de Crafter son largas.** Las proposiciones `UTIL` se demuestran con confirmaciones repetidas en una vida; el legado
   de 31h trae, p. ej., en la generación 1: `zombi PELIGROSO 0,719`, `piedra UTIL 0,778`, `madera UTIL 0,776`
   (`datos/equivalencia/legado_herencia_31.json`, 14 legados).

## 3. Ficheros guardados

`datos/evaluacion/minigrid/g5_preparacion/linaje_*_31.json.gz` (filas `por_episodio` con `heredados`, `saber_final` y
`legado_proposiciones`). Además quedaron los `linaje.json` en `%TEMP%\ida_linaje_minigrid_*` (el directorio temporal no se
borra); los cuatro de 20 generaciones coinciden con los JSON (`lava, vivo=False` ×20 en dos; `meta` ×8 + `tiempo` ×12 en
FourRooms; `meta` ×1 + `tiempo` ×19 en DoorKey).

| Linaje | `legado_final` | `saber_final` (estado, confianza) |
|---|---|---|
| FourRooms sin manual | proposiciones `[]`; registros `MOVER suelo` (n 87, media −0,799) | `pared UTIL` HIPOTESIS 0,405; en las vidas con meta, `{}` (una vez `meta UTIL` 0,405) |
| DoorKey-8x8 sin manual | proposiciones `[]`; 3 registros; requisitos `COGER llave` y `USAR puerta_con_llave` (1 éxito) | `llave UTIL` 0,405, `pared UTIL` 0,405 (máximo 0,494 en la generación 1) |
| LavaGapS7 sin manual | proposiciones `[]`; registros `MOVER suelo` (n 10, media −19,833) | `{}` en las 20 generaciones: «lava» no aparece nunca |
| LavaGapS7, P02 invertido | proposiciones `[]`; registros `MOVER suelo` (n 13, media −15,226) | `lava PELIGROSO` HIPOTESIS 0,25 y `meta NUTRITIVO` HIPOTESIS 0,55 en las 20 |

Qué contienen: el legado **sí** se escribe y se carga (registros y requisitos pasan; `heredados` > 0). Qué falta: ninguna
proposición llega a `DEMOSTRADA`, y la muerte por lava se registra como `MOVER` sobre `suelo` con daño −100, sin causa.

## 4. Conclusión: (b) fallo de IdA, no de la herramienta

El camino de la herramienta es el mismo que en Crafter y funciona (§1, §3). El legado sale sin proposiciones porque ninguna
cumple `DEMOSTRADA` (`ida/nucleo/memoria/proposiciones.py:61-70`): `confirmaciones ≥ 3`, `confianza ≥ 0,7` y 30 latidos sin
refutar. Dos condiciones no se cumplen:

**(i) La muerte por lava no se atribuye, y por eso el atajo del trauma no se dispara.** `Memoria.aprender` solo crea o
confirma `PELIGROSO` y aplica el trauma (`mortal`: confirmaciones a 3 y confianza a 0,7, demostrada de una vez) si hay
`causa` (`proposiciones.py:283-287`). En MiniGrid:
- el mundo no la da (`causa=None`, `adaptador.py:453-454`);
- `_causa(c, onda, "sospecha")` necesita `onda.notas["sospecha"]`, que no existe sin Amenaza → devuelve `None` (`latido.py:478-480`).

Aunque se montara Amenaza, su reparto da peso 0 a lo que no se espera que dañe: `golpe` usa el previo solo si
`Memoria.peligrosa(clase)` (`amenaza.py:199-203`, `291-297`), y `peligrosa` exige `confianza ≥ 0,5` (`proposiciones.py:323-327`).
Sin manual, «lava» no tiene proposición; con P02 invertido, su confianza es 0,25. En las dos condiciones el reparto sale vacío y
la lava seguiría sin atribuirse. Solo con el manual completo (P02 afirma: confianza (0,3 + 0,8)/2 = 0,55) Amenaza la atribuiría.
**No verificado por ejecución**: los cuatro linajes medidos son sin manual o con P02 invertido.

**(ii) Lo no letal no llega a 0,7 en una vida.** `confirmar` sube `c ← c + 0,15·(1 − c)` desde 0,3 (`proposiciones.py:28`,
`72-76`): 0,405 → 0,494 → 0,570 → 0,634 → 0,689 → 0,736; hacen falta **6 confirmaciones en una sola vida**. Lo observado es 1 o 2
(máximo `pared UTIL` 0,494 en DoorKey, generación 1). Como solo se hereda lo demostrado, cada generación vuelve a empezar en 0,3:
la evidencia no se acumula entre generaciones (los registros sí, porque pasan con `n ≥ 2`).

Además, el éxito no se aprende: al llegar a la meta, `vivir` corta por `terminado()` sin el latido que contrastaría el efecto
(`latido.py:453-454`; `_aprender_de_la_muerte` solo corre si muere), y `aprender` solo confirma `NUTRITIVO` con `COMER`
(`proposiciones.py:274-279`), no con llegar (`MOVER`) a la meta. Por eso en las 8 vidas con meta de FourRooms no queda nada sobre
la meta (una vez `meta UTIL` 0,405, de otra acción).

No es (a): el legado se escribe y se carga (`heredados` 1–7, registros y requisitos heredados). No hace falta (c): las cifras
guardadas y el código bastan para nombrar las condiciones que fallan. Lo que no se ha comprobado ejecutando es el efecto de un
arreglo (p. ej., montar Amenaza en MiniGrid y medir con el manual completo); eso es diseño y queda fuera de este encargo.

## Por qué la lava se queda exactamente en 0,25

Solo en la condición con P02 invertido. `aplicar_manual` crea `lava PELIGROSO` con `c_exp = 0,3` (valor por defecto,
`proposiciones.py:28`) y `aplicar_autoridad("niega", 0,8, 1,0)` da `c_aut = 1 − 0,8 = 0,2`, `w_aut = 1,0`
(`almacen.py:163-164, 179`; `proposiciones.py:91-101`). La confianza combinada es
`(w_exp·c_exp + w_aut·c_aut)/(w_exp + w_aut)` con `w_exp = 1 + confirmaciones + refutaciones = 1` (`proposiciones.py:50-55`):
(1·0,3 + 1·0,2)/2 = **0,25**. No se mueve porque nunca hay `confirmar` ni `refutar` sobre «lava» (sin causa, §4 i); es
HIPOTESIS porque tiene 0 confirmaciones; y no se hereda (no es demostrada): cada generación la vuelve a poner el manual. Por la
misma cuenta, `meta NUTRITIVO` = (0,3 + 0,8)/2 = 0,55. Sin manual, «lava» no llega a existir en la memoria.
