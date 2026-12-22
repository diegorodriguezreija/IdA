# Encargo 54, parte B · Comprobación conjunta: main frente a main con los tres arreglos apagados

22/12/2026. Predicción y puerta escritas y subidas antes de medir: [`PREDICCION.md`](PREDICCION.md) (`a6559ec4`).

**Código.** «main» = `origin/main` `a30787b6` (worktree limpio). «apagado» = el mismo commit con, en una copia sin commit,
`DESEMPATAR_SALIDA = False`; `Alimentarse.ACERCARSE_A_LO_NUEVO`, `Alimentarse.LO_NUEVO_RESPETA_PELIGRO`,
`Explorar.BUSCAR_POR_NECESIDAD`, `SeguirEnMovimiento.BUSCAR_POR_NECESIDAD` y `Objeto.UNO_POR_CLASE` = False; y
`Proposicion.OLVIDO_ENTERO = False`. Es la copia con la que la parte A.1 dio `EQUIVALENCIA: OK` frente a las referencias
de `0dadbe0f`.

**Lote.** 18 órdenes ([`lote/ordenes.txt`](lote/ordenes.txt), `fase3_paso1b/lote.sh`, 2 procesos), salida 0 en las 18,
0 trazas de error, plazo lógico 40, **0 latidos cortados** en Crafter, FourRooms y ajedrez. Semillas de desarrollo: nada
de esto está validado con semillas de validación.

## Resultado: las dos mejoras se mantienen juntas

| Mundo | Semillas, tamaño | Apagado → main | Diferencia (main − apagado), IC 95 % | Predicción | ¿Se cumple? |
|---|---|---|---|---|---|
| Ajedrez (Huir) | 31–32, 200 partidas pareadas | 49,50 % → 58,75 % de puntos | **+9,25 pp [+3,15; +15,35]** (187 partidas distintas) | ≥ +5 pp | Sí en la estimación; el límite inferior del IC (+3,15) queda por debajo de +5 |
| FourRooms con manual (paso 1) | 31–32, 200 episodios | 151 → 180 éxitos | **+14,5 pts [+9,0; +20,0]** (91 episodios distintos) | ≥ +10 | Sí en la estimación; el límite inferior (+9,0) queda por debajo de +10 |
| FourRooms sin manual (paso 1) | 31–32, 200 episodios | 107 → 171 éxitos | **+32,0 pts [+25,5; +38,5]** (89 episodios distintos) | ≥ +10 | Sí, también el límite inferior |
| Crafter, humo sin herencia | 31–33, 20 000 pasos | vida mediana 236,5 → 250,5 pasos | Hodges–Lehmann **1,051** | ≥ 0,95 | Sí |
| | | | **Ningún logro baja** (D17, McNemar exacta, Holm entre 22, α 0,05) | ninguno baja | Sí |

La predicción no fijó si «al menos +5» y «al menos +10» se referían a la estimación o al límite inferior del IC. Se informan
los dos: las estimaciones superan las tres; los límites inferiores superan el umbral solo en FourRooms sin manual.

**Crafter, detalle** ([`analisis.json`](analisis.json)). Episodios: 210 (apagado) y 196 (main) en los 60 000 pasos.
Score por semilla (31, 32, 33): 20,06 / 22,23 / 19,07 → 21,38 / 24,48 / 19,73. Suben con Holm: `make_wood_pickaxe`
+10,8 pts [+5,6; +16,4] (p Holm 0,004), `place_table` +10,3 [+5,1; +15,9] (0,007), `make_wood_sword` +10,8 [+4,6; +16,9]
(0,029), `eat_cow` +11,8 [+4,6; +19,0] (0,034). Suben sin pasar Holm: `collect_stone` +9,7 (p 0,009; Holm 0,17),
`place_stone` +8,7 (0,027; 0,46), `collect_drink` +6,7 (0,041; 0,66). El que más baja es `collect_iron`, −2,6 pts
(5,1 % → 2,6 %, p 0,27; Holm 1,0), el mismo coste de la cara (i) ya anotado en F2-15. Muertes (apagado → main): zombi
152 → 135, hambre 16 → 21, sed 23 → 22, flecha 15 → 15, esqueleto 1 → 0, vivas al final 3 → 3. Son semillas de
desarrollo y no se presentan como mejora de Score (D18).

## Incidencia de la parte A que no afecta a esta parte

Al regenerar las referencias (A.2), `equivalencia.py --base` escribió `base_31`, `base_32` y `base_herencia_31` en
`.json.gz`, que `.gitignore` ignora, y dejó los `.json` antiguos. El primer commit de A (`7a1e2eef`) llevó los `.json`
viejos; se corrigió en `0a3d106f` y se verificó con `EQUIVALENCIA: OK` desde un worktree limpio de la rama. Esta parte no
usa referencias (compara main con apagado directamente) y no se ve afectada.

## Órdenes

`herramientas/evaluar_crafter.py --sin-herencia --semilla S --pasos 20000 --plazo-logico 40 --quiet`;
`herramientas/evaluar_minigrid.py --entorno MiniGrid-FourRooms-v0 --semilla S --episodios 100 [--sin-manual] --plazo-logico 40 --quiet`;
[`ajedrez_b.py`](ajedrez_b.py) `<main|apagado> S 100` (`medir_ajedrez` de `fase3_huir`, dificultad 2, apertura 4; en
«apagado», `desempatar=False`). Análisis: `python datos/evaluacion/fase3_paso1b/olvido/analiza.py datos/evaluacion/fase3_conjunta/datos analisis.json`
(«antes» = apagado, «despues» = main). Datos en [`datos/`](datos/).
