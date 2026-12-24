# Changelog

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
