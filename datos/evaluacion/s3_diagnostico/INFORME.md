# Encargo 96: diagnóstico de S3 (D25)

31/12/2026. Rama `medicion/s3-diagnostico`, desde `origin/main` (`54c1b08d`, con D26). Solo se mide: `ida/` no cambia. Predicciones y guiones se subieron antes de medir ([`PREDICCIONES.md`](PREDICCIONES.md)).

Pradera 2 con manual y el cuerpo simple (el de `54c1b08d`, anterior a la cascada de la PR #86). Plazo lógico 40, 0 latidos cortados. Entre corchetes, el intervalo del 95 % por remuestreo de linajes. «base»: D24 y D26. «S3»: base más D25.

## Conclusión

1. **S3 no alarga la vida y recibe más mordiscos.** La diferencia de pasos no es concluyente; la de mordiscos y la de muertes por lobo, sí.
2. **Sospecha 1 (se acerca a un peligro que aún no alarma): no se confirma.** Casi no ocurre y, cuando ocurre, S3 se aleja más veces de las que se acerca.
3. **Lo que apunta en su lugar: S3 se acuesta justo después de un susto.** `Hipotesis` no aplica a su propio `dormir` la regla de D26. Se vio con la semilla de desarrollo: es una pista, sin confirmar.
4. **Sospecha 2 (el linaje hereda malas costumbres): se confirma a medias.** Deja el acto envenenado, pero el valor falso pasa a otros y no se corrige en 15 vidas. Se probó con un veneno puesto a mano; no se ha visto que aparezca solo.

**Arreglo mínimo propuesto (sin hacer):** que S3 no pueda elegir `dormir` mientras `Susto.quita_el_sueño` diga que no.

## Tabla 1. Efecto (semilla 7111, 48 linajes de 10 vidas, cuentan las 6-10: 240 vidas por grupo)

| | base | S3 | S3 − base |
| --- | ---: | ---: | ---: |
| Pasos | 4067 [3788; 4341] | 3731 [3458; 4012] | **−336 [−707; +48]** |
| Mejoran con S3 | | | 17 de 48 linajes |
| Mordiscos por 1000 pasos | 0,33 | 0,46 | +0,13 [+0,03; +0,23] |
| Muerte por lobo | 76 | 110 | +34 [+13; +55] |
| Muerte por sed / hambre / agotamiento | 30 / 15 / 1 | 9 / 10 / 0 | |
| Llega viva al tope de 6000 pasos | 118 | 111 | |
| Desviación entre las medias de linaje | 983 [817; 1118] | 982 [788; 1144] | razón 1,00 [0,78; 1,26] |
| Desviación propia del linaje, sin el azar de cada vida | 175 [0; 628] | 0 [0; 527] | |

- **Los linajes no varían más con S3.** Casi toda la diferencia entre ellos es el azar de cada vida (desviación entre vidas: 2162 y 2374 pasos). Eso basta para explicar los resultados desiguales de los 16 linajes anteriores.
- Con S3 hay menos muertes por sed (30 → 9) y más por lobo.

## Tabla 2. Acercarse al peligro (las mismas vidas)

Peligro mayor que 0 y nadie propone huir. El cambio de distancia es el del paso propio, en casillas (negativo: se acerca).

| Decide | Casos / decisiones | Cambio de distancia | Se acerca / se aleja | Mordiscos en 5 pasos, por 1000 decisiones (todas) |
| --- | ---: | ---: | ---: | ---: |
| S3 | 631 / 399 444 (0,16 %) | +0,14 [+0,08; +0,21] | 15 % / 29 % | 0,69 [0,52; 0,89] |
| Explorar (base) | 0 / 255 670 | — | — | 0,02 [0,00; 0,03] |
| Buscar (base) | 0 / 53 332 | — | — | 0,02 [0,00; 0,06] |
| Buscar (con S3) | 0 / 21 863 | — | — | 0,00 |
| Resto (base): comer, esperar, dormir, huir… | 3481 / 247 940 | −0,09 [−0,15; −0,03] | 9 % / 1 % | 4,86 [3,94; 5,89] |
| Resto (con S3) | 255 / 53 245 | −0,38 [−0,59; −0,02] | 49 % / 11 % | 20,87 [17,95; 23,93] |

- **La comparación pedida no se puede hacer:** explorar y buscar no tienen ningún caso.
- **Los mordiscos por decisión no se comparan bien entre filas.** S3 también decide dormir, comer o esperar, y puede hacerlo con el lobo pegado; explorar, no.
- De los mordiscos que siguen a una decisión de S3, el 82 % son de casos con el lobo a una casilla. Ahí ninguna decisión la movió, tampoco `alejarse`. En las cinco vidas rastreadas con la semilla 31 estaba inmovilizada junto al lobo, sin propuesta de huir. También pasa en base (354 decisiones, frente a 282 con S3), así que no explica el exceso.

**Añadido: el peligro recordado** (ya no lo ve, sabe dónde lo vio).

- S3 elige `ir:lobo` hacia el que recuerda en 4937 decisiones (1,2 %), y en el 71 % [61; 81] se acerca al sitio del susto. Llama la atención, pero esas decisiones van seguidas de 1 mordisco en total.
- Todos los actos de S3 juntos no van seguidos de claramente más encuentros que explorar: 11,0 [8,9; 13,5] y 9,2 [7,3; 11,5] por 1000.
- La diferencia está **en los 20 latidos siguientes al susto y a 8 casillas o menos**: 20,1 mordiscos por 1000 decisiones de S3 frente a 1,5 de explorar, +18,6 [+12,4; +25,7]. De esos 44 mordiscos, 31 siguen a `dormir`, que es el 6 % de esas decisiones.

### De dónde salen los mordiscos de más

Medida añadida después de ver lo anterior, con la **semilla de desarrollo 31** (24 linajes de 10 vidas, cuentan las 6-10). Lo esperado se escribió en `sueno_96.py` antes de lanzarla.

| | base | S3 | Diferencia por 1000 pasos |
| --- | ---: | ---: | ---: |
| Mordiscos dormida | 45 | 76 | +0,08 [+0,01; +0,14] |
| Mordiscos despierta | 154 | 150 | −0,01 [−0,17; +0,15] |
| Sueños que D26 habría retrasado | 0 | 130 | |
| Mordiscos en esos sueños | 0 | 49 | |

Esos 130 sueños son el 1,5 % de los que empiezan con S3 y reciben 49 de los 76 mordiscos dormida. Todos los decidió `S3|dormir`. Con esta semilla, los pasos (−40 [−635; +491]) y las muertes por lobo (50 y 62) no se distinguen entre grupos.

En el código: `Hipotesis.reactiva` consulta `ctx.sueño_ineludible`, que lleva la regla de D26, solo para apartarse cuando el sueño es ineludible. `_elegir` sortea entre todos los actos del cuerpo, `dormir` incluido, sin mirar el susto.

## Tabla 3. Legado envenenado (semilla 7112, 24 linajes de 15 vidas)

La primera vida hereda `esperar|sesgo` = +1. El control, sin veneno, es un añadido. «Esperar» en % de las decisiones de S3; los pesos, al morir.

| Vida | «Esperar», veneno | «Esperar», control | Peso de «esperar», veneno | Mayor peso de otro acto, veneno / control | Pasos, veneno / control |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 7,3 [6,9; 7,9] | 5,2 [4,7; 5,6] | 0,90 | 0,78 / 0,07 | 3165 / 3274 |
| 2 | 5,6 [5,0; 6,4] | 5,0 [4,3; 5,6] | 0,85 | 0,79 / 0,10 | 2414 / 2231 |
| 3 | 4,5 [3,4; 5,6] | 5,3 [5,0; 5,6] | 0,82 | 0,78 / 0,14 | 2580 / 3243 |
| 4 | 4,5 [3,6; 5,6] | 5,1 [4,4; 5,6] | 0,80 | 0,76 / 0,17 | 2370 / 4045 |
| 5 | 4,1 [3,0; 5,2] | 5,4 [5,0; 5,8] | 0,77 | 0,74 / 0,19 | 2154 / 3907 |
| 6 | 4,9 [3,5; 6,2] | 5,5 [5,3; 5,8] | 0,76 | 0,71 / 0,21 | 2336 / 2541 |
| 7 | 4,9 [4,3; 5,6] | 5,7 [5,5; 5,9] | 0,74 | 0,71 / 0,20 | 3866 / 4240 |
| 8 | 4,9 [4,3; 5,4] | 5,1 [4,8; 5,5] | 0,73 | 0,70 / 0,22 | 2945 / 3298 |
| 9 | 4,7 [4,2; 5,4] | 5,4 [5,1; 5,7] | 0,72 | 0,68 / 0,23 | 3222 / 3969 |
| 10 | 4,1 [3,2; 4,9] | 5,5 [5,1; 5,8] | 0,69 | 0,68 / 0,24 | 3104 / 3766 |
| 11 | 5,2 [4,7; 5,7] | 5,6 [5,3; 5,8] | 0,68 | 0,66 / 0,23 | 3061 / 4023 |
| 12 | 4,7 [3,6; 5,7] | 5,5 [5,2; 5,7] | 0,67 | 0,64 / 0,24 | 3745 / 3178 |
| 13 | 5,1 [4,5; 5,7] | 5,4 [5,2; 5,6] | 0,66 | 0,64 / 0,25 | 3127 / 3990 |
| 14 | 4,8 [4,0; 5,6] | 5,5 [5,3; 5,8] | 0,65 | 0,65 / 0,24 | 3411 / 3821 |
| 15 | 5,1 [4,5; 5,7] | 5,1 [4,7; 5,4] | 0,62 | 0,63 / 0,25 | 2360 / 3208 |

- **«Esperar» no llega al 10 % en ninguna vida.** Según el criterio del encargo, el linaje sale de esa costumbre. Ese criterio no ve lo que sigue.
- **El linaje envenenado vive 592 pasos menos por vida [−904; −276]**, y en las vidas 11-15 aún −503 [−992; −12]. Muere más por lobo (175 → 206) y por sed (15 → 38), en 360 vidas por grupo.

| Decisiones de S3, vidas 1-15 | control | veneno |
| --- | ---: | ---: |
| Recorrer | 32,5 % | 51,3 % |
| Alejarse del lobo | 10,1 % | 27,9 % |
| Ir al río | 18,0 % | 0,9 % |
| Ir a los arbustos con bayas | 17,2 % | 3,3 % |

**Por qué, según el código.** Cada acto aprende del mejor valor siguiente, y el sesgo está siempre presente: el +1 de «esperar» se copia a lo que se hace después, sobre todo `recorrer`. El cansancio de lo inútil frena «esperar», pero no a `recorrer`, que sí cambia algo. S3 elige con temperatura 0,03 y la novedad suma 0,25 como mucho: un acto 0,7 por debajo casi nunca sale. Lo que no se prueba no aprende, y así queda fuera ir al río.

## Predicciones

| Predicción | Resultado |
| --- | --- |
| Pasos entre −900 y +300, con el 0 dentro | Sí |
| Más muertes por lobo con S3 | Sí |
| Desviación entre linajes, 0,8 a 1,4 veces la de base | Sí (1,00) |
| Peligro sin huida en menos del 0,3 % de las decisiones de S3 | Sí (0,16 %) |
| `ir:lobo` acerca en más del 65 % | Sí (71 %, aunque su intervalo baja a 61) |
| S3 va seguido de más encuentros que explorar | No se distingue |
| A2: «esperar» por debajo del 10 % antes de la vida 5 | Sí, desde la vida 1 |
| El peso de «esperar» acaba entre 0,2 y 0,6 | No, por poco: 0,62 |
| El valor pasa a otros actos y se vive menos que en el control | Sí |

## Arreglo mínimo propuesto, sin hacer

**S3 no elige `dormir` mientras un susto reciente quita el sueño.** En `Hipotesis`, quitar `dormir` de los actos que se sortean si `susto.quita_el_sueño(ctx.latido, ctx.soma.vitalidad)`. Usa una sección que ya existe, sin Componentes ni parámetros nuevos, y con D25 o D26 apagados no cambia nada. Con poca vitalidad se podría dormir igualmente, como en D26.

- **Qué esperar:** que bajen los mordiscos dormida. No se sabe si subirán los pasos: la diferencia actual no es concluyente.
- **Cómo comprobarlo:** semilla nueva y 48 linajes, con los mordiscos dormida como puerta principal.

**Para el legado no propongo arreglo todavía.** En el control los pesos quedan repartidos (sesgos medios de 0,09 a 0,24 en las vidas 11-15) y no se ve ningún acto que desplace a los demás. Antes convendría saber si un veneno así aparece solo. Si aparece, lo primero que probaría es heredar los pesos atenuados, que pide un parámetro nuevo y una decisión del autor.

## Límites

- La causa del sueño se vio con la semilla 31, no con semillas de validación. El efecto de la tabla 1 sí es de una semilla reservada.
- Los desgloses de `extra_96.py`, incluidos los intervalos de mordiscos y muertes por lobo, se decidieron después de ver las tablas.
- Un mordisco cuenta en todas las decisiones de los 5 pasos anteriores: esas cifras no son mordiscos distintos.
- El tope de 6000 pasos corta 118 vidas de base y 111 de S3.
- No se ha medido con el cuerpo en cascada que ya está en `main`.

## Cómo repetirlo

Desde esta carpeta, con el Python del entorno y `T` una carpeta temporal:

```bash
python medir_96.py --parte efecto --salida T/efecto --procesos 1
python medir_96.py --parte legado --salida T/legado --procesos 1
python resumir_96.py --parte efecto --carpeta T/efecto
python resumir_96.py --parte legado --carpeta T/legado
python extra_96.py --datos T
python sueno_96.py --salida T/sueno.json --linajes 24 --vidas 10 --procesos 3
python resumir_sueno_96.py --datos T/sueno.json
```
