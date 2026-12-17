# Fase 2, paso 0d: las decisiones por encuentro, a una tasa por latido. Diseño (iteración 2, aprobado)

> Encargo 20, 16/12/2026. Rama `conducta/tasa-por-latido`, desde `main` `d528a08`.
> - **Iteración 1** (`f16c70d`): la tasa continua con conservación de la propensión. Se paró en D6 y quedó descartada por la respuesta del director (apartado 11).
> - **Iteración 2** (este documento): «el no caduca» (renovación), con las decisiones del director del 16/12/2026.
> - **Aprobación (16/12/2026):** el director aprueba el diseño con cinco decisiones, escritas aquí antes de medir y marcadas **[APROBADO 16/12]**: la resolución de los conflictos de P2c, la liberación por plazo, P2a en el laboratorio, el olvido del laboratorio entero en P3 y P4 como comprobación de identidad.
> - Este documento no toca `ida/`.
> - **Ejecuciones:** la simulación a nivel de ensayo (`sim_ensayo.py`) y el inventario de encuentros con un trazador de solo lectura sobre el código de `main` (`traza_encuentros.py`, apartado 6.3).

## 0. Resumen

- **Modelo (D2):** al empezar un encuentro se sortea una vez, exactamente como en `main`. Un «no» dura τ latidos desde que se sorteó; si el encuentro sigue, se vuelve a sortear con la x de ese latido. Un «sí» compromete.
  - Con x constante: P(sin respuesta en un encuentro continuo de D latidos) = (1 − x)^⌈D/τ⌉.
- **Escala (D4):** τ = `Perfil.latidos_por_episodio` = 6. Es la cota superior de la unidad de experiencia y un compromiso declarado para conservar la identidad con `main`.
- **Identidad (D2.5):** en los encuentros de τ latidos o menos, el número y el orden de las extracciones de `ctx.azar` son los de `main`, y la conducta también. Se demuestra con el código.
  - **Una condición:** la liberación del «sí» por el Tribunal respeta el mismo plazo **[APROBADO 16/12, D2.3]**.
- **Puertas:** P2 se sustituye por P2a (el vacío de la elección no empeora), P2b (tests del mecanismo) y P2c (el beneficio, en el piloto de la cámara con el aparato de la respuesta demorada, antes de fusionar).
- **Motivo de esta parada (P2c):** la combinación de ramas para P2c tiene **conflictos fuera de los ficheros del aparato**: `.gitignore`, `docs/HOJA_DE_RUTA.md` y `herramientas/laboratorio_estadistica.py`.
  - Los tres son de adyacencia: los dos lados añaden en el mismo punto, sin tocar lo del otro.
  - Propongo resolverlos uniendo los dos lados (apartado 8). El director pidió parar y decirlo, y aquí está dicho.

## 1. D1. Alcance e inventario de código

No cambia respecto a la iteración 1, salvo lo que se marca.

### 1.1. Los tres sorteos

`Alimentarse._sorteo` (`ida/s1/reaccionar/estrategias/alimentarse.py:92-106`):
- hace una sola extracción de `ctx.azar.probabilidad(p)` (`ida/nucleo/azar.py:24`) cuando la clave no estaba en el latido anterior;
- mantiene la decisión mientras la clave se consulte en latidos consecutivos (`ctx.latido − previo[0] ≤ 1`, línea 101);
- con p ≥ 1 o p ≤ 0 no extrae nada ni actualiza el registro (líneas 95-98).

| Sorteo | Llamada | Clave | x | Entra |
|---|---|---|---|---|
| Hábito (3a, R11) | `_habito`, `alimentarse.py:108-115` | `("habito", clase)`, o `("habito", impulso, clase)` | `valor_accion(COMER, clase)` (`ida/nucleo/memoria/proposiciones.py:596-603`) | Sí: es el que anula los ensayos (DIAGNOSTICO, 1a) |
| Primer contacto (3c-b) | `_por_probar`, `alimentarse.py:224-225` | `("probar", o.id)` | `_prob_probar` (`alimentarse.py:141-149`) | Sí |
| Olvido (R10) | `_nueva`, `alimentarse.py:227-236` | `("olvidado", clase)`, o `("olvidado", impulso, clase)` | `1 − recuerdo_probada` (`proposiciones.py:567-574`) | Sí. Renovarlo da más ocasiones de volver a probar (decisión 6 del director) |

- **Las tres comparten el defecto:** un «no» al empezar el encuentro dura todo el encuentro.
- **No cambia cuánto se responde:** `valor_accion`, `probabilidad_de_probar`, su dependencia de la urgencia y `recuerdo_probada` se quedan como están. Este paso no es la regla 5b.

### 1.2. Quién llama a `_sorteo` o lee `_encuentros`

| Dónde | Efecto |
|---|---|
| `alimentarse.py:115`, `:225`, `:236` | El cambio |
| `_con_habito` (`:117-118`), `_comestible` (`:173-181`), `_habituales_a_la_vista` (`:312-315`), `elegible`, `paso` y `actuar` (`:252-373`) | Leen el resultado. Consultan varias veces en el mismo latido: la decisión es la misma en todas (D2.2) |
| `AlimentarseConPrudencia(Alimentarse)` (`ida/mundos/archivos/s1/reaccionar/estrategias/alimentarse_con_prudencia.py:10`, `nombre = "alimentarse"`, línea 20) | Hereda el cambio y el interruptor. Su `nombre` es el mismo, así que la liberación (D2.3) la reconoce como propia |
| `tests/test_ley_del_efecto.py:263-271` | **Aprobado (decisión 7):** se fija `TASA_POR_LATIDO = False` (el modo de `main`) y se añaden los tests de P2b |
| Rama `mundo/respuesta-demorada`: `traza_camara.py:44`, `traza_eleccion_camara.py:60`, `traza_laboratorio.py:57` | Leen `_encuentros[clave][0]` (latido) y `[1]` (decisión). La tupla gana dos campos al final (`t_sorteo`, `soltado`), así que esos índices siguen valiendo |
| `datos/evaluacion/fase1_bloque1/it2_etapa2/scripts/intervencion.py:6-7` | Histórico; no se edita |

## 2. D2. Modelo: el «no» caduca (renovación)

### 2.1. La regla

Para cada clave, en cada consulta:
1. Con x ≥ 1, «sí»; con x ≤ 0, «no». Sin extracción y sin tocar el registro, como hoy (`alimentarse.py:95-98`).
2. **Encuentro nuevo:** si la clave no se consultó en el latido anterior (o nunca), se extrae `ctx.azar.probabilidad(x)` y se guarda `(latido, decisión, t_sorteo = latido, soltado = False)`. Es exactamente `main` (`alimentarse.py:99-105`).
3. **Mismo encuentro** (`ctx.latido − previo[0] ≤ 1`, la línea 101 de hoy): se conserva la decisión, salvo que:
   - sea «no» y `ctx.latido − t_sorteo ≥ τ`: **el no caduca** y se extrae de nuevo con la x de este latido (`t_sorteo = latido`);
   - sea un «sí» soltado (2.3) y `ctx.latido − t_sorteo ≥ τ`: se extrae de nuevo igual.
4. **En el mismo latido:** la primera consulta que renueva pone `t_sorteo = latido`, así que las siguientes ven `ctx.latido − t_sorteo = 0` y no extraen. Hay como mucho una extracción por clave y latido.

**La renovación solo actúa dentro de un encuentro continuo.** Si la clave deja de consultarse un latido, el encuentro termina como en `main` (línea 101). Su reaparición sortea de nuevo (paso 2) sin heredar el plazo del «no».

### 2.2. El «sí» compromete; no hay vaivén en la decisión

- Un «sí» no caduca: se mantiene hasta consumar, hasta perder la cosa de vista o hasta que el Tribunal ejecute otra estrategia (2.3).
- **Consumar:** al comer, la cosa se retira (en la cámara), o pasa a creerse comestible y el hábito deja de consultarse (`alimentarse.py:118`: el hábito solo se consulta si `comestible(o)` es falso). El encuentro termina por el paso 2.
- **Perder la cosa de vista:** la clave deja de consultarse.

### 2.3. Liberación por el Tribunal **[APROBADO 16/12]**

- **La comprobación.** En cada latido del encuentro posterior al sorteo (`ctx.latido > t_sorteo`), se mira la `Accion` ejecutada en el latido anterior, `ctx.onda.ei("Accion")`, el mismo dato que usan `Estrategia.reactiva` (`ida/sistemas/estrategia.py:63-65`) y el Tribunal (`ida/core/actuar/tribunal.py:94-99`).
- **Cuándo se suelta.** Si su `origen.estrategia` no está vacío y no es una pieza de esta estrategia, el «sí» queda **soltado**. Las piezas propias tienen el id `"{sistema}:alimentarse:{impulso}"` (`ida/nucleo/estrategia.py:216`). Un ESPERAR «sin candidatos» tiene el origen vacío y no suelta nada.
- **[APROBADO 16/12] Un «sí» soltado se vuelve a sortear cuando se cumple su plazo de τ latidos, no en el latido siguiente.** El motivo es conservar la identidad con `main` en los encuentros cortos (2.5). Se vuelve a sortear (`t_sorteo + τ`), o enseguida si el plazo ya se cumplió. Es decir:
  - en un encuentro largo, al volver tras huir, se empieza de nuevo, como pide la decisión 2;
  - en los primeros τ latidos no se vuelve a sortear.
- **Por qué no la versión literal** (sortear en el latido siguiente a la liberación): esa versión rompería la identidad con `main` en los encuentros cortos en los que el Tribunal ejecuta otra estrategia mientras el «sí» sigue en pie. En `main`, ese «sí» se mantiene todo el encuentro.
- **El inventario (6.3, columna `si_soltado_corto`)** dice cuántas veces pasaría eso en cada medición, para que el autor vea qué cuesta la versión literal.

### 2.4. El compromiso es interno de la estrategia

- **Lo único que cambia** es el booleano que devuelven `_habito`, `_por_probar` (la lista) y `_nueva`. Esos valores entran solo en `comestible` y en las ramas de `Alimentarse` (`alimentarse.py:117-118`, `:216-225`, `:252-373`).
- **No cambian las propuestas.** Las fórmulas de arousal y confianza de cada `Propuesta` siguen igual: `alimentarse.py:250`, `:287`, `:299`, `:303`, `:308`, `:349`, `:357`, `:361`, `:367`, `:373`.
- **El Tribunal no lee el compromiso.** La puntuación es `arousal·estrés + confianza·(1 − estrés)` (`tribunal.py:50`), más la experiencia y el plus de continuidad, que depende del agotamiento y del progreso de la pieza `Estrategia` (`tribunal.py:53-54`). El empate lo decide el azar (`tribunal.py:59-60`).
- **No cambian la competición entre estrategias ni el agotamiento:**
  - la histéresis por puntuación (`ida/sistemas/estrategia.py:118-135`, `:142-160`);
  - el cierre por agotamiento (`ida/sistemas/estrategia.py:93-97`; `ida/nucleo/estrategia.py:236-246`).
- **No cambia la seguridad:**
  - el reflejo se activa sin consultar a `Alimentarse` (`ida/sistemas/estrategia.py:104-115`);
  - con estrés, el Tribunal pesa el arousal (`tribunal.py:50`), y el compromiso no añade candidatos ni arousal.

### 2.5. Demostración: en los encuentros de τ latidos o menos, todo es idéntico a `main`

El `_sorteo` previsto (la implementación sigue este esquema; el interruptor, en D5):

```python
def _sorteo(self, ctx, clave, p):
    if p >= 1.0:
        return True                                   # = main, 95-96
    if p <= 0.0:
        return False                                  # = main, 97-98
    encuentros = self.__dict__.setdefault("_encuentros", {})
    previo = encuentros.get(clave)
    if previo is not None and ctx.latido - previo[0] <= 1:          # = main, 101: el mismo encuentro
        _, decision, t_sorteo, soltado = previo
        if self.TASA_POR_LATIDO:
            soltado = soltado or (decision and ctx.latido > t_sorteo and self._otra_estrategia(ctx))
            if (not decision or soltado) and ctx.latido - t_sorteo >= ctx.perfil.latidos_por_episodio:
                decision, t_sorteo, soltado = ctx.azar.probabilidad(p), ctx.latido, False
    else:
        decision, t_sorteo, soltado = ctx.azar.probabilidad(p), ctx.latido, False   # = main, 104
    encuentros[clave] = (ctx.latido, decision, t_sorteo, soltado)
    return decision
```

**Afirmación.** Sea un encuentro de una clave el tramo máximo de latidos t0, …, t0 + D − 1 en los que se consulta la clave con 0 < x < 1 en cada latido. Si D ≤ τ, el `_sorteo` previsto devuelve en cada consulta lo mismo que el de `main` y hace las mismas extracciones de `ctx.azar`, en el mismo orden.

**Prueba**, para dos ejecuciones con la misma historia hasta la primera consulta del encuentro:
1. **En t0**, el registro no existe o tiene `ctx.latido − previo[0] ≥ 2`: las dos versiones entran en la rama del sorteo y llaman a `ctx.azar.probabilidad(x)` con la misma x, en el mismo punto de la secuencia del azar. La decisión es la misma, y `t_sorteo = t0`.
2. **En t0 < t ≤ t0 + D − 1:**
   - el registro se actualiza en cada consulta, así que `ctx.latido − previo[0] ≤ 1` y las dos versiones están en la rama del mismo encuentro;
   - `main` devuelve `previo[1]` sin extraer;
   - la rama solo extrae si `ctx.latido − t_sorteo ≥ τ`. Como `t_sorteo = t0` (no hubo renovación antes), eso pide t ≥ t0 + τ > t0 + D − 1. No pasa nunca;
   - el «soltado» solo influye en esa misma condición, así que tampoco cambia nada.
3. **Las lecturas nuevas no tienen efectos:**
   - `ctx.perfil.latidos_por_episodio` es un campo de un dataclass;
   - `ctx.onda.ei("Accion")` devuelve un diccionario (`ida/nucleo/onda.py:425-426`).
4. **Las consultas con x ≥ 1 o x ≤ 0** salen por las mismas líneas en las dos versiones, sin tocar el registro.
5. **Inducción** sobre las consultas de la vida, en orden:
   - si todos los encuentros de todas las claves hasta un latido duran τ o menos, la secuencia de extracciones y todas las decisiones son las de `main`;
   - por tanto, la Onda de cada latido y la `Accion` elegida también lo son (los demás Componentes no cambian).
   - La identidad se rompe, como muy pronto, en el latido t0 + τ del primer encuentro que llega a durar más de τ.

**Corolario (P1).** Con `TASA_POR_LATIDO = False` no se entra nunca en el bloque de renovación: el camino es el de `main` en todos los encuentros, también en los largos.

**Comprobado en la simulación:** `sim_ensayo.py` da `identicos_a_main_si_D_le_tau: true`, con la misma P(sin respuesta) y 1 extracción por encuentro para D = 4 y D = 6 con τ = 6, y para D = 4, 6 y 7 con τ = 8.

**Lo que la prueba no cubre (se verifica al implementar, con P1 y P2b):** que la implementación sea la del esquema. La identidad práctica en cada medición la da el inventario (6.3).

## 3. D3. La clave (aprobada, decisión 11)

- **La de `main` en cada sorteo:** la clase en el hábito y en el olvido, el objeto al probar. Es lo que permite la identidad de 2.5.
- **Hábito y olvido, por clase.** Con k objetos iguales a la vista, la tasa total no se multiplica: una sola decisión por clase, como hoy.
- **Probar, por objeto.** Con k objetos nuevos iguales, se sortea cada uno, como hoy: P(algún «sí» en el primer sorteo) = 1 − (1 − p)^k. Cada «no» caduca por su cuenta. En cuanto se prueba uno, los demás de la clase dejan de ser nuevos, porque `probada` es por clase (`proposiciones.py:576-594`).

## 4. D4. La escala: τ = `Perfil.latidos_por_episodio` = 6

- **Dónde está:** `ida/nucleo/mundo.py:299`. Se lee de `ctx.perfil`, así que no hay parámetro nuevo. Ningún mundo lo cambia (`git grep`); el aparato de la respuesta demorada tampoco (`git grep` en `origin/mundo/respuesta-demorada`, 16/12/2026).
- **Qué es, dicho con honestidad:** el episodio se cierra al llegar a 6 latidos, o antes si hay calma, si se duerme o si se muere (`ida/core/latido.py:449-450`). Así que **6 es la cota superior** de la unidad de experiencia del organismo, **no su duración exacta**.
- **Lo más fiel a esa biología** sería renovar al cerrarse cada episodio. Pero eso rompería la identidad con `main` en los encuentros cortos cuando un episodio se cierra antes de 6 latidos.
- **Por eso se elige un τ fijo** igual a la cota, para conservar la identidad de 2.5. **Es un compromiso declarado:** se cambia fidelidad al episodio por identidad con `main` en todo encuentro de 6 latidos o menos.
- **Sensibilidad (solo información, decisión 5):** τ = 8 = `Perfil.corto_plazo` (`ida/nucleo/mundo.py:300`).
- **Fundamento de que la propensión se reparta en el tiempo:** Herrnstein, R. J. (1970), «On the law of effect», *JEAB*, 13(2), 243–266, doi:10.1901/jeab.1970.13-243 (volumen, número y páginas comprobados en PubMed Central y CiNii, 16/12/2026). Su ley habla de tasa de respuesta frente a tasa de refuerzo; aquí se toma solo la idea cualitativa: la propensión a responder se reparte en el tiempo en lugar de decidirse una vez. La forma concreta (un «no» caduca a los τ latidos) no sale de su ecuación.

## 5. D5. Ablación

- **El interruptor:** `Alimentarse.TASA_POR_LATIDO`, de clase, **encendido por defecto en la rama** (decisión 8).
- **Apagado:** no se entra en el bloque de renovación ni se lee el `Perfil` o la `Onda`, y la conducta es la de `main` (corolario de 2.5; P1).
- **Rasgo del arquetipo que lo modula:** ninguno.
- **D18:** 0 Componentes, 0 estrategias, 0 piezas y 0 parámetros nuevos (τ es un campo que ya existe). Se añade 1 interruptor de clase.
- **El framework base:** se toca `ida/s1/` (`alimentarse.py`), con el permiso del encargo y en un commit propio.

## 6. D6. Consecuencias previstas

### 6.1. Conversión de las ventanas a latidos (sin cambios respecto a la iteración 1)

- **Cámara: 1 paso = 1 latido.**
  - Cada latido observa (`ida/core/latido.py:106`), y un latido sin acto gasta un paso (`ida/mundos/camara/adaptador.py:117-119`).
  - Cada Actuación es una primitiva (`ida/mundos/camara/cuerpo.py:29`, `:37-43`), y cada primitiva avanza un paso (`ida/mundos/camara/entorno.py:288-298`).
  - Así, la ventana de la elección son 4 latidos, y la muestra de la respuesta demorada, 48.
- **Laboratorio de MiniGrid:** una Actuación son los giros más el acto, y en el modo cambiante solo los giros (`ida/cuerpos/cuadricula/motor.py:150-161`). Una ventana de 16 pasos son entre 8 y 16 latidos.

### 6.2. Simulación a nivel de ensayo (`sim_ensayo.py`; cerrada y Monte Carlo, 200 000 encuentros, semilla 31; coinciden en ±0,003)

**P(sin respuesta)** en un encuentro continuo de D latidos con x constante. τ = 6 es la escala fijada; τ = 8, solo información.

| D | x | `main` | τ = 6 | τ = 8 |
|---|---|---|---|---|
| 4 (elección, cámara) | 0,35 · 0,50 · 0,75 | 0,650 · 0,500 · 0,250 | **idéntico** | idéntico |
| 6 | 0,35 · 0,50 · 0,75 | 0,650 · 0,500 · 0,250 | **idéntico** | idéntico |
| 7 | 0,35 · 0,50 · 0,75 | 0,650 · 0,500 · 0,250 | 0,423 · 0,250 · 0,063 | idéntico |
| 12 | 0,35 · 0,50 · 0,75 | 0,650 · 0,500 · 0,250 | 0,423 · 0,250 · 0,063 | 0,423 · 0,250 · 0,063 |
| 48 (respuesta demorada, cámara) | 0,35 · 0,50 · 0,75 | 0,650 · 0,500 · 0,250 | **0,032 · 0,004 · 0,000** | 0,075 · 0,016 · 0,000 |

**Latencia esperada si responde** (latidos desde el inicio del encuentro; en `main`, 0) **y extracciones esperadas por encuentro** (en `main`, 1), con τ = 6:

| D | x = 0,35 | x = 0,50 | x = 0,75 |
|---|---|---|---|
| ≤ 6 | 0 · 1 | 0 · 1 | 0 · 1 |
| 7 y 12 | 2,36 · 1,65 | 2,00 · 1,50 | 1,20 · 1,25 |
| 48 | 9,56 · 2,77 | 5,81 · 1,99 | 2,00 · 1,33 |

### 6.3. Inventario de los encuentros largos, por prueba y por sorteo

**Método:**
- `traza_encuentros.py` sobre el código de `main` (esta rama no cambia `ida/`), con las órdenes de medición de siempre. El lote está en ``inventario/ordenes.txt` y `inventario/lanzar.sh`; trazas en `inventario/trazas/`.
- Plazo lógico 40, 3 procesos y **0 latidos cortados en las 33 órdenes**, todas con código de salida 0.
- **La traza no cambia la vida:** la elección de la cámara, `ida`, semilla 31, sale **IDÉNTICA** a `rama2/lab_camara_elec_ida_31.json.gz` en las 4 condiciones (`compara_identico.py` del 0c).
- **Vidas:**
  - cámara, todas (60 por condición);
  - laboratorio de MiniGrid, 5 por semilla y condición (10; las 60 cuestan 17–58 min de CPU por prueba);
  - las 15 tareas de MiniGrid, con y sin manual, 10 episodios con la semilla 31;
  - DoorKey-5x5 sin manual, 50 episodios con la semilla 31;
  - Crafter, semilla 31, 1000 pasos (4 vidas).
- **Resumen:** `analiza_encuentros.py` → `inventario.json`. «Largos» son los encuentros de D > τ. «Sí soltado corto» son los encuentros con «sí», D ≤ τ, y otra estrategia ejecutada con la clave aún a la vista: los que la liberación literal rompería (2.3).

| Medición | Sorteo | Encuentros | D máx. | Largos (τ = 6) | De ellos con «no» | Sí soltado corto | Largos (τ = 8) |
|---|---|---|---|---|---|---|---|
| Cámara, elección, `ida` (31 · 32) | hábito | 1730 · 1763 | 4 | 0 | 0 | 0 | 0 |
| | olvido | 1125 · 1116 | 4 | 0 | 0 | 0 | 0 |
| Cámara, elección, `sin_r2` | hábito | 1730 · 1757 | 4 | 0 | 0 | 2 · 4 | 0 |
| | olvido | 608 · 568 | 4 | 0 | 0 | 0 | 0 |
| Cámara, elección, `sin_r11` | — (ninguna consulta con 0 < x < 1) | | | | | | |
| Cámara, extinción clásica, `ida` | hábito · olvido | 3038 · 1910 | 4 | 0 | 0 | 0 | 0 |
| Cámara, olvido (R10) | hábito | 945 · 1014 | 4 | 0 | 0 | 0 | 0 |
| | olvido | 390 · 474 | 4 | 0 | 0 | 6 · 2 | 0 |
| Cámara, apetito específico | hábito · olvido · probar | 473 · 193 · 32 | 4 | 0 | 0 | 0 · 6 · 3 | 0 |
| Cámara, instinto | hábito · olvido · probar | 409 · 179 · 125 | 4 · 4 · **6** | 0 | 0 | 0 | 0 |
| **Laboratorio, elección, `ida`** | **hábito** | 636 · 581 | **7** | **7 · 7** | 7 · 7 | 5 · 2 | 0 |
| | olvido · probar | 353 · 7 | 4 · 1 | 0 | 0 | 12 · 0 | 0 |
| **Laboratorio, elección, `sin_r2`** | **hábito** | 701 · 743 | **7 · 8** | **5 · 4** | 5 · 4 | 15 · 16 | 0 |
| | olvido · probar | 151 · 7 | 3 · 1 | 0 | 0 | 5 · 0 | 0 |
| Laboratorio, elección, `sin_r11` | — | | | | | | |
| **Laboratorio, extinción clásica, `ida`** | **hábito** | 506 · 487 | **8** | **13 · 11** | 13 · 11 | 10 · 1 | 0 |
| | olvido | 198 · 203 | 3 | 0 | 0 | 11 · 2 | 0 |
| Laboratorio, olvido (R10) | hábito | 110 · 92 | **6** | 0 | 0 | 3 · 1 | 0 |
| | olvido | 38 · 43 | 2 | 0 | 0 | 0 · 1 | 0 |
| Laboratorio, instinto | — | | | | | | |
| MiniGrid, 15 tareas con manual (31) | probar | 78 | 2 | 0 | 0 | 8 | 0 |
| MiniGrid, 15 tareas sin manual (31) | — | | | | | | |
| DoorKey-5x5 sin manual (31, 50 episodios) | — | | | | | | |
| **Crafter (31, 1000 pasos)** | **probar** | 321 | **7** | **2** | 1 | 12 | 0 |

**Lectura:**
- **Cámara: ninguna prueba de la fase 1 tiene encuentros largos.** D máximo de 4 (la ventana) y de 6 en el probar del instinto, que es igual a τ. Por 2.5, con la liberación por plazo, la cámara entera es idéntica a `main`.
  - El vacío de la elección (P2a) se cumple por identidad.
  - El beneficio solo puede verse donde los encuentros son largos: la respuesta demorada (P2c).
- **Laboratorio de MiniGrid: hay encuentros largos de hábito** (D de 7 a 8, todos con «no») en la elección (`ida` y `sin_r2`) y en la extinción clásica. En el olvido, D máximo de 6 = τ en 10 vidas: ninguno largo, pero en el límite. En el instinto y con `sin_r11`, ninguna consulta.
- **Otras mediciones:**
  - DoorKey-5x5 sin manual no hace ninguna consulta con 0 < x < 1: P4 será idéntico a `main` por construcción (y lo es su éxito en este lote: 27/50, como en `rama2`);
  - las 15 tareas de MiniGrid, sin encuentros largos;
  - Crafter, 2 encuentros largos de probar en 4 vidas.
- **Liberación literal (2.3):** habría roto la identidad en encuentros cortos de la cámara (elección `sin_r2`, olvido, apetito), del laboratorio, de MiniGrid con manual y de Crafter. Con la liberación por plazo, no.
- **τ = 8 (información):** ningún encuentro largo en ninguna medición del inventario.

### 6.4. Qué mediciones pueden dejar de ser idénticas a `main`

Con la liberación por plazo, solo las que tienen encuentros de más de τ latidos (2.5):
- en el laboratorio de MiniGrid, la elección (`ida` y `sin_r2`) y la extinción clásica, por el hábito; el olvido, posiblemente (D máximo = τ en la muestra);
- Crafter, por el primer contacto.

Todo lo demás del inventario es idéntico por construcción: la cámara entera, el laboratorio con `sin_r11`, el instinto del laboratorio, las 15 tareas de MiniGrid y DoorKey-5x5 sin manual.

**No medido:** las vidas del laboratorio fuera de las 10 de la muestra. Lo cubren P3 y sus comprobaciones de identidad.

## 7. Las puertas (fijadas antes de medir; nada se cambia después)

**P1.** Con el interruptor apagado: `EQUIVALENCIA: OK` (idéntico a `main`).

**P2a. El vacío de la elección no empeora frente a `main`.**
- **Si en la elección ningún encuentro continuo pasa de τ latidos** (lo demuestra el trazador de solo lectura en 6.3), la puerta se cumple por identidad (2.5).
- **Si alguno pasa:** se mide con 60 vidas (semillas 31 y 32). Puerta: vacío de la rama ≤ vacío de `main` + 5 pp.
- **Aplicado:**
  - **Cámara: se cumple por identidad.** En 6.3, D máximo es 4 en 60 vidas por condición. La identidad se confirma además en la medición de P3 (la elección de la cámara, idéntica a `rama2`).
  - **Laboratorio de MiniGrid [APROBADO 16/12]:** hay encuentros largos de hábito (6.3), así que se mide. **Puerta: vacío de la rama ≤ vacío de `main` + 5 pp.**
    - Muestra: las mismas 60 vidas de la elección del laboratorio de P3, condición «normal», sin vidas extra. Rama y `main` en la misma ejecución.
    - Trazador de solo lectura `traza_p2a.py`. Envuelve `laboratorio.vida_ida` para añadir un `al_latir` que lee la ventana abierta y la confianza del activo, y `_sorteo`, que lee las decisiones del hábito sin cambiarlas.
    - **Definición en la traza** (la del 0b, generalizada):
      - el universo son las ventanas de la fase A con al menos una comida previa del activo y una confianza del activo < 0,5 en su primer latido con algún objeto de la elección a la vista;
      - **vacío** es la proporción de esas ventanas en las que el hábito del activo se consultó y no dio «sí» en ningún latido. En el 0b, un sorteo sin consulta en el primer latido no contaba como «no»; aquí tampoco.
- **Definición del vacío** (`analiza_eleccion_camara.py` del 0b), condición «normal», fase A:
  - **universo:** las ventanas con al menos una comida previa del activo y una confianza de NUTRITIVO del activo < 0,5 en su primer latido;
  - **vacío:** la proporción en la que, en ningún latido de la ventana, la decisión del hábito sobre la clase del activo es «sí». En `main`, 84/201 en la cámara.

**P2b. Tests del mecanismo** (con `pytest`, nunca a la vez que las mediciones). Todos con un `ctx` mínimo y `Azar` con semilla:
1. el «no» se vuelve a sortear a los τ latidos, y no antes;
2. un reencuentro tras un hueco sortea como en `main`, sin heredar el plazo;
3. el «sí» persiste hasta consumar o hasta perder la cosa de vista;
4. si el Tribunal ejecuta otra estrategia, el compromiso se suelta y el «sí» se vuelve a sortear al cumplirse su plazo de τ latidos, no en el latido siguiente (2.3, aprobado);
5. con el interruptor apagado, el sorteo es el de `main`: misma secuencia de decisiones y de extracciones que el código de `main`, en una secuencia de consultas con huecos;
6. identidad en los encuentros de τ latidos o menos: con el interruptor encendido y apagado, misma secuencia de decisiones y de extracciones;
7. una sola extracción por clave y latido aunque se consulte varias veces.

**P2c. El beneficio, ANTES de fusionar.** La puerta y su previsión quedan escritas aquí antes de medir.
- **Dónde:**
  - en `F:\code\tmp\fase2_paso0d\p2c\`, dos worktrees de medición aparte, sin commit ni push: la rama (con la implementación) + `origin/mundo/respuesta-demorada`, y `main` + `origin/mundo/respuesta-demorada`, como contraste en la misma ejecución;
  - resolución de los conflictos, plan del apartado 8 **[APROBADO 16/12]**. Solo en el worktree de medición, sin commit ni push. El parche de la resolución se guarda en `datos/evaluacion/fase2_paso0d/`.
  - Al terminar, `git worktree remove` sin `--force`. Si no se deja borrar, se informa.
- **Qué:** solo el piloto de los ensayos previos, con las reglas del 0b:
  - `herramientas/laboratorio_rd.py ejecutar --mundo camara --agente ida --semilla {31,32} --vidas 30 --plazo-logico 40 --piloto 20`, y `laboratorio_rd.py piloto --datos <carpeta>`;
  - la alimentación en 20 y τ = 6 congelado (el aparato no cambia `latidos_por_episodio`).
- **Cómo se cuenta «anulado sin candidatos»:** con el trazador de solo lectura del 0b, `datos/evaluacion/fase2_paso0b/diagnostico/traza_camara.py 20 {31,32} 30`, comprobando que sus vidas son las del piloto (120/120 en el 0b). Un previo cuenta si está anulado y todos los latidos de su muestra son «sin candidatos».
- **Puerta:** previos de la cámara anulados sin candidatos **≤ 5 %** en la rama (≤ 24 de 480).
- **Previsión:** 0,4 % con v = 0,5; 3,2 % si v bajara a 0,35 (6.2, D = 48). `main` con alimentación 20 dio 15,4 % (74/480) antes del 0c. Se informa la cifra de `main` de esta ejecución.
- **Solo información:** el resto del piloto (p90, laboratorio de MiniGrid con `--mundo minigrid`), sin juzgarlo.
- **Si no se cumple:** el 0d no se fusiona y se diagnostica, sin tocar τ.

**P3. Regresión de la fase 1.**
- **Pruebas que entran:** sin excepción, todas las que tienen encuentros de más de τ latidos según el inventario (6.3), incluido el efecto de renovar el olvido.
- **Puerta:** mismos veredictos que `main`; cada firma que en `main` da «aparece» conserva al menos el 50 % de su magnitud; 60 vidas por celda.
- **Fuera de la puerta:** la ventaja del instinto de la cámara (F1-12) solo se informa.
- **Línea base de `main`:** los datos de `datos/evaluacion/fase2_paso0c/iteracion2/rama2/`, de código de conducta igual a `main` (`ce92040`, fusionado en `20c329f`).
  - **[APROBADO 16/12] En las cuatro pruebas del laboratorio que entran, `main` se mide en la misma ejecución**, en un worktree de `origin/main` (`F:\code\tmp\fase2_paso0d\wt_main`, sin commits). `rama2/` queda como referencia histórica.
- **Las pruebas sin encuentros largos en el inventario no entran**, pero se comprueba su identidad: 10 vidas, las mismas semillas de desarrollo, `main` frente a la rama, trayectorias idénticas (`compara_identico.py` del 0c). Es la regla de la decisión 6 aplicada a todas.

**Lo que entra, según 6.3** (60 vidas por celda, semillas 31 y 32):

| Prueba | Agentes | Por qué | Línea base de `main` |
|---|---|---|---|
| Laboratorio, extinción con elección (adquisición, extinción, recuperación) | `ida`, `sin_r2` | Encuentros largos de hábito | En la misma ejecución |
| Laboratorio, extinción clásica | `ida` | Encuentros largos de hábito | En la misma ejecución (no está en `rama2/`) |
| Laboratorio, olvido (R10) | `ida` | **[APROBADO 16/12] Entra entero.** En 10 vidas, D máximo = 6 = τ, en el límite | En la misma ejecución |

**Identidad, 10 vidas** (lives 1–5 de 31 y de 32, rama frente a `main` medidos en la misma ejecución):
- cámara: elección (`ida`, `sin_r11`, `sin_r2`), extinción clásica, olvido, apetito específico e instinto (con los legados de `rama2/`);
- laboratorio: elección `sin_r11` e instinto (con los legados de `rama2/`).
- Cualquier diferencia para el paso y se diagnostica.

**P4. DoorKey-5x5 sin manual: comprobación de identidad [APROBADO 16/12; sustituye a la P4 de 65–66].**
- **Motivo:** en el inventario (6.3), DoorKey-5x5 sin manual no hace ninguna consulta con 0 < x < 1.
- **Medida:** semilla de desarrollo 31, 200 episodios, `main` frente a la rama, plazo lógico 40. `compara_identico.py` del 0c: trayectorias y resultados idénticos episodio a episodio.
- **Si es idéntico:** P4 se cumple (idéntico implica no inferior) y la pareja 65–66 queda sin gastar.
- **Si aparece una sola diferencia:** se PARA y se informa. Entonces se aplica la P4 original (65–66, −5 pp, 1400 episodios por semilla, potencia `(1,96 + 1,75)² · d / 0,05²` con d = 2p(1 − p) y p = 0,54), con aprobación.

**P5. Control de humo.**
- **MiniGrid**, semilla 31 (PUERTAS 8.4): las 15 tareas, con y sin manual, 50 episodios; ninguna INFERIOR. Línea base: `rama2/mg_n{1,2,3}_{con,sin}_31.json.gz`.
- **Crafter: el control de humo estándar de PUERTAS_CONDUCTA 8.4** [corregido el 17/12/2026]: `evaluar_crafter.py --pasos 20000 --semilla 31 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`, rama y `main` en la misma ejecución. El paso se para si la Score de la rama baja del 80 % de la de `main`, o si desaparece un logro que `main` consigue en 3 episodios o más. Si queda cerca del límite, se confirma con la semilla 32 sin cambiar nada.
  - **Nota:** el encargo lo había rebajado por error a «3 vidas (unos 1000 pasos): sin errores», que es lo que decía aquí antes. El error es del encargo y lo corrigió el director el 17/12/2026, antes de fusionar. La corrida de 1000 pasos queda como información.

**En todas las mediciones:**
- plazo lógico 40, 0 latidos cortados en todo el lote y 3 procesos como máximo;
- datos en `F:\code\tmp\fase2_paso0d\` y copiados al final;
- pytest nunca a la vez;
- para cancelar, primero el lanzador.

Se para en el primer fallo, en el orden de trabajo del director (16/12): P2b (con pytest, ruff y mypy), P1, P3 y P2a, las identidades (P4 incluida), P5 y P2c.

## 8. Plan de P2c: los ficheros del aparato y la combinación de ramas (comprobado sin medir)

**Ficheros del aparato:** lo que `origin/mundo/respuesta-demorada` cambia desde su base con `main` (`db8e8d1`), sin contar `datos/`:
- **nuevos:**
  - `ida/mundos/respuesta_demorada.py`;
  - `ida/mundos/camara/respuesta_demorada.py` y `ida/mundos/camara/pruebas/respuesta_demorada.json`;
  - `ida/mundos/minigrid/laboratorio/respuesta_demorada.py` y `ida/mundos/minigrid/laboratorio/pruebas/respuesta_demorada.json`;
  - `herramientas/laboratorio_rd.py` y `herramientas/laboratorio_sinteticos_rd.py`;
  - `tests/test_respuesta_demorada.py`;
- **modificados:**
  - `ida/mundos/camara/adaptador.py` y `ida/mundos/camara/cuerpo.py`;
  - `ida/mundos/minigrid/laboratorio/adaptador.py` y `ida/mundos/minigrid/laboratorio/entornos.py`;
  - `herramientas/laboratorio.py` y `herramientas/laboratorio_estadistica.py`;
  - `docs/HOJA_DE_RUTA.md` y `.gitignore`.
- **Ninguno está en los paquetes base**, y ninguno es `alimentarse.py` ni `tests/test_ley_del_efecto.py`, que son los que tocará la implementación.

**Combinación, comprobada con `git merge-tree --write-tree`** (sin worktree, 16/12/2026). La rama (`2c14619` + este diseño) + el aparato, y `main` (`d528a08`) + el aparato:

| Fichero | Conflicto | Naturaleza | Resolución propuesta |
|---|---|---|---|
| `.gitignore` | Sí, en los dos casos | La rama añade `!datos/evaluacion/fase2_paso0c/` y `fase2_paso0d/` donde el aparato no añade nada | Los dos lados (no afecta a la ejecución) |
| `docs/HOJA_DE_RUTA.md` (línea de semillas de la fase 2) | Sí, en los dos casos | Las dos ramas reescriben la misma línea | Cualquiera de los dos lados (no afecta a la ejecución) |
| `herramientas/laboratorio_estadistica.py` | Sí, en los dos casos | Las dos ramas solo añaden al final de `firmas_extincion_eleccion` (un único bloque `@@ -733,3` en cada diff desde la base): `main` añade las funciones del ahorro S y de F1-14; el aparato, las `rd_*`, `_media`, `_cmp_rd`, `_tasa_celdas` y las constantes `RD_*`. Ningún nombre en común | Unir los dos bloques, sin cambiar ninguna línea |
| `herramientas/laboratorio.py`, `ida/mundos/minigrid/laboratorio/entornos.py` | No (combinación automática) | Cambiados por las dos ramas | Ninguna |

- **Los tres conflictos están fuera de los ficheros propios del aparato**, así que, por la regla del director, **se para y se dice**. Todos son de adyacencia y se resuelven sin cambiar ninguna línea de ninguno de los dos lados.
- **[APROBADO 16/12] El procedimiento de P2c:**
  1. `git worktree add --detach` de cada base;
  2. `git merge --no-commit --no-ff origin/mundo/respuesta-demorada`;
  3. la resolución de la tabla, guardando la resolución en un parche junto a los datos;
  4. `pytest tests/test_respuesta_demorada.py tests/test_ley_del_efecto.py -q` en cada worktree, antes de medir y no a la vez;
  5. el piloto y la traza;
  6. `git worktree remove`.
- **Se repite la comprobación de la combinación tras implementar.** Si aparece algún conflicto nuevo (por ejemplo, en `alimentarse.py`), se para.

## 9. Tiempo estimado (reloj, 3 procesos como máximo, plazo lógico 40)

Con los `t_segundos` por vida de las mismas órdenes en `main` (`suma_tiempos.py` sobre `rama2/` y `main/` del 0c) y con lo medido en el inventario (6.3). Actualizado con las decisiones del 16/12.

| Puerta | Qué | CPU |
|---|---|---|
| P1 | `equivalencia.py` con el interruptor apagado y, como información, encendido (sola) | 8 min |
| P2b | `pytest` completo (solo) | ≈ 5 min |
| P3 y P2a | Laboratorio, elección `ida` y `sin_r2`, rama y `main` | 68 min |
| P3 | Laboratorio, extinción clásica, rama y `main` | 28 min |
| P3 | Laboratorio, olvido, rama y `main` | 116 min |
| P3 | Identidad, 10 vidas (cámara y laboratorio, rama y `main`) | 16 min |
| P4 | Identidad, DoorKey-5x5 sin manual, 200 episodios × 2 | 2 min |
| P5 | MiniGrid 31 (15 tareas con y sin manual, 50 episodios) y Crafter 31 (rama y `main`, para la información) | 13 min |
| P2c | 2 worktrees: combinación, `pytest tests/test_respuesta_demorada.py` (solo), piloto de la cámara y del laboratorio y traza de la cámara | ≈ 15 min (más ≈ 4 min de pytest) |
| **Total** | | **≈ 275 min de CPU** |

- **Reloj con 3 procesos:** unos 260 / 3 ≈ 87 min de las partes en paralelo, más unos 17 min de las que van solas. **≈ 1 h 45 min**, por debajo de las 2 h.
- **El inventario de este diseño** ya consumió unos 65 min de CPU (unos 25 min de reloj). Es de solo lectura y no forma parte de las puertas.

## 10. Ficheros

- `DISENO.md`: este documento.
- `sim_ensayo.py` y `sim_ensayo.json`: la simulación a nivel de ensayo, iteración 2. La de la iteración 1 está en `f16c70d`.
- `traza_encuentros.py`: el trazador de solo lectura del inventario. Envuelve `_sorteo`, llama al original y anota.
- `analiza_encuentros.py` e `inventario.json`: el resumen del inventario.
- `suma_tiempos.py`: la suma de los tiempos por vida.
- `traza_p2a.py`: el trazador de solo lectura de P2a (se escribe al implementar).

## 11. Iteración de diseño 1: la tasa continua con conservación, descartada, y por qué

- **Qué era** (`f16c70d`): en cada latido sin compromiso, h = 1 − (1 − x)^(1/τ), con τ = 6, de modo que la probabilidad de responder en τ latidos fuera la de `main` por encuentro.
- **Lo que mostró la simulación:** en la ventana de la elección (4 latidos), con v = 0,5, el 63 % de los encuentros quedaba sin respuesta, frente al 50 % de `main` y al 21 % de la antigua P2. Cualquier τ de varios latidos empeora por fuerza toda ventana más corta que τ: P2 solo se cumplía con τ ≤ 1,78.
- **Las salidas que se ofrecieron:**
  - (a) τ = 6 redefiniendo P2: empeora todos los encuentros cortos;
  - (b) τ = 1: su fundamento (la respuesta libre de Bush y Mosteller y de Estes) no se pudo verificar, cambia el significado de v y pone en riesgo la extinción.
- **Decisión del director (16/12/2026):** ninguna de las dos.
  - El error estaba en la antigua P2 y en el criterio. En la ventana corta de la elección, responder en la mitad de las ventanas con v = 0,5 es el ritmo del aprendizaje, no el defecto.
  - El defecto de H1 es que un «no» se mantiene durante un encuentro **largo**.
  - De ahí el modelo de renovación: idéntico a `main` en los encuentros cortos, y con un «no» que caduca en los largos.
