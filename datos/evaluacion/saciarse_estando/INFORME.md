# Encargo 101: saciarse estando en un sitio (D28)

01/01/2027. Rama `nucleo/saciarse-estando`, desde `origin/main` (`74b0008b`). Medido en `3d38f540`. Las puertas y las predicciones se subieron antes de medir ([`PREDICCIONES.md`](PREDICCIONES.md)).

«base»: el núcleo actual con D24. «estando»: base más `saciarse_estando`. Los dos con el adaptador nuevo.

## Resultado

**La puerta B no pasa.** El mecanismo funciona y alarga la vida un 29 % en los 24 linajes, pero la media encendida es de 567 pasos, no de 850. No se ha ajustado nada después de medir. El interruptor queda apagado.

| Puerta | Resultado | Pasa |
| --- | --- | --- |
| A. Apagado | `EQUIVALENCIA: OK`. Idéntico a `main` en 40 casos (8 mundos; modos actual, D24, D25, D26 y v2). pytest: 3026 en verde, 0 fallos, 22 saltados, 1 fallo esperado (xfail) | Sí |
| A. Encendido en pradera, pradera 2 (también en cascada) y Crafter | Idéntico al apagado en 8 casos (modos actual y D24) | Sí |
| B. Diferencia en pasos, límite inferior > 0 | 440,5 [428; 452] → 566,7 [561; 573]: **+126,2 [+116,0; +137,5]**; mejoran 24 de 24 linajes | Sí |
| B. Media encendida > 850 pasos | **566,7**; ninguna de las 120 vidas llega a 850 (máximo, 782) | **No** |

B: prado solar con manual, D24, S3 apagado, semilla 7125, 24 linajes de 10 vidas, cuentan las 6-10. Plazo lógico 40, 0 latidos cortados. IC del 95 % por linajes pareados.

**Las predicciones.** El implementador predijo que no pasaría, con una media en torno a 565 y una diferencia en torno a +100. El autor esperaba más de 1000 pasos.

## Tiempo al sol con la batería por debajo de 50

| | base | estando |
| --- | ---: | ---: |
| **Todos los pasos:** tiempo al sol | 28,6 % | **58,5 %** |
| Casillas pisables al sol en esos pasos | 18,7 % | 23,3 % |
| Todo el mapa al sol en esos pasos | 13,7 % | 16,8 % |
| **Solo de día:** tiempo al sol | 56,5 % | **93,9 %** |
| Casillas pisables al sol en esos pasos | 37,0 % | 37,3 % |
| Todo el mapa al sol en esos pasos | 27,0 % | 26,9 % |

De día y con poca batería, encendido está al sol 2,5 veces más de lo que daría el azar sobre las casillas pisables; apagado, 1,5 veces.

## Por qué no llega a 850

| Por vida (media de 120) | base | estando |
| --- | ---: | ---: |
| Pasos al sol | 156 | 328 |
| Energía cargada | 35,7 | 71,6 |
| Pasos andando | 149 | 180 |
| Pasos andando de noche | 41 | 122 |
| Latidos yendo hacia algo recordado | 1 | 80 |
| Actos de COMER | 10,7 | 1,7 |
| Muere de noche | 40 de 120 | 111 de 120 |

- Todas mueren sin batería. Encendido, 110 de 120 caen en la segunda noche.
- **De noche anda.** Casi todo el sol ya está aprovechado de día; lo que queda por ganar está en la noche. Parte de ese andar es `RecordarComida`, que va hacia el sol que recuerda y que ya no está. Es «olvidar lo que se mueve», fuera de este encargo.
- **Cuánto cuesta:** andar gasta 0,476 por paso y estar parada 0,222. Esos 122 pasos cuestan unos 31 puntos de batería de más por vida, unos 140 pasos parada. Sumados a la media dan unos 700, aún por debajo de 850. Es una cuenta aproximada, no una medida: no incluye lo que cargaría quien llegue vivo al día siguiente.
- **Techos calculados** con las reglas del mundo y la batería a 100 al nacer: siempre quieta al sol, sin suspenderse, 1118 pasos; igual pero andando toda la noche, 557; suspendida de noche, 1823. Los 1000 pasos esperados están cerca del máximo sin dormir.

## Diseño: lo que ha decidido el implementador

1. **«Aliviar» es seguir sobre una clase que sacia**, no que la batería suba neta. Quieta al sol solo sube en 92 de los 180 pasos de luz; con la lectura literal dejaría el sol por la mañana y por la tarde.
2. Lo sabido va en la Memoria del Core. El campo del manual es `"modo": "estando"`.
3. Lo aprende con 3 alivios, quieta y sin actuar sobre nada, y solo para necesidades con el rasgo «nutritivo». Cuenta el suelo que había antes de cambiar.
4. Mientras está encima no se cansa (`Definicion.rinde`, en `ida/sistemas/estrategia.py`). Sin esto, la estrategia se agotaría hacia los 30 latidos por falta de progreso.
5. Si hay comida normal a la vista, va antes a ella. Ya encima, se queda salvo peligro (alarma ≥ 0,3) u otra necesidad más intensa.
6. El prado solar entrega `energia` fija a 100, porque la batería ya no se copia ahí.
7. Los hijos heredan la mitad de las veces. En B no interviene: solo pasan las pistas.

## Límites

- Una semilla de validación, ya gastada: 7125.
- B se ha medido con manual. Sin manual solo hay un ensayo de desarrollo (semilla 31, 4 vidas: 498-568 pasos): aprende el sol y nunca la sombra.
- La comparación es entre grupos con el adaptador nuevo. El efecto del adaptador solo no se ha medido.
- Las pruebas de la D28 (26) se pasaron una vez, unos 9 segundos, mientras corría la primera tanda de identidad, contra la regla de no solaparlas. Esa tanda tuvo 0 latidos cortados, y los 48 casos de esta rama se repitieron después sin pytest, con las mismas huellas. La medición B corrió sola.
- MiniHack no se ha comprobado (necesita WSL).

## Sobriedad (D18) y generalidad (D20)

- **Componentes, estrategias y secciones de memoria nuevos:** 0. Se amplían `Alimentarse` y las proposiciones de la Memoria. **Piezas propias de un mundo:** sin cambios. **Interruptores:** 1. **Constantes nuevas:** 0.
- **Generalidad:** nada en el núcleo nombra el sol ni la batería; las pruebas usan clases inventadas, y Soma no se toca. Solo un mundo sacia estando, así que no hay evidencia de que valga en otros.
- **Las tres preguntas de D18:** no busca Score; sirve a la alimentación. Alarga la vida donde se aplica y no cambia nada donde no.

## Cómo repetirlo

```
python datos/evaluacion/saciarse_estando/medir_101.py --puerta B --salida CARPETA_TEMPORAL --procesos 3
python datos/evaluacion/saciarse_estando/medir_101.py --puerta B --resumir datos/evaluacion/saciarse_estando/B
```

El resumen está en `resumen_B.json`.
