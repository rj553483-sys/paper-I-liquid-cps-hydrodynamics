# Paper I — Predicting Fast-Neutron Permeability Decay and Thermal Dryout Thresholds in Liquid Lithium Capillary Porous Systems

![Target Journal](https://img.shields.io/badge/Target%20Journal-Fusion%20Engineering%20%26%20Design-1d4ed8)
![Tests](https://img.shields.io/badge/pytest-2%2F2%20passing-0f766e)
![Fluid](https://img.shields.io/badge/Working%20Fluid-Pure%20Liquid%20Li-0f172a)
![ORCID](https://img.shields.io/badge/ORCID-0009--0009--7084--6523-475569)

**Author:** Jacob James Rasmussen (ORCID: `0009-0009-7084-6523`)
**Affiliation:** Independent Researcher, Shell Lake, WI 54871, USA; Incoming STEM Transfer Program Scholar, Chippewa Valley Technical College (CVTC)

---

## Executive Summary
This repository provides the verified hydrodynamic solver, benchmark datasets, publication-grade figures (300-DPI PNG + vector SVG), and journal-submission manuscript package for **Paper I** of the Unified Fusion Multiphysics Series. We model **pure liquid lithium (Li)** anchored in tungsten Capillary Porous Systems (CPS) under 14.1 MeV D-T fast-neutron displacement damage ($0$–$20\text{ dpa}$), proving that **Carman-Kozeny permeability collapse ($-69.6\%$)** overrides rising static Young-Laplace capillary pressure ($+64.4\%$) to trigger thermal dryout.

> **Cross-Paper Fluid Separation Audit:** Paper I models **pure liquid lithium (Li)** at divertor surface temperatures ($\gamma_{LV} = 0.350\text{ N/m}$ at $\sim 750\text{ K}$, $\theta = 15^\circ$, per Davison 1968 / Jeppson et al. 1978), strictly decoupled from the eutectic **Pb-17Li** blanket MHD channel domain in Paper IV.

## Governing Equations
$$r_p(D) = r_{p0} - (r_{p0} - r_{p,20})\frac{1 - e^{-\beta_r D}}{1 - e^{-20\beta_r}}, \qquad \Delta P_{\text{cap}}(D) = \frac{2\gamma_{LV}\cos\theta}{r_p(D)}$$
$$K(D) = K_0\left[1 - f_k\frac{1 - e^{-\beta_k D}}{1 - e^{-20\beta_k}}\right], \qquad q''_{\text{dryout}}(D) = q''_0 e^{-k_q D}, \qquad \text{SF}(D) = \frac{q''_{\text{dryout}}(D)}{15.0\text{ MW/m}^2}$$

## Verified Benchmark Table (`data/benchmark_summary.json`)
| Damage State | Fluence (dpa) | $r_p$ ($\mu$m) | $\Delta P_{\text{cap}}$ (kPa) | $K$ ($10^{-11}\text{ m}^2$) | $q''_{\text{dryout}}$ (MW/m$^2$) | Safety Factor (SF) |
|---|---:|---:|---:|---:|---:|---:|
| Pristine Substrate | 0.0 | 25.00 | 27.05 | 1.25 | 41.50 | 2.77 |
| **Mandatory Replacement** | **9.8** | **17.54** | **38.55** | **0.60** | **22.44** | **1.50** |
| High-Fluence Margin | 13.0 | 16.49 | 41.00 | 0.50 | 18.41 | 1.23 |
| Exact Dryout Parity | 16.25 | 15.74 | 42.96 | 0.43 | 15.00 | 1.00 |
| Extreme Compaction | 20.0 | 15.20 | 44.48 | 0.38 | 11.87 | 0.79 |

## Publication Figures
![Figure 1: Pore Compaction and Permeability Collapse](figures/figure1_vector.svg)
![Figure 2: Critical Dryout Envelope and Safety Factor](figures/figure2_vector.svg)

## Reproduction & Verification
```bash
pip install -r requirements.txt
pytest -v                             # 2/2 automated unit tests
python3 src/solver.py                 # Regenerate CSV & JSON benchmark data
python3 scripts/generate_figures.py   # Regenerate 300-DPI PNG & vector SVG figures
pip install weasyprint                # PDF build dependency
python3 scripts/build_docs.py         # Rebuild journal-grade docs/*.pdf deliverables
```

## Artifact Inventory
- `data/shared_physical_constants.json` — Shared physical constants, unit conversions, and constitutive closures (schema v2.1.0), mirrored byte-identically across `fusion-cross-domain-simulation-suite`, `paper-I`–`paper-IV`, and `tokamak-fusion-architecture-001` (Pass 4, 2026-12-24).
- `src/utils.py`, `src/solver.py` — Closed-form Li-CPS hydrodynamic & dryout solver
- `scripts/build_docs.py` — WeasyPrint builder for the `docs/*.pdf` deliverables
- `scripts/generate_figures.py` — Publication figure generator
- `tests/test_cps.py` — Automated monotonicity & dryout-threshold test suite
- `figures/figure{1,2}_vector.svg` — Publication-grade vector figures (300-DPI PNGs via `scripts/generate_figures.py`)
- `docs/` — `Main_Manuscript.pdf`, `Supplementary_Information.pdf`, `Figure_Table_Ledger.pdf`, `Highlights.pdf`, `Cover_Letter.pdf` (generated locally via `scripts/build_docs.py`; not tracked in git)

> **Binary artifacts:** The repository tracks the vector SVG figures. The 300-DPI PNG figures and the `docs/*.pdf` deliverables are generated locally with the commands above (`scripts/build_docs.py` embeds the committed SVG figures) and are included in the accompanying release archive.

## Key References
- Pitts et al. (2019), *Nucl. Mater. Energy* 20, 100696 — doi:10.1016/j.nme.2019.100696
- Vertkov et al. (2017), *Fusion Eng. Des.* 117, 130–134 — doi:10.1016/j.fusengdes.2017.01.041
- Tabarés (2016), *Plasma Phys. Control. Fusion* 58, 014014 — doi:10.1088/0741-3335/58/1/014014
- Jeppson et al. (1978), *HEDL-TME 78-15* — doi:10.2172/6885395
