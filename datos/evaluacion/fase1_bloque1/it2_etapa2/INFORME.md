# Fase 1, bloque 1, iteración 2, etapa 2: diagnósticos

Fecha: 2026-12-10. Rama `conducta/ley-efecto`, código de IdA en `fec89a4` (sin cambios desde la iteración 1; los commits posteriores solo tocan instrumentos, especificaciones y datos). Main de comparación: `d293ddb`. En esta etapa no se ha cambiado IdA. Las intervenciones son parches en memoria de los scripts de diagnóstico y no son ablaciones del encargo.

Scripts en `scripts/` y datos en `datos/` (las trazas por latido, en `datos/trazas.tar.gz`). Plazo lógico 40 en todo; 0 latidos cortados en todas las trazas del laboratorio.

## 2a. Control de humo

### Dynamic-Obstacles-8x8: la bola que se mueve, y la pared

**Datos:** `scripts/lote_perdidos.py` sobre `humo/` (50 episodios por modo). Son los episodios que main gana y la rama pierde: 27 con manual y 17 sin manual.

**Causa (verificada en los 44 episodios):** el último acto antes del choque es un COMER del primer contacto (`alimentarse · COMER`, motivo «probar …»):
- sobre pared en 32 episodios (21 con manual, 11 sin manual);
- sobre bola en 12 (6 y 6).

Todos acaban por «otra», que es la colisión.

**Mecanismo:**
- En MiniGrid, COMER es la primitiva `forward` (`ida/mundos/minigrid/adaptador.py:94`, «llegar a la meta es avanzar sobre ella»). Probar es avanzar hacia la cosa: se ejecuta como `['left'|'right', 'forward']`.
- Sobre una bola en movimiento, ese avance entra en la casilla a la que llega el obstáculo. Sobre una pared, el giro y el avance dejan a IdA parada frente a la pared, en la trayectoria de las bolas.
- La bola llega con el rasgo `agente` = 0,0, así que el filtro `o.rasgo("agente") < 0.5` de `Alimentarse._por_probar` (`ida/s1/reaccionar/estrategias/alimentarse.py:115`) no la excluye.
- Esto confirma la hipótesis (i) del director y justifica 3c-a.

**Hipótesis (iii), confirmada:** con manual, IdA prueba aunque crea «meta nutre» (0,55, autoridad). La neofobia de `_por_probar` (`alimentarse.py:111-113`) solo mira la comida al alcance o a la vista: con la meta fuera de la vista, prueba.

### Unlock sin manual: tres pruebas por episodio

En los 28 episodios perdidos (todos por tiempo):
- hay 2,89 pruebas por episodio de media (máximo 3): una a pared, una a llave y una a puerta_con_llave;
- después, `seguir_en_movimiento` domina hasta el final;
- el balbuceo «USAR puerta_con_llave» (`perseguir_metas`, M6b), que en main abre la puerta, no llega.

**La hipótesis (ii), el reintento sin fin, no se observa aquí:** cada clase se prueba una vez, porque `Memoria.probada` (`ida/nucleo/memoria/proposiciones.py:345-349`) cuenta la evidencia de ese COMER.

**Intervención 1** (`scripts/intervencion.py`, 10 episodios perdidos): se prohíbe probar las clases dadas.

| Clases prohibidas | Éxitos de 10 |
|---|---|
| una cualquiera | 2–3 |
| pared + llave | 5 |
| las tres | 10 |

El efecto es acumulativo: cada prueba cuesta pasos y cambia la trayectoria.

**Intervención 2** (`scripts/intervencion_memoria.py`, mismos 10 episodios): las pruebas se ejecutan, pero su rastro en la memoria se borra.
- Hay 887 COMER de prueba en 10 episodios.
- Sin evidencia registrada, la prueba se repite sin fin. Lo único que frena el reintento es la evidencia, no el intento.

### KeyCorridorS3R1 con manual: la prueba destapa una fragilidad de antes

En los 14 episodios perdidos (todos por tiempo):
- hay 1 prueba por episodio: COMER puerta_con_llave, ejecutado como `right+forward`;
- deja «puerta_con_llave nutre» en 0,28 y a IdA mirando a la puerta;
- desde ahí, el Tribunal queda «sin candidatos» durante una mediana de 263 pasos.

En main, el mismo episodio 1 (`main_kc_1.json`):
- balbucea «USAR puerta» en el latido 20;
- después, el plan de hambre «metas (hambre): puerta_con_llave ← falta llave ← COGER llave» (`PerseguirMetas._plan_necesidad`, `ida/s3/reaccionar/estrategias/perseguir_metas.py:148`) lo lleva al éxito.

**Lo que no es causa de la rama:**
- Main también tiene muchos latidos «sin candidatos». Es una fragilidad de antes, que la prueba expone.
- El balbuceo de M6b solo es elegible en `calma` (`perseguir_metas.py:164-166`), y `calma` depende solo del hambre y del peligro (`ida/sistemas/motivacion.py:18-23`, `CALMA_HAMBRE` = 0,6).

### Crafter: hambre de 2 a 6

**Datos:** `scripts/traza_crafter.py`, episodios 11, 16, 22, 28, 39, 54 y 72 con la configuración de `evaluar_crafter` (semilla `Azar(31).derivar(ep)`), en la rama y en main. `datos/crafter_*.json`.

| Episodio | Main | Rama | Pruebas en la rama |
|---|---|---|---|
| 11 | zombi, 206 pasos | hambre, 487 | hierro, piedra, horno (1 cada una) |
| 16 | zombi, 284 | hambre, 346 | mesa, piedra |
| 22 | zombi, 227 | hambre, 661 | **planta ×19**, mesa, árbol |
| 28 | hambre, 638 | sed, 456 | piedra |
| 39 | hambre, 562 | hambre, 376 | árbol |
| 54 | zombi, 525 | hambre, 684 | **diamante ×18**, árbol, mesa, piedra |
| 72 | desgaste, 394 | hambre, 295 | mesa, carbón |

**Supervivencia más larga (11, 16, 22 y 54):** en main muere antes por zombi. La rama vive más y muere de hambre. Parte del aumento del hambre es esa supervivencia; no hay más muertes en total.

**Reintento sin fin (22 y 54), hipótesis (ii) confirmada en Crafter:** `scripts/juicio_crafter.py` (`datos/juicio_crafter_*.txt`) da:
- planta: 19 COMER con juicio `sin_efecto` y `sin_evidencia` = «saciado»;
- diamante: 17 COMER con la misma marca.

La cadena es esta:
1. «saciado» sale de `ida/core/actuar/actuador.py:65-66`: alguna constante nutritiva, la sed, está a 100.
2. Por eso el COMER no refuta (`proposiciones.py:495-499`).
3. Entonces `probada()` sigue en False y la prueba se repite.

Este es el caso de 3c-c: contar el intento, no solo la evidencia.

**Hipótesis (iii), confirmada:** todas las pruebas ocurren con agua y vaca creídas nutritivas por el manual (0,54–0,99).

**Sin causa establecida (39 y 72):** la rama muere antes de hambre con 1 o 2 pruebas. Las trayectorias divergen desde la primera prueba.

## 2b. La recuperación de MiniGrid sin R2

### Con los instrumentos de esta iteración (ventana 14) no hay recuperación sin R2

**Comando:** `scripts/traza_lab.py RAIZ SEMILLA 20 SALIDA --ablacion sin_r2 [--asistida]`, semillas 31 y 32, 20 vidas por condición. Datos en `datos/lab_sinr2_*.json`.

| Modo | D1-3, normal | D1-3, pausa corta | Vidas idénticas normal / pausa corta |
|---|---|---|---|
| Sin asistir, 31 | 0/60 | 0/60 | 20/20 |
| Sin asistir, 32 | 0/60 | 0/60 | 20/20 |
| Asistida, 31 | 1/60 | 1/60 | 19/20 |
| Asistida, 32 | 0/60 | 0/60 | 20/20 |

Sin R2 y con la ventana geométrica, la pausa no cambia nada: las vidas son idénticas.

La única respuesta en D (asistida, 31) es el balbuceo «metas: probar a usar caja (sin plan)» (`perseguir_metas · USAR`), con la misma vida y la misma respuesta en las dos pausas.

### El 0,078 de la iteración 1: un artefacto de la ventana de 4 pasos

La iteración 1 se midió con ventana = 4 (especificación de `fec89a4`). `--ventana 4` reproduce sus cadenas de respuesta vida a vida: por ejemplo, las vidas 4, 5, 6 y 11 de la semilla 31 coinciden con `final/extincion_ida_sin_r2_31.json.gz`.

Con 20 vidas (semilla 31; `datos/lab_v4_sinr2_31_20.json` y `datos/lab_v4_sinr2_asistida_31.json`):

| Modo | D1-3, normal | D1-3, pausa corta | Vidas idénticas |
|---|---|---|---|
| Sin asistir | 6/60 (5 `alimentarse · COMER`, 1 balbuceo USAR) | 1/60 (balbuceo USAR) | 11/20 |
| Asistida | 11/60 (`alimentarse · COMER`) | 1/60 | 7/20 |

**Lo que no es:**
- **No es la creencia.** Al empezar D, la confianza en «caja NUTRITIVO» es la misma en las dos pausas, vida a vida. Hay 6 vidas con ≥ 0,55 en cada condición sin asistir y 14 en cada una asistida. Sin R2, nada en ella depende del tiempo.
- **No es el hambre.** Está igualada al empezar D (soma 0,288 en las dos).
- **No es `RecordarComida`** (`ida/s2/reaccionar/estrategias/recordar_comida.py:43`, confianza ≥ 0,55). Sí guía buena parte de la pausa larga: 101 de 751 latidos con acción en los 40 pasos previos a D, frente a 0 en la pausa corta. Pero con la estrategia anulada por intervención (`--sin-recordar`) la diferencia sigue: 5/60 frente a 1/60 sin asistir y 11/60 frente a 1/60 asistida (`datos/lab_v4_sinr2_sinrecordar*_31.json`).

**Lo que es: el tiempo que tarda IdA en ver el comedero al abrirse la ventana.** Trazas por latido de 20 vidas por condición (`scripts/traza_lab_detalle.py`, `det_v4_*`):
- Alimentarse propone en la misma proporción de ventanas en las dos pausas: 17 y 16 de 60.
- Lo que cambia es la latencia, en pasos desde que se abre la ventana: en la pausa larga, 1 paso en 11 de 17 ventanas (3 pasos en 1); en la pausa corta, 1 paso en 6 de 16 (3 pasos en 10).
- Con 4 pasos de ventana, una latencia de 3 deja un paso para avanzar y ninguno para COMER.

**El ejemplo de la vida 5** (`detP_v4_5_*.json`):
- En la pausa corta, al abrirse D3, IdA está en [2,1], delante del comedero pero mirando al sur. Hacia ahí la llevó `seguir_en_movimiento` al cerrarse la ventana anterior, 4 pasos antes.
- Necesita tres pasos para girarse y verlo. Solo entonces Alimentarse propone.
- En la pausa larga, la misma ventana la encuentra en [2,2] mirando al norte: propone en el paso 1 y come en el 2.
- Al abrirse D1, IdA está en [2,1] mirando al sur en 6 de 20 vidas en la pausa corta y en ninguna en la pausa larga.

**Interpretación:**
- Con la pausa corta, D1 llega 4 pasos después del cierre de B12. IdA está todavía en la fase del ciclo intervalo-ventana de B: se ha apartado del comedero cuando desapareció.
- Tras 400 pasos sin ventanas, esa fase se pierde.
- No es memoria ni recuperación del aprendizaje. Es un acoplamiento de la trayectoria con el horario, que solo pesa cuando la ventana es más corta que el tiempo de girarse y llegar.
- La ventana geométrica (14) lo elimina: las vidas son idénticas en las dos pausas.

**Conclusión 2b:**
- La recuperación sin R2 de la iteración 1 (0,078 larga − corta en MiniGrid) sale de la ventana de 4 pasos y no de un Componente que «recupere».
- La asistida con la memoria que solo borraba (0,089) se midió en `1dee58f`, antes de R11 y R2, también con la ventana de 4. Ese código no se ha vuelto a ejecutar. Su equivalente aquí, la asistida sin R2 con la ventana de 4, da 11/60 frente a 1/60 por el mismo mecanismo, y con la ventana de 14 da 1/60 frente a 1/60.
- Con los instrumentos actuales, sin R2 la recuperación es 0.
- No cuenta como firma de R2 ni de ningún otro mecanismo.

## Hallazgo lateral (sin tocar)

`Alimentarse` en ACERCARSE alterna el rumbo en el sitio cuando la comida está en diagonal. Por ejemplo, la vida 5, paso 637, en [1,3]: rumbo 0, 3, 0, 3 en pasos sucesivos. Es una de las causas de las latencias largas. Queda anotado, sin diagnóstico ni cambio.

## Lo que esto pide a la etapa 3

| Regla | Lo que la motiva | Dónde está la causa |
|---|---|---|
| 3c-a, «agente» en bruto | bolas sin rasgo `agente` (12 choques) | `adaptador.py` de MiniGrid (rasgos); filtro en `alimentarse.py:115` |
| 3c-b, menos pruebas con fuente conocida | pruebas con la meta o el agua y la vaca creídas nutritivas (todas las de Dynamic con manual y de Crafter) | neofobia solo a la vista: `alimentarse.py:111-113` |
| 3c-c, contar el intento | planta ×19, diamante ×17 (`sin_evidencia` «saciado»); 887 sin rastro | `probada()` solo cuenta evidencia: `proposiciones.py:345-349` |

**Lo que no motiva una regla:**
- **La fragilidad «sin candidatos» de KeyCorridor** es de antes. 3c-b y 3c-a reducen la prueba que la destapa.
- **La regla 3c-a no cubre la pared en Dynamic** (32 de los 44 choques). La pared no se mueve. Lo que reduce esa prueba es 3c-b con manual; sin manual (11 choques), nada de lo encargado la evita. Se medirá en la etapa 4.
