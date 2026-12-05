# Diagnóstico del coste en Crafter de los pasos 4c y M6 (parte A del encargo del 5/12/2026)

Solo lectura: sin cambios en `ida/`. Una medición por versión, semilla de desarrollo 31, 100 000 pasos del entorno,
`--sin-herencia`, manual estricto, plazo lógico 40, 0 latidos cortados. Versiones: `main` (881a677, `tmp/w_main`), 4c
(90ac4ae, el `ida/` de `conducta/explorar-c`) y M6 (e815c86, el `ida/` de `conducta/m6`). Los Score coinciden con las
mediciones de referencia en la misma semilla (`main` 21,45 = `p3b_31`; M6 20,46 = `p5_31`): los ganchos no cambian la
conducta.

    python herramientas/diagnostico_coste_crafter.py ejecutar --raiz ../w_main --version main --salida coste_main_31.json
    python herramientas/diagnostico_coste_crafter.py resumir datos/evaluacion/coste_crafter_main_31.json \
        datos/evaluacion/coste_crafter_4c_31.json datos/evaluacion/coste_crafter_m6_31.json

Definiciones: «iba a por madera o a la mesa» = el motivo de la Acción nombra el árbol, la madera, `place_table` o el
lote de la mesa. A3 empareja la vida g de las dos versiones (sin herencia, el mundo de la vida g es el mismo) y mira el
mismo latido de la vida: es una correspondencia aproximada, porque las trayectorias divergen. A4 clasifica cada
`explorar · MOVER`: prueba (destino de una clase no probada, paso 4b), frontera (paso 4) o vecino más nuevo (como en
`main`). Fecha: 5/12/2026.

## Causa del coste del 4c en Crafter

Con la semilla 31, el coste del 4c es pequeño: Score −0,09 puntos, `make_wood_pickaxe` en el 74,7 % de las vidas frente
al 76,3 %, y los logros de madera llegan más tarde (`place_table`, latido 54 frente a 49; `make_wood_pickaxe`, 63 frente
a 57). Coincide con el único cambio de conducta visible, que está en los primeros 100 latidos de la vida: unos 11
latidos por vida pasan del vecino más nuevo a la frontera (9,9) o a la prueba (1,2). En las 38 vidas que pierden el pico,
cuando `main` iba a por madera, el 4c no estaba explorando (5,1 %), sino comiendo o bebiendo por metas (34,7 %) o
huyendo (20,3 %). El 4c no quita tiempo a la madera directamente: cambia el recorrido de los primeros latidos y la vida
diverge después. Ese mecanismo no tiene un arreglo general claro, y la parte B4 no lo toca. El −3,3 pp de
`collect_sapling` del 4c (cuatro semillas) no aparece en esta semilla (69,5 % de las vidas frente al 68,9 %).

| Versión | Vidas | Latidos | Latidos por vida | Score | Cortados |
|---|---|---|---|---|---|
| main | 338 | 97248 | 288 | 21.45 | 0 |
| 4c | 348 | 97121 | 279 | 21.36 | 0 |
| m6 | 352 | 97178 | 276 | 20.46 | 0 |

### A1 · Estrategia: latidos por vida (media), latidos 1–500 · resto

| Estrategia | main | 4c | m6 |
|---|---|---|---|
| perseguir_metas | 87.9 · 0.6 | 89.2 · 0.9 | 89.5 · 0.5 |
| huir | 59.7 · 0.7 | 57.7 · 1.2 | 57.2 · 1.2 |
| sin candidatos | 28.6 · 3.2 | 21.4 · 1.3 | 18.4 · 2.5 |
| sobresalto | 24.1 · 0.5 | 24.7 · 0.6 | 24.5 · 0.8 |
| alimentarse | 22.2 · 0.7 | 22.0 · 0.6 | 21.0 · 1.2 |
| explorar | 17.6 · 0.0 | 15.2 · 0.1 | 17.5 · 0.3 |
| proteger | 12.7 · 0.7 | 13.0 · 0.4 | 12.5 · 0.5 |
| ? | 8.5 · 0.5 | 9.2 · 0.8 | 7.9 · 0.5 |
| afrontar | 7.6 · 0.4 | 7.1 · 0.5 | 6.2 · 0.8 |
| quieto_o_huir | 6.5 · 0.2 | 5.0 · 0.2 | 4.7 · 0.5 |
| refugiarse | 1.5 · 0.1 | 3.6 · 0.3 | 3.5 · 0.3 |
| recordar_comida | 1.2 · 0.2 | 2.2 · 0.5 | 2.5 · 0.4 |
| defenderse | 1.6 · 0.0 | 1.3 · 0.0 | 1.3 · 0.0 |
| salir_del_recinto | 0.0 · 0.0 | 0.0 · 0.0 | 0.0 · 0.0 |
| total | 279.9 · 7.8 | 271.6 · 7.5 | 266.7 · 9.4 |

### A1 · Verbo: latidos por vida (media), latidos 1–500 · resto

| Verbo | main | 4c | m6 |
|---|---|---|---|
| MOVER | 173.7 · 2.8 | 173.3 · 4.2 | 173.2 · 5.1 |
| COMER | 30.0 · 0.2 | 30.7 · 0.3 | 31.8 · 0.3 |
| sin candidatos | 28.6 · 3.2 | 21.4 · 1.3 | 18.4 · 2.5 |
| COGER | 18.6 · 0.1 | 18.2 · 0.1 | 17.4 · 0.1 |
| DORMIR | 11.7 · 1.0 | 11.5 · 1.1 | 10.6 · 0.8 |
| USAR | 9.3 · 0.0 | 9.2 · 0.0 | 8.8 · 0.0 |
| ESPERAR | 4.0 · 0.4 | 3.4 · 0.4 | 2.7 · 0.6 |
| ATACAR | 3.6 · 0.0 | 3.4 · 0.1 | 3.3 · 0.0 |
| ACECHAR | 0.5 · 0.1 | 0.3 · 0.0 | 0.5 · 0.0 |
| total | 279.9 · 7.8 | 271.6 · 7.5 | 266.7 · 9.4 |

### A2 · Primer latido de cada logro (media sobre las vidas que lo consiguen) y fracción de vidas

| Logro | main | 4c | m6 |
|---|---|---|---|
| collect_wood | 32 · 92.3 % | 34 · 92.2 % | 33 · 91.2 % |
| place_table | 49 · 83.1 % | 54 · 83.0 % | 50 · 81.5 % |
| make_wood_pickaxe | 57 · 76.3 % | 63 · 74.7 % | 60 · 73.0 % |
| make_wood_sword | 69 · 68.3 % | 69 · 64.4 % | 65 · 61.4 % |
| collect_sapling | 51 · 68.9 % | 50 · 69.5 % | 53 · 67.3 % |

### A3 · 4c: 38 vidas (de 338 comunes) en que main hace make_wood_pickaxe y 4c no; 709 latidos en que main iba a por madera o a la mesa (y 38 en que la vida de 4c ya había acabado)

| Gana en 4c | Latidos | % |
|---|---|---|
| perseguir_metas · COMER | 246 | 34.7 |
| huir · MOVER | 144 | 20.3 |
| perseguir_metas · MOVER | 114 | 16.1 |
| sobresalto · MOVER | 79 | 11.1 |
| explorar · MOVER | 36 | 5.1 |

### A3 · m6: 43 vidas (de 338 comunes) en que main hace make_wood_pickaxe y m6 no; 771 latidos en que main iba a por madera o a la mesa (y 38 en que la vida de m6 ya había acabado)

| Gana en m6 | Latidos | % |
|---|---|---|
| perseguir_metas · COMER | 252 | 32.7 |
| huir · MOVER | 148 | 19.2 |
| perseguir_metas · MOVER | 115 | 14.9 |
| sobresalto · MOVER | 88 | 11.4 |
| explorar · MOVER | 41 | 5.3 |

### A4 · explorar · MOVER por tipo y tramo de la vida (latidos por vida, media)

| Versión | Tipo | 1–100 | 101–500 | 501–2000 | 2001–∞ | total |
|---|---|---|---|---|---|---|
| main | prueba | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| main | frontera | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| main | vecino | 11.6 | 5.5 | 0.0 | 0.0 | 17.1 |
| 4c | prueba | 1.2 | 0.1 | 0.0 | 0.0 | 1.4 |
| 4c | frontera | 9.9 | 3.0 | 0.1 | 0.0 | 13.0 |
| 4c | vecino | 0.4 | 0.3 | 0.0 | 0.0 | 0.7 |
| m6 | prueba | 1.3 | 0.1 | 0.0 | 0.0 | 1.4 |
| m6 | frontera | 10.8 | 4.0 | 0.3 | 0.0 | 15.0 |
| m6 | vecino | 0.4 | 0.5 | 0.0 | 0.0 | 0.9 |
