[![DOI](https://zenodo.org/badge/github/1480276430.svg)](https://doi.org/10.5281/zenodo.24740413)

# Boundary Collapse Test (BCT v2.0)

Reproducibility repository for:

> **The Boundary Collapse Test: Distinguishing Combinatorial Slot-Table Generators from Homophonic Substitution Ciphers in the Voynich Manuscript (MS 408)**  
> Vladyslav Airapetian (2026)

## Overview

`boundary_collapse_benchmark.py` is a zero-dependency Python 3 implementation of the **Boundary Collapse Test (BCT v2.0)** and **Net Boundary Sandhi ($\Delta D_1$)**. It measures supra-boundary mutual information $\Delta I_{\mathrm{Cond}} = I(S_i; P_{i+1} \mid \mathrm{last}(w_i), \mathrm{first}(w_{i+1}))$ above a stratified permutation null, normalized by residual conditional entropy $\eta_{\mathrm{BCT}}$, alongside the Inversion Ratio $\Delta I_{\mathrm{Cond}} / \Delta D_1$.

## Key Result

| Corpus | Split | $\Delta D_1$ (mbit) | $\Delta I_{\mathrm{Cond}}$ (mbit) | $\Delta I_{\mathrm{Cond}} / \Delta D_1$ | $\eta_{\mathrm{BCT}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Voynich B (T3)** | `midpoint` | +202.7 | +16.4 | **0.08×** | +0.86% |
| **Voynich A (T3)** | `midpoint` | +90.7 | +14.7 | **0.16×** | +0.94% |
| **Naibbe Official 50/50** | `midpoint` | +3.6 | +29.0 | **8.07×** | +1.55% |
| **Naibbe Official 72/28** | `cv_strict` | +5.4 | +78.2 | **14.55×** | +4.98% |
| **5 Natural Languages** *(Latin, IT, DE, EN, VI)* | `midpoint` | +28.1 .. +156.4 | +72.8 .. +277.1 | **1.32× – 4.39×** | +4.67% .. +19.64% |

![Phase Space and Inversion Ratio](bct_final_9corpora_phase_space.png.jpeg(2).png)


## Quick Start

Requires Python 3.8+ (standard library only, no external packages).

```bash
# Run on MS 408 (ZL3b-n.txt) and plain-text language controls
python3 boundary_collapse_benchmark.py \
  --voynich ZL3b-n.txt \
  --corpus Italian_Dante:italian.txt \
  --corpus German_Goethe:german.txt \
  --corpus Vietnamese_Wiki:vietnamese.txt \
  --max-tokens 22000 \
  --split both \
  --out bct_results
