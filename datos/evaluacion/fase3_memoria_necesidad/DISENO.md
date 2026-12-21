# Fase 3 · Diseño del paso «memoria por necesidad» (`conducta/memoria-necesidad`)

> Rama `conducta/memoria-necesidad` (desde `origin/main` `945a3572`). Fecha: 21/12/2026.
> Redactado antes de implementar el arreglo y sin ejecutar mediciones de IdA.

---

## 1. Los tres defectos (comprobados en el código, encargo 51)

1. **(a) Piezas recordadas apagadas con varias necesidades nutritivas (`ida/s1/sentir/valoracion.py:189,235-238,298`):**
   `Valoracion._nutritivo_sin_ambiguedad(ctx)` exige que el mundo declare exactamente **una** necesidad con `rasgo == "nutritivo"`. En mundos con `hambre` y `sed` (pradera 1 y 2, Crafter), devuelve `False`, por lo que las piezas recordadas fuera de vista de `MemoriaTrabajo` y `MemoriaEpisodica` nunca entran en `Valoracion._fuentes` ni en `Valoracion._lugares`.
2. **(b) `RecordarComida` bloqueada por cualquier objeto nutritivo a la vista (`ida/s2/reaccionar/estrategias/recordar_comida.py:47,76,85-89,108`):**
   `RecordarComida._plan` exige `not any(o.rasgo("nutritivo") >= 0.3 for o in objetos(ctx))` y selecciona cualquier clase `Relacion.NUTRITIVO` sin filtrar por `impulso`. Así, un arbusto con bayas a la vista bloquea completamente volver al río recordado cuando el impulso activo es `sed`.
3. **(c) La memoria episódica no distingue qué necesidad satisfizo cada episodio (`ida/nucleo/memoria/episodios.py:33-42`, `ida/core/memoria/memoria_episodica.py:84`, `ida/nucleo/memoria/proposiciones.py:689-757`):**
   `Episodio` etiqueta todo suceso valioso con `Relacion.NUTRITIVO` y descarta `subieron` (que `Organismo._aprender` ya calcula y pasa a `Memoria.aprender`, `ida/core/latido.py:288`).

---

## 2. Arreglo general (D18, D20)

Un único interruptor de ablación: **`MemoriaEpisodica.MEMORIA_POR_NECESIDAD = True`** (`ida/core/memoria/memoria_episodica.py`). Con el interruptor apagado (`False`), la conducta es idéntica a `main` (`EQUIVALENCIA: OK`).

1. **Guardar la necesidad satisfecha en `Aprendizaje` y `Episodio`:**
   - `Aprendizaje` (`ida/nucleo/memoria/proposiciones.py`) añade `subieron: Tuple[str, ...] = ()`, poblado con `tuple(subieron)` en `Memoria.aprender`.
   - `Episodio` (`ida/nucleo/memoria/episodios.py`) añade `necesidades: Tuple[str, ...] = ()` (campo con valor por defecto, compatible hacia atrás).
   - `MemoriaEpisodica.aprender` guarda `necesidades=ap.subieron` cuando `MEMORIA_POR_NECESIDAD` está activo.
   - `Episodios.activaciones(..., necesidad: Optional[str] = None)` filtra los episodios por `necesidad` cuando se solicita (si `e.necesidades` no está vacío, exige `necesidad in e.necesidades`).
2. **Valoración por necesidad dominante (`ida/s1/sentir/valoracion.py`):**
   - Cuando `MEMORIA_POR_NECESIDAD` está activo y el mundo declara 2+ necesidades con `rasgo == "nutritivo"`, `Valoracion._necesidad_nutritiva_activa(ctx)` selecciona la necesidad nutritiva con mayor déficit (`intensidades(ctx) > 0`).
   - En `_fuentes` y `_lugares`, las piezas recordadas fuera de vista entran filtradas a las que satisfacen esa necesidad dominante (por `e.necesidades` o por `Aliestesia.satisfaccion(clase)[nec] >= SATISFACE_MIN`), con la misma competición sesgada `v + (1 − v)·a`.
   - En mundos con 1 sola necesidad nutritiva (MiniGrid, laboratorio, cámara), la ruta de código es idéntica a `main`.
3. **`RecordarComida` por necesidad del impulso (`ida/s2/reaccionar/estrategias/recordar_comida.py`):**
   - Cuando `MEMORIA_POR_NECESIDAD` está activo y el mundo tiene 2+ necesidades nutritivas (y `impulso` es una de ellas):
     - Solo se bloquea por objetos a la vista que **satisfagan `impulso`** (`satisface_de(ctx, o).get(impulso, 0.0) >= SATISFACE_MIN`), no por objetos de otra necesidad.
     - Filtra `candidatos` (de `Memoria.saber` / `Recuerdo` y `Valoracion.recordadas`) a las clases que satisfacen `impulso`.
     - Evalúa el umbral de activación (`>= 0,35`) con la intensidad de `impulso` (`intensidades(ctx).get(impulso, hambre)`).
   - En mundos con 1 sola necesidad nutritiva, la conducta no cambia.

- **Sobriedad (D18):** 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias de mundo nuevas, 0 parámetros numéricos nuevos (reutiliza `SATISFACE_MIN = 0,3` y `intensidades`/`satisface_de`).
- **Generalidad (D20):** 0 menciones a mundos ni clases.

---

## 3. Puerta propuesta y márgenes fijados antes de medir

- **Puerta (1) — Tests de reproducción e integración:** los 3 tests de `tests/test_memoria_necesidad.py` fallan en `main` y pasan con el arreglo.
- **Puerta (2) — Pradera 1 (semillas 31–33, 30 vidas por semilla = 90 vidas, `hogar=False`, con manual, plazo lógico 40, 0 cortados):**
  - Contadores de activación: `rc_desbloqueadas_otra_necesidad > 0` y `valoracion_recordadas_multinecesidad > 0`.
  - **Vida:** diferencia pareada `rama − main` con su IC 95 %, **límite inferior > −25 pasos**.
  - **Vueltas a lo recordado:** diferencia pareada `rama − main` con su IC 95 %, **límite inferior > −0,05** en la proporción.
- **Puerta (3) — Crafter (humo, semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, 0 cortados):**
  - **Razón de vida de Hodges–Lehmann ≥ 0,95** (`rama / main`).
  - **Ningún logro que baje de forma significativa** (herramienta D17, corrección de Holm, $\alpha = 0,05$).
- **Puerta (4) — Regresión y equivalencia:**
  - **Identidad 100 %** en MiniGrid, laboratorio fases 1–2 (extinción y respuesta demorada), cámara, Snake y ajedrez (todos tienen ≤ 1 necesidad con rasgo `"nutritivo"`).
  - **Equivalencia:** `EQUIVALENCIA: OK` con `MEMORIA_POR_NECESIDAD = False`.
- **Información adicional (sin puerta):** la **pradera 2** se medirá como información en un worktree temporal que combine `conducta/memoria-necesidad` y `mundo/pradera2`, sin hacer commit de la combinación.

### Nota sobre el cobijo (solo diseño; fuera del código y de la puerta de este paso)

En Crafter, el ~87 % de las muertes por zombi ocurren en la primera noche, por lo que recordar un cobijo que ya funcionó no ayuda donde más falta. **El cobijo entrará en la memoria por necesidad más adelante** (útil a partir de la segunda noche y con la herencia, F1-11); la **primera noche** corresponde al **paso 2** (anticipar: reunir materiales y elegir sitio antes del atardecer). No se cambia el código ni la puerta de este paso por ello.

---

## 4. Predicciones por mundo y contadores

| Mundo | Predicción | Elección que cambia | Contador de solo lectura |
|---|---|---|---|
| **Pradera 1 y 2** | **Mejora** en vueltas al río/bayas y reducción de muertes por una necesidad ya conocida (sed junto a bayas o hambre junto al río). | Con sed junto a bayas, `RecordarComida` propone `MOVER` hacia el río recordado en vez de quedar bloqueada; `Valoracion` orienta el gradiente hacia la fuente recordada de la necesidad dominante. | `rc_desbloqueadas_otra_necesidad`, `valoracion_recordadas_multinecesidad`, `vueltas_a_casa`, `muertes_por_necesidad_conocida`, `vida_mediana`. |
| **Crafter** | **Mejora pequeña o neutro** (menos muertes por sed/hambre cuando el otro recurso está a la vista; 2 necesidades nutritivas). | Volver al agua recordada con sed aunque haya una vaca/planta a la vista (o viceversa). | `rc_desbloqueadas_otra_necesidad`, `muertes_sed_hambre`, `vida_mediana`, `score`. |
| **MiniGrid** | **Sin cambio (identidad)** — solo declara 1 necesidad nutritiva (`hambre`). | Ninguna. | `identico_a_main == True`. |
| **Laboratorio (fases 1–2) y Cámara** | **Sin cambio (identidad)** — solo declaran 1 necesidad nutritiva (`hambre`). | Ninguna. | `identico_a_main == True`. |
| **Ajedrez y Snake** | **Sin cambio (identidad)** — 0 o 1 necesidad nutritiva. | Ninguna. | `identico_a_main == True`. |
