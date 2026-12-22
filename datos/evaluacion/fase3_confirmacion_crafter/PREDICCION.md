# Encargo 57, parte C · Confirmación de la mejora de Crafter con semillas nuevas: predicción y puerta, antes de medir

22/12/2026. Escrito y subido antes de lanzar ninguna medición de esta parte.

## Qué se compara

- **«main»** = `origin/main` `eb967853` tal cual: Huir hacia salidas con valor, el paso 1 (caras (i) y (ii), B.1 y B.4),
  el arreglo del olvido y la memoria por necesidad.
- **«apagado»** = el mismo commit con, en una copia sin commit: `DESEMPATAR_SALIDA = False` (`ida/s1/comun.py:21`);
  `Alimentarse.ACERCARSE_A_LO_NUEVO` y `Alimentarse.LO_NUEVO_RESPETA_PELIGRO` = False
  (`ida/s1/reaccionar/estrategias/alimentarse.py:107,111`); `Explorar.BUSCAR_POR_NECESIDAD` = False
  (`ida/s2/reaccionar/estrategias/explorar.py:47`); `SeguirEnMovimiento.BUSCAR_POR_NECESIDAD` = False
  (`ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:43`); `Objeto.UNO_POR_CLASE` = False
  (`ida/s1/interpretar/objeto.py:44`); `Proposicion.OLVIDO_ENTERO` = False (`ida/nucleo/memoria/proposiciones.py:48`).
  La memoria por necesidad queda encendida, como en `main`. Son los mismos interruptores que la comprobación conjunta
  (encargo 54, parte B).
- **«sin_memnec»** (información, sin puerta): `main` con `MemoriaEpisodica.MEMORIA_POR_NECESIDAD = False`
  (`ida/core/memoria/memoria_episodica.py:39`), para separar el efecto de la memoria por necesidad en Crafter.

## Medición

Semillas **132, 133 y 134** (reservadas en la HOJA; escaneo del 22/12/2026: sin uso). Se gastan una sola vez: lo que
salga es el resultado, sin repetir ni ampliar. `herramientas/evaluar_crafter.py --sin-herencia --semilla S --pasos 20000
--plazo-logico 40 --quiet`, las tres versiones: 9 ejecuciones, 3 procesos como máximo. Válido solo con 0 latidos cortados
en todo el lote; si hay alguno, se informa y no se interpreta.

## Predicción (main frente a apagado)

1. **La vida mejora.** Duración de cada vida en pasos del entorno (sin la última de cada ejecución, censurada). Razón de
   Hodges–Lehmann sobre el logaritmo (main / apagado) con el IC 95 % de Moses, como `fase2_paso2/.../analiza_crafter.py`.
   **Se cumple si la razón > 1 y el límite inferior del IC > 1.** Se informan también la p de Mann–Whitney bilateral y la
   razón con todas las vidas (como en la comprobación conjunta, 1,051 en las semillas de desarrollo).
2. **Suben `make_wood_pickaxe`, `place_table`, `make_wood_sword` y `eat_cow`.** D17 (`logros_d17_conducta`: McNemar
   exacta por episodio pareado, Holm entre los 22 logros, α 0,05, `pasos_minimos` 20 000). Cada uno se cumple si aparece
   entre los cambios significativos con diferencia > 0. Se informa cada uno por separado, con su diferencia en puntos y
   su IC 95 %.
3. **Ningún logro baja** (D17, Holm): la lista `bajan` vacía.

Estas son las medidas del resultado que se busca: la duración de la vida y los logros. Se informan además, sin puerta, las
causas de muerte (zombi, hambre, sed, flecha) por versión.

**Veredicto.** «Se confirma la mejora» si se cumplen 1, 2 (los cuatro) y 3. Si se cumplen 1 y 3 pero no los cuatro de 2,
«se confirma en parte», con la lista de los que no suben. Si no se cumple 1 o 3, «no se confirma». Se informa con el signo
que salga.

## Score (regla i de la HOJA, 22/12/2026), sin puerta

La Score de cada versión con su IC 95 % (bootstrap por episodio, 2000 réplicas, semilla 42), por semilla y en conjunto, y
la diferencia pareada main − apagado (y main − sin_memnec) con el IC del bootstrap pareado estratificado de
`resumen_evaluacion.comparar_pareado_conjunto`. No hay predicción sobre la Score: no se presenta como mejora (D18).

## Información: main frente a sin_memnec

Las mismas medidas (vida, D17, Score, muertes), sin puerta ni predicción. En las semillas de desarrollo (encargo 54, C) la
razón fue 0,983.

## Potencia, comprobada antes de medir

`analiza.py`, aplicado a los datos ya publicados de la comprobación conjunta (semillas de desarrollo 31–33,
`fase3_conjunta/datos`, «despues» como main y «antes» como apagado), reproduce sus cifras (Score 21,38 / 24,48 / 19,73
frente a 20,06 / 22,23 / 19,07; razón con todas las vidas 1,051; suben los cuatro logros; ninguno baja). Con esos datos,
la puerta 1 **no se cumpliría**: razón 1,054, IC de Moses [0,992; 1,123], p 0,092, con 193 y 207 vidas. Si el efecto
real es de ese tamaño, con unas 200 vidas por versión lo esperable es que el IC incluya el 1. Se mantiene la puerta
estricta, porque es la que corresponde a afirmar que la vida mejora. El aviso queda escrito antes de medir.

## Análisis

[`analiza.py`](analiza.py), escrito antes de medir: `python datos/evaluacion/fase3_confirmacion_crafter/analiza.py
<carpeta con main/, apagado/ y sin_memnec/> <salida.json>`.
