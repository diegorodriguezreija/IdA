# Encargo 105 · El mundo de las dos cajas: informe

**Fecha:** 1/1/2027. **Quién:** Claude Code (Opus 5.6). No se ha medido IdA.

**Resultado:** el mundo está hecho y pasa las siete puertas de [`PUERTAS.md`](PUERTAS.md), fijadas antes de medir. De las 5 predicciones se cumplen 4. No se ha tocado `ida/`.

## El mundo

Se crea con `MundoDosCajas(tipo, linaje)`. Es una sala de 5 × 5 casillas, toda a la vista, con el cuerpo cuadrícula de giro y sin manual.

| Tipo | Qué hay | Necesidad | Acaba al | Límite de pasos |
| --- | --- | --- | --- | --- |
| E1 | Las dos cajas. Usar una la abre y deja su objeto en esa casilla | Ninguna (déficit 0) | Abrir las dos | 90 |
| E2a | Una llave en el suelo; comerla quita el hambre | Hambre | Saciarse | 50 |
| E2b | Una bola en el suelo; comerla quita la sed | Sed | Saciarse | 50 |
| EXAMEN | Las dos cajas; abrir una cierra la otra | Hambre o sed | Saciarse | 60 |

- **Qué caja guarda qué** depende solo del linaje. **Las posiciones y la necesidad del EXAMEN**, solo de la semilla. Los dos sorteos van por parejas de números seguidos (0-1, 2-3...), para que salgan mitad y mitad.
- **Registro:** `diagnostico()` da la primera caja abierta, en qué paso, si era la buena (`acierto`), si llegó a saciarse y por qué acabó.

## Medidas

200 semillas por tipo (105000 a 105199). Entre paréntesis, la predicción; en negrita, la que falla.

| | Con solución | Pasos mínimos: mediana | Máximo | Lo percibido no delata el contenido |
| --- | --- | --- | --- | --- |
| E1 | 200/200 | 9 (8–10) | 14 | 200/200 |
| E2a | 200/200 | 5 (4–6) | 10 | 200/200 |
| E2b | 200/200 | 4 (4–6) | 10 | 200/200 |
| EXAMEN | 200/200 | 6 (5–7) | 12 | 200/200 |

- **Los planes** del resolvedor, repetidos en el mundo, acaban bien en los mismos pasos en las 800 salas.
- **«No delata»** es que dos linajes de contenido opuesto reciben exactamente la misma Observación hasta abrir la primera caja.
- **En el EXAMEN,** sin la caja buena no hay solución en ninguna semilla. Hay 100 con hambre y 100 con sed, y la buena es la roja en 100.

**Azar en el EXAMEN** (10 vidas por semilla, 2000, eligiendo por igual entre las 6 acciones elementales):

| | Resultado |
| --- | --- |
| Primera caja abierta, la buena | 392 de 764: 51,3 %, IC 95 % por semillas [45,8; 56,8] (47–53 %; puerta, 45–55 %) |
| Vidas que abren alguna caja | 764 de 2000: **38,2 %** (50–85 %) |
| Vidas que se sacian | 212 de 2000: 10,6 % |

**El cuerpo ofrece todos los actos.** Con el Repertorio y el Motor reales del núcleo v2, un guion que solo elige entre los actos ofrecidos termina los cuatro tipos (8 semillas de cada uno, en las pruebas). Sustituye la elección del Tribunal, así que no dice nada de lo que haría IdA.

## Decisiones que conviene revisar

1. **El déficit es 0,501, no 0,5.** El Repertorio solo da el rasgo «siento:hambre» o «siento:sed» si el déficit pasa de 0,5 (`APRIETA`, en `repertorio.py`). Con 0,5 justo, el núcleo v2 no distinguiría un examen con hambre de uno con sed. No cambia durante el episodio.
2. **La caja que se cierra se ve distinta:** pasa a la clase `caja_cerrada`, la misma para las dos. Si se viera igual, usarla sin efecto enseñaría que esa caja no sirve.
3. **Comer algo que no quita la necesidad que se tiene no hace nada,** y el objeto se queda. Por eso, en el EXAMEN, abrir la caja mala lleva hasta el límite de pasos.
4. **E2a y E2b tienen el mismo límite.** La regla fijada (10 × la mediana) daba 50 y 40, pero son el mismo episodio con otro objeto: llevan 50 los dos.

## Al medir IdA

- **Hay que mirar cuántas vidas abren alguna caja.** La primera elección solo existe en las que la abren.
- **Cada linaje debe ver el EXAMEN con las dos necesidades.** Con una sola, basta preferir una caja, sin usar lo aprendido en E2.

## Repetir

```
python -m herramientas.dos_cajas.medir resolver --salida <carpeta>
python -m herramientas.dos_cajas.medir azar --salida <carpeta>
python -m pytest -q herramientas/dos_cajas
```

Los datos por semilla y por vida están en [`resultados/`](resultados/). `pytest` sin argumentos (y por tanto la CI) solo mira `tests/` y no pasa estas pruebas.

**Sobriedad (D18) y generalidad (D20):** no se toca `ida/`; Componentes, piezas propias y parámetros, igual que antes.
