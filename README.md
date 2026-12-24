# Paper I — Predicting Fast-Neutron Permeability Decay and Thermal Dryout Thresholds in Liquid Lithium Capillary Porous Systems

![Target Journal](https://img.shields.io/badge/Target%20Journal-Fusion%20Engineering%20%26%20Design-1d4ed8)
![Tests](https://img.shields.io/badge/pytest-19%2F19%20passing-0f766e)
![Fluid](https://img.shields.io/badge/Working%20Fluid-Pure%20Liquid%20Li-0f172a)
![ORCID](https://img.shields.io/badge/ORCID-0009--0009--7084--6523-475569)
[![CI](https://github.com/rj553483-sys/paper-I-liquid-cps-hydrodynamics/actions/workflows/python-test.yml/badge.svg)](https://github.com/rj553483-sys/paper-I-liquid-cps-hydrodynamics/actions/workflows/python-test.yml)

**Author:** Jacob James Rasmussen (ORCID: `0009-0009-7084-6523`)
**Affiliation:** Independent Researcher, Shell Lake, WI 54871, USA; Incoming STEM Transfer Program Scholar, Chippewa Valley Technical College (CVTC)

> [!NOTE]
> **Scope & Status:** Tier 2 — Coupled 0D/1D Screening Module (Paper I, liquid-Li CPS hydrodynamics). **Validity boundary:** Closed-form 0D/1D correlations for pore compaction, permeability decay and dryout. It is **not** a 3D CFD or pore-scale simulation and makes no claim of experimental validation.
> **Licensing:** source code, tests and build scripts are released under the **MIT License** (`LICENSE`); manuscript prose, tables and figures are licensed under **CC BY 4.0** unless stated otherwise.
> **Shared constants:** solver parameters are checked against `data/shared_physical_constants.json` (schema v2.1.0) by `src/constants_loader.py` and `tests/test_shared_constants.py`; the implemented ARC-class design point `a = 1.10 m` is recorded separately from the published ARC minor radius `a = 1.13 m` (Sorbom et al. 2015).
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
pip install -e . --no-deps           # editable install of the src/ package (pyproject.toml)
python -m src.constants_loader        # shared-constants schema + solver-parameter consistency report
python -m pytest -v                             # 19/19 automated unit tests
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

- `data/peer_benchmarks.json` — Published peer-reviewed reference fixtures (Dejarnac et al. 2020 COMPASS Li/LiSn CPS; Morgan et al. 2017 Pilot-PSI Sn CPS; Rindt et al. 2021 EU-DEMO Sn CPS design; Davison 1968 Li surface-tension correlation; Klimenkov et al. 2016 neutron-irradiated W), each with DOI/URL and value source
- `tests/test_peer_benchmarks.py` — 8 comparison tests placing the solver against those published bounds (context checks, not experimental validation)
- `pyproject.toml` — packaging metadata (setuptools, Python >= 3.10, CI baseline 3.12) enabling `pip install -e .`
- `src/constants_loader.py`, `tests/test_shared_constants.py` — shared-constants schema and solver-parameter consistency checks
- `.gitignore` — ignores caches, virtual environments, and locally generated `docs/*.pdf` and `figures/*_300dpi.png`

## Key References
- Pitts et al. (2019), *Nucl. Mater. Energy* 20, 100696 — doi:10.1016/j.nme.2019.100696
- Vertkov et al. (2017), *Fusion Eng. Des.* 117, 130–134 — doi:10.1016/j.fusengdes.2017.01.041
- Tabarés (2016), *Plasma Phys. Control. Fusion* 58, 014014 — doi:10.1088/0741-3335/58/1/014014
- Jeppson et al. (1978), *HEDL-TME 78-15* — doi:10.2172/6885395

## Artifact Policy & Licensing
- **Generated binaries:** compiled `docs/*.pdf` deliverables and 300-DPI `figures/*_300dpi.png` figures are intentionally not tracked in git (see `.gitignore`). They are generated locally and deterministically from source with `python scripts/build_docs.py` and `python scripts/generate_figures.py`, and are distributed through the release archives.
- **Licensing:** MIT for code (`LICENSE`); CC BY 4.0 for manuscript prose, tables and figures.
- **Citation:** see `CITATION.cff` (ORCID `0009-0009-7084-6523`). No Zenodo DOI has been minted yet.
