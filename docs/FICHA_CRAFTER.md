# Crafter Benchmark Submission — IdA

## Row for `danijar/crafter` README (External Knowledge)

```markdown
| IdA | 17.5 ± 0.8% | 7.5 ± 0.2 | 0 | [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA) |
```

*(Exact values from `scores/crafter_noreward-ida.json` using `danijar/crafter` `analysis/common.py`: Score `17.49% ± 0.79` across 10 seeds (`n - 1` std; `0.75` with `n`), Reward `7.50 ± 0.18` (`7.4970 ± 0.1790`).)*

---

## Pull Request Text

### Title

`Add IdA (17.5 ± 0.8%, External Knowledge, no training)`

### Body

This PR adds **IdA** (*Identidad Artificial*) to the **External Knowledge** table in `README.md`.

#### What is IdA?
IdA is a bio-inspired agent framework without trained neural networks. It runs a general-purpose core organized into three cognitive systems—survival (S1), value (S2), and truth/reasoning (S3)—regulated by bodily state and a cooperative deadline ("guillotine"). There is **no training, no GPU, and no LLM**; decisions run in ~15 ms/step on a standard CPU.

#### Declared Input (External Knowledge)
In accordance with the External Knowledge category, IdA does not learn from raw pixels. Its full declared input in Crafter is:
- **Symbolic observation:** Official local view (9×7; 5×5 at night) with tile and creature classes, stable creature identity across steps, exact daylight value, inventory, and vitals.
- **No absolute position:** The agent does not receive `player.pos`; its grid body performs path integration from heading and step success.
- **Walkable neighbors:** Only neighboring tiles whose material is in Crafter's `constants.walkable` (`grass`, `path`, `sand`, excluding lava) are exposed as walkable places.
- **Strict declarative manual:** 62 facts extracted from the Crafter paper and `danijar/crafter` README with verified citations, plus the adapter's achievement-to-action mapping (M01–M22, including "sapling from grass" and "wood from tree" without paper citations).
- **Damage prior:** `100 * 2/9` from Crafter's zombie/arrow damage code.
- **Action names:** Environment action names (`move_left`, `move_right`, `move_up`, `move_down`, `do`, `sleep`, `noop`) in the grid body.
- **Repeatability patch:** `world.reset` is patched to fix `_chunks` insertion order for deterministic seeding without altering the environment distribution.
- **Mounted components:** Only 2 Crafter-specific components (`Recinto` and `SalirDelRecinto`) alongside the general `Cuadricula` body and 4 general optional components (`Apetencia`, `Amenaza`, `Afrontar`, `Proteger`). Parameters were tuned by hand on development seeds `31` and `32`; there is no training or inheritance across episodes.

#### Evaluation & Calculation Method
- **Budget & seeds:** 10 held-out seeds (`1000`–`1009`), **100,000 environment steps per seed** (**1,000,000 steps total**, 3,523 episodes of up to 10,000 steps, 0 cut heartbeats). Each episode starts in a fresh world with no memory or lineage carried over.
- **Why 100k steps per seed:** Because IdA does not train or learn across episodes, the expected per-seed Crafter Score does not depend on whether each seed runs 100k or 1M steps; using 100k steps per seed makes the inter-seed standard deviation wider (more conservative) than 1M steps per seed.
- **Calculation method:** Following `danijar/crafter` (`analysis/common.py`: `compute_success_rates` and `compute_scores`), the table reports the **mean and sample standard deviation (`n - 1`) of the 10 per-seed Scores**: **17.49% ± 0.79** (Reward **7.50 ± 0.18**). Pooling all 3,523 episodes together yields **17.53%** (95% stratified bootstrap CI: 17.13–17.93%). The 11 episodes truncated by the 100k budget are included in the denominator (conservative).

#### Ablation (without Crafter-specific components)
Running the exact same setup with `--sin-piezas-de-mundo` (removing `Recinto` and `SalirDelRecinto`, keeping only the general core and general optional components) over seeds `1000`–`1009` (3,966 episodes, 1M steps total) yields:
- **Score:** **15.55% ± 0.64** per-seed mean (`15.63%` pooled)
- **Reward:** **7.18 ± 0.14**

#### Reproducibility & Independent Review
- **Tag:** `crafter-m7` at [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA)
- **Scores file:** `scores/crafter_noreward-ida.json` (and ablation `scores/crafter_noreward-ida_sin_piezas_de_mundo.json`) in `danijar/crafter` format.
- **Commands:**
  ```bash
  # Per-seed evaluation (seeds 1000..1009)
  python herramientas/evaluar_crafter.py --pasos 100000 --semilla 1000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1000.json
  # Aggregate & export official format
  python herramientas/resumen_m7.py datos/evaluacion/m7_100?.json
  python herramientas/exportar_scores_crafter.py --entrada "datos/evaluacion/m7_100?.json" --salida scores/crafter_noreward-ida.json
  ```
- **Independent review (R1):** Seed `1000` was reproduced bit-for-bit and all summary metrics were independently recomputed (`docs/R1_REVISION.md`).

---

## Para el autor

Pasos para abrir el pull request en `danijar/crafter`:

1. Haz un **fork** de [`danijar/crafter`](https://github.com/danijar/crafter) en GitHub y clónalo en local (o trabaja desde la interfaz web).
2. En el `README.md` del fork, busca la tabla **External Knowledge** y añade la fila de arriba:
   ```markdown
   | IdA | 17.5 ± 0.8% | 7.5 ± 0.2 | 0 | [diegorodriguezreija/IdA](https://github.com/diegorodriguezreija/IdA) |
   ```
3. *(Opcional, si decides incluir el fichero de scores en el PR)*: copia `scores/crafter_noreward-ida.json` de este repositorio a la carpeta `scores/` del fork de `danijar/crafter`.
4. Haz commit de los cambios en una rama de tu fork y abre el **Pull Request** contra `danijar/crafter` usando el título y el cuerpo en inglés de arriba.
