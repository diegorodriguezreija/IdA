# Fase 2, paso 0b, parte 1 (encargo 25): el instrumento ajustado, la línea base B1 y los márgenes B2

> 17/12/2026. Rama `medicion/rd-b1`, desde `main` `c6ad37b` (contiene el merge de `mundo/respuesta-demorada-sobre-main`, PR #48). Las mediciones corren en un worktree fijado a `c6ad37b` (`F:\code\tmp\encargo25\wt_main`). No cambia `ida/` ni las especificaciones del aparato (iteración 2: alimentación 20; cámara, ventana (7, 4); laboratorio, ventana (26, 8)).

## 1. Veredictos esperados (escritos antes de medir)

**Fuente:** las simulaciones de §3.3 del DISENO (100 réplicas × 120 vidas, K_R): `simulaciones/v2_camara_v120.txt` y `simulaciones/v2_lab_v120.txt`; y las de 0d: `simulaciones/v2_0d_camara_v120.txt` y `simulaciones/v2_0d_lab_v120.txt` (`ruido_cap2`, `ruido_cap4`).

**Regla del encargo:** un veredicto entra en la puerta si la simulación lo da en al menos 95 de 100 réplicas (o en como mucho 5 de 100, que es el mismo caso visto desde el veredicto contrario). Los demás se informan sin juzgarlos. Cada veredicto que entra debe salir en al menos 4 de 5 réplicas del aparato real; si no, PARAR.

- (b): «pasa» o «no pasa» (Wilcoxon sobre ΔK_R − 1,25 frente a la base pareada, p < 0,01 con media > 0).
- (c): «aparece» si aparecen C_carga y C_demora; «no aparece» si el veredicto de (c) es «no aparece» (equivalencia). Un «sin potencia» no cuenta como ninguno de los dos.

| Sintético | Cámara (b) | Cámara (c) | Laboratorio (b) | Laboratorio (c) |
|---|---|---|---|---|
| `sin_memoria` | no pasa (pasa 0/100) · **puerta** | no aparece (100/100) · **puerta** | no pasa (0/100) · **puerta** | no aparece (100/100) · **puerta** |
| `capacidad_2` | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** |
| `perfecta` | pasa (100/100) · **puerta** | no aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | no aparece (100/100) · **puerta** |
| `decaimiento` | pasa (100/100) · **puerta** | no aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | no aparece (100/100) · **puerta** |
| `motiv_nulo` | no pasa (0/100) · **puerta** | no aparece (100/100) · **puerta** | no pasa (0/100) · **puerta** | no aparece (100/100) · **puerta** |
| `un_lugar` | no pasa (0/100) · **puerta** | aparece (100/100) · **puerta** | no pasa (0/100) · **puerta** | aparece (100/100) · **puerta** |
| `motiv_cap2` | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** |
| `ruido_cap2` | pasa 38/100 · se informa | aparece (100/100) · **puerta** | pasa 39/100 · se informa | aparece (100/100) · **puerta** |
| `ruido_cap4` | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** |

- Entran en la puerta 34 de los 36 veredictos; se informan sin juzgar los 2 de (b) de `ruido_cap2`.
- Notas de la simulación que no cambian la tabla: en `motiv_nulo`, C_demora sale «no aparece» en 94 y «sin potencia» en 6, pero (c) sale «no aparece» en 100; en `decaimiento` (laboratorio), (c) «no aparece» 100 (la K secundaria da 99 y 1 «sin potencia», no es la medida principal).
- Las simulaciones de §3.3 son de la iteración 1 del aparato (ventanas de la simulación, sin el ajuste de encaje). La simulación no modela la ventana salvo por la anulación por fallo de recogida (0,01 por posición), así que los veredictos de (b) y (c) no dependen de ella. En el aparato real, las ventanas nuevas son más largas que las de la iteración 1, con las que R2 cumplió (cámara 7k + 4 frente a 4k + 4; laboratorio 26k + 8 frente a 12k + 8; especificaciones, `ventana` e `historial_diseno`).
- En R2 (iteración 1) no eran puerta `un_lugar`, `ruido_cap2` ni `ruido_cap4`; `perfecta` y `decaimiento` solo lo eran en (c). Con la regla de este encargo entran también sus (b) y los (c) de los tres.

*(El resto del informe se escribe después de medir.)*
