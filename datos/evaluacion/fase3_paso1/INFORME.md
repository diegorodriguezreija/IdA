# Fase 3, paso 1: informe (encargo 44)

> Rama `conducta/buscar`. Mecanismo en `9dac0389` y siguientes; decisiones en DISENO.md, «Decisiones del 21/12/2026». Este informe se completa por partes; la parte F lo cierra.

## Parte C: comprobaciones rápidas (21/12/2026, semilla 31, datos en `c/`)

1. **R1 con el mecanismo:** 0 latidos cortados, nivel fijo, posiciones contiguas en las 6 condiciones. N privado: acceso a los 8 pasos (`main`: 38), con la cara (i) 5 veces y la (ii)b 19; N saciado, igual que `main` (47; ninguna cara); N medio, 18 (`main`: 14).
2. **Celda B, 5 + 5 vidas:** desplazamiento máximo 19–23 con hambre moderada y 23–25 con alta (alta − moderada: +3, 0, +5, +2, 0); `main` daba la misma trayectoria en las dos (R1: 26 y 26). La cara (ii)b propone 58–71 veces (moderada) y 84–93 (alta) en 150 pasos.
3. **Pradera sin manual (31000–31004):** 31000 bebe por primera vez (17 tragos) y vive 394 pasos (`main`: 269, sed); las otras 4 siguen muriendo de sed a los 269 pasos; 2 de ellas (31002, 31003) no ven nunca el agua, como en `main`. «No hacer nada» sin nada a la vista: 0,16–0,27.
4. **Pradera con manual (31000–31004):** la misma duración que en `main` (269, 319, 269, 269, 394), con la cara (ii)a actuando de 56 a 173 veces por vida. Las muertes caen en tiempos fijos (269 sin beber, 394 sin comer), así que la duración igual no significa trayectoria igual.
5. **Contadores:** 0 propuestas con peligro presente (≥ 0,3) y 0 con destino recordado, en las 26 vidas.
6. **Un fallo de implementación, corregido antes de esta versión:** «algo con valor a la vista» miraba el rasgo `nutritivo`, que en la pradera comparten el agua y las bayas; con sed y bayas a la vista, la búsqueda quedaba bloqueada (31000 con manual: 3 propuestas). Ahora usa la satisfacción por necesidad, como `Alimentarse._comestible`; con test. Los datos de la primera vuelta no se conservan en el repositorio.
7. **La cara (i) en el laboratorio también actúa en la sala vacía de la celda B (5 veces por vida):** IdA se acerca a probar la pared, que no ha probado nunca (en `main` también la probaba al alcance: «COMER pared»).
8. **Sin problema de diseño a la vista:** las dos caras actúan, las condiciones se respetan y no se corta ningún latido. Sigo con la parte D.

## Parte D.1: sintéticos con réplicas de 150 vidas (21/12/2026, datos en `d1_150/`)

Decisión 3 del 21/12/2026: 5 réplicas de 150 vidas; margen de las firmas binarias ±0,10. Pradera: semillas 31–33, 50 vidas cada una, `sem_vida = s·1000 + 50r + v`. Laboratorio: semillas 31–32, 75 vidas cada una, réplica r con k = 75r + 1 … 75r + 75. Comando: `datos/evaluacion/fase3_paso1/d1_150/lanzar_d1.sh` y, después, `sinteticos_pradera.py veredictos` y `lab_paso1.py veredictos` sobre cada carpeta (`veredictos.json`).

**Laboratorio (celdas N y B):** los 8 sintéticos (positivo, como `main`, constante y azar en cada celda) dan el veredicto esperado en 5 de 5 réplicas. Criterio cumplido.

**Pradera:** 22 de las 23 casillas con predicción dan el veredicto esperado en 5 de 5 réplicas. La que falla es la separación «solo (ii) − ninguna» en (i)a (índice de acercamiento, sin manual): se esperaba «no aparece» y salen 2 de 5. Las otras 3 réplicas dan «sin potencia» (medias 0,087, 0,083 y 0,028; el IC de la réplica 0 es [0,013; 0,160], p = 0,018, n = 44). **No sale «aparece» en ninguna réplica**, así que no hay firma cruzada. Pero el criterio de 4 de 5 **no se cumple en esta casilla**. Es la casilla que DISENO (D.4, información de las 5 réplicas de 30 vidas) ya señalaba como la de más riesgo: la búsqueda lleva hacia el agua y sube algo el índice de acercamiento.

Consecuencia para la lectura de la parte D.4: la firma (i)a de la pradera se lee solo con la otra cara apagada («solo (i) − ninguna») y con ella encendida («las dos − solo (ii)»). Que (ii) sola también mueva (i)a algo menos de 0,1 queda como límite del aparato.

Información: vida mediana por réplica, sin manual: ninguna 269 (×5); solo (i) 269 (×5); solo (ii) 269, 269, 269, 337, 269; las dos 275,5–367,5. Con manual: solo (ii) y las dos 294,5–387,5. Buscador 479–664,5. σ de las diferencias de vida «las dos − ninguna»: 300,5 sin manual y 336,0 con manual (750 pares); n para detectar una media de 100 con α = 0,05 y potencia 0,8: 71 y 89 vidas.
