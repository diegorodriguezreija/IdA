# Encargo 61, parte B.1 · Materiales a tiempo (v2): ¿actúa el mecanismo?

> Rama `conducta/materiales-a-tiempo` con `origin/main` (`daa8f4b5`) fusionado (`369716a2`). Fecha: 22/12/2026.
> Crafter, semillas de desarrollo 31–33, 20 000 pasos del entorno por semilla, `--sin-herencia --plazo-logico 40`,
> `REGISTRAR_RECINTO = True` (registro de solo lectura de la rama). **0 latidos cortados.**
> Versiones: **encendida** (los cinco interruptores en `True`: `SIN_INERCIA_TENDENCIA`, `TENDENCIA_RAPIDA_SUBIDA`,
> `ANTICIPAR_COBIJO`, `PRIORIZAR_PETICIONES`, `RESERVAR_PEDIDO`), **apagada** (los cinco en `False`, mismo árbol y mismo
> proceso, `envoltorio.py`) y **main** (`origin/main`, `daa8f4b5`). Sin herencia entre versiones.
> Datos en `datos/`; análisis en `analisis.json` (`analiza_b.py b1`); órdenes y tiempos en `lote/`.

## Regla fijada en el encargo antes de medir

Si la medida de mecanismo cambia con claridad (IC 95 % que excluye el 0 y un cambio de al menos un 30 % en número
absoluto), se propone medir las muertes con 600 vidas (60 000 pasos) en otra noche; si no, el arreglo no actúa como se
diseñó y no se mide más. IC por bootstrap de episodios estratificado por semilla (2000 remuestreos, semilla 42),
diferencia de totales en el mismo presupuesto de pasos.

## Resultado

La medida de mecanismo se lee en la rama encendida frente a la apagada, porque el registro solo existe en la rama. La
apagada es **idéntica a main** en las tres semillas (0 diferencias en pasos, logros, causa de muerte y recompensa de
cada vida) y la equivalencia con los cinco interruptores apagados da `EQUIVALENCIA: OK`.

| Medida (3 semillas, número absoluto) | Encendida | Apagada (= main) | Diferencia [IC 95 %] | Cambio |
|---|---|---|---|---|
| **Latidos ganados por la Peticion de Proteger antes del paso 150** (mecanismo) | 1602 | 393 | +1209 [+907; +1542] | +308 % |
| **Vidas con piedra al atardecer** (`piedras_paso_150 > 0`) (resultado) | 69 | 70 | −1 [−20; +18] | −1,4 % |
| Piedras en el inventario al paso 150 (total) | 153 | 182 | −29 [−83; +27] | −16 % |
| Muertes por zombi en la primera noche (pasos 150–270), información | 112 | 110 | +2 [−18; +21] | +1,8 % |

- **Vida** (encendida frente a main): razón de Hodges–Lehmann 0,996 [0,939; 1,057], p 0,91 (194 y 199 vidas sin la
  última de cada ejecución; mediana 239 frente a 247 pasos).
- **Logros:** ninguno cambia (D17, McNemar con Holm, α 0,05).
- **Score de Crafter:** encendida 23,87 [21,41; 25,97]; main 22,70 [20,35; 24,90]; diferencia pareada +1,07
  [−1,31; +3,37].
- **Muertes por causa:** encendida zombi 146, hambre 18, sed 15, flecha 15, sin causa 3 (197 vidas); main zombi 137,
  sed 24, hambre 23, flecha 15, sin causa 3 (202 vidas).

## ¿Actúa el mecanismo?

**La primera pieza actúa; la segunda, no.** La Peticion de Proteger gana el Tribunal cuatro veces más a menudo antes
del atardecer (393 → 1602 latidos), con un IC lejos del 0: `PRIORIZAR_PETICIONES` hace lo que se diseñó. Pero eso no
llega al resultado que se buscaba: las vidas con piedra al atardecer no cambian (70 → 69) y la piedra en el inventario
al paso 150 tiende a bajar (182 → 153, IC con el 0 dentro). Las muertes por zombi de la primera noche tampoco se mueven
(110 → 112).

**Aplicación de la regla:** la medida de mecanismo de los latidos de Peticion cambia con claridad (IC que excluye el 0 y
+308 %), así que, según la regla, se propone medir las muertes con 600 vidas en otra noche (DISENO §6, con la nota de
potencia). La medida de resultado (vidas con piedra al atardecer) no cambia, así que la vía por la que el arreglo
debería bajar las muertes (más piedra a tiempo) no aparece en estos datos. Es decisión del autor si gastar la noche:
con lo medido, no hay ninguna señal de que las muertes vayan a bajar.

No se ha diagnosticado por qué ganar la Peticion no se traduce en piedra (posibles vías, sin comprobar: la petición que
gana no es de piedra, o lo es pero la piedra no está al alcance a tiempo).

## Tests

`python -m pytest -q` en la rama con main fusionado: 2539 pasan, 1 omitido, 0 fallos.

## Reproducir

Desde la raíz de cada árbol: `python envoltorio.py <b1_on|b1_off|main> herramienta herramientas/evaluar_crafter.py
--sin-herencia --semilla <s> --pasos 20000 --plazo-logico 40 --quiet --salida <ruta>/crafter_<s>.json` (las órdenes
exactas en `lote/ordenes.txt`; `<tmp>/scripts/` es esta carpeta). Análisis, desde un árbol de la rama:
`python datos/evaluacion/fase3_materiales/encargo61/analiza_b.py b1 <encendida> <apagada> <main> <salida.json>`.
