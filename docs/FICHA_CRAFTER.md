# Crafter Benchmark Submission — IdA

## Estado

Pull request enviado el 2/12/2026: https://github.com/danijar/crafter/pull/39 (abierto). El repositorio de Crafter no recibe cambios desde enero de 2024, así que puede no revisarse.

## Row for `danijar/crafter` README (External Knowledge)

```markdown
| IdA | 17.5±0.8 | 7.5±0.2 | Symbolic view, Crafter paper, hand design | 0 | [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA) |
```

*(Exact values from `scores/crafter_noreward-ida.json` using `danijar/crafter` `analysis/common.py`: Score `17.49% ± 0.79` across 10 seeds (`n - 1` std; `0.75` with `n`), Reward `7.50 ± 0.18` (`7.4970 ± 0.1790`).)*

---

## Pull Request Text

### Title

`Add IdA to the External Knowledge scoreboard (17.5% score, no training)`

### Body

This PR adds **IdA** to the External Knowledge table.

| Algorithm | Score (%) | Reward | Uses | Interaction | Open Source |
|---|---|---|---|---|---|
| IdA | 17.5±0.8 | 7.5±0.2 | Symbolic view, Crafter paper, hand design | 0 | [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA) |

**What it is.** IdA is a bio-inspired agent without trained neural networks: a general core with three cognitive systems (survival, value and reasoning) regulated by bodily state and a decision deadline. No training, no GPU and no LLM; it decides in about 15 ms per step on a standard CPU.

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

**Reproducibility.** Code at tag [`crafter-m7`](https://github.com/diegorodriguezreija/IdA/tree/crafter-m7); protocol, results and per-episode data in [`docs/historico/M7_PROTOCOLO.md`](https://github.com/diegorodriguezreija/IdA/blob/main/docs/M7_PROTOCOLO.md) and [`docs/historico/M7_RESULTADOS.md`](https://github.com/diegorodriguezreija/IdA/blob/main/docs/M7_RESULTADOS.md); scores in this repository's format in [`scores/crafter_noreward-ida.json`](https://github.com/diegorodriguezreija/IdA/blob/main/scores/crafter_noreward-ida.json). An independent review reproduced seed 1003 bit for bit and recomputed every summary figure ([`docs/historico/R1_REVISION.md`](https://github.com/diegorodriguezreija/IdA/blob/main/docs/R1_REVISION.md)).

**What's next.** The same core, unchanged, is now being tested on other worlds; the next one is MiniGrid, with an oriented body and an egocentric view, and no world-specific code. Results will be published in the IdA repository. The documentation is mostly in Spanish; happy to answer any question here.

---

## Actualización v2 (10/12/2026)

Fila nueva para la tabla del PR (sustituye a la de M7):

```markdown
| IdA | 20.7±0.6 | 8.2±0.2 | Symbolic view, Crafter paper, hand design | 0 | [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA) |
```

Valores exactos: Score 20.74% ± 0.60 (media por semilla, `n - 1`), Reward 8.18 ± 0.19, semillas 2000–2009, 3445 episodios, `scores/crafter_noreward-ida_v2.json`, etiqueta `crafter-publicacion-v2` (commit `2c0313a`). El comentario publicado en el PR está en el informe de la conversación del 10/12/2026.

## Para el autor

Enviado desde la web de GitHub (edición del README con fork automático). Si los mantenedores piden cambios, se responden en el propio PR.
