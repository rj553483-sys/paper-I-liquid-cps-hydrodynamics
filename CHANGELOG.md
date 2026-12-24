# Changelog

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
- Unit test suite `tests/test_cps.py` verifying monotonic neutron-fluence decay and dryout parity thresholds ($9.8\text{ dpa} \rightarrow \text{SF}=1.50$, $13.0\text{ dpa} \rightarrow \text{SF}=1.00$).
