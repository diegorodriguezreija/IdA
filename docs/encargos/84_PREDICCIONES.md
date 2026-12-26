# Encargo 84 · Predicciones antes de medir

**Fecha:** 26/12/2026. **Quién:** Claude Code (Opus 5.5), en sustitución de Neon. Escritas y subidas antes de lanzar ninguna medida con la semilla 7039; la única ejecución previa fue la comprobación de mapas (1 linaje × 2 vidas, más 2 × 4 en la pradera), cuyos resultados no se usan.

**Aviso de independencia:** Neon era el contraste con otro modelo. Quien mide y predice aquí comparte modelo con A1, A2 y Opus: que coincida con ellos no es una confirmación.

## Protocolo (el del encargo)

- Rama `medicion/sueno-ineludible`, desde `origin/nucleo/sueno-ineludible` (`17714b5a`). Sin cambios en `ida/`.
- Condiciones: **con reflejo** (`nucleo="v2"`, `nucleo_sin=()`) y **sin reflejo** (`nucleo_sin=("ineludible",)`), mismos sorteos (`Azar(7039).derivar(10000 * linaje + vida)`), sin manual, plazo lógico 40, 0 latidos cortados, 2 procesos como mucho.
- Pradera: `datos/evaluacion/sueno_84/medir_84_pradera.py` (derivado de `medir_82.py`), 40 linajes × 50 vidas, cuentan las 31-50; más la IdA anterior (`nucleo="actual"`) sin herencia en los mismos sorteos.
- `minimo` (20 × 60, cuentan 41-60) y Crafter (16 × 40, cuentan 21-40): `herramientas/mapa/medir.py` de `origin/medicion/mapa-cobertura` (encargo 81), con la condición `v2_sin_ineludible` añadida en esta rama, tope de 1000 latidos por vida (el defecto del medidor).
- `contrato=2`: ninguno de los tres adaptadores tiene la opción (solo MiniGrid y MiniHack); no se aplica.
- Comprobación previa: en 1 linaje × 2 vidas, la huella del mapa de cada vida coincide entre condiciones en los tres mundos (y con la IdA anterior en la pradera).

## Regla (copiada del encargo, fijada antes de medir)

Se queda si en la pradera la diferencia de medias (con − sin) es positiva, con el IC 95 % por encima de 0, y ni en `minimo` ni en Crafter empeora la media de latidos más de un 10 %.

## Predicciones

Base: diagnóstico de A1 (24 linajes, semilla 7032): 656 → 1077, +422 [192; 643]; informe del 82 (semilla 7033): 600 pasos sin reflejo.

| # | Qué | Predicción |
| --- | --- | --- |
| P1 | Pradera, sin reflejo, pasos medios 31-50 | 500-750 |
| P2 | Pradera, con reflejo, pasos medios 31-50 | 850-1250 |
| P3 | Pradera, con − sin | +250 a +550, IC 95 % por encima de 0 |
| P4 | Muertes por agotamiento (de 800 vidas) | sin: 120-260; con: 0-10 |
| P5 | Linajes por debajo de 400 (de 40) | sin: 14-26; con: 2-10 |
| P6 | Porcentaje de latidos durmiendo (mundo) | sube con el reflejo, entre +1 y +6 puntos |
| P7 | Muertes por lobo con el cuerpo dormido | más con el reflejo que sin él (en número absoluto) |
| P8 | Muertes por lobo y por sed, en total | suben con el reflejo (vidas más largas, otras causas ocupan el lugar del agotamiento) |
| P9 | Primera vida, con − sin | entre −100 y +250; el IC incluye el 0 |
| P10 | IdA anterior sin herencia, pasos medios 31-50 | 300-600 |
| P11 | Con reflejo − IdA anterior sin herencia | +350 a +850, IC por encima de 0 |
| P12 | `minimo`, latidos medios 41-60, con frente a sin | cambio menor del 3 %; el Core casi nunca pide el sueño ineludible |
| P13 | Crafter, latidos medios 21-40, con frente a sin | cambio menor del 5 % en cualquier sentido |
| P14 | Veredicto de la regla | se queda |
