# Encargo 87 · Cuánto azar hay al elegir

- **Diseño:** A1 y A2. **Construye y mide:** Opus, en Claude Code.
- **Rama:** `nucleo/azar-al-elegir`, desde `origin/main` si ya incluye el 86; si no, desde `origin/nucleo/arreglos-86`.
- **Permiso:** Diego autoriza a construirlo y medirlo en su rama. **No se adopta ni se fusiona hasta que A2 revise el código.**

## Por qué

El Tribunal v2 elige con softmax a temperatura fija (T = 0,03). En varios mundos, los dos mejores actos se diferencian menos que eso (mediana: 0,003 en KeyCorridorS4R3, 0,008 en Snake, 0,024 en la pradera), así que lo aprendido apenas se nota. En las pruebas de A1, T = 0,003 mejora KeyCorridorS4R3 y Snake, pero hunde la pradera.

## Antes: dos comprobaciones del 85 (en `../wt-85`, rama `mundos/recetas-y-ajedrez`)

1. Un test que compruebe que `done` de MiniGrid no aparece como receta y que el motor nunca lo ejecuta.
2. En el WSL, con el entorno real: identidad acto a acto en Room-Monster y KeyRoom-S5, y 0 recetas en las dos.

Sube la rama y avisa a Diego: con eso, A2 da el 85 por bueno. Si algo falla, dilo y sigue con el 87.

## Dónde se trabaja

1. En la carpeta principal: `git fetch`. No cambies de rama ahí ni edites nada, salvo lo del punto 3.
2. `git worktree add ../wt-87 -b nucleo/azar-al-elegir <base>`
3. Mueve (no copies) `docs/encargos/87.md` a tu worktree y súbelo en tu primer commit.
4. Trabaja siempre desde la raíz de tu worktree.

## Qué construyes

Una opción nueva en el Perfil, solo para `nucleo="v2"`, con tres valores:

| Valor | T |
| --- | --- |
| `hoy` (por defecto) | 0,03 |
| `calma` | 0,003 |
| `sorpresa` | σ, la media móvil de abs(δ), entre 0,003 y 0,03 |

- δ es el error de predicción de `ValorActos`. Paso de la media: 0,001. Factor: 1.
- σ empieza en 0,03 y **pasa al linaje** en el legado. Solo se escribe con `sorpresa`, para que el legado de `hoy` no cambie.
- El sueño ineludible (84), la novedad y todo lo demás no se tocan.
- No añadas el «rumbo» ni el freno de la curiosidad ante una amenaza: quedan fuera de este encargo.

**Tests:** con `hoy`, identidad acto a acto y en el legado en KeyCorridorS3R2, UnlockPickup, Room-Monster y la pradera; σ respeta los límites, se actualiza una vez por δ y se hereda; con las tres opciones manda el sueño ineludible. Después, `equivalencia.py`, pureza, trinquete, ruff, mypy y pytest completo, **antes** de medir. Actualiza D23.

## Medida

Sube tus predicciones antes. Mismos sorteos en las tres condiciones, sin manual, plazo lógico 40, 0 latidos cortados. Pytest nunca a la vez.

| Orden | Mundo | Semilla | Linajes × vidas | Cuentan |
| --- | --- | --- | --- | --- |
| 1 | Pradera (tope 3000) | 7070 | 40 × 50 | 31-50 |
| 2 | Snake | 7071 | 24 × 40 | 21-40 |
| 3 | KeyCorridorS4R3 | 7072 | 24 × 40 | 21-40 |
| 4 | Room-Monster (WSL) | 7073 | 40 × 40 | 21-40 |
| 5 | `minimo` | 7074 | 40 × 40 | 21-40 |
| 6 | KeyCorridorS3R2 (control) | 7075 | 24 × 40 | 21-40 |
| 7 | UnlockPickup (control) | 7076 | 24 × 40 | 21-40 |
| 8 | Crafter (control) | 7077 | 16 × 40 | 21-40 |

Diferencias con `hoy` emparejadas por linaje, con IC 95 %.

## Regla, fijada por A2 antes de medir

Una variante se adopta si cumple las tres:
1. Mejora, con el IC por encima de 0, en al menos 3 de estos 4: Snake, KeyCorridorS4R3, Room-Monster y `minimo`.
2. En la pradera, la media no baja más de 100 pasos y el límite inferior del IC no baja de −250.
3. Ningún control baja más de 5 puntos de media (en Crafter, más de un 5 % de latidos).

Si las dos cumplen, se elige `sorpresa` solo si gana a `calma` en la pradera con el IC por encima de 0; si no, `calma`. Si no cumple ninguna, todo sigue como hoy.

**Predicción de A2:** `calma` falla en la pradera. `sorpresa` pasa en la pradera y no mejora `minimo`; se adopta solo si mejora los otros tres.

Al terminar, sube la rama, los datos y el informe. Sin PR.

## Reglas

- Nunca leer, mostrar ni usar credenciales. No leer `C:\Users\aline\.ida_arnes_privado`.
- Si una herramienta o un fichero no está, PARAR y decirlo, sin buscarlo.
- No instalar nada salvo autorización expresa. No tocar main. Nunca -f ni --force en git. Sin merge: las PR las abre y fusiona el autor.
- No regenerar referencias salvo encargo que lo autorice. No escribir en las carpetas de datos del autor.
- Las puertas y las predicciones se fijan antes de medir; las semillas reservadas se usan una sola vez.
- A la vez, solo un agente de Antigravity y uno de Claude Code, cada uno en su carpeta o worktree. Mediciones en paralelo solo con plazo lógico 40 y 0 latidos cortados; pytest nunca a la vez que una medición; para cancelar, primero el lanzador.
