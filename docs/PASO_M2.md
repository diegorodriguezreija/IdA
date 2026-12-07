# Paso M2 · La frustración abre la búsqueda o la manipulación según dónde esté lo que falta

Encargo del 7/12/2026, rama `conducta/meta-m2`, sobre `main` con T fusionado (`fd149aa`, «Rebase tras T» `7e90440`).
Punto de partida: M (`df8f9fa`), aplicado con `cherry-pick -x` (`ac50f81`). Puerta copiada en `HOJA_DE_RUTA.md` antes de
medir (`62b351e`).

**Resultado: el diagnóstico (punto 1) no confirma la hipótesis principal ni encuentra otro mecanismo que cumpla los tres
criterios. Se para aquí, como pide el encargo: sin mecanismo, sin firmas, sin puerta y sin semillas de validación
(MiniGrid 61–62 y Crafter 119–121, sin usar).**

**Definición del encargo:** un objeto está «localizado» si la clase que pide el siguiente paso del plan tiene al menos una
instancia en el mapa de lugares (sección `cuadricula` de la memoria), vista en esta vida.

## 1. Método

- **Versiones:** M (rama, `62b351e`) frente a T (`main`, `5d52358`), cada una en su árbol aparte.
- **Configuraciones:** semillas 31 y 32, 200 episodios por semilla. KeyCorridorS3R2 con el manual completo; DoorKey-5x5,
  6x6, 8x8 y Unlock con el manual al 50 % (`--manual-ablacion 50`).
- **Ejecución:** 4 mediciones en paralelo, plazo lógico 40, **0 latidos cortados** en las 40 mediciones (7 y 8/12/2026).
- **Script de diagnóstico:** `datos/evaluacion/minigrid/meta_m2/diag/scripts/diag_m2b.py`. Reproduce
  `evaluar_minigrid.evaluar_entorno` y, tras cada latido, anota en solo lectura:
  - la acción y su origen;
  - el resultado de M6c (`_tarea_en_marcha`);
  - el agotamiento de `perseguir_metas` por impulso;
  - sus propuestas;
  - el inventario;
  - las clases con casilla en el mapa;
  - si hay frontera alcanzable (camino por casillas conocidas y transitables hasta una con un vecino nunca visto).
- **Comprobaciones de la instrumentación:**
  - frente a `evaluar_minigrid.py` normal (S3R2, semilla 31, 20 episodios), 20 de 20 episodios idénticos en éxito, pasos
    y latidos;
  - entre los dos lotes del diagnóstico (con y sin el campo de frontera), las 20 mediciones son idénticas en 200 de 200
    episodios.
- **Objeto que pide el plan:**
  - S3R2: la llave mientras no se ha llevado; después, la bola.
  - DoorKey al 50 %: la meta (sin R01–R04, el plan no sabe que hace falta la llave).
  - Unlock al 50 %: la puerta con llave.
- **Datos y scripts de análisis:** `datos/evaluacion/minigrid/meta_m2/diag/` (`pasos.py`, `frontera.py`, `asoc_t.py`,
  `diverge.py`).

## 2. Diagnóstico

**Éxitos (de 200 por semilla) y episodios pareados distintos:**

| Tarea | Sem. | M | T | Solo M | Solo T |
|---|---|---|---|---|---|
| KeyCorridorS3R2, manual | 31 | 67 | 86 | 24 | 43 |
| | 32 | 73 | 77 | 34 | 38 |
| DoorKey-5x5, 50 % | 31 / 32 | 180 / 177 | 111 / 117 | 75 / 70 | 6 / 10 |
| DoorKey-6x6, 50 % | 31 / 32 | 176 / 171 | 108 / 114 | 72 / 66 | 4 / 9 |
| DoorKey-8x8, 50 % | 31 / 32 | 169 / 171 | 78 / 88 | 97 / 87 | 6 / 4 |
| Unlock, 50 % | 31 / 32 | 176 / 189 | 6 / 6 | 171 / 184 | 1 / 1 |

**1. No hay frustración salvo en Unlock.** Hay 0 episodios con algún plan frustrado (agotamiento ≥ 1) en S3R2 y en las
tres DoorKey, en las dos versiones y las dos semillas. En Unlock hay 200 y 199 en las dos versiones.
- En S3R2 no existe «el latido en que el juego se abre por frustración».
- El juego de M se abre allí por la otra mitad de M: una meta sin plan ya no lo bloquea.
- M y T divergen en 196 y 197 de los 200 episodios. La primera divergencia de acción llega en el latido 28 de media,
  siempre con la llave sin localizar. M prueba a coger o usar una pared, el vacío o una puerta donde T sigue con
  `seguir_en_movimiento` o `explorar`.

**2. En S3R2, M pierde con el objeto sin localizar.**
- En los 43 y 38 episodios que solo gana T, M no localiza nunca la llave (100 %).
- M manipula solo con la llave sin localizar: 0,0 pasos por episodio manipulando con ella localizada, en las dos
  versiones.
- Pasos por episodio manipulando con la llave sin localizar:

| Versión | Sem. 31 | Sem. 32 | De ellos, juego «saber» (31 / 32) |
|---|---|---|---|
| M | 11,3 | 11,5 | 11,2 / 11,5 |
| T | 11,7 | 11,8 | 4,1 / 4,3 |

  En T, el resto es el balbuceo G3-b del hambre sobre lo que tiene al alcance.

**3. Pero en DoorKey, M gana también con el objeto sin localizar.**
- Pasos por episodio manipulando con la meta localizada: M ≤ 0,1, en las tres tareas y las dos semillas.
- Pasos manipulando con la meta sin localizar (M frente a T, semillas 31 / 32):

| Tarea | M | T |
|---|---|---|
| 5x5 | 13,0 / 12,6 | 9,2 / 9,4 |
| 6x6 | 14,9 / 14,4 | 13,7 / 13,6 |
| 8x8 | 20,0 / 20,2 | 37,0 / 35,4 |

- Toda la mejora de M (neto de +57 a +91 episodios por tarea y semilla) se da manipulando sin tener localizado el objeto que
  pide el plan.
- Solo Unlock encaja con la segunda mitad de la hipótesis: la puerta está localizada desde el paso 4–7 y M la manipula
  7,6–8,0 pasos por episodio con ella localizada (T, 0), tras frustrarse el plan de usarla.

**4. La hipótesis principal no se confirma.** «M pierde cuando el objeto que falta no está localizado y gana cuando está
localizado pero no se sabe usar» falla en DoorKey: la misma condición (objeto sin localizar, juego abierto por falta de
plan) gana en DoorKey y pierde en S3R2.

**5. Mecanismo alternativo examinado: la frontera alcanzable.** La idea: buscar mientras quede por ver algo alcanzable y
manipular cuando la búsqueda se agota. Descriptivamente separa las tareas (pasos por episodio manipulando con y sin
frontera, M, semillas 31 / 32):

| Tarea | Con frontera | Sin frontera |
|---|---|---|
| DoorKey-8x8 | 0,3 / 0,3 | 19,8 / 19,9 |
| Unlock | 0,0 / 0,0 | 7,6 / 7,7 |
| S3R2 | 6,2 / 6,3 | 5,1 / 5,2 |
| DoorKey-5x5 | 5,3 / 4,7 | 7,7 / 7,9 |

No cumple los criterios del encargo dentro de S3R2. Episodios en que M manipuló con frontera y con la llave sin localizar
durante los primeros 60 pasos (en ese tramo no ha terminado ningún episodio de S3R2), frente a los que no:

| Sem. | Con esa manipulación: n · neto (solo M − solo T) | Sin ella: n · neto |
|---|---|---|
| 31 | 122 · −12 | 78 · −7 |
| 32 | 126 · **+4** | 74 · −8 |

- Con 40 y 80 pasos el patrón es el mismo: el sentido cambia entre semillas y la pérdida no se concentra en esos
  episodios.
- Sin acotar el tramo, la asociación parece fuerte (−26 / −11 frente a +7 / +7). Es un efecto de la duración: los
  episodios que fallan duran 270 pasos y tienen más ocasiones de manipular.
- Lo mismo pasa con «M prueba la puerta cerrada sin llave»:
  - a 150 pasos, neto −31 / −26 frente a +12 / +22;
  - a 60 pasos lo hacen 5 y 1 episodios, con neto −1 y 0.

  Es consecuencia de una búsqueda larga, no su causa.

**Criterios del encargo:**

| Criterio | Hipótesis principal | Frontera alcanzable |
|---|---|---|
| (1) Mismo sentido en las dos semillas | No: falla en DoorKey | No, dentro de S3R2 |
| (2) En la cantidad que lleva a la diferencia | No | No, controlada la duración |
| (3) Con una corrección general | Sin probar | Sin probar |

**Lo que se sabe de S3R2 con manual:**
- La pérdida (−19 y −4 en desarrollo; −5,8 pp en la validación de M) se debe a episodios en que la llave no se localiza
  nunca.
- M diverge de T en 196 y 197 de los 200 episodios, en el latido 28 de media.
- Con los datos de este diagnóstico, la pérdida no se puede atribuir a un tipo de episodio, a una situación ni a una
  acción concreta.

## 3. Lo que no se ha hecho

- Los puntos 2 a 5 (mecanismo, firmas, puerta y cierre con fila en `DISENO_COMPONENTES.md`).
- Los commits de la rama son:
  - M (`ac50f81`, sin cambios sobre `df8f9fa`);
  - las semillas 61–62 en `resumen_minigrid.py` y los bloques de `PUERTAS_CONDUCTA.md` (`e2fbf42`);
  - la puerta en `HOJA_DE_RUTA.md` (`62b351e`);
  - este diagnóstico.
- La conducta de la rama es la de M. La equivalencia no se ha tocado; según `PASO_TESTIMONIO_META.md`, apartado 7, M
  cambia 31, 32, 31h y el legado.
- **Decide el autor el paso siguiente.**
