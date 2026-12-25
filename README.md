# Paper I: Liquid Lithium Capillary Porous System (CPS) Hydrodynamics

## Scope & Limitations

> **(a) Claim tested:** a deterministic 1D Darcy–MHD–vaporization screening estimate of liquid-lithium CPS dryout heat flux and safety factor, including a parametric pore-compaction sensitivity hypothesis and a zero-tuning COMPASS geometry check.  
> **(b) Not proven:** the pore-compaction curve is a parametric hypothesis, not a measured irradiation law; the model is 1D screening, not 3D CPS flow, and is not an experimental validation.  
> **(c) Would falsify it:** measured dryout heat fluxes on the stated geometries outside the model range, or irradiated-pore measurements that contradict the assumed compaction sensitivity.  


[![Liquid CPS Hydrodynamics Verification CI](https://github.com/rj553483-sys/paper-I-liquid-cps-hydrodynamics/actions/workflows/python-test.yml/badge.svg)](https://github.com/rj553483-sys/paper-I-liquid-cps-hydrodynamics/actions/workflows/python-test.yml)
[![Tests](https://img.shields.io/badge/pytest-20%2F20-brightgreen)](tests/)
[![License: MIT / CC BY 4.0](https://img.shields.io/badge/license-MIT%20%7C%20CC%20BY%204.0-blue)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25610731.svg)](https://doi.org/10.5281/zenodo.25610731) | Concept DOI: [`10.5281/zenodo.25610731`](https://doi.org/10.5281/zenodo.25610731)

> **Scope & Modeling Status (Tier 2 — First-Principles 1D Darcy–MHD Screening Model):** This repository implements a deterministic, first-principles 1D capillary-replenishment model coupling Davison (1968) liquid-lithium thermophysical correlations, Kozeny–Carman porous-media permeability, Young–Laplace capillary pressure, transverse MHD Lorentz drag, and latent-heat vaporization balance. Irradiation-driven pore compaction $r_p(D)$ is explicitly treated as a **parametric sensitivity hypothesis** (not calibrated to irradiated-CPS measurements; published bulk tungsten neutron-cavity data such as Klimenkov et al. 2016 are at 1.6 dpa). This is a 1D screening solver, not a 3D multiphase CFD or pore-scale simulation; vapor shielding, Rayleigh–Taylor/Kelvin–Helmholtz droplet ejection, ELM transients, and thermal-expansion mesh deformation (the mechanism observed in COMPASS by Dejarnac et al. 2020) are outside its scope.

## Overview
This repository accompanies **Paper I**, analyzing capillary replenishment and thermal dryout limits in a liquid-lithium-infused porous tungsten Capillary Porous System (CPS) divertor plasma-facing component (PFC). All liquid-lithium properties are evaluated at $T_{\mathrm{op}} = 750.0\ \mathrm{K}$ directly from Davison (1968, NASA TN D-4650).

## Governing Physics
1. **Liquid-Lithium Properties at $T_{\mathrm{op}} = 750.0\ \mathrm{K}$ (Davison 1968, NASA TN D-4650):**
   - Density (Eq. 1): $\rho_{\mathrm{Li}}(T) = 562.0 - 0.100\,T = 487.00\ \mathrm{kg/m^3}$
   - Electrical conductivity (Eq. 2): $\sigma_e(750\ \mathrm{K}) = 2.923\times 10^6\ \mathrm{S/m}$
   - Surface tension (Eq. 6): $\gamma_{LV}(T) = 0.447 - 1.07\times 10^{-4}T - 1.35\times 10^{-8}T^2 = 0.35916\ \mathrm{N/m}$
   - Dynamic viscosity (Eq. 10): $\mu_{\mathrm{Li}}(T) = 10^{-3.080 + 57.63/T - 5.172\times 10^{-4}T} = 4.064\times 10^{-4}\ \mathrm{Pa\cdot s}$
   - Latent heat of vaporization (Clausius–Clapeyron from Eq. 9): $h_{fg} = 22.244\ \mathrm{MJ/kg}$
2. **Parametric Pore-Compaction Sensitivity Hypothesis:**
   $$r_p(D) = r_{p,0} - (r_{p,0} - r_{p,20})\,\frac{1 - e^{-\beta_r D}}{1 - e^{-20\beta_r}}, \qquad \varepsilon(D) = \varepsilon_0\left(\frac{r_p(D)}{r_{p,0}}\right)^2$$
   with $r_{p,0} = 25.0\ \mu\mathrm{m}$ ($50\ \mu\mathrm{m}$ pore diameter, satisfying Rindt 2021's $<50\ \mu\mathrm{m}$ guideline), $r_{p,20} = 15.2\ \mu\mathrm{m}$ (assumed 20 dpa sensitivity endpoint), $\beta_r = 0.12\ \mathrm{dpa}^{-1}$, and pristine porosity $\varepsilon_0 = 0.40$.
3. **Kozeny–Carman Permeability ($k_K = 5.0$, hydraulic radius $r_h = r_p / 2$):**
   $$K(r_p, \varepsilon) = \frac{\varepsilon\,r_p^2}{4\,k_K} = \frac{\varepsilon\,r_p^2}{20} \implies K_0 = 1.250\times 10^{-11}\ \mathrm{m}^2$$
4. **Young–Laplace Capillary Head & Self-Consistent Transverse MHD Drag ($B_\perp = 5.0\ \mathrm{T}$, assumed $\theta = 15^\circ$):**
   $$\Delta P_{\mathrm{cap}} = \frac{2\gamma_{LV}(T)\cos\theta}{r_p}, \qquad \mathrm{Ha}_K^2 = \frac{K\,\sigma_e\,B_\perp^2}{\mu_{\mathrm{Li}}\,\varepsilon}, \qquad \Delta P_{\mathrm{mhd}} = \Delta P_{\mathrm{cap}}\,\frac{\mathrm{Ha}_K^2}{1 + \mathrm{Ha}_K^2}$$
   Note that the pore-scale Hartmann number $\mathrm{Ha}_p = B_\perp r_p \sqrt{\sigma_e/\mu_{\mathrm{Li}}} = 6.45\text{–}10.60$ at $5\ \mathrm{T}$, demonstrating that transverse MHD drag is **not** negligible ($\mathrm{Ha}_p \not< 1$) in reactor-relevant magnetic fields.
5. **First-Principles Darcy–MHD–Vaporization Dryout Limit ($\delta_{\mathrm{wick}} = 2.0\ \mathrm{mm}$, $L_{\mathrm{wick}} = 15.0\ \mathrm{mm}$, $L_{\mathrm{eff}} = L_{\mathrm{wick}}/2$):**
   $$q''_{\mathrm{dryout}} = \left(\frac{\delta_{\mathrm{wick}}}{L_{\mathrm{wick}}}\right)\rho_{\mathrm{Li}}\,h_{fg}\,\frac{K}{\mu_{\mathrm{Li}}}\,\frac{\Delta P_{\mathrm{cap}} - \Delta P_{\mathrm{mhd}}}{L_{\mathrm{wick}}/2}, \qquad SF = \frac{q''_{\mathrm{dryout}}}{15.0\ \mathrm{MW/m^2}}$$

## Computed Reference States & COMPASS Validation
| Operating State | $D$ (dpa) | $r_p$ ($\mu$m) | $\varepsilon$ | $\Delta P_{\mathrm{cap}}$ (kPa) | $\Delta P_{\mathrm{mhd}}$ (kPa) | $\mathrm{Ha}_p$ | $K$ ($10^{-11}\ \mathrm{m}^2$) | $q''_{\mathrm{dryout}}$ (MW/m$^2$) | Safety Factor ($SF$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pristine W-CPS | 0.00 | 25.00 | 0.4000 | 27.75 | 23.56 | 10.60 | 1.250 | **24.83** | 1.66 |
| Replacement Limit ($SF = 1.50$) | **1.52** | 23.20 | 0.3445 | 29.90 | 24.78 | 9.84 | 0.927 | **22.50** | 1.50 |
| Dryout Parity ($SF = 1.00$) | **9.96** | 17.48 | 0.1956 | 39.69 | 29.10 | 7.41 | 0.299 | **15.00** | 1.00 |
| Extreme Compaction Hypothesis | 20.00 | 15.20 | 0.1479 | 45.65 | 30.81 | 6.45 | 0.171 | **12.01** | 0.80 |

**Direct Experimental Benchmark — COMPASS Li CPS (Dejarnac et al. 2020, `doi:10.1016/j.nme.2020.100801`):**
Evaluating `calc_darcy_dryout_heat_flux` with zero tuning on COMPASS geometry ($r_p = 75\ \mu\mathrm{m}$, Mo wire $d_w = 100\ \mu\mathrm{m} \Rightarrow \varepsilon = 0.60$, $\delta_{\mathrm{wick}} = 1.0\ \mathrm{mm}$, $45\times 25\ \mathrm{mm}$ module, $B_t = 1.4\ \mathrm{T}$, $T = 723\ \mathrm{K}$) yields **$18.44\ \mathrm{MW/m^2}$** ($L_{\mathrm{wick}} = 30\ \mathrm{mm}$), **$16.21\ \mathrm{MW/m^2}$** ($32\ \mathrm{mm}$), and **$13.55\ \mathrm{MW/m^2}$** ($35\ \mathrm{mm}$), directly bracketing the COMPASS experimental **12 MW/m$^2$** undamaged and **16–18 MW/m$^2$** damaged window. Pristine W-CPS dryout (**24.83 MW/m$^2$**) also sits physically below the **26.5 MW/m$^2$** EU-DEMO Sn steady-state design limit (Rindt et al. 2021) and above the **18.1 MW/m$^2$** Pilot-PSI Sn exposure (Morgan et al. 2017).

## Reproduction & Verification
```bash
pip install -r requirements.txt
pip install -e . --no-deps
python -m src.constants_loader    # shared-constants schema v2.1.0 check
python src/solver.py              # regenerates data/raw_simulation_data.csv & data/benchmark_summary.json
python scripts/generate_figures.py # regenerates deterministic figures/*_vector.svg
pytest -v                         # 20/20 tests passing
```

## Repository Structure
- `src/utils.py` — Davison (1968) liquid-Li property correlations, Kozeny–Carman permeability, Young–Laplace + transverse MHD pressure balance, Darcy–vaporization dryout solver, and exact bisection threshold finder
- `src/solver.py` — 500-point parametric sweep writing `data/raw_simulation_data.csv` and `data/benchmark_summary.json` (decoupled from committed `figures/*_vector.svg`)
- `scripts/generate_figures.py` — sole deterministic builder of `figures/figure1_vector.svg` and `figures/figure2_vector.svg` (`svg.hashsalt` + `metadata={'Date': None, 'Creator': None}`)
- `data/peer_benchmarks.json` — published peer-reviewed CPS reference fixtures (Dejarnac 2020, Morgan 2017, Rindt 2021, Lyublinski 2015, Tabares 2016, Davison 1968, Klimenkov 2016)
- `data/shared_physical_constants.json` & `src/constants_loader.py` — canonical v2.1.0 shared physical constants and dimensional guards
- `tests/` — 20 automated pytest checks (`test_cps.py`, `test_peer_benchmarks.py`, `test_shared_constants.py`, `test_solver_figure_decoupling.py`)

## Key References
- Davison, H. W. (1968), *Compilation of thermophysical properties of liquid lithium*, NASA TN D-4650 — https://ntrs.nasa.gov/citations/19680018893
- Dejarnac, R. et al. (2020), *Nucl. Mater. Energy* 25, 100801 — doi:10.1016/j.nme.2020.100801
- Morgan, T. W. et al. (2017), *Nucl. Mater. Energy* 12, 210–215 — doi:10.1016/j.nme.2017.01.017
- Rindt, P. et al. (2021), *Fusion Eng. Des.* 173, 112812 — doi:10.1016/j.fusengdes.2021.112812
- Vertkov, A. V. et al. (2012), *Fusion Eng. Des.* 87, 1755–1759 (TJ-II liquid lithium limiter) — doi:10.1016/j.fusengdes.2011.10.004
- Tabarés, F. L. (2016), *Plasma Phys. Control. Fusion* 58, 014014 — doi:10.1088/0741-3335/58/1/014014
- Klimenkov, M. et al. (2016), *Nucl. Mater. Energy* 9, 480–483 — doi:10.1016/j.nme.2016.09.010
- Pitts, R. A. et al. (2019), *Nucl. Mater. Energy* 20, 100696 — doi:10.1016/j.nme.2019.100696

## Artifact Policy & Licensing
- **Generated binaries:** the primary manuscript PDF (`docs/Main_Manuscript.pdf`) is tracked with embedded vector figures; auxiliary PDFs and 300-DPI PNGs remain untracked (`.gitignore`).
- **Licensing:** MIT for code (`LICENSE`); CC BY 4.0 for manuscript prose, tables, and figures.
- **Citation:** see `CITATION.cff` (ORCID `0009-0009-7084-6523`).
