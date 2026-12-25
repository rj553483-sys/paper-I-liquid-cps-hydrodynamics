# Changelog

## v2.1.1 — 2026-12-24 (Batch 2 checklist)

- Aligned Section 3 table headers and numeric columns, restored the SF column that overflowed when headers were set not to wrap, and kept wick-notation subscripts. Added REPRODUCIBILITY.md, LICENSE-CC-BY-4.0.txt, and a README Scope & Limitations box.


## First-Principles Darcy–MHD Remediation — 2026-12-24

### Physics & Solver Remediation
- **Replaced unsourced exponential dryout fit** (`q''_dryout = 41.50 * exp(-0.0626 * D)`) in `src/utils.py` with a coupled first-principles **Darcy capillary-replenishment + transverse MHD Lorentz drag + latent-heat vaporization balance**:
  `q''_dryout = (delta_wick / L_wick) * rho_Li * h_fg * (K / mu_Li) * (Delta_P_cap - Delta_P_mhd) / (L_wick / 2)`.
- **Primary-source liquid-lithium properties (Davison 1968, NASA TN D-4650):** implemented `calc_li_density` (Eq. 1), `calc_li_electrical_resistivity` / `calc_li_electrical_conductivity` (Eq. 2), `calc_li_surface_tension` (Eq. 6), `calc_li_vapor_pressure` (Eq. 9), Clausius–Clapeyron `calc_li_latent_heat_vaporization` ($22.244\ \mathrm{MJ/kg}$), and `calc_li_viscosity` (Eq. 10), evaluated consistently at $T_{\mathrm{op}} = 750.0\ \mathrm{K}$ ($\gamma_{LV} = 0.35916\ \mathrm{N/m}$, eliminating the `573 K` / `750 K` / `821 K` mismatch).
- **Coupled Kozeny–Carman permeability & MHD drag:** replaced independent `beta_k = 0.115` / `decay_frac = 0.696` decay with `K(r_p, eps) = eps * r_p^2 / (4 * k_K)` ($k_K = 5.0$, $K_0 = 1.25\times 10^{-11}\ \mathrm{m}^2$) coupled to fixed-pitch pore-closure porosity `eps(D) = eps_0 * (r_p / r_p0)^2` and self-consistent transverse MHD pressure drop `Delta_P_mhd = Delta_P_cap * Ha_K^2 / (1 + Ha_K^2)` ($\mathrm{Ha}_p = 6.45\text{–}10.60$ at $5\ \mathrm{T}$, correcting the erroneous qualitative claim that $\mathrm{Ha}_p < 1$).
- **Explicit sensitivity labeling:** documented `r_p(D)` ($25.0 \to 15.2\ \mu\mathrm{m}$) as an unvalidated parametric sensitivity hypothesis (not calibrated to irradiated-CPS measurements; Klimenkov et al. 2016 only reports 0.33–0.45% bulk-W cavity density at 1.6 dpa).
- **Direct COMPASS Li CPS validation:** evaluating the zero-tuning Darcy–MHD solver on Dejarnac et al. (2020) COMPASS geometry ($r_p = 75\ \mu\mathrm{m}$, $\varepsilon = 0.60$, $\delta = 1.0\ \mathrm{mm}$, $B_t = 1.4\ \mathrm{T}$, $723\ \mathrm{K}$) yields $13.55\text{–}18.44\ \mathrm{MW/m}^2$ for $L_{\mathrm{wick}} = 30\text{–}35\ \mathrm{mm}$ on the $45\ \mathrm{mm}$ module, bracketing COMPASS's $12\ \mathrm{MW/m}^2$ undamaged and $16\text{–}18\ \mathrm{MW/m}^2$ damaged window. Pristine W-CPS dryout ($24.83\ \mathrm{MW/m}^2$, $SF = 1.66$) is now bounded below EU-DEMO's $26.5\ \mathrm{MW/m}^2$ steady-state design limit (Rindt et al. 2021).
- **Eliminated `13.0 dpa` parity bug:** exact root-found thresholds via `find_dpa_for_safety_factor` give $SF = 1.50$ at `1.52 dpa` and exact $SF = 1.00$ dryout parity at `9.96 dpa` (replacing the stale `dryout_parity_limit_13_0_dpa` JSON key and plot labels).
- **Fixed Vertkov reference:** replaced the wrong FTU liquid-tin DOI (`10.1016/j.fusengdes.2017.01.041`) in `README.md` and `scripts/build_docs.py` with Vertkov et al. (2012), *Fusion Eng. Des.* 87, 1755–1759 (`doi:10.1016/j.fusengdes.2011.10.004`, TJ-II liquid lithium limiter).
- Regenerated `data/raw_simulation_data.csv`, `data/benchmark_summary.json`, and byte-deterministic `figures/figure1_vector.svg` & `figures/figure2_vector.svg`, while preserving `src/solver.py` figure decoupling and expanding the test suite to **20/20 passing**.

## Peer-Reviewed Benchmark Fixtures — 2026-12-24

- Added `data/peer_benchmarks.json`: published CPS heat-flux and pore-geometry reference points from Dejarnac et al. (2020, NME 25, 100801, doi:10.1016/j.nme.2020.100801), Morgan et al. (2017, NME 12, 210-215, doi:10.1016/j.nme.2017.01.017) and Rindt et al. (2021, FED 173, 112812, doi:10.1016/j.fusengdes.2021.112812); the Davison (1968, NASA TN D-4650) liquid-Li surface-tension correlation; and Klimenkov et al. (2016, NME 9, 480-483, doi:10.1016/j.nme.2016.09.010) neutron-irradiated tungsten cavity data. Values were transcribed from publisher abstracts or open-access full texts; nothing was estimated.
- Added `tests/test_peer_benchmarks.py` (8 tests). These are context/comparison checks against published bounds, not experimental validation. They record that the 15.0 MW/m^2 baseline lies between the COMPASS Li CPS undamaged level (12 MW/m^2) and its damage range (16-18 MW/m^2); that the pristine model dryout flux (41.50 MW/m^2) exceeds every published CPS heat-flux point in the fixture; that gamma_LV = 0.350 N/m matches the Davison correlation near 821 K (the code comment says 573 K and the manuscript says ~750 K); and that the implemented dryout curve is an independent exponential in dpa.
- README pytest badge and command comment updated from 11/11 to 19/19.
- No solver, physics, or numerical result was changed.

## Repository Metadata Polish - 2026-12-24

- Added live GitHub Actions CI badge to `README.md`.
- Restored the full standard MIT License text in `LICENSE` (previously truncated), so GitHub detects the license as MIT. The prose/figures licensing note remains in `README.md`.
- Synchronized `CITATION.cff` (author Jacob James Rasmussen, ORCID 0009-0009-7084-6523).
- Added `.zenodo.json` deposition metadata (used by Zenodo for any future archived release).

## Deterministic SVG Output — 2026-12-24 (Final Compliance Cleanup)

- **`scripts/generate_figures.py`**: set `matplotlib.rcParams['svg.hashsalt'] = 'paper-I-liquid-cps-hydrodynamics'` so Matplotlib's internal SVG element IDs are stable across runs, and passed `metadata={"Date": None, "Creator": None}` to every `.svg` `savefig(...)` call so the generation timestamp and Matplotlib creator string are omitted.
- Regenerated the 2 committed `figures/*_vector.svg` file(s). Two consecutive runs produce byte-identical SVGs (identical SHA-256). Compared with the previous committed SVGs, the drawing content is unchanged after normalizing the Matplotlib timestamp/creator metadata and internal element IDs.
- **`data/raw_simulation_data.csv`** refreshed with `python -m src.solver` to the current solver output (49 of 3,006 numeric cells changed; maximum relative difference 4.33e-16, i.e. last-digit floating-point rounding only). A second solver run leaves the working tree unchanged.
- No solver, physics, or numerical result was changed.

## Figure-Source Decoupling — 2026-12-24

### Changed
- **`src/solver.py` no longer writes figures by default.** Previously, running `python src/solver.py` / `python -m src.solver` (including the CI "Run solver verification" step) silently overwrote the committed `figures/*_vector.svg` with legacy solver-side plots of different dimensions and styling. The default solver run now only computes and writes the `data/` CSV/JSON outputs; its numerical results are unchanged.
- The legacy solver-side plotting code is retained but opt-in only: `python -m src.solver --write-figures [--figure-dir DIR]` writes diagnostic plots to a scratch directory (default `scratch/solver_figures/`, now git-ignored) and refuses to write into the committed `figures/` directory.
- **`scripts/generate_figures.py` is the single deterministic builder of the committed `figures/*_vector.svg`** (it uses the same verified physics functions in `src/utils.py` as the solver).

### Added
- **`tests/test_solver_figure_decoupling.py`**: runs `python -m src.solver` and `python src/solver.py` and asserts every committed `figures/*.svg` is byte-for-byte unchanged; also checks that `--figure-dir figures/` is refused and that opt-in diagnostic plots go only to the scratch directory.

## Compliance Pass — 2026-12-24 (GitHub Repository Compliance Checklist)

### Added
- **Scope & Status banner** near the top of `README.md` (tier classification, explicit 0D/1D screening vs. 3D FEM/CFD/MHD validity boundary, MIT code vs. CC BY 4.0 prose/figures licensing note).
- **`pyproject.toml`** (setuptools, `requires-python = ">=3.10"`, CI baseline Python 3.12, `src` package) so `pip install -e .` works without `PYTHONPATH` hacks.
- **`.gitignore`** ignoring `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.venv/`, packaging artifacts, and locally generated `docs/*.pdf` and `figures/*_300dpi.png` (rebuilt via `scripts/build_docs.py` / `scripts/generate_figures.py`; distributed through release archives).
- **`src/constants_loader.py`** and **`tests/test_shared_constants.py`**: load `data/shared_physical_constants.json`, validate schema `v2.1.0`, required SI keys/units and unit conversions, confirm the file is byte-identical to the canonical mirror (SHA-256 `2e3ad1a0…aec`), and assert this repository's solver parameters match the shared reference. Implemented design-point values (ARC-class `a = 1.10 m`) are kept explicitly separate from literature reference values (published ARC `a = 1.13 m`). No solver output was changed.

### Changed
- **CI** (`.github/workflows/python-test.yml`): `actions/checkout@v4`, `actions/setup-python@v5` (`"3.12"`), `pip install -r requirements.txt` + `pip install -e . --no-deps`, shared-constants JSON schema check, `python -m src.constants_loader`, solver run, and `python -m pytest -v`.
- **README**: reproduction commands use `python -m pytest -v`; test count updated from 2/2 to 7/7 (adds 5 shared-constants compliance tests); added Artifact Policy & Licensing section.

## v2.0.0 — 2026-12-23 (Lab-Standard Publication Figures, Typeset PDFs & README Upgrade)

### Upgraded
- Added reproducible `scripts/generate_figures.py` generating 300-DPI PNG and crisp vector SVG publication figures directly from the fixed solvers.
- Rebuilt all `docs/*.pdf` manuscripts and technical artifacts via WeasyPrint with journal-grade typesetting, formatted equations, verified benchmark tables, embedded figures, physical discussions, and peer-reviewed DOIs (exported in release archive).
- Upgraded `README.md` to national-lab standard with badges, governing equations, verified benchmark tables, embedded vector figure previews, and exact reproduction commands.

## v1.1.0 — 2026-12-23 (Cross-Paper Audit vs. Papers II–IV & Unit Tests)

### Verified & Documented
- Audited all constants in `src/utils.py` and `src/solver.py` against Papers II–IV and Martelli et al. (2019). Confirmed Paper I models pure liquid lithium (Li) rather than Pb-17Li, and documented the conservative $\gamma_{LV} = 0.350\text{ N/m}$ reference ($\sim 750\text{ K}$ divertor operating regime per Davison 1968 / Jeppson et al. 1978) in `README.md`.

### Added
- Unit test suite `tests/test_cps.py` verifying monotonic neutron-fluence decay and dryout parity thresholds ($9.8\text{ dpa} \rightarrow \text{SF}=1.50$, $13.0\text{ dpa} \rightarrow \text{SF}=1.00$; *historical erratum: in v1.1.0–v2.0.0 the exponential formula actually gave SF = 1.23 at 13.0 dpa and SF = 1.00 at 16.25 dpa, superseded by the first-principles Darcy–MHD remediation above*).
