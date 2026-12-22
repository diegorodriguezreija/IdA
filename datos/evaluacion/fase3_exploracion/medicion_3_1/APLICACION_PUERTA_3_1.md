# Encargo 61, parte A · Cómo se aplica la puerta del 3.1 (escrito antes de medir, 22/12/2026)

La puerta es la de `DISENO_3_1.md` §3, sin cambios. Este texto solo fija lo que el DISENO deja sin precisar, antes de ver
ningún dato del 3.1. Los seis parámetros (`W_ARS`, `L_BUCLE`, `P_GIRO_M1..M4`) quedan como están.

## Versiones

- **rama** = `conducta/exploracion-modos` con `origin/main` fusionado (`fb309cf8`), `MODOS_EXPLORACION = True`.
- **apagado** = el mismo árbol con `MODOS_EXPLORACION = False` en el mismo proceso (`envoltorio.py a_off`).
- **main** = `origin/main` (`daa8f4b5`), sin envoltorio de conducta.
- **pradera 2** = worktree temporal con la rama (o `main`) y `origin/mundo/pradera2` (`089d51c0`) fusionados sin commit.
  Conflicto resuelto solo en el registro de medición de `entorno.py` (`tiempos_siguiente_comida`, que ningún paquete de
  `ida` lee): se conserva el cómputo de `main` y, de la pradera 2, el primer bocado en otra mancha y el vaciado del hogar;
  en `.gitignore`, las dos listas.

## Criterios

1. **Celdas M y ARS** (aparato de `diseno/exploracion` `f76d1349`, encargo 58: ARS con `intervalo = 0`, `ventana = 2`,
   `MANUAL_ARS`; semillas 31–33, 30 vidas por semilla y condición, k = 1…30). Las vidas con la misma (semilla, k) se
   emparejan entre condiciones. «X − Y > m (IC 99 %)» se cumple si el **límite inferior del IC 99 %** de la media de las
   diferencias pareadas es mayor que m. «Desaparece con `False`» se cumple si con `apagado` el criterio no se cumple; se
   informa además si el IC 99 % de `apagado` contiene el 0.
2. **FourRooms y KeyCorridor S3R2** (semillas 31–32, 30 episodios por semilla, episodios pareados por semilla de
   episodio): el DISENO no fija margen. Se informa la diferencia de éxitos en número absoluto (rama − main) con su IC 95 %
   (pareado por episodio) y la b/c de McNemar. «No inferior» se aplica literalmente: éxitos de la rama ≥ éxitos de main;
   si no se cumple, se dice si el IC 95 % contiene el 0.
3. **KeyCorridor S3R2, tras abrir la puerta** (registro de solo lectura en `envoltorio.py`): por episodio, desde el paso
   de la primera puerta abierta (`puerta_abierta`), los pasos, las casillas nuevas (no pisadas antes en el episodio) y los
   pasos repetidos (= pasos − nuevas); lo mismo desde la puerta con llave (`con_llave_abierta`), como información. «Mayor
   número de casillas nuevas / menos pasos repetidos» se lee en el total de los 60 episodios, con la media pareada por
   episodio y su IC 95 %. Además, el total de casillas visitadas (`casillas_visitadas`).
4. **KeyCorridor S3R3 y BlockedUnlockPickup** (reservadas para G5): con `--reservada` y semillas de desarrollo, como los
   pilotos del encargo 41 (`fase2_panel/DISENO_PILOTOS.md`: semilla 31 con 50 episodios y 32 con 200). Información, sin
   criterio en el DISENO del 3.1.
5. **Pradera 2** (`hogar = True`, semillas 31–33, 10 vidas por semilla, lobos 3, reposición 60, 3000 pasos, con manual):
   - vidas que comen de una segunda mancha = `paso_primer_bocado_otra_mancha` no nulo, en número absoluto;
   - pasos `noop` con necesidad = pasos despierta con acción `noop` y comida o agua ≤ 6 de 9 (déficit ≥ 0,30,
     `UMBRAL_NECESIDAD`), en número absoluto y por 100 pasos despierta con necesidad (tiempo vivido con necesidad).
   El DISENO no dice cuánto es «fuerte»: se toma la regla que el encargo 61 fija para la parte B (IC 95 % que excluye el
   0 y al menos un 30 % menos en número absoluto), declarado aquí antes de medir.
6. **Crafter** (31–33, 20 000 pasos, `--sin-herencia --plazo-logico 40`): razón de Hodges–Lehmann de la vida (sin la
   última vida de cada ejecución) ≥ 0,95 en el punto, con su IC 95 %; ningún logro baja (D17, Holm, α 0,05); Score con
   IC 95 % de las dos versiones y su diferencia pareada.
7. **Resto de MiniGrid** (Dynamic-Obstacles-8x8, LavaGapS7, UnlockPickup; 31–32, 30 episodios), **laboratorio** (extinción
   y respuesta demorada, MiniGrid y cámara, 31–32), **pradera 1** (31–33, 10 vidas, información), **ajedrez** (31–32, 50
   partidas) y **Snake**: «sin regresión» = éxitos (o la medida de la prueba) de la rama ≥ main, o idénticos donde la
   lista de identidad lo prevé (ajedrez, Snake, cámara operante; mínimo y archivos con `invariancia.py` encendido).
8. **Equivalencia**: `herramientas/equivalencia.py` en un árbol con `MODOS_EXPLORACION = False` escrito en el código (sin
   commit), contra las referencias de `origin/main`.
9. Toda medición con plazo lógico 40 y 0 latidos cortados; si alguna corta, no vale.
