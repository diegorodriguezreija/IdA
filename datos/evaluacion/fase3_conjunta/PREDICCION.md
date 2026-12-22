# Encargo 54, parte B · Comprobación conjunta: predicción y puerta, escritas antes de medir

22/12/2026. Escrito antes de lanzar ninguna medición de esta parte.

**Qué se compara.** «main» = `origin/main` (`a30787b6`), con Huir hacia salidas con valor, el paso 1 (caras (i) y (ii),
B.1 y B.4) y el arreglo del olvido. «apagado» = el mismo código con los tres arreglos apagados en una copia sin commit:
`DESEMPATAR_SALIDA = False` (`ida/s1/comun.py`); `Alimentarse.ACERCARSE_A_LO_NUEVO`, `Alimentarse.LO_NUEVO_RESPETA_PELIGRO`,
`Explorar.BUSCAR_POR_NECESIDAD`, `SeguirEnMovimiento.BUSCAR_POR_NECESIDAD` y `Objeto.UNO_POR_CLASE` = False (la ablación
`main` de `fase3_paso1b/ablacion_1b.py`); `Proposicion.OLVIDO_ENTERO = False`. Es la misma copia que la parte A.1.

**Predicción: las dos mejoras se mantienen juntas.**

- Ajedrez (Huir): 200 partidas pareadas, semillas 31–32 (100 por semilla). Se espera una mejora de al menos +5 puntos
  porcentuales (main − apagado).
- FourRooms (paso 1), con y sin manual: 100 episodios por semilla (31–32). Se espera al menos +10 puntos de éxito en cada
  condición.
- Crafter, humo sin herencia: semillas 31–33, 20 000 pasos. Ningún logro baja de forma significativa (D17: McNemar exacta
  con Holm entre los 22, α 0,05) y razón de Hodges–Lehmann de la duración de la vida (main / apagado) ≥ 0,95.

Plazo lógico 40 y 0 latidos cortados en todo el lote; 3 procesos como máximo. Semillas de desarrollo: lo medido aquí no
está validado. Si una mejora desaparece o algo baja, se informa así.

**Instrumentos.** `herramientas/evaluar_crafter.py --sin-herencia --semilla S --pasos 20000 --plazo-logico 40`;
`herramientas/evaluar_minigrid.py --entorno MiniGrid-FourRooms-v0 --semilla S --episodios 100 [--sin-manual] --plazo-logico 40`;
ajedrez con `medir_ajedrez` de `fase3_huir/medir_huir.py` (dificultad 2, apertura 4). Análisis con
`fase3_paso1b/olvido/analiza.py` («antes» = apagado, «despues» = main): IC 95 % pareado del ajedrez, IC de FourRooms y
D17 con Holm de Crafter.
