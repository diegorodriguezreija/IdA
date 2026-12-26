Vidas idénticas al examen: 200 de 200

| Tarea | Versión | Éxitos | Tramos | Largo medio (actos) | Largo medio (pasos) | Mediana (actos) | % actos explorar | Cambia de acto (% latidos) | Casillas nuevas / 10 pasos | Ve la salida | Pasos hasta verla (mediana) | Pasos de verla a llegar (mediana, éxitos) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MazeWalk-9x9 | nueva | 33/50 | 1219 | 1.60 | 1.60 | 1 | 49.9 | 70.6 | 3.27 | 33/50 | 1 | 3 |
| MazeWalk-9x9 | anterior | 50/50 | 70 | 12.07 | 12.07 | 10 | 81.2 | 9.1 | 7.90 | 50/50 | 6 | 3 |
| Corridor-R3 | nueva | 1/50 | 9497 | 1.41 | 1.41 | 1 | 30.7 | 80.3 | 0.30 | 5/50 | 197 | 104 |
| Corridor-R3 | anterior | 15/50 | 2559 | 9.10 | 9.10 | 5 | 57.8 | 20.5 | 1.76 | 21/50 | 34 | 109 |

**MiniHack-MazeWalk-9x9-v0, nueva, retornos inútiles** (añadido): «ir:» hacia algo ya alcanzado que no sirvió, 986 de 3907 actos (25.24 %; todos los «ir:», 28.23 %); casillas movidas con ellos 985 (19.7 por vida); distancia a la frontera ganada con ellos 868 pasos.

**MiniHack-MazeWalk-9x9-v0, nueva.** Tramos de «recorrer» que acaban al llegar a la frontera: 171; que acaban sin llegar y con frontera por ver: 1042.

| Cambia a | Veces | Dif. de valor media (elegido − recorrer) | Mediana | S1 | S2 | P(recorrer) media |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ir:escalera_arriba | 526 | +0.0189 | +0.0036 | -0.0063 | +0.0252 | 0.329 |
| comer | 266 | +0.0152 | +0.0076 | +0.0058 | +0.0094 | 0.233 |
| tocar | 246 | +0.0152 | +0.0067 | +0.0044 | +0.0108 | 0.220 |
| ir:escalera | 4 | +0.1800 | +0.1895 | -0.0060 | +0.1860 | 0.026 |

Todas: dif. media +0.0177, P(recorrer) media 0.278; con frontera alcanzable: 1042 de 1042.

**MiniHack-Corridor-R3-v0, nueva, retornos inútiles** (añadido): «ir:» hacia algo ya alcanzado que no sirvió, 9989 de 43764 actos (22.82 %; todos los «ir:», 40.34 %); casillas movidas con ellos 9929 (198.6 por vida); distancia a la frontera ganada con ellos 6612 pasos.

**MiniHack-Corridor-R3-v0, nueva.** Tramos de «recorrer» que acaban al llegar a la frontera: 282; que acaban sin llegar y con frontera por ver: 8671.

| Cambia a | Veces | Dif. de valor media (elegido − recorrer) | Mediana | S1 | S2 | P(recorrer) media |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ir:escalera_arriba | 3544 | +0.0139 | +0.0004 | -0.0019 | +0.0158 | 0.314 |
| comer | 1248 | +0.0072 | +0.0029 | +0.0044 | +0.0028 | 0.193 |
| tocar | 1133 | +0.0038 | +0.0002 | +0.0009 | +0.0029 | 0.194 |
| ir:puerta_abierta | 1115 | +0.0181 | +0.0080 | +0.0026 | +0.0156 | 0.220 |
| esperar | 720 | -0.0028 | -0.0186 | +0.0063 | -0.0091 | 0.259 |
| abrir | 488 | -0.0077 | -0.0055 | +0.0116 | -0.0193 | 0.178 |
| golpear | 168 | -0.0227 | -0.0072 | -0.0115 | -0.0112 | 0.162 |
| ir:puerta | 130 | +0.0328 | +0.0216 | +0.0058 | +0.0269 | 0.164 |

Todas: dif. media +0.0093, P(recorrer) media 0.250; con frontera alcanzable: 8671 de 8671.

