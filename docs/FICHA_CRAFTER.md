# Crafter Benchmark Submission — IdA

## Row for `danijar/crafter` README (External Knowledge)

```markdown
| IdA | 17.5±0.8 | 7.5±0.2 | 0 | [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA) |
```

*(Exact values from `scores/crafter_noreward-ida.json` using `danijar/crafter` `analysis/common.py`: Score `17.49% ± 0.79` across 10 seeds (`n - 1` std; `0.75` with `n`), Reward `7.50 ± 0.18` (`7.4970 ± 0.1790`).)*

---

## Pull Request Text

### Title

`Add IdA to the External Knowledge scoreboard (17.5% score, no training)`

### Body

This PR adds **IdA** to the External Knowledge table.

| Algorithm | Score (%) | Reward | Interaction | Open Source |
|---|---|---|---|---|
| IdA | 17.5±0.8 | 7.5±0.2 | 0 | [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA) |

**What it is.** IdA is a bio-inspired agent without trained neural networks: a general core with three cognitive systems (survival, value and reasoning) regulated by bodily state and a decision deadline. No training, no GPU and no LLM; it decides in about 15 ms per step on a standard CPU. The same core also runs in other worlds (chess, a file system, Snake in a real browser, MiniGrid).

**Results.** Mean and sample standard deviation over 10 held-out seeds (1000–1009) of the per-seed Crafter Score, computed exactly as in `analysis/common.py`: **17.49% ± 0.79**; Reward **7.50 ± 0.18**. 3,523 episodes, each in a fresh world with a newborn agent: nothing carries over between episodes. Interaction is 0 because there is no training phase.

**Budget.** Each seed ran 100k environment steps (1M in total), not 1M per seed. Since IdA does not learn across episodes, the expected per-seed score does not depend on this; the spread across seeds is just wider (conservative). `analysis/common.py` will warn that runs end at 100k steps; the rates and scores it computes are the ones reported here.

**Declared input (why External Knowledge).**
- Symbolic version of the official local view (9×7; 5×5 at night): class of each tile and creature, stable creature identity, daylight as a number, inventory and vitals. No pixels.
- No absolute position: the agent integrates its own path from heading and movement success.
- Walkable neighbouring tiles taken from Crafter's `constants.walkable` (lava excluded).
- A manual of 62 facts from the Crafter paper and README, each with a quoted citation, plus a mapping from achievements to actions that includes two facts without a citation (saplings come from grass, wood from trees).
- A prior of 2/9 for unknown damage, taken from the game code; the environment's action names; a patch to `world.reset` so seeding is repeatable (the environment distribution is unchanged).
- Two Crafter-specific components (night shelter: `Recinto`, `SalirDelRecinto`); everything else is general. Parameters were tuned by hand on development seeds 31–32 and validated on 41–42.

**Ablation.** Without the two Crafter-specific components: **15.55% ± 0.64**, Reward 7.18 ± 0.14. Their contribution comes almost entirely from surviving the night (`wake_up` 4.7% → 26.1%).

**Reproducibility.** Code at tag [`crafter-m7`](https://github.com/diegorodriguezreija/IdA/tree/crafter-m7); protocol, results and per-episode data in [`docs/M7_PROTOCOLO.md`](https://github.com/diegorodriguezreija/IdA/blob/main/docs/M7_PROTOCOLO.md) and [`docs/M7_RESULTADOS.md`](https://github.com/diegorodriguezreija/IdA/blob/main/docs/M7_RESULTADOS.md); scores in this repository's format in [`scores/crafter_noreward-ida.json`](https://github.com/diegorodriguezreija/IdA/blob/main/scores/crafter_noreward-ida.json). An independent review reproduced seed 1003 bit for bit and recomputed every summary figure ([`docs/R1_REVISION.md`](https://github.com/diegorodriguezreija/IdA/blob/main/docs/R1_REVISION.md)). The documentation is mostly in Spanish; happy to answer any question here.

---

## Para el autor

Comprobaciones previas antes de abrir el Pull Request:

- Verifica que el repositorio [`diegorodriguezreija/IdA`](https://github.com/diegorodriguezreija/IdA) sea público (el PR enlaza directamente a sus ficheros y etiquetas).
- Comprueba que todos los enlaces del cuerpo del PR funcionan correctamente (`crafter-m7`, `docs/M7_PROTOCOLO.md`, `docs/M7_RESULTADOS.md`, `scores/crafter_noreward-ida.json`, `docs/R1_REVISION.md`).

Pasos para abrir el pull request desde la web de GitHub en `danijar/crafter`:

1. Haz un **fork** de [`danijar/crafter`](https://github.com/danijar/crafter) en GitHub.
2. En el `README.md` de tu fork, edita la tabla **External Knowledge** desde la interfaz web y añade la fila siguiente después de **Achievement Distillation** y antes de **ELLM**:
   ```markdown
   | IdA | 17.5±0.8 | 7.5±0.2 | 0 | [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA) |
   ```
3. Haz commit del cambio en una rama de tu fork.
4. Abre el **Pull Request** contra `danijar/crafter` usando literalmente el título y el cuerpo en inglés de arriba.
