# Encargo 78 · El paso al azar no choca con paredes conocidas: medida de diagnóstico

- **Fecha:** 25/12/2026. Plazo lógico 40, semilla 42, 1 proceso, 0 latidos cortados en todos los lotes.
- **Cambio:** `nucleo/v2-h2` `e15c8c2c`; medido en `diagnostico/h3` `8b48ae5c` (merge), árbol limpio. Antes: `a6da3bb0`.
- **Predicciones:** `d8944a5e`. Diferencias emparejadas por linaje, bootstrap (10 000 réplicas), IC 95 %.
- **Semilla 42, de desarrollo; sin validación.**

## Resultado: KeyCorridorS4R3 baja más de 5 puntos. Paro, como pide el encargo

| Tarea (vidas 81–100) | Antes | Después | Diferencia [IC 95 %] | Predicción mía / A2 |
| --- | ---: | ---: | --- | --- |
| **KeyCorridorS4R3**, 20 × 100, Windows | 218/400 (54,5 %) | 153/400 (38,2 %) | **−16,3 [−25,2; −6,8]** | +4 [−2; +10] / 62 [55; 69] |
| KeyCorridorS3R2, 20 × 100, Windows | 368/400 (92,0 %) | 353/400 (88,2 %) | −3,8 [−7,8; +0,3] | 92 [89; 95] |
| Room-Monster-15x15, 24 × 100, WSL | — | — | 0: las 2400 vidas idénticas | 0 [−4; +4] / ±3 |

- **KeyCorridorS4R3, eslabones 81–100:** el que más baja es «la abre» (0,898 → 0,742; −15,6 [−27,1; −4,8]). «Ve la
  llave» −2,5 [−6,2; +1,5]; «la coge» −4,2 [−11,9; +3,3]; «lo coge» −3,5 [−6,8; −0,3]. Vidas que no ven la llave: 93 → 103
  (predicción: 80). Vidas 1–20: éxito −0,5 [−5,3; +4,0]. Tabla completa: `COMPARACION_s4r3.md`.
- **KeyCorridorS3R2:** `recorrer` en b) pasa de 933 de 2396 (39,0 %) a 604 de 3360 (18,0 %) (auditoría 4 × 40;
  `auditoria_s3r2/`); predije menos del 10 %. Tabla completa: `COMPARACION_s3r2.md`.
- **Room-Monster-15x15 (WSL):** `resultados.jsonl` antes (`d8944a5e`) y después (`8b48ae5c`) iguales byte a byte; éxito
  vidas 1–100 entre 52 y 91 por linaje. Sale idéntico porque en esa sala el borde nunca figura como pared vista: lo
  comprobó A1 en 30 vidas, contando las casillas vecinas (no lo he repetido).

## Lo que no he hecho

- No he buscado por qué baja S4R3 ni he ajustado nada: el encargo pide parar y decirlo.
- Decisión de Diego y A1: el cambio se revierte sin investigar la causa (`765459eb` revierte `e15c8c2c`; D23 en
  `dec63319` lo anota como intento retirado). `ida/` y `tests/` quedan iguales que en `a6da3bb0`. Dos tests fallaban con él
  (`test_el_ataque_de_un_agente_contiguo_enseña_a_temerlo` y
  `test_morir_cuenta_la_vitalidad_que_quedaba_sin_minimo_para_los_agentes`), por depender del recorrido al azar de la
  semilla 2; no se tocaron y vuelven a pasar tras revertir.
- Pendiente del encargo 77, cerrado: en WSL, v2 de `a6da3bb0` sale idéntico a `cc8b3d89` en Room-Monster-15x15 y
  KeyRoom-S5 (2 linajes × 3 vidas, acto a acto y legado).
