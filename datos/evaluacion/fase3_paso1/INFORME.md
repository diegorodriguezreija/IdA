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
