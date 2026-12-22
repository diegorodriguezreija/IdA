# Encargo 57, parte C · Confirmación de la mejora de Crafter con semillas nuevas: informe

22/12/2026. La predicción, la puerta y el análisis se escribieron y se subieron antes de medir: [`PREDICCION.md`](PREDICCION.md)
y [`analiza.py`](analiza.py) (`c394976c`).

**Código.** «main» = `origin/main` `eb967853` tal cual (Huir, paso 1, arreglo del olvido y memoria por necesidad).
«apagado» = el mismo commit con, en una copia sin commit, `DESEMPATAR_SALIDA`, `Alimentarse.ACERCARSE_A_LO_NUEVO`,
`Alimentarse.LO_NUEVO_RESPETA_PELIGRO`, `Explorar.BUSCAR_POR_NECESIDAD`, `SeguirEnMovimiento.BUSCAR_POR_NECESIDAD`,
`Objeto.UNO_POR_CLASE` y `Proposicion.OLVIDO_ENTERO` = False. «sin_memnec» = `main` con
`MemoriaEpisodica.MEMORIA_POR_NECESIDAD = False`. Los valores se comprobaron importándolos desde cada copia antes de lanzar.

**Lote.** Semillas **132, 133 y 134** (reservadas en la HOJA, gastadas aquí una sola vez). 9 órdenes
([`lote/ordenes.txt`](lote/ordenes.txt): `evaluar_crafter.py --sin-herencia --semilla S --pasos 20000 --plazo-logico 40`),
`fase3_paso1b/lote.sh` con 3 procesos, de 10:34 a 10:54. Salida 0 en las 9, sin trazas de error, 20 000 pasos del entorno
en cada una y **0 latidos cortados** (el campo `latidos_cortados` está en los 9 ficheros y vale 0). Datos en [`datos/`](datos/);
análisis completo en [`analisis.json`](analisis.json).

## Resultado: no se confirma la mejora

| Puerta (main frente a apagado) | Resultado | ¿Se cumple? |
|---|---|---|
| 1. La vida mejora: razón HL > 1 y límite inferior del IC de Moses > 1 | **0,981 [0,925; 1,039]**, p 0,52 (Mann–Whitney), 203 y 198 vidas; mediana 230 frente a 239 pasos | **No** |
| 2. Suben con Holm `make_wood_pickaxe`, `place_table`, `make_wood_sword` y `eat_cow` | solo `eat_cow` (p Holm 0,030) | **No** (1 de 4) |
| 3. Ningún logro baja (D17, Holm) | ninguno baja | Sí |

Veredicto con la regla fijada antes: **NO SE CONFIRMA** (falla la puerta 1). Con todas las vidas, la razón es 0,982. En las
semillas de desarrollo había sido 1,051 (1,054 [0,992; 1,123] sin la última vida). El aviso de potencia de la predicción
ya decía que, con un efecto de ese tamaño, el IC incluiría el 1. Aquí la estimación queda además por debajo de 1.

**Logros predichos** (D17: episodios pareados por orden, 194; apagado → main; diferencia en puntos con su IC 95 % por
bootstrap; p de McNemar exacta y p de Holm entre 22):

| Logro | Apagado → main | Diferencia [IC 95 %] | p | p Holm |
|---|---|---|---|---|
| `make_wood_pickaxe` | 76,3 → 82,0 % | +5,7 [0,0; +11,9] | 0,108 | 1,0 |
| `place_table` | 82,5 → 89,7 % | +7,2 [+2,1; +12,4] | 0,016 | 0,32 |
| `make_wood_sword` | 62,9 → 70,6 % | +7,7 [+1,0; +15,0] | 0,044 | 0,84 |
| `eat_cow` | 72,7 → 82,0 % | **+9,3 [+4,1; +15,0]** | 0,0014 | **0,030** |
| `collect_drink` (no predicho) | 77,8 → 89,2 % | **+11,3 [+6,7; +16,5]** | < 0,0001 | **< 0,001** |
| `collect_iron` | 7,2 → 9,8 % | +2,6 [−1,0; +6,7] | 0,30 | 1,0 |

Los cuatro logros predichos tienen la estimación positiva y del mismo orden que en desarrollo (+10 a +12 allí, +6 a +9
aquí), pero solo `eat_cow` pasa Holm. `collect_drink` sube con Holm sin estar predicho; en desarrollo subió +6,7 sin pasar
Holm. `collect_iron` no baja (en desarrollo, −2,6).

**Muertes** (apagado → main, todas las vidas): zombi 139 → 145, sed 31 → 18, hambre 16 → 20, flecha 10 → 19, lava 1 → 1,
desgaste 1 → 0, vivas al final 3 → 3. Bajan las muertes por sed, como corresponde a la subida de `collect_drink`. Suben
las de flecha y zombi, y la vida total no cambia.

## Score (regla i), sin puerta

Score de cada versión con su IC 95 % (bootstrap de episodios, 2000 réplicas, semilla 42; todos los episodios):

| Versión | 132 | 133 | 134 | Conjunto |
|---|---|---|---|---|
| main | 23,76 [21,16; 25,93] | 24,36 [20,23; 27,68] | 22,08 [18,75; 24,65] | **23,80 [21,66; 25,50]** (206 episodios) |
| apagado | 26,53 [19,83; 32,13] | 20,89 [17,83; 23,59] | 23,35 [20,29; 25,61] | **24,27 [21,07; 27,25]** (201) |
| sin_memnec | 24,16 [21,36; 26,50] | 21,32 [18,23; 23,71] | 21,19 [18,22; 23,61] | **22,48 [20,88; 23,93]** (202) |

Diferencia pareada de la Score (bootstrap pareado estratificado por semilla de `comparar_pareado_conjunto`, sobre los
primeros min(n₁, n₂) episodios de cada semilla, por eso no coincide con la resta de las Score de la tabla):

| Comparación | 132 | 133 | 134 | Conjunto |
|---|---|---|---|---|
| main − apagado | −1,85 [−7,22; +4,57] | +3,70 [−0,49; +7,82] | −0,47 [−3,94; +2,33] | **+0,15 [−3,13; +3,33]** |
| main − sin_memnec | +0,38 [−0,72; +1,66] | +2,66 [+0,17; +5,15] | +1,21 [−1,32; +3,46] | **+1,60 [+0,06; +3,04]** |

La Score no cambia entre main y apagado. En la semilla 132, el apagado tiene una Score alta con un IC ancho
([19,8; 32,1]). Son semillas de validación, pero la Score no tenía predicción y no se presenta como mejora (D18).

## Información: main frente a sin_memnec (la memoria por necesidad)

- Vida: razón HL 0,982 [0,926; 1,039], p 0,52 (203 y 199 vidas). No cambia, igual que en desarrollo (0,983).
- Logros (D17, Holm): sube `eat_cow` (+7,1 [+3,1; +11,2], p Holm 0,029); ninguno baja. Sin pasar Holm: `collect_iron` +3,6
  (p 0,016; Holm 0,33) y `place_table` +3,6 (p 0,039; Holm 0,78).
- Score: +1,60 [+0,06; +3,04] en conjunto. Sin predicción y sin puerta: es una comparación informativa.
- Muertes (sin_memnec → main): zombi 143 → 145, hambre 24 → 20, sed 19 → 18, flecha 13 → 19.

Esta separación no es aditiva. «Apagado» lleva la memoria por necesidad encendida, así que main − apagado mide los tres
arreglos con ella encendida. Que `eat_cow` suba en las dos comparaciones no permite atribuírselo a ninguno de los dos
cambios por separado sin una celda con todo apagado, que no se midió.

## Qué se confirma y qué no

- **No se confirma** que la vida mejore en Crafter con los tres arreglos. En semillas nuevas la estimación es 0,981 y el IC
  incluye el 1 por los dos lados.
- **No se confirman** tres de los cuatro logros con Holm. Sí se confirma `eat_cow`. La dirección de los cuatro coincide
  con la de desarrollo.
- **Se confirma** que ningún logro baja.
- Lo nuevo y no predicho es `collect_drink` +11,3 con Holm y 13 muertes por sed menos. No entra como resultado confirmado,
  porque no estaba en la predicción.

Sin cambios de código ni de Componentes, piezas o parámetros en este paso (solo interruptores en copias sin commit). No toca
la base: la auditoría D20 no aplica.

## Reproducir

`python datos/evaluacion/fase3_confirmacion_crafter/analiza.py datos/evaluacion/fase3_confirmacion_crafter/datos <salida.json>`.
