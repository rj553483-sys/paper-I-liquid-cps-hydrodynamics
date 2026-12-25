# Reproducibility Map — paper-I-liquid-cps-hydrodynamics v2.1.1

Author: Jacob J. Rasmussen — Independent Researcher, Wisconsin, USA (ORCID 0009-0009-7084-6523)

## Environment

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

## Artifact map

| Artifact | Generator | Inputs | Command |
|---|---|---|---|
| `figures/figure1_vector.svg` — Figure 1 | `scripts/generate_figures.py` | `src/solver.py`, `src/utils.py`, `data/shared_physical_constants.json` | `python scripts/generate_figures.py` |
| `figures/figure2_vector.svg` — Figure 2 | `scripts/generate_figures.py` | `src/solver.py`, `data/raw_simulation_data.csv` | `python scripts/generate_figures.py` |
| Manuscript Section 3 results table | `scripts/build_docs.py` | `data/benchmark_summary.json`, `src/solver.py` | `python scripts/build_docs.py` |
| `docs/Main_Manuscript.pdf` and companion PDFs | `scripts/build_docs.py` | `figures/*_vector.svg` | `python scripts/build_docs.py` |

v2.1.1 changes Section 3 table header/column alignment only; reported values are unchanged.
