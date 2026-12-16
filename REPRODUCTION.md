# About this reproduction

This repository is a fork of Adam H. Sobel's [atlantic_tc_attribution](https://github.com/ahs129/atlantic_tc_attribution) (doi:[10.5281/zenodo.24759806](https://doi.org/10.5281/zenodo.24759806)), converted to a [Calkit](https://calkit.org) project by Pete Bachant. The original analysis was built largely by an AI agent (see the paper's Use of AI Tools section), and this fork modifies it to explore ways to make agent-created science easier to understand, verify, and validate. [docs/calkit-understanding.md](docs/calkit-understanding.md) is the design note behind it. It is not affiliated with or endorsed by the original author. The analysis, data, and paper are his; the `main` branch matches his repository, and the changes made here are on the `calkit` branch.

## What was changed
- `calkit.yaml` defines the environments and a pipeline that runs every step, from the data downloads to the paper PDF, so `calkit run` rebuilds whatever is out of date.
- The analysis writes its results to JSON (`outputs/*.json`), and the paper reads every number, both tables, and the figure from those outputs with `\ckvalue` and `\ckfigure`, instead of having them typed in. The text is otherwise the author's, with three approximate values ("~30%" and "about 30%") still typed.
- Two stages were added so that statements in the paper have a source: `robustness` (the detrending and end-year checks, previously one-off results in `docs/notes.md`) and `datasets` (ranges across the three SST datasets).
- `calkit.yaml` lists the questions the analysis answers, each with its evidence from the pipeline and, where an approach was chosen over alternatives, the rationale. `calkit check questions` checks the answers against the current outputs.

## What was found
Rebuilt from the primary data sources, the pipeline gives the same numbers the paper reports. Tracing each number to the output it comes from turned up three statements whose wording doesn't match its source. They are left as written in the paper:
- The abstract says sensitivities fit on 1950–1979 predict 85–104% of the post-1980 trend "for MDR-based indices". Two of the four MDR-based indices give that; MDR − global 60°S–60°N and MDR − S. Atl. 0–20°S give 77% and 53% (Table 1).
- §3.1 says high-pass filtering, first differencing, or OLS on detrended ln(ACE) give β_A from 1.02 to 1.36 K⁻¹. Those three give 1.17–1.36; the lower end, 1.02, comes from fitting with no detrending at all (`outputs/robustness_rebuilt.json`).
- §3.3 says the direct Pacific term contributes −1% "of the forward prediction". That value is a share of the observed trend, not of the prediction.

These are notes from the reproduction, not corrections by the author.
