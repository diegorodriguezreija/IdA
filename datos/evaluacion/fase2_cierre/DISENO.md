# Cierre de la fase 2, primer tiempo: el panel de rendimiento. Diseño y predicciones

> Encargo 42, parte A. 20/12/2026. Escrito y subido **antes de medir**. Rama `datos/cierre-fase2`, desde `origin/main` `61ee4699` (contiene el giro, `e66d25b1`, y los pilotos, `8cf897cf`).
>
> Mandan: [`HOJA_MEDIO_PLAZO.md`](../../../docs/HOJA_MEDIO_PLAZO.md) (5.0, punto 6, y fase 2, «Estado y tope») y [`HOJA_DE_RUTA.md`](../../../docs/HOJA_DE_RUTA.md) (fila de la pradera). La prueba de generalidad va en otro encargo.

## 1. Lo que se compara

- **Rama:** `main` tal cual, `61ee4699`.
- **Ablación:** el mismo commit con las memorias de la fase 2 apagadas: `MemoriaTrabajo.ACTIVA = False`, `MemoriaEpisodica.ACTIVA = False` y `Alimentarse.GANANCIA_NETA = False`. Es una copia temporal con esas tres líneas cambiadas, sin commit. Cada lanzamiento comprueba `ida.__file__` y los tres valores, y aborta si no son los esperados.
- **Límite declarado:** los cambios de los pasos 0b a 0d (la navegación con el mapa cambiante, el «no» que caduca) no se apagan. El panel mide las memorias, no toda la fase 2.

## 2. Predicciones

Tabla aprobada por el autor y el revisor el 20/12/2026:

| Celda | Qué se mide | Predicción |
|---|---|---|
| Pradera (informativa) | Rama frente a ablación, semillas 6000–6009, 30 vidas por semilla, configuración congelada (3 lobos, reposición 60, con manual), máximo 3000 pasos | Las fijadas en la HOJA_DE_RUTA: poca mejora, porque lo no consolidado caduca a los 150 latidos |
| Crafter | Rama frente a ablación, semillas 125–131, con el análisis del paso 2 (vida como medida principal, Score como no inferioridad, margen log(0,96), Holm), con el tamaño de su diseño | Sin mejora; no inferior |
| MiniGrid: KeyCorridorS3R2 y S3R3, BlockedUnlockPickup, UnlockPickup, ObstructedMaze-1Dl | Rama y ablación, semillas 89–92, 200 episodios por semilla, con manual según PROTOCOLO_MINIGRID. Si los episodios son idénticos uno a uno: no inferior por identidad (regla a del 17/12). Si alguno cambia: no inferioridad en el éxito con margen −5 puntos, con esos mismos episodios | No inferior, por identidad |
| Ajedrez y Snake | Identidad rama frente a ablación, con sus vidas de regresión (simulado=1 en Snake) | No inferior, por identidad |
| MemoryS7 | Informativo. Si la HOJA fijó umbral y potencia, aplícalos; si no, dilo e informa sin veredicto | Plano |

Puerta de cierre (HOJA_MEDIO_PLAZO, punto 6): se espera que ningún mundo ajeno muestre mejora, con lo que salta la alarma del punto c. El diagnóstico obligatorio se escribirá con los datos, en el informe de cierre.

## 3. Medida, tamaño y regla de cada celda

### 3.1. MiniGrid

- **Medida:** la identidad, episodio a episodio. Dos episodios son idénticos si coinciden la trayectoria (por latido: verbo, objetivo, primitivas, posición real, pasos y constantes vitales) y el resultado (éxito, causa de fin, pasos, recompensa e hitos).
- **Tamaño:** 4 semillas × 200 = 800 episodios pareados por tarea (`PROTOCOLO_MINIGRID.md`, apartado 2; `fase2_panel/INFORME_PILOTOS.md`, §4). Con manual, sin herencia, 20 latidos por paso.
- **Veredicto:** por tarea.
  - Los 800 idénticos: **no inferior por identidad** (HOJA_DE_RUTA, «Reglas de medición», 1.a).
  - Alguno distinto: no inferioridad en el éxito con esos 800: **NO INFERIOR** si el límite inferior del IC 95 % pareado (Newcombe, 1998b) es mayor que −5 puntos. Si no, INFERIOR o NO CONCLUYENTE según `PROTOCOLO_MINIGRID.md`, apartado 6. MEJORA, si además McNemar da p < 0,05 a favor. Sin ampliación: el encargo fija esos mismos episodios.
- `KeyCorridorS3R3`, `BlockedUnlockPickup` y `ObstructedMaze-1Dl` son tareas reservadas del protocolo, ya medidas en G5; se ejecutan con `--reservada` porque lo pide este encargo.

### 3.2. Ajedrez y Snake

- **Medida y tamaño:** las vidas de regresión de `herramientas/invariancia.py`: semillas 1 a 3, 400 latidos, Snake con `simulado=1`. Se compara cada latido (decisión, objetivo, vitales, amplitud) y la puntuación.
- **Veredicto:** idénticas, **no inferior por identidad** (la misma regla 1.a). Si algo cambia, no hay regla de no inferioridad fijada para estos mundos: se informa sin veredicto.
- Esta herramienta congela el reloj en lugar de usar el plazo lógico 40; el plazo no corta nunca.

### 3.3. MemoryS7

- **La HOJA no da cifras.** HOJA_MEDIO_PLAZO, fase 2, dice que se mide «como información, con el umbral y la potencia fijados antes», pero ni ella ni HOJA_DE_RUTA ni el protocolo los fijan. Por tanto, **sin veredicto**.
- **Medida y tamaño:** éxito con manual, rama y ablación, 200 episodios por semilla, con su IC de Wilson y la identidad episodio a episodio.
- **Semillas: 31 y 32, de desarrollo.** El encargo no nombra semillas para esta celda y solo permite gastar las de fin de fase en lo indicado. Además son las de la línea base: 205 de 400, 51,2 % [46,4; 56,1], el nivel de elegir al azar entre los dos extremos ([`PASO_EXITO_MOVER.md`](../../../docs/historico/PASO_EXITO_MOVER.md), §3).

### 3.4. Crafter

- **Tamaño:** 230 000 pasos por semilla, sin herencia, con la orden del paso 2 (`fase2_paso2/DISENO.md`, H.14.8): vista oficial, manual estricto, perfil Equilibrado. Con 7 semillas en lugar de 3, unas 5500 vidas por versión.
- **Medidas y regla:** las de H.14.8, con las funciones de `fase2_paso2/opcionB/medicion/crafter/analiza_crafter.py` sin cambios. Solo cambian las semillas, y la referencia es la ablación en lugar de `main`.
  - Vida: Mann–Whitney sobre el logaritmo, bilateral, con la diferencia de Hodges–Lehmann y su IC 95 %; la última vida de cada ejecución, censurada, fuera. No inferior si el límite inferior ≥ log(0,96).
  - Score: Δ con el bootstrap pareado y estratificado de D17. No inferior si Δ ≥ −0,3 pp y el límite inferior ≥ −1,0 pp.
  - Holm sobre las dos p, α = 0,01.
- **Veredicto:** EMPEORA si alguna incumple su no inferioridad; MEJORA si al menos una mejora con Holm y la otra no empeora; SIN MEJORA en el resto.
- La referencia ya es la ablación, así que una MEJORA se atribuye a las memorias sin otra prueba.

### 3.5. Pradera (informativa, sin puerta)

- **Tamaño:** 10 semillas × 30 = 300 vidas pareadas. Semilla de cada vida: semilla × 1000 + número, como en el piloto (6 000 000 a 6 009 029). Configuración congelada: `lobos=3`, `reposicion=60`, `manual=True`, `longitud=3000`.
- **Medidas** (especificación `docs/propuestas/pradera.md`, con las definiciones de la HOJA_DE_RUTA):

  | Medida | Por vida | Predicción fijada en la HOJA |
  |---|---|---|
  | Eficiencia del forrajeo | bayas por 100 pasos despierta | Más |
  | Vuelta a lo recordado | vueltas / todas las llegadas | Más |
  | Visitas en vano | interacciones con arbustos vacíos por 100 pasos despierta | Menos |
  | Tiempo hasta la siguiente comida | pasos desde que se agota una mancha | Sin predicción |
  | Duración de la vida | pasos | No inferior, sin margen fijado |
  | Causas de muerte | hambre, sed, agotamiento, lobo | Información |
  | Muertes por una necesidad ya satisfecha | murió de sed habiendo bebido, o de hambre habiendo comido | Menos |

- **Diferencias:** rama − ablación, pareadas por vida, media con IC 95 % por bootstrap de los pares, estratificado por semilla (10 000 réplicas, percentiles, semilla 42). La vuelta a lo recordado y el tiempo hasta la siguiente comida no existen en todas las vidas: se calculan como cociente de totales, remuestreando los mismos pares, y además como media pareada de las vidas que los tienen en las dos versiones.
- **Veredicto:** ninguno. Se informa el signo que salga, sin ajustar nada. No se corrige por el número de medidas.
- **Entre la última vez que bebió o comió y la muerte:** de cada muerte por una necesidad ya satisfecha se guardan los pasos transcurridos, las veces que el recurso volvió a entrar en la vista, el reparto de acciones y estrategias y los latidos en que actuó la memoria. De todas las vidas se guarda el registro por latido.

## 4. Contadores de la memoria (Crafter y pradera)

De solo lectura, sobre los de los pasos 2 y 3. Cada lectura se repite sin las memorias y se compara:

- **Latidos en que cambia algo:** aquellos en que las memorias cambian algún valor leído (lo que se recuerda sin verse, el orden de las cosas o el de los lugares).
- **Elecciones que cambian:** latidos en que una estrategia propone otra cosa u otro lugar por lo recordado; y, de ellos, los que además se ejecutan (esa estrategia gana en el Tribunal).
- Lo mismo con solo la episódica apagada, para separar lo que aporta el paso 3.
- Las vidas se distinguen por organismo y no por `id` (F2-21).

Antes de gastar semillas, con semillas de desarrollo se comprueba que el instrumento no altera la conducta.

## 5. Ejecución

- Orden: MiniGrid, ajedrez y Snake; MemoryS7; Crafter; pradera.
- Plazo lógico 40, 3 procesos como máximo y 0 latidos cortados: si una ejecución corta un latido o falla, el lanzador para.
- Datos en una carpeta temporal fuera del repositorio, copiados al final.
- **Semillas que se gastan, una sola vez:** MiniGrid 89–92, Crafter 125–131 y pradera 6000–6009.

## 6. Nota del 20/12/2026, antes de gastar ninguna semilla de fin de fase

No cambia las predicciones, las medidas ni las reglas.

- **Guiones:** `medir_panel.py` (instrumento), `lanzar.py` (orden y paradas) y `analiza_panel.py` (reglas del §3), escritos antes de medir.
- **El instrumento no altera la conducta.** Con la semilla de desarrollo 31, las vidas con y sin contadores son idénticas: 50 de 50 en KeyCorridorS3R2, 10 de 10 en la pradera y 22 de 22 en Crafter (5000 pasos). 0 latidos cortados.
- **Bucle de la pradera:** las vidas se ejecutan con `Organismo.vivir`, como en los demás mundos, y no con el bucle de `latir` del piloto, que se saltaba la fase de descanso al dormir. En 10 vidas de la semilla 31, 9 son idénticas con los dos bucles.
- **Contador añadido:** `elige_a_la_vista`, las elecciones de `alimentarse` entre cosas que se ven. Los contadores de los pasos 2 y 3 no lo recogían, así que `elecciones` no es comparable con sus cifras.
- **Señal de desarrollo ya vista.** Al comprobar el instrumento en la pradera con las semillas 31–33 (30 vidas por versión, guion del piloto), la rama quedó por debajo de la ablación: vida media 371,8 frente a 463,2 pasos y eficiencia media 1,21 frente a 1,43 bayas por 100 pasos despierta. Es lo contrario de la predicción de la HOJA_DE_RUTA. Son semillas de desarrollo, sin intervalo de confianza calculado; la predicción se deja como estaba.
