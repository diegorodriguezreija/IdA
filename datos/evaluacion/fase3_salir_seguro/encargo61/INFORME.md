# Encargo 61, parte B.2 · Salir seguro (v2): ¿actúa el mecanismo?

> Rama `conducta/salir-seguro` con `origin/main` (`daa8f4b5`) fusionado (`22c5a88c`). Fecha: 22/12/2026.
> Crafter, semillas de desarrollo 31–33, 20 000 pasos del entorno por semilla, `--sin-herencia --plazo-logico 40`,
> `REGISTRAR_RECINTO = True` (registro ampliado de la rama: luz, peligro exterior, `deficit_max`, estrategia y motivo de
> la acción ganadora en cada salida). **0 latidos cortados.**
> Versiones: **encendida** (`MANTENER_HORIZONTE_DENTRO`, `Proteger.SALIR_SEGURO`, `SalirDelRecinto.SALIR_SEGURO` y
> `Proteger.PROTEGER_PERMANENCIA` en `True`), **apagada** (los cuatro en `False`, mismo árbol y proceso,
> `envoltorio.py`) y **main** (`origin/main`, `daa8f4b5`). Sin herencia entre versiones.
> Datos en `datos/`; análisis en `analisis.json` (`analiza_b.py b2`); órdenes y tiempos en `lote/`.

## Regla fijada en el encargo antes de medir

Si la medida de mecanismo cambia con claridad (IC 95 % que excluye el 0 y un cambio de al menos un 30 % en número
absoluto), se propone medir las muertes con 600 vidas en otra noche; si no, el arreglo no actúa como se diseñó y no se
mide más. IC por bootstrap de episodios estratificado por semilla (2000 remuestreos, semilla 42).

## Resultado

La apagada es **idéntica a main** en las tres semillas (0 diferencias en pasos, logros, causa de muerte y recompensa
de cada vida) y la equivalencia con los cuatro interruptores apagados da `EQUIVALENCIA: OK`.

| Medida (3 semillas, número absoluto) | Encendida | Apagada (= main) | Diferencia [IC 95 %] | Cambio |
|---|---|---|---|---|
| **Salidas del recinto con poca luz** (`luz < 0,85` y `deficit_max < 0,90`) | 160 | 161 | −1 [−97; +89] | −0,6 % |
| Salidas del recinto, todas | 245 | 193 | +52 [−56; +157] | +27 % |
| Muertes por zombi en la mañana siguiente (pasos 271–360), información | 11 | 15 | −4 [−13; +5] | −27 % |

Salidas con poca luz por estrategia ganadora del latido de salida (registro ampliado):

| Estrategia (motivo) | Encendida | Apagada |
|---|---|---|
| ninguna acción ganadora («sigue dormido») | 67 | 56 |
| ninguna acción ganadora («sin candidatos») | 47 | 22 |
| `S1:proteger:cobijo` («proteger: cerrar place_stone …») | 43 | 50 |
| `S1:huir:seguridad` («huir de zombi») | 0 | 17 |
| `S3:perseguir_metas:progresar` | 1 | 6 |
| `S1:afrontar:seguridad` | 0 | 4 |
| `S1:sobresalto:seguridad` | 1 | 3 |
| `S1:alimentarse:sed` | 1 | 2 |
| `S2:refugiarse:seguridad` | 0 | 1 |

Con peligro exterior > 0 en el momento de salir: 2 (encendida) frente a 30 (apagada).

- **Vida** (encendida frente a main): razón de Hodges–Lehmann 1,005 [0,949; 1,070], p 0,80 (194 y 199 vidas sin la
  última de cada ejecución; mediana 246 frente a 247 pasos).
- **Logros:** ninguno cambia (D17, McNemar con Holm, α 0,05).
- **Score de Crafter:** encendida 21,87 [19,94; 23,44]; main 22,70 [20,35; 24,90]; diferencia pareada −0,78
  [−2,17; +0,43].
- **Muertes por causa:** encendida zombi 137, hambre 27, sed 16, flecha 14, sin causa 3 (197 vidas); main zombi 137,
  sed 24, hambre 23, flecha 15, sin causa 3 (202 vidas).

## ¿Actúa el mecanismo?

**No como se diseñó.** La medida fijada (salidas con poca luz y sin emergencia) no cambia: 161 → 160, con un IC que
contiene el 0 y un cambio del −0,6 %. Por la regla, no se mide más (no se propone la medición de 600 vidas).

Lo que dice el registro ampliado, como información (no es la medida de la puerta):

1. Las salidas que el arreglo quería quitar sí desaparecen: con peligro exterior, 30 → 2; por `huir de zombi`, 17 → 0;
   por `perseguir_metas`, 6 → 1.
2. Pero la mayoría de las «salidas» que cuenta el registro no son aperturas: en la encendida, 114 de 160 ocurren sin
   ninguna acción ganadora («sigue dormido» 67, «sin candidatos» 47) y 43 con `Proteger` *cerrando* (`place_stone`).
   El registro cuenta los latidos en que la pieza `Recinto` pasa de `dentro = True` a `False`, y ese cambio ocurre sin
   que IdA abra nada. Sin comprobar en el código: puede deberse a cómo `Recinto` recalcula `dentro` (por ejemplo, de
   noche, con menos vista, o mientras se coloca la piedra que cierra).
3. Consecuencia: la medida de mecanismo, tal como está definida, está dominada por cambios del indicador `dentro` que
   no son salidas. Antes de otra iteración habría que comprobar en el código de `Recinto` por qué cambia `dentro` sin
   acción, y redefinir la medida (por ejemplo, salidas con una acción ganadora que abre o que pica una pared del
   recinto). Esto es una propuesta para el diseño, no una medida nueva.

## Justificación de los dos valores fijos nuevos


1. **Confianza de 0,95 al quedarse dentro** (`ida/s1/reaccionar/estrategias/proteger.py:154`,
   `confianza = acotar(max(fuerza, 0,95))`, solo cuando `PROTEGER_PERMANENCIA` y `fuerza > cobijo`).
   - **Qué hace.** El Tribunal puntúa `arousal·estrés + confianza·(1 − estrés)` (`ida/core/actuar/tribunal.py:50`). En
     calma (estrés bajo) pesa sobre todo la confianza. Las estrategias que picaban la pared del recinto llegan con
     confianza alta: `PerseguirMetas` con la tasa estimada de la acción (≈ 0,95 según el diagnóstico del DISENO, §5.2) y
     `CogerLoUtil` ≈ 0,9. Con la confianza antigua (`acotar(cobijo)`, p. ej. 0,43 al amanecer) la permanencia perdía
     siempre en calma. Con 0,95 queda a la altura de la competidora más fuerte medida en el diagnóstico.
   - **De dónde sale.** No se reutiliza ningún parámetro de IdA: es un literal nuevo. En todo `ida/` solo aparece otro
     0,95 (`REDUCCION_HIPOTESIS`, `ida/nucleo/memoria/mecanismos.py:223`), sin relación. El valor se eligió para igualar la
     confianza típica de las competidoras del diagnóstico, no a partir de un principio biológico ni de una medida propia.
   - **Límite.** Igualar no garantiza ganar por la confianza sola. Frente a `PerseguirMetas` con arousal 0,50 y
     confianza 1,0, la permanencia con `fuerza = 0,85` (esperando luz plena) puntúa `0,35·estrés − 0,05·(1 − estrés)
     = 0,40·estrés − 0,05` más que ella: gana con estrés > 0,125 y supera `Tribunal.EMPATE = 0,02` (`tribunal.py:27`)
     con estrés > 0,175; en calma casi total pierde o empata. Es un valor fijo sin más derivación que la dicha.
2. **Horizonte mínimo de 1,0 al quedarse dentro** (`ida/s1/comun.py:219`, `horizontes[COBIJO] = h_ant if h_ant > 0 else 1,0`,
   solo con `MANTENER_HORIZONTE_DENTRO`, dentro y con la tendencia del cobijo positiva).
   - **Qué hace.** La alostasis anticipa con `max(d, d + t·h)` (`comun.py:225`). Fuera del recinto, `h` es el coste en
     pasos del mejor sitio; dentro era 0 y borraba la anticipación, lo que producía el oscilador de periodo 2. La regla
     nueva conserva el horizonte del latido anterior; el 1,0 solo actúa si el anterior era 0 (p. ej. el primer latido
     dentro sin horizonte previo o tras un latido con coste 0).
   - **De dónde sale.** Es la unidad del horizonte: un paso (el horizonte del cobijo es un coste en pasos, `comun.py:197`).
     Con `h = 1`, la anticipación suma una sola vez la tendencia por latido (`t`, media móvil con ventana 50,
     `VENTANA_TENDENCIA`, `comun.py:18`), que es pequeña; su papel es que el horizonte no sea 0, no fijar su tamaño.
   - **Límite.** No es un parámetro ajustado; cualquier valor positivo pequeño cumple el mismo papel, y su efecto sobre
     la intensidad es del orden de `t` (pequeño). No se ha medido una alternativa.

## Tests

`python -m pytest -q` en la rama con main fusionado: 1 fallo, 2540 pasan, 1 omitido. El fallo,
`tests/test_defensa.py::test_crafter_fija_la_escala_de_antes` (`MundoCrafter.perfil.escala == Escala()`, falla porque
`luz_minima_salida` vale 0,85 en Crafter y 0,0 por defecto), ya estaba en la punta de la rama antes de fusionar
(`7c0e5320`): viene del parámetro de escala nuevo del DISENO §6.1, no de la fusión. No se ha tocado el test; resolverlo
(actualizar la escala de referencia de ese test o no) es una decisión de diseño.

## Reproducir

Desde la raíz de cada árbol: `python envoltorio.py <b2_on|b2_off|main> herramienta herramientas/evaluar_crafter.py
--sin-herencia --semilla <s> --pasos 20000 --plazo-logico 40 --quiet --salida <ruta>/crafter_<s>.json` (las órdenes
exactas en `lote/ordenes.txt`; `<tmp>/scripts/` es esta carpeta). Análisis, desde un árbol de la rama:
`python datos/evaluacion/fase3_salir_seguro/encargo61/analiza_b.py b2 <encendida> <apagada> <main> <salida.json>`.
