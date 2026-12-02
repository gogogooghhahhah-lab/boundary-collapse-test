[![DOI](https://zenodo.org/badge/github/1480276430.svg)](https://doi.org/10.5281/zenodo.24740413)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

# The Boundary Collapse Test (BCT v2.0)

**Distinguishing Combinatorial Slot-Table Generators from Homophonic Substitution Ciphers in the Voynich Manuscript (Beinecke MS 408)**

**Author:** Vladyslav Airapetian (Independent Researcher, Yerevan, Armenia)

---

## Overview

Recent cryptanalytic models—most notably the **Naibbe** homophonic substitution cipher (Greshko, 2025)—demonstrate that verbose cipher constructions can reproduce many first-order statistical properties of the Voynich Manuscript (MS 408), including word-length distributions, Zipfian rank-frequency curves, and low conditional character entropy ($h_2$).

The **Boundary Collapse Test (BCT v2.0)** is a zero-dependency, non-parametric information-theoretic benchmark that separates local **orthographic boundary sandhi** ($\Delta D_1$) from **supra-boundary morphemic coupling** ($\Delta I_{\mathrm{Cond}}$):

$$\Delta I_{\mathrm{Cond}} = I\big(S_i;\, P_{i+1} \mid \mathrm{last}(w_i),\, \mathrm{first}(w_{i+1})\big) - I_{\mathrm{null}}, \qquad \eta_{\mathrm{BCT}} = \frac{\Delta I_{\mathrm{Cond}}}{H\big(P_{i+1} \mid \mathrm{first}(w_{i+1})\big)}$$

Evaluated across nine corpora and extended in **v1.1** with constructive controls directly on official Naibbe tables (`naibbe_tables.csv`), the joint $(\Delta D_1,\, \Delta I_{\mathrm{Cond}},\, \eta_{\mathrm{BCT}})$ phase space establishes two core results:

1. **Complete Mechanistic Inversion:** MS 408 combines massive boundary-glyph coupling ($\Delta D_1 = +90.7$ to $+202.7\text{ mbit}$) with near-zero supra-boundary coupling ($\Delta I_{\mathrm{Cond}}/\Delta D_1 = 0.00\times\text{–}0.16\times$, $\eta_{\mathrm{BCT}} < 1\%$), whereas official Naibbe ciphertexts exhibit negligible sandhi ($+3.6$ to $+5.4\text{ mbit}$) alongside persistent plaintext bigram leakage ($4.00\times\text{–}14.55\times$)—a **50- to 200-fold separation**. All five natural languages, including high-$\Delta D_1$ isolating Vietnamese, remain strictly above $1.0\times$ ($1.32\times\text{–}4.39\times$).
2. **Constructive Proof & The Sandhi Backfire Effect (v1.1):** Augmenting the official six-table Naibbe cipher with greedy boundary sandhi lifts $\Delta D_1$ to the exact Voynich B level ($+201.3\text{–}+210.5\text{ mbit}$) but *amplifies* supra-boundary plaintext leakage ($3.9\times\text{–}4.8\times$ above Voynich B, $Z = +12.7\sigma$ to $+15.8\sigma$). Conversely, a minimal non-linguistic combinatorial slot-table generator (`Slot-Table + Sandhi`) lands directly inside the MS 408 boundary-collapse zone.

---

## Main Benchmark Results (9 Corpora, `midpoint` split)

![BCT v2.0 Phase Space across 9 Corpora](bct_final_9corpora_phase_space.png.jpeg(2).png)

| Corpus | Class | Net Sandhi $\Delta D_1$ (mbit) | $\eta_{\mathrm{BCT}}$ (%) | $Z$-score | Regime |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Voynich B (ZL3b-n, T3)** | MS 408 | **+202.7** | **+0.86%** | +4.7σ | Boundary Collapse (`0.00×–0.16×`) |
| **Voynich A (ZL3b-n, T3)** | MS 408 | **+90.7** | **+0.94%** | +1.9σ | Boundary Collapse (`0.00×–0.16×`) |
| **Naibbe Official (50/50)** | Homophonic Cipher | +3.6 | +1.55% | +7.7σ | Plaintext Leakage (`4.00×–14.55×`) |
| **Naibbe Official (72/28)** | Homophonic Cipher | +5.4 | +1.06% | +3.9σ | Plaintext Leakage (`4.00×–14.55×`) |
| **Latin (Cicero)** | Natural (Inflected) | +28.1 | +4.67% | +3.6σ | Natural Language (`1.32×–4.39×`) |
| **German (Goethe)** | Natural (Compounding) | +55.5 | +5.10% | +4.8σ | Natural Language (`1.32×–4.39×`) |
| **English (pydoc)** | Natural (Analytic) | +63.1 | +19.64% | +15.5σ | Natural Language (`1.32×–4.39×`) |
| **Italian (Dante)** | Natural (Inflected) | +80.8 | +6.30% | +4.6σ | Natural Language (`1.32×–4.39×`) |
| **Vietnamese (Wiki)** | Natural (Isolating) | +156.4 | +18.11% | +26.2σ | Natural Language (`1.69×`, $\Delta I = +264.2$) |

In the structural `cv_strict` split, MS 408 collapses completely to statistical noise: **Voynich A** ($\Delta I_{\mathrm{Cond}} = -0.4\text{ mbit}$, $Z = 0.0\sigma$, $\eta_{\mathrm{BCT}} = -0.03\%$) and **Voynich B** ($\Delta I_{\mathrm{Cond}} = +14.8\text{ mbit}$, $Z = +1.3\sigma$, $\eta_{\mathrm{BCT}} = +1.49\%$).

---

## Constructive Controls & The Sandhi Backfire Effect (v1.1)

To test whether a stateful homophonic cipher can enter the MS 408 collapse regime by conditioning table selection on `last(w_i)`, `bct_constructive_controls.py` evaluates two constructive controls (22,000 tokens each):

- **Positive Control (`Slot-Table + Sandhi`):** a minimal non-linguistic `Prefix + Suffix` generator whose initial glyph depends solely on `last(w_i)` ($p_{\text{sandhi}} = 34\%$).
- **Stateful Cipher Stress Test (`Official Naibbe + Sandhi`):** the official six-table Naibbe deck (`naibbe_tables.csv`; $\alpha, \beta_{1\text{–}3}, \gamma_{1\text{–}2}$, 72/28 bigram regime) augmented with greedy boundary sandhi ($0\%, 50\%, 100\%$) on both official source languages—Dante's Italian and Pliny's botanical Latin (`nathist_book16.txt`).

![Constructive Controls and Sandhi Backfire Effect](bct_fig2_sandhi_backfire_dual.png)

| Corpus / Model | $\Delta D_1$ (mbit) | `midpoint` $\Delta I_{\mathrm{Cond}}$ ($Z$ / $\eta_{\mathrm{BCT}}$) | `cv_strict` $\Delta I_{\mathrm{Cond}}$ ($Z$ / $\eta_{\mathrm{BCT}}$) |
| :--- | :---: | :---: | :---: |
| **Slot-Table + Sandhi (34%)** *(Positive Control)* | **+121.0** | **−0.6** (−0.2σ / −0.03%) | **+9.1** (+1.0σ / +0.79%) |
| **Voynich A (T3)** | +90.7 | +14.7 (+1.9σ / +0.94%) | −0.4 (0.0σ / −0.03%) |
| **Voynich B (T3)** | **+202.7** | **+16.4** (+4.7σ / +0.86%) | +14.8 (+1.3σ / +1.49%) |
| **Official Naibbe — Dante (0% Sandhi)** | +3.9 | +37.9 (+6.7σ / +1.91%) | +90.0 (+7.2σ / +5.78%) |
| **Official Naibbe — Dante (50% Sandhi)** | +58.7 | +56.5 (+9.3σ / +2.07%) | +79.4 (+6.0σ / +5.51%) |
| **Official Naibbe — Dante (100% Sandhi)** | **+201.3** | **+64.3** (+12.7σ / +2.17%) | **+77.4** (+5.7σ / +6.54%) |
| **Official Naibbe — Pliny Latin (0% Sandhi)** | +2.7 | +31.5 (+5.6σ / +1.63%) | +85.5 (+6.7σ / +5.39%) |
| **Official Naibbe — Pliny Latin (50% Sandhi)** | +58.5 | +63.6 (+13.3σ / +2.46%) | +70.0 (+4.4σ / +4.57%) |
| **Official Naibbe — Pliny Latin (100% Sandhi)** | **+210.5** | **+79.4** (**+15.8σ** / +2.60%) | **+56.9** (+3.8σ / +3.90%) |

**Why Sandhi Backfires:** Restricting table choice to match orthographic sandhi reduces homophonic mixing within each $(\mathrm{last}(w_i), \mathrm{first}(w_{i+1}))$ stratum, exposing *more* of the underlying plaintext bigram correlation rather than hiding it.

---

## Repository Contents

- `boundary_collapse_benchmark.py` — zero-dependency Python 3 implementation of BCT v2.0 and $\Delta D_1$ (includes IVTFF `ZL3b-n` parser with Tier-3 re-gluing, stratified permutation nulls, and 80% line-block subsampling CIs).
- `bct_constructive_controls.py` — constructive positive control (`Slot-Table + Sandhi`) and stateful `Official Naibbe + Sandhi` stress test operating directly on official `naibbe_tables.csv`.
- `main.tex` — LaTeX source of the preprint.
- `bct_final_9corpora_phase_space.png` — Figure 1 (9-corpora $(\Delta D_1, \Delta I_{\mathrm{Cond}})$ phase space and Inversion Ratio).
- `bct_fig2_sandhi_backfire_dual.png` — Figure 2 (Sandhi Backfire trajectories on Dante & Pliny and matched-sandhi separation).
- `LICENSE` — MIT License.

---

## Quick Start & Reproducibility

Requires only **Python 3.8+** (standard library only; no external packages needed).

### 1. Core Benchmark (MS 408 vs. Natural Languages & EVA Ciphertexts)

```bash
# Run on MS 408 (ZL3b-n.txt) and plain-text comparison corpora
python3 boundary_collapse_benchmark.py \
  --voynich ZL3b-n.txt \
  --corpus Italian_Dante:italian.txt \
  --corpus German_Goethe:german.txt \
  --corpus Vietnamese_Wiki:vietnamese.txt \
  --max-tokens 22000 \
  --split both \
  --out bct_results
```

To evaluate external EVA-encoded ciphertexts (e.g., official Naibbe outputs), pass them via `--eva-corpus Label:path/to/file.txt`. Results are exported automatically to `bct_results.md` and `bct_results.json`.

### 2. Constructive Controls (Official Naibbe + Sandhi & Slot-Table Positive Control)

```bash
# Requires official naibbe_tables.csv and plaintext from [https://github.com/greshko/naibbe-cipher](https://github.com/greshko/naibbe-cipher)
git clone [https://github.com/greshko/naibbe-cipher.git](https://github.com/greshko/naibbe-cipher.git)

# Run on Pliny's botanical Latin
python3 bct_constructive_controls.py \
  --naibbe-csv naibbe-cipher/references/naibbe_tables.csv \
  --plaintext naibbe-cipher/input/examples/nathist_book16.txt

# Run on Dante's Italian
python3 bct_constructive_controls.py \
  --naibbe-csv naibbe-cipher/references/naibbe_tables.csv \
  --plaintext naibbe-cipher/input/examples/divina_commedia.txt
```

---

## Citation

If you use the Boundary Collapse Test or reproduce these benchmarks, please cite:

```bibtex
@misc{airapetian2026bct,
  author       = {Airapetian, Vladyslav},
  title        = {The Boundary Collapse Test: Distinguishing Combinatorial Slot-Table Generators from Homophonic Substitution Ciphers in the Voynich Manuscript (MS 408)},
  year         = {2026},
  publisher    = {Zenodo},
  version      = {v1.1.0},
  doi          = {10.5281/zenodo.24740413},
  url          = {[https://github.com/gogogooghhahhah-lab/boundary-collapse-test](https://github.com/gogogooghhahhah-lab/boundary-collapse-test)}
}
```

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
