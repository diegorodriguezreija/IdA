# M6 · Motivación intrínseca

> Paso 5 de `HOJA_DE_RUTA.md`. Diseño del segundo arquitecto, adoptado y ajustado por el arquitecto principal (4/12/2026). **Pendiente de la aprobación del autor.** Se construye sobre la rama `conducta/explorar-c` (paso 4c), y su puerta es la conjunta de `PUERTAS_CONDUCTA.md`, apartado 6.

## 1. Idea

Un solo valor, **«cuánto no sé de esto»**, leído en un solo sitio, y una **curiosidad que vale lo que el mundo me está enseñando**. Las tres formas de probar que ya existen (pisar lo no probado, el balbuceo de S3 y la frontera) dejan de ser reglas fijas y compiten por su valor.

Objetivos: que el organismo aprenda sin manual lo que hoy solo sabe con él (el nivel 2 de MiniGrid está en el 0 % sin manual) y que deje de tantear lo que no le enseña nada (el coste de las plántulas en Crafter del paso 4c), sin nada propio de un mundo.

## 2. Piezas, en orden de implementación

| # | Pieza | Qué hace | Se juzga en desarrollo por |
|---|---|---|---|
| M6-0 | Diagnóstico previo | Crafter 31: los latidos de prueba de arena y camino, ¿son pocas pruebas largas o pruebas que se repiten? KeyCorridorS3R2 31 y 32: el 63 % de balbuceo sobre paredes, ¿son pares (verbo, clase) distintos o repeticiones? | Informa. Un bucle se arregla en M6-1. Solo para si contradice la premisa (si en Crafter las pruebas no tienen coste que valorar) |
| M6-1 | Incertidumbre en un solo sitio | Consulta de la memoria `incertidumbre(verbo, clase, contexto)` en [0, 1], a partir de lo que ya existe: memoria del cuerpo para MOVER (pisadas, descritas, paso bloqueado), «requisitos», «intentos» y «estorbos» (G3-a) de S3 para COGER y USAR. El manual es un previo: incertidumbre 0 (D19). No probado y sin manual: 1. Probado y confirmado: 0. Una sorpresa sobre ese par la reabre a 0,5: lo que creía saber resultó falso y vuelve a interesar (versión mínima de B11c; Behrens y colaboradores, 2007). Es la vista única del saber del paso 5; la fusión física de los almacenes queda para un paso de limpieza posterior | Tests de la consulta; misma conducta mientras nadie la use |
| M6-1b | Contexto en los intentos fallidos | Un intento sin efecto se guarda con lo que se llevaba (`soma.cargando`). Con otra cosa en la mano, el par vuelve a tener incertidumbre 1. Inspirado en el aprendizaje dependiente del contexto | **Mecanismo:** sin manual, en DoorKey y Unlock, ¿prueba USAR la puerta llevando la llave y aprende que se abre? Cuántos episodios |
| M6-2 | Curiosidad que se apaga si no aprende | La intensidad del impulso de exploración (S2) se multiplica por el progreso de aprendizaje reciente: media móvil de «saber nuevo por latido» (pares aprendidos más sorpresas), con `Soma.TASA_TONICA`. **Arranca en 1** (sin progreso previo no habría exploración inicial) y decae si el mundo deja de enseñar; una sorpresa la reaviva. Inspirado en el progreso de aprendizaje como recompensa intrínseca (Oudeyer, Kaplan y Hafner, 2007) y la búsqueda de información (Gottlieb y colaboradores, 2013; Kidd y Hayden, 2015) | Curva de la curiosidad a lo largo de la vida en Crafter 31 y en MiniGrid |
| M6-2b | Sin «televisor ruidoso» | Un cambio que devuelve un objeto a su estado anterior (abrir y cerrar) no cuenta como saber nuevo | Test |
| M6-2c | Curiosidad solo en calma | La curiosidad solo pesa con los umbrales de calma que ya existen (hambre < 0,6, peligro < 0,3) y nunca desplaza una necesidad urgente con satisfactor a la vista | Barrido de hambre (mínimo y archivos): **esta vez puede cambiar**, porque M6-2 toca el impulso general de S2 |
| M6-3 | Probar por valor | Valor de una prueba = incertidumbre × curiosidad / (1 + pasos hasta ella). `ir_a_la_frontera` devuelve el mejor destino entre frontera (incertidumbre 1 sobre lo no visto) y pruebas, según ese valor; deja de dar prioridad absoluta a probar. El balbuceo mantiene `CADA_EXPLORACION`, pero su fuerza pasa de 0,3 fija a 0,3 × curiosidad. Con peligro a la vista no se prueba | Latidos de prueba en Crafter 31 (deben concentrarse al principio de la vida) y los logros de plántulas |

Después de cada pieza, medición rápida en desarrollo (MiniGrid 31 y 32 con 50 episodios, niveles 1 y 2, con y sin manual; Crafter 31 cuando la pieza lo toque). **Una pieza que en desarrollo no hace lo que debe por su mecanismo y empeora algo se quita antes de la validación**, y se informa.

## 3. D18 y D20

Se modifica lo que existe: memoria (consulta), impulso de exploración de S2, `Explorar` e `ir_a_la_frontera` del cuerpo, balbuceo de `PerseguirMetas`. Ningún Componente ni estrategia nuevos. Como mucho un parámetro nuevo, el 0,5 de la reapertura, con dueño (la memoria) y razón. Toda la geometría sigue en el cuerpo. Auditoría de generalidad en el informe.

## 4. Hipótesis contraria (escrita antes de medir)

«Si el coste de Crafter no viniera de tantear sin valor, con M6 los latidos de prueba en Crafter 31 no bajarán y las plántulas no se recuperarán. Si el nivel 2 sin manual estuviera bloqueado por algo distinto del contexto de los intentos (por ejemplo, porque nunca coge la llave), M6-1b no lo desbloqueará.»

## 5. Qué esperamos ver (solo informa)

En Crafter, las pruebas concentradas al principio de la vida y luego casi nulas. En MiniGrid sin manual, las ganancias del 4c conservadas o mayores, y algún éxito en el nivel 2. Más saber por unidad de tiempo que el explorador aleatorio.

## 6. Puerta

La de `PUERTAS_CONDUCTA.md`, apartado 6, sin cambios: atribución en desarrollo (`main`, 4c y 4c + M6); MiniGrid en validación con las semillas 43 y 44 en dos fases, ninguna tarea INFERIOR y éxito sin manual por encima del azar en al menos una tarea del nivel 2 (`--m6`); D17 de conducta en Crafter (31–33, −1,5 pp); barrido de hambre. «Saber por unidad de tiempo» se informa, no decide. Sin segundo intento con las mismas semillas.

## 7. Fuera de M6

B11c completa (aprendizaje del valor con una tasa según la volatilidad) pasa al laboratorio animal, como dice PENDIENTES; en M6 entra solo su versión mínima (la reapertura). La fusión física de los almacenes de saber, a un paso de limpieza posterior.
