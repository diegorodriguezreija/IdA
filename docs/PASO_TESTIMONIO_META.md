# Testimonio y meta: la experiencia corrige el testimonio (T) y la meta sin plan abre la exploración de los medios (M)

Encargo del 7/12/2026, autorizado por el autor. Rama `conducta/testimonio-meta` desde `main` (`ed2fc2e`). Puertas
fijadas antes de medir en [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md) (`d10d3b2`). Arreglo previo de las herramientas:
`arbol_limpio` ignora `datos/` y la cabecera lista los ficheros sin confirmar de fuera de `datos/` (`d64ceba`).

## 1. Diagnóstico de T (lectura y desarrollo, semilla 31)

**Pregunta.** Con P02 invertido (`--manual-ablacion falso`: el manual dice que la lava *no* es peligrosa), la lava está
demostrada a 0,70 en el legado de cada generación y, aun así, el linaje muere en la lava en las 20 generaciones
(`PASO_LINAJE.md` §3).

**Cómo se combinan manual y legado.** Todo pasa por `Proposicion.confianza` (`ida/nucleo/memoria/proposiciones.py:57-68`),
una media ponderada de las fuentes: la experiencia (`c_exp`, peso `1 + confirmaciones + refutaciones`), la autoridad del
manual (`c_aut`, `w_aut`) y, desde L2, el previo heredado (`c_her`, `w_her`). El manual entra al nacer, antes que el
legado (`herramientas/evaluar_minigrid.py:225-228`), con `c_aut = 1 − 0,8 = 0,2` para un hecho que «niega» y `w_aut = 1`
(`almacen.py:164-180`, `proposiciones.py:139-155`). Lo demostrado del legado entra con `c_exp = confianza × 0,8` y 2
confirmaciones (hipótesis), y conserva la autoridad del manual (`almacen.py:250-261`). El peso de linaje (`peso`) solo lo
usa el legado siguiente, no la confianza al nacer.

**Quién lee esa confianza.** `Memoria.peligrosa(clase)` (`proposiciones.py:388-392`): no refutada y confianza ≥ 0,5. La
usan todas las rutas del mapa aversivo de G4a: la valoración preatentiva de lugares (`ida/s1/sentir/valoracion.py`,
`_lugares`), `ir_por_el_mapa` (`ida/cuerpos/cuadricula/mapa.py:48`), `ir_a_la_frontera` (`mapa.py:114`) y la prueba de lo
no probado del paso 4b (`mapa.py:90-92`: destino es una clase nunca pisada **que la memoria no tiene por peligrosa**),
además del previo de daño de Amenaza (`ida/s1/sentir/amenaza.py`).

**Medido (desarrollo, semilla 31).** Con el legado de cada generación guardado en
`datos/evaluacion/minigrid/linaje/final/linaje_LavaGapS7_{falso,sin}_31.json.gz` (`c3dd894`), cargado como lo carga
`evaluar_minigrid.py` (manual y después legado), la proposición «lava PELIGROSO» al nacer queda así:

| Generación que nace | Legado recibido | Manual | `c_exp` | conf. | `c_aut` | `c_her` | Confianza | `peligrosa` |
|---|---|---|---|---|---|---|---|---|
| 2 (linaje P02 invertido) | lava D 0,70 (peso 1,5) | P02 niega | 0,560 | 2 | 0,20 | — | **0,470** | **No** |
| 3 (linaje P02 invertido) | lava D 0,70 (peso 2,0) | P02 niega | 0,560 | 2 | 0,20 | — | **0,470** | **No** |
| 2 (linaje sin manual) | lava D 0,70 (peso 1,5) | — | 0,560 | 2 | — | — | 0,560 | Sí |
| 3 (linaje sin manual) | lava previo 0,70 / 1,5 | — | 0,300 | 0 | — | 0,70 | 0,540 | Sí |
| 3 (hipotético: previo con P02 invertido) | lava previo 0,70 / 1,5 | P02 niega | 0,300 | 0 | 0,20 | 0,70 | 0,443 | No |

(Script de diagnóstico fuera del repositorio; la fórmula es `(3 · 0,56 + 1 · 0,2) / 4 = 0,47`.)

**Por qué el linaje la pisa.** 
1. La generación 1 muere en la lava (13 pasos). La contigüidad de L1 atribuye la muerte a la lava y el atajo del trauma
   (`proposiciones.py:349-353`, con `asegurar_confianza`) la deja demostrada a 0,70 **pese** al manual: el legado lleva
   «lava PELIGROSO» D 0,70.
2. Al nacer, la hija recibe esa evidencia como hipótesis (0,56, 2 confirmaciones) y el manual la vuelve a leer en contra
   (0,2, peso 1): 0,47 < 0,5. Para todas las rutas, la lava **no** es peligrosa.
3. La lava es además una clase nunca pisada: la prueba de lo no probado (4b) la hace destino. La hija entra en la lava en
   3–17 pasos (`resumen.txt`), muere, y el ciclo se repite: el trauma vuelve a demostrar la lava a 0,70 y la hija
   siguiente vuelve a empezar en 0,47.
4. Lo que crece en el linaje (el `peso` de linaje: 1,5 → 2,0 → …) no entra en la confianza al nacer: lo demostrado se
   hereda «como hoy». La evidencia de 20 muertes vale al nacer lo mismo que la de una.

**Conclusión.** El manual no es un previo que la evidencia pueda vencer entre generaciones: cada generación vuelve a
leerlo con el mismo peso que la evidencia heredada que lo contradice, y la evidencia heredada entra rebajada. La corrección
que una vida consigue (por el trauma) no sobrevive al nacimiento de la siguiente. Una vida sola no puede corregirlo: la
primera experiencia con la lava es la muerte.
