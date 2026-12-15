# Atlantic hurricane trend attribution: project handoff

## Goal
Attribute the post-1980 upward trend in North Atlantic TC activity to two drivers:
- (a) **RSST**: rising MDR SST relative to the tropical mean (or to the South Atlantic)
- (b) **RN34**: a trend toward a more La Niña-like equatorial Pacific

Next, split (a) into its aerosol, GHG, and internal parts.

## Status
The first pass (Cowork sandbox, offline) has been rebuilt as a reproducible `uv` package, `src/tcattr`. On the frozen first-pass data it reproduces every key result below exactly; on data rebuilt from primary sources it agrees to within about 1 percentage point. The first-pass outputs are `attribution_writeup.md`, `fig_attribution.png`, and `Atlantic_TC_attribution_AGU.pptx`. The original scripts in `code/` are kept for reference only and are superseded.

## How to run
This is a Calkit project. `calkit.yaml` defines the environments (`main`: uv; `tex`: TeX Live) and the pipeline: `fetch-data` → `report`, `report-legacy`, `oos`, `indices` (each over rebuilt/hadisst/cobe), `robustness`, `figure` → `datasets` → `paper`, plus `deck` and `forced`. `calkit run` reruns what's stale; `calkit status` lists it. Edit `calkit.yaml`, never `dvc.yaml`. `report`, `oos`, `indices`, `robustness` and `datasets` write JSON (`outputs/*.json`). The paper reads every result and the figure from those outputs with `\ckvalue` and `\ckfigure` (never type a number into `paper/grl_paper.tex`), and the `questions` in `calkit.yaml` cite them, with a `rationale` for each choice between alternatives; after a run, `calkit check questions`. The `%` and `+` formats the paper uses need Calkit with calkit/calkit#2408.

The underlying commands:
```
uv run tcattr fetch                       # download HURDAT2, ERSSTv5 (OPeNDAP subset), CPC RONI -> data/processed
uv run tcattr report [--source legacy|hadisst|cobe]  # key results -> outputs/key_results_<source>.md
uv run tcattr figure                      # -> outputs/fig_attribution_<source>.png
uv run tcattr oos                         # out-of-sample tests -> outputs/out_of_sample_<source>.md
uv run tcattr indices                     # Atlantic-index grid -> outputs/atlantic_index_variants_<source>.md (rebuilt only)
uv run tcattr forced --model CanESM5      # CMIP6 forced/internal split of RSST -> outputs/forced_split_<model>.md, fig_forced_<model>.png
uv run tcattr deck                        # AGU talk -> outputs/Atlantic_TC_attribution_AGU_<source>.pptx (~90 s)
uv run pytest                             # regression tests against the key results below
```
Modules:
- `config` (paths, pinned URLs, regions)
- `hurdat`, `ersst`, `roni`, `fetch` (data)
- `model` (statsmodels GLM, attribution, mediation, bootstrap)
- `analysis` (all headline numbers)
- `oos` (out-of-sample tests)
- `indices` (grid of Atlantic region × reference region)
- `cmip6` (DAMIP runs from Pangeo/ESGF -> regional SST tables in `data/processed/cmip6/`), `forced` (scaling regression, perfect-model test, unscaled trends)
- `deck` (python-pptx talk with native charts and tables; every number is computed live)
- `figure`, `cli`

## Data
`data/legacy/` holds the frozen first-pass tables, which are the regression baseline. `data/processed/` holds the same tables rebuilt by `tcattr fetch`; `manifest.json` records the source URLs and sha256 checksums. `data/raw/` holds the downloads and is gitignored.

Rebuild notes:
- **HURDAT2** (pinned `hurdat2-1851-2025-092326.txt`):
  - ACE is the sum of vmax² at synoptic times for TS/HU/SS fixes ≥34 kt. Named-storm counts include subtropical storms, to match the CSU table.
  - Only Atlantic-side fixes count. A divide line along the Central American isthmus drops East Pacific portions (e.g. Bonnie 2022).
  - Since 1980, the counts are identical to the CSU table; ACE differs by <3% in a few years because of HURDAT2 revisions.
  - Before 1976, the values differ more, because the reanalysis now extends through 1975.
- **ERSSTv5:** the OPeNDAP request is fetched in 5-year chunks, because one large request silently returned all zeros. The result matches the legacy table to 0.0006 K.
- **RONI:** identical to the legacy table.
- **HadISST1.1** (alternative SST; `--source hadisst`): the Met Office netCDF (`HadISST_sst.nc.gz`, academic use only) is subset to 62S–62N, 1950–2025 and built into `hadisst_seasonal.csv` with the same regions and code as ERSST. Sea-ice flags (−1000) are set to −1.8 °C. TC and RONI tables are shared with the rebuilt set.
- **COBE-SST2** (alternative SST; `--source cobe`): JMA analysis served by PSL THREDDS (`Datasets/COBE2/sst.mon.mean.nc`), fetched with the ERSST code into `cobe2_seasonal.csv`; values below −1.8 °C (under ice) floored to −1.8.

Table descriptions:
- `atlantic_tc.csv`: annual ACE and TS/HU/MH counts, 1950–2025. The legacy version came from the CSU/HURDAT2 table on Wikipedia's ACE page; the rebuilt version comes from HURDAT2 directly.
- `ersst5_seasonal.csv`: ERSSTv5 regional means for ASO (Aug–Oct) and JASO (Jul–Oct), 1950–2025. These are cos(lat)-weighted area means from PSL THREDDS (`Datasets/noaa.ersst.v5/sst.mnmean.nc`), ocean points only. Regions:
  - `mdr`: 10–20N, 80–20W
  - `mdr2`: 10–25N, 80–20W
  - `trop20`: 20S–20N, all longitudes
  - `trop30`: 30S–30N, all longitudes
  - `satl`: 0–20S, 30W–10E
  - `n34`: 5S–5N, 170–120W
  - `natl`: 0–60N, 100W–0, Atlantic-basin mask; includes the Gulf of Mexico and Caribbean; excludes the Pacific, Hudson Bay, Great Lakes, and Mediterranean (rebuilt data only)
  - `satl60`: 0–60S, 70W–20E, with the Chilean Pacific coast masked (rebuilt data only)
  - `glob60`: 60S–60N, all longitudes; this is the reference for the Trenberth & Shea (2006) AMO (rebuilt data only)
  - The ERSST subset is now 62S–62N. Detrended `natl` ASO correlates 0.88 with PSL's AMO (0.75 for `mdr`).
- `data/cpc_roni_aso.csv`: CPC's official RONI for ASO, 1980–2025. It is used as a check: it correlates 0.996 with our RN34.

## Method (`src/tcattr/model.py`)
- **Predictors:**
  - RSST = mdr − trop20 (alternative: mdr − satl)
  - RN34 = n34 − trop20 (unscaled; CPC's RONI applies a variance rescaling)
- **Sensitivities:** log-link quasi-Poisson regression of activity on [RSST, RN34, year]. Including the year term means the coefficients come from detrended covariability.
- **Attribution:** each predictor's contribution = its coefficient × its linear trend. This is compared with the observed trend from a Poisson regression of activity on year.
- **Uncertainty:** moving-block bootstrap (block length 5, 2000 resamples), reporting 5–95% ranges.

## Key results (regression tests in `tests/test_key_results.py`)
Baseline: 1980–2025, ASO, trop20, legacy data. The rebuilt data give ACE shares of 98%/13% (MDR − satl: 52%/33%); all other headline numbers are unchanged.
- **Predictor trends:**
  - RSST: +0.130 K/decade
  - RN34: −0.141 K/decade
  - Correlation between them: −0.54 raw, −0.51 detrended
- **ACE:**
  - Coefficients: 1.047 per K (RSST), −0.136 per K (RN34)
  - Observed ln(ACE) trend: 0.139 per decade
  - Shares of the trend: RSST 97%, RN34 14%
- **Same, with mdr − satl as the Atlantic predictor:** RSST 51%, RN34 34%.
- **RN34 coefficient alone:** −0.31 per K, versus −0.14 per K when RSST is also in the model.
- **Mediation:** detrended regression of RSST on RN34 gives γ = −0.17. That implies ~18% of the RSST trend comes via the Pacific, which raises the Pacific share to ~31%.
- **Other metrics (RSST / RN34 shares):**
  - Hurricanes: 109% / 21%
  - Major hurricanes: 62% / 15%
  - Named storms: 48% / 6%

## Known issues
- Resolved in the rebuild: hard-coded sandbox paths, the hand-rolled IRLS (now a statsmodels GLM; quasi-Poisson leaves the coefficients unchanged), and the browser-based data pulls.
- `code/build_deck.js` still depends on the sandbox pptx skill and `/tmp/ts.json`. It is not part of the pipeline.
- The Atlantic/East Pacific divide in `hurdat.py` is a hand-drawn approximation.

## Non-overlapping decomposition (done; added in response to peer review, 2026-10-29)
`model.decompose`: Atlantic net = β_A(dRSST/dt − γ dRN34/dt); Pacific total = (β_P + β_A γ) dRN34/dt (= β_RN34-alone × RN34 trend); plus the fitted time term δ. These sum to ≈ the observed trend. Ranges use component / point observed trend (`bootstrap_decomposition`).
- **Rebuilt ERSST, baseline:** Atlantic net 80% [22, 182], Pacific total 31% [7, 63] (P>0 = 0.98), time term −11%. MDR − S. Atl. 0–60S: 90% / 30% / −16%.
- Pacific total is 30–31% for all 8 indices *by construction* (it doesn't depend on the Atlantic index). HadISST: 24% [0, 52]; COBE: 31% [4, 60].
- Block lengths 3–10 give the same Pacific range. Gamma GLM β = 1.15 / −0.19; OLS ln(ACE) 1.17 / −0.17.
- Out of sample, the 1950–79 RN34-alone β (−0.12) implies a Pacific total of only 12% (9–13% across datasets): the OOS test supports the Atlantic sensitivity, not the size of the Pacific share.
- Paper (`paper/`) now uses this split; Figure 1b shows it for MDR − trop and MDR − S. Atl. 0–60S.

## Out-of-sample results (done; rebuilt data, ACE, MDR − trop20)
Method: fit the sensitivities in one period and multiply them by the other period's predictor trends. Uncertainty comes from independent block bootstraps of each period. Trends below are ln(ACE) per decade.

- **Forward (fit 1950–79, predict 1980–2025):**
  - β = 0.94 ± 0.44 (RSST), 0.01 ± 0.13 (RN34)
  - Predicted +0.119 [5–95%: +0.069, +0.259] vs. observed +0.140, i.e. 85%
- **Reverse (fit 1980–2025, hindcast 1950–79):**
  - 1950–79 trends: RSST −0.165, RN34 +0.009 K/decade
  - Predicted −0.176 vs. observed −0.229, i.e. 77%
- **Other metrics:** hurricanes and major hurricanes are predicted within the ranges in both directions. Named storms fail: forward prediction 0.00 vs. observed +0.17, consistent with detection changes.
- **The RN34 sensitivity is unstable:** ~0 before 1980 (−0.12 alone) vs. −0.13 after (−0.30 alone). The Pacific share therefore rests on post-1980 data.
- **MDR − satl predicts only ~53% of the trend out of sample.**
- The legacy data give nearly identical results.

## Atlantic-index sensitivity (done; `tcattr indices`, ACE, 1980–2025)
The grid is Atlantic region {MDR, N. Atlantic 0–60N} × reference {20S–20N, global 60S–60N, S. Atl. 0–20S, S. Atl. 0–60S}. RN34 is fixed throughout.

- **The total Pacific share is 30–31% in all eight versions.** It equals the RN34-only regression (β ≈ −0.30). The direct share (10–34%) depends only on how correlated the Atlantic index is with RN34; that correlation ranges from −0.66 to +0.18.
- **The Atlantic share is 52–127%, and the 5–95% bootstrap ranges are very wide** (e.g. 25–251% for the baseline).
- **MDR-based indices are stable out of sample.** MDR − S. Atl. 0–60S is the cleanest: corr with RN34 is −0.05, β is 0.75 (1950–79) vs 0.78 (1980–2025), and OOS fwd/rev = 104%/102%. Its in-sample shares are 91% Atlantic / 29% Pacific.
- **N. Atlantic (0–60N) indices fail the forward test.** β before 1980 is ≈ 0 (−0.10 to 0.45), even for 0–30N alone, so OOS fwd = 4–66%. Only the MDR box carries a stable interannual signal.
- **The S. Atl. 0–20S reference gives the smallest β and OOS ≈ 36–53%.** It also has the largest variance, probably from Atlantic Niño/Benguela noise that attenuates β.

## SST-dataset sensitivity (ACE, 1980–2025)
| | ERSSTv5 | HadISST1.1 | COBE-SST2 |
|---|---|---|---|
| RN34 trend 1980–2025 / 1950–2025 (K/decade) | −0.141 / −0.049 | −0.110 / −0.065 | −0.140 / −0.064 |
| RSST trend 1980–2025 | +0.130 | +0.128 | +0.139 |
| β RSST / β RN34 (RN34 alone) | 1.06 / −0.13 (−0.30) | 1.01 / −0.16 (−0.31) | 0.94 / −0.14 (−0.30) |
| Baseline: Atlantic / Pacific direct / Pacific total | 98 / 13 / 31% | 92 / 13 / 24% | 93 / 14 / 31% |
| MDR − S. Atl. 0–60S: Atlantic / Pacific | 91 / 29% | 89 / 24% | 104 / 27% |
| Pacific total, all 8 indices | 30–31% | 24–25% | 30–31% |
| Out of sample, baseline fwd / rev | 85 / 77% | 100 / 74% | 106 / 52% |
| Out of sample, MDR − S. Atl. 0–60S fwd / rev | 104 / 102% | 82 / 90% | 113 / 71% |

- HadISST is the outlier post-1980: its tropical mean warms less (+0.094 vs +0.118 ERSST, +0.130 COBE), shrinking the relative Niño3.4 trend. Over 1950–2025, HadISST and COBE are both more La Niña-like than ERSST.
- The Atlantic side is robust across datasets. Whole-North-Atlantic indices fail the forward out-of-sample test in all three.

## Next steps
1. ~~Out-of-sample test~~ (done, see above).
2. **Aerosol split of RSST — PAUSED (2026-10-07) after the first model:**
   - Availability survey: `outputs/cmip6_damip_availability.md`. Only CanESM5, GISS-E2-1-G and MIROC6 have every single-forcing run through 2025; ~9 more reach 2020.
   - CanESM5 done (p1 physics; 10 members to 2025, 15–25 to 2020). Model `ts` uses ocean cells only (land fraction < 50%) and is floored at −1.8 °C under sea ice.
   - **The scaling regression (TLS) fails for CanESM5:** factors are implausible and the perfect-model test fails, because the forced RSST signals (0.01–0.04 K/decade) are small next to internal trend spread (~0.04) and similar in shape.
   - **Unscaled CanESM5 trends, 1980–2025:** aerosol ≈ +0.04 K/decade for both indices (≈ 31% / 26% of observed RSST). All forcings: +0.057 for MDR − trop (44% of observed; obs above the 95th percentile of members) vs +0.140 for MDR − S. Atl. 0–60S (85%).
   - The model's forced response lacks the observed 1960s–80s RSST dip and recovery.
   - Options when resuming: (1) unscaled responses across models, with model spread as uncertainty; (2) a better-posed scaling (absolute regional SSTs, 2 signals, 5-yr means), kept only if it passes the perfect-model test. Then MIROC6 next.
   - Original plan:
   - Compute the same RSST index from CMIP6 DAMIP ensemble means (hist-aer, hist-GHG, hist-nat, extended to 2025 with the ssp245-aer/GHG/nat runs). Use Amon `ts` masked with `sftlf` on the regular atmosphere grid, to avoid native ocean grids.
   - Regress the observed RSST on the three forced series over 1950–2025 to get scaling factors. The aerosol share of the post-1980 RSST trend is the aerosol scaling factor × the hist-aer trend.
   - Check against the CESM2 single-forcing large ensemble, which also gives internal spread.
   - Access options: ESGF (OPeNDAP/wget) or the Pangeo CMIP6 cloud catalog via intake-esm.
3. **Combine:** aerosol share of the ACE trend = aerosol share of the RSST trend × the RSST sensitivity.
4. **Caveats:** most CMIP models lack the observed La Niña-like trend, which may bias their tropical-mean SST. Separating forced aerosol response from AMV remains contested (Booth et al. 2012 vs Zhang et al. 2013).

## Files
- `src/tcattr/`: the pipeline (see "How to run")
- `tests/test_key_results.py`: regression tests
- `data/legacy/`, `data/processed/`, `data/raw/`: see "Data"
- `outputs/`: everything the pipeline generates: the report, out-of-sample tables, figure, and AGU deck
- `attribution_writeup.md`, `fig_attribution.png`, `Atlantic_TC_attribution_AGU.pptx`: first-pass write-up, figure, and talk
- `code/`: the first-pass scripts (superseded; `build_deck.js` builds the deck)

## Session history
See `docs/notes.md` for the reasoning and one-off results behind the current state, and `docs/session_*_transcript.md` for full conversation transcripts.
