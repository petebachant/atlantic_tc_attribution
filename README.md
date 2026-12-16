# Atlantic hurricane trend attribution (`tcattr`)

> **This is a reproduction, not the original.** It is a fork of Adam H. Sobel's [atlantic_tc_attribution](https://github.com/ahs129/atlantic_tc_attribution), modified by Pete Bachant as a [Calkit](https://calkit.org) project to explore ways to make agent-created science easier to understand, verify, and validate. It is not affiliated with or endorsed by the author. See [REPRODUCTION.md](REPRODUCTION.md) for what was changed and found.

Code and data for the preprint *Relative Atlantic Warming and a La Niña-Like Pacific Trend in the Post-1980 Increase in North Atlantic Hurricane Activity: A Statistical Decomposition* (A. H. Sobel). The manuscript is in [`paper/`](paper/).

The analysis splits the 1980–2025 upward trend in North Atlantic accumulated cyclone energy (ACE) between two predictors:
- **RSST**: sea surface temperature (SST) in the Main Development Region (MDR, 10–20N, 80–20W) relative to the tropical mean (20S–20N)
- **RN34**: Niño-3.4 SST relative to the tropical mean

The sensitivities come from a log-link quasi-Poisson regression of activity on both predictors plus a linear time term. Each predictor's contribution is its sensitivity times its linear trend. Uncertainty comes from a moving-block bootstrap. The out-of-sample tests fit the sensitivities on 1950–1979 and predict 1980–2025, and the reverse.

## Running it
Requires [uv](https://docs.astral.sh/uv/) and Python ≥ 3.12.

The project is a [Calkit](https://calkit.org) project: `calkit.yaml` defines the environments and a pipeline that rebuilds every output, from the data downloads to the paper PDF. `calkit run` runs whatever is out of date, and `calkit status` shows what that is. The individual steps can also be run directly:

```
uv run tcattr fetch                                  # download HURDAT2, ERSSTv5, HadISST, COBE-SST2, CPC RONI -> data/processed
uv run tcattr report [--source legacy|hadisst|cobe]  # key results -> outputs/key_results_<source>.md
uv run tcattr figure                                 # main figure
uv run tcattr oos                                    # out-of-sample tests
uv run tcattr indices                                # sensitivity to the choice of Atlantic index
uv run pytest                                        # regression tests of the key numbers
```

`data/processed/` already holds the processed tables, so `fetch` is needed only to rebuild them from the primary sources. `data/processed/manifest.json` lists every source URL and its sha256 checksum.

## Data sources
- **HURDAT2** (NOAA National Hurricane Center): file `hurdat2-1851-2025-092326.txt`
- **ERSSTv5** and **COBE-SST2**: NOAA PSL THREDDS server
- **HadISST1.1**: Met Office Hadley Centre. It is released for non-commercial use under the UK Non-Commercial Government Licence; this repository contains only regional seasonal means derived from it.
- **CPC RONI**: NOAA Climate Prediction Center

## Layout
- `src/tcattr/`: the pipeline (data retrieval, regression, attribution, bootstrap, out-of-sample tests, figures)
- `tests/`: regression tests against the published numbers
- `data/legacy/`: frozen first-pass tables; `data/processed/`: tables rebuilt from primary sources
- `outputs/`: generated reports and figures
- `paper/`: the manuscript (LaTeX, AGU template) and its figures
- `code/`, `attribution_writeup.md`: first-pass scripts and write-up, superseded by `src/tcattr`
- `src/tcattr/cmip6.py`, `forced.py`: exploratory CMIP6 single-forcing analysis, not used in the paper

This code was written with substantial assistance from Claude (Anthropic); see the paper's "Use of AI Tools" section.

## License
MIT; see [LICENSE](LICENSE). Archived on Zenodo: [doi:10.5281/zenodo.24759806](https://doi.org/10.5281/zenodo.24759806) (all versions). To cite the code, see [CITATION.cff](CITATION.cff).
