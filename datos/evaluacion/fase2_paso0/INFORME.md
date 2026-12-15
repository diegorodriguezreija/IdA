# Fase 2, paso 0: el sueño y la consolidación, y la memoria de lo visto, a Componentes

> Encargo del 14/12/2026. Rama `limpieza/memoria-a-componentes`, desde `origin/main` (`f99e388`). Los números de línea de la sección 1.1 son los de `f99e388`. Paso de limpieza: sin cambio de conducta; la puerta es la equivalencia idéntica. Implementación: Opus. Pendiente de la revisión del director y de la aprobación del autor; sin merge.

## 1. Parte 0: diseño (escrito antes de tocar el código)

### 1.1 Qué hay hoy

| Mecanismo | Dónde | Cuándo | Condición |
|---|---|---|---|
| Sueño y consolidación | `Organismo.vivir` (`ida/core/latido.py:470-476`) | Entre latidos, justo después del latido en que el soma pasa de despierto a dormido, antes de `al_dormir` | `con_experiencia`; `Memoria.consolidar(ciclo, reduccion=mecanismos.reduccion)` y, con `mecanismos.consolidacion`, `Memoria.consolidar_dia(ciclo)` |
| Consolidación del día al final de la vida | `Organismo.vivir` (`ida/core/latido.py:499-500`) | Tras el bucle de latidos (muerte, fin del mundo o tope de latidos) | `con_experiencia`, `mecanismos.consolidacion` y el mundo no duerme (`not perfil.duerme`) |
| Memoria de lo visto (A): lo que está al alcance y lo que se ve lejos | `Organismo._aprender` (`ida/core/latido.py:252-275`) | Paso 4 (aprender), tras `registrar_transicion` y antes de la fase de plasticidad «cuerpo» | `con_experiencia` y ubicación conocida |
| Memoria de lo visto (B): lo obtenido tras un éxito | `Organismo._aprender` (`ida/core/latido.py:281-285`) | Paso 4, tras la fase «cuerpo» y antes de la fase «efecto» | `con_experiencia`, acción previa con éxito de COGER, COMER o USAR y ubicación conocida |

`Memoria` sigue siendo el almacén: `consolidar`, `consolidar_dia` y `registrar_donde` no cambian ni de sitio ni de firma. Lo que se mueve es quién decide cuándo y con qué se llaman.

### 1.2 Los Componentes nuevos

Dos Componentes generales del Core, dueños de la parte de la memoria que la tabla de D7 ya da al Core («Lugares, hogar y mapa topológico: Core»; el olvido y la consolidación son del almacén entero, que el Core gobierna):

| Componente | Fichero | Destino | Fase de plasticidad (D6) | Qué decide |
|---|---|---|---|---|
| `Consolidacion` | `ida/core/memoria/consolidacion.py` | `CORE.Memoria` | `descanso` (nueva) | Con experiencia: al dormirse, `consolidar` (con o sin reducción, según `mecanismos.reduccion`) y, con `mecanismos.consolidacion`, `consolidar_dia`; al final de la vida, en un mundo que no duerme y con `mecanismos.consolidacion`, `consolidar_dia` |
| `Localizacion` | `ida/core/memoria/localizacion.py` | `CORE.Memoria` | `vista` (nueva) | Con ubicación: lo que está al alcance, aquí; lo que se ve lejos, donde el cuerpo sabe que está (la instancia más próxima de cada clase); y, tras un éxito de COGER, COMER o USAR, lo obtenido, aquí |

Nombres: sustantivos sin tilde, como `Saliencia`, `Valoracion` o `Requisito`. `Localizacion`: la memoria de la posición de los objetos (*object-location memory*). Rasgo del arquetipo que los modula (5.0, punto 4): ninguno, porque el paso no cambia la conducta; la fase 2 decidirá si la apertura modula el olvido.

**Destino `CORE.Memoria` (nuevo).** Hoy no hay ninguna ubicación para un Componente del Core que solo aprende. No pueden ir en un módulo de los sistemas: `Modulo.ejecutar` llama a `onda.control_vital` en cada barrido de cada Componente activo (`ida/nucleo/arquitectura.py:228-240`), y fuera del Core exento cada llamada suma una operación al plazo lógico (`ida/nucleo/onda.py:199-204`). Un Componente más en S1, aunque sus barridos no hicieran nada, sumaría tres operaciones por latido y movería la guillotina. Tampoco en `CORE.Sentir` (exento), porque allí solo viven los sensores que leen la Observación (D4). Se sigue el precedente de `Regulacion` (`CORE.Regulacion`): un Componente del Core que el Organismo guarda fuera de los módulos y llama directamente. El montaje los deja en `Organismo.memoria_core` (en este orden: `Localizacion`, `Consolidacion`), y `Organismo.montados()` los incluye justo después de `Regulacion`.

### 1.3 En qué punto exacto corre cada uno

Dos fases nuevas del gancho `aprender` (D6), que se suman a `cuerpo`, `efecto` y `general`:

| Fase | Cuándo la recorre el Core | Quién la declara hoy |
|---|---|---|
| `vista` | Dentro de `Organismo._aprender`, con experiencia, justo después de `registrar_transicion` (donde estaba el bloque A) y antes de la fase `cuerpo` | `Localizacion` |
| `descanso` | Fuera del latido, en `Organismo.vivir`: (1) tras el latido en que el soma pasa de despierto a dormido, antes de `al_dormir`; (2) al terminar la vida, tras el bucle. El momento va en `ctx.extra["descanso"]` (`"dormir"` o `"final"`); el contexto es el del último latido | `Consolidacion` |

El Core decide que el momento existe (como hoy decide que hubo acción para la fase `efecto`); el Componente decide qué se hace en él (experiencia, interruptores del `Perfil`, ubicación, verbo y éxito). Ninguna condición cambia: se trasladan tal cual.

**Desviación de orden única (B de la memoria de lo visto).** Una fase por Componente obliga a llamar a `Localizacion` en un solo punto. Se elige el del bloque A, así que el registro de lo obtenido tras un éxito (B) pasa de ir después de la fase `cuerpo` a ir antes. El resultado no puede cambiar:
- la fase `cuerpo` (`MapaLocal.aprender`, `ModeloDirecto.aprender`) ni lee ni escribe `Memoria.donde` (los únicos lectores son `RecordarComida`, `Recuerdo` y `ida/s3/comun.py`, que corren en la cognición, y el único que borra es `RecordarComida`);
- B solo lee la ubicación (`ctx.ubicacion()`, de la pieza «yo») y la carga de la acción previa, que la fase `cuerpo` no modifica;
- `registrar_donde` solo escribe `Memoria.donde[clase]`.

Lo comprueban E1 y E2. Las demás llamadas conservan su orden exacto: A sigue después de `registrar_transicion` y antes de la fase `cuerpo`; B sigue después de A y antes de la fase `efecto`; `consolidar` sigue antes de `consolidar_dia` y ambas antes de `al_dormir`; la consolidación del final sigue después del aprendizaje de la muerte o del final.

**Caso límite.** Si no se vive ningún latido (`max_latidos = 0`), no hay contexto y la fase `descanso` del final no corre. Hoy se llamaba a `consolidar_dia(0)` con el búfer diurno y el día vacíos (solo los llena `_marcar_dia`, dentro de un latido), lo que no cambia nada (`ida/nucleo/memoria/mecanismos.py:58-86`).

### 1.4 Cómo se garantiza que corren siempre y en el mismo orden

- **Exentos de la guillotina y de la atención:** no están en ningún módulo, así que nunca pasan por `Modulo.ejecutar` ni por `control_vital`; el Core llama a su `aprender` directamente, como a los de las fases `cuerpo` y `efecto`. No emiten piezas ni proponen acciones. La guillotina solo salta dentro de la cognición (paso 5), y estos corren en el paso 4 (`vista`) o entre latidos (`descanso`).
- **Siempre montados:** el montaje los crea para todo Organismo, en todos los mundos, como `Regulacion`; un mundo no puede quitarlos ni registrarlos (`CORE.Memoria` no es un destino válido del registro).
- **Mismo orden:** cada fase nueva la declara hoy un solo Componente, y su punto en el latido es el del código que sustituye (sección 1.3). `_comprobar_plasticidad` acepta las dos fases nuevas.
- **Listas de autores:** `registrar_donde`, `consolidar` y `consolidar_dia` no comprueban autor (solo `olvidar_donde`, con `AUTORES_DONDE`), así que no hace falta añadir ningún nombre.

### 1.5 Cambios de diseño que aprueba el autor en el PR

- D6: las fases `vista` y `descanso` del gancho `aprender`, con su fila en el registro de cambios de `docs/DISENO_COMPONENTES.md`.
- El destino `CORE.Memoria` en `componentes.toml` y en `herramientas/mapa_componentes.py`, con las dos entradas nuevas (`decision = "D6"`).

## 2. Parte 1: commits

| Commit | Qué | pytest completo | ruff (`ida tests`) | mypy (`ida`) |
|---|---|---|---|---|
| `5581467` | 1a: `Consolidacion`, fase `descanso`, destino `CORE.Memoria` | 2272 pasados | sin avisos | sin avisos |
| `adb3dd1` | 1b: `Localizacion`, fase `vista` | 2278 pasados | sin avisos | sin avisos |
| (siguiente) | Documentación (parte 3), `.gitignore` y este informe | se repite antes del push | | |

pytest del 1a, en un worktree con ese commit; el del 1b, en la rama. Cada commit incluye, además del movimiento:
- el mapa: entradas en `componentes.toml` (`decision = "D6"`), destino `CORE.Memoria` en `herramientas/mapa_componentes.py`, 06 y 07 regenerados con `--escribir`, y el test del mapa cuenta `Organismo.memoria_core`;
- el recuento exacto de elementos del mapa en `tests/test_laboratorio.py` (75 → 76 → 77), que sube con cada elemento nuevo (como hizo G2 con `Odometria`);
- las citas por número de línea a `ida/core/latido.py` de la tabla de análogos (`tests/test_t5b.py`, `docs/DISENO_OBSERVABILIDAD.md` y `ida/telemetria/web/lab/biologia.js`), trasladadas a la misma línea de texto (el test comprueba que la línea citada contiene el texto: no se relaja nada).

**Nota de proceso.** El primer pytest del 1a (sin esos dos últimos ajustes) dio 3 fallos: los dos del recuento y el de las citas. Como la rama no estaba publicada, se corrigieron los dos commits (`--amend` en un worktree y `git reset --keep` de la rama, sin `--force`) para que cada uno quede en verde por sí solo. Los SHA originales eran `e9fa708` y `ba23c7c`.

## 3. Parte 2: puertas

### E1. Equivalencia: **`EQUIVALENCIA: OK`**

`.venv\Scripts\python.exe herramientas/equivalencia.py` sobre `adb3dd1` (14/12/2026, 3 min 35 s): `31`, `32`, `31h` y `31h legado` IDÉNTICOS; `minimo`, `archivos`, `crafter`, `ajedrez` y `snake` OK. Salida: [`e1_equivalencia.txt`](e1_equivalencia.txt).

### E2. Pruebas animales, vida a vida: **idénticas (13 260 / 13 260 vidas)**

- **Qué:** todas las pruebas de cada especificación, en sus dos mundos (MiniGrid: extinción, extinción con elección, olvido e instinto; cámara: además, apetito específico), IdA (con y sin asistir en la extinción) y todos sus sintéticos (y `referencia_azar` en la extinción), semillas 31 y 32, las vidas de cada especificación, plazo lógico 40, y los legados del instinto (que generan vidas de IdA).
- **Cómo:** `herramientas/laboratorio.py` en dos worktrees temporales (`origin/main` `f99e388` y la rama `adb3dd1`), 108 órdenes por árbol con 3 procesos ([`lanzar_lab.py`](lanzar_lab.py)); datos en `F:\code\tmp\fase2_paso0\datos_main` y `datos_rama`. Comparación ([`comparar_lab.py`](comparar_lab.py), resultado en [`e2_comparacion.json.gz`](e2_comparacion.json.gz)): por fichero y condición, el hash SHA-256 de los ensayos de cada vida y, aparte, el de la vida entera; los legados, enteros. Se excluyen los metadatos de la ejecución (fecha, commit, versiones) y el tiempo de reloj de cada vida (`t_segundos`), que cambia en cada ejecución.
- **Latidos cortados:** 0 en `origin/main` y 0 en la rama, en todo el lote.
- **Órdenes que no existen:** 4 de 108 (extinción con elección y asistida, semillas 31 y 32, en los dos mundos) terminan con `KeyError: 'asistida'` en los dos árboles: la especificación de la elección no tiene condición asistida. No hay datos que comparar.

| Mundo | Prueba | Agentes | Ficheros | Vidas idénticas |
|---|---|---|---|---|
| MiniGrid | extinción | ida, ida asistida, positivo, borrado, habituacion, azar, referencia_azar | 14 | 1500/1500 |
| MiniGrid | extinción con elección | ida, positivo, borrado, habituacion, azar, referencia_azar | 12 | 1260/1260 |
| MiniGrid | olvido | ida, positivo, sin_olvido, borrado, azar | 10 | 2700/2700 |
| MiniGrid | instinto (y sus 2 legados, idénticos) | ida, positivo, obediente, sin_herencia, azar | 10 + 2 | 1200/1200 |
| Cámara | extinción | ida, ida asistida, positivo, borrado, habituacion, azar, referencia_azar | 14 | 1500/1500 |
| Cámara | extinción con elección | ida, positivo, borrado, habituacion, azar, referencia_azar | 12 | 1260/1260 |
| Cámara | apetito específico | ida, positivo, nutritivo_general, azar | 8 | 240/240 |
| Cámara | olvido | ida, positivo, sin_olvido, borrado, azar | 10 | 2700/2700 |
| Cámara | instinto (y sus 2 legados, idénticos) | ida, positivo, obediente, sin_herencia, azar | 10 + 2 | 900/900 |
| **Total** | | | **104** | **13 260/13 260** |

### E3. Referencias y datos del autor: **sin tocar**

- `git diff --stat origin/main HEAD -- datos/`: vacío (ni `datos/equivalencia/` ni ninguna otra referencia regenerada; no se ejecutó `--base`).
- Ficheros de `datos/` modificados hoy fuera de esta carpeta: solo 24 de `datos/archivos/bioma/`, todos a las 18:25, durante E1. Los escribe el mundo de archivos al vivir en su bioma (`ida/mundos/archivos/adaptador.py:109-156`), como en cualquier ejecución de la equivalencia; no son legados ni referencias. Nada más en `datos/<mundo>/`.

## 4. Desviaciones

1. **Orden de la memoria de lo obtenido (sección 1.3).** Se anota antes de la fase `cuerpo` y no después. Justificado allí; E1 y E2 idénticos.
2. **Fases y destino nuevos.** `vista`, `descanso` y `CORE.Memoria` son cambios de D6 y del mapa que aprueba el autor en el PR (fila del registro de cambios en `docs/DISENO_COMPONENTES.md`, 14/12/2026).
3. **Ajustes de tests (sección 2):** recuento exacto del mapa y citas por línea; ninguna aserción relajada.
4. **Caso límite sin latidos (sección 1.3):** la fase `descanso` del final no corre sin un latido vivido; antes se llamaba a `consolidar_dia(0)` sobre un búfer vacío, sin efecto.

## 5. D18 y auditoría de generalidad (D20)

- **Componentes:** generales 2 más (`Localizacion`, `Consolidacion`, en `CORE.Memoria`); el mapa pasa de 75 a 77 elementos. **Piezas propias de cada mundo:** sin cambios (el trinquete pasa). **Parámetros nuevos:** ninguno. **Estrategias:** ninguna.
- **Generalidad:** los dos Componentes viven en `ida/core/memoria/` y no nombran ningún mundo (`tests/test_pureza.py` pasa); leen piezas (`Exterocepcion`, «yo», la `Accion` previa) y el `Perfil`, no la Observación. Se montan igual en todos los mundos.
- **Framework base tocado** (permiso del encargo): `ida/core/latido.py`, `ida/core/montaje.py`, `ida/core/memoria/` (nuevo) e `ida/nucleo/arquitectura.py` (`FASES_PLASTICIDAD` y comentarios), con una vida con semilla idéntica antes y después (E1, E2).

## 6. Parte 3: documentación (borrador para el director)

- `docs/ARQUITECTURA_ACTUAL.md`: tabla «Core · Memoria» en la fase 4, fases `vista` y `descanso`, y la sección 3 ya no pone la memoria de lo visto en `latido.py`.
- `docs/DISENO_COMPONENTES.md`: D2 (carpeta `core/memoria/`), D6 (filas de `vista` y `descanso` y el párrafo de `CORE.Memoria`) y la fila del registro de cambios.
- `.gitignore`: la carpeta de este informe, como las de los pasos anteriores.

## 7. Para el PR

Rama `limpieza/memoria-a-componentes`, no publicada (sin push hasta que el autor lo pida). Enlace para abrir el PR una vez publicada: https://github.com/diegorodriguezreija/IdA/compare/main...limpieza/memoria-a-componentes. Sin merge.
