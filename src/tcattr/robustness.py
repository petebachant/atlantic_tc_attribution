"""Alternatives to the baseline choices, run so the choices can be justified with results.

Two checks, both for ACE over 1980-2025 with each of two Atlantic indices:

- How the trend is removed before estimating sensitivities. The baseline fits a linear time
  term alongside the raw predictors; the alternatives detrend explicitly, filter, difference,
  or don't detrend at all. Shares are each variant's sensitivity times the raw predictor trend,
  as a fraction of the observed trend.
- Ending the record in 2020 instead of 2025.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

from . import model as m
from .data import load

REFS = ("trop", "satl60")


def _highpass(v, window=11):
    """Departure from a centered running mean, i.e., an 11-yr high-pass filter."""
    s = pd.Series(np.asarray(v, float))
    return (s - s.rolling(window, center=True, min_periods=1).mean()).values


def detrending(d, resp="ACE"):
    """[RSST, RN34] sensitivities and shares of the observed trend for each way of removing
    the trend."""
    t = d.year.values.astype(float)
    tc = t - t.mean()
    base = m.attribute(d, resp)
    y = d[resp].values.astype(float)
    ly = np.log(y)
    X = d[["RSST", "RN34"]].values
    Xd = np.column_stack([m.detrend(X[:, i], t) for i in range(2)])
    Xh = np.column_stack([_highpass(X[:, i]) for i in range(2)])

    def ols(yy, XX):
        return sm.OLS(yy, sm.add_constant(XX)).fit().params[1:3]

    betas = {
        "time_term": base.beta,
        "detrended_time_term": m.glm(np.column_stack([Xd, tc]), y).params[1:3],
        "detrended_no_time_term": m.glm(Xd, y).params[1:3],
        "ols_detrended_log": ols(m.detrend(ly, t), Xd),
        "highpass_ols": ols(_highpass(ly), Xh),
        "first_difference_ols": ols(np.diff(ly), np.diff(X, axis=0)),
        "none": m.glm(X, y).params[1:3],
    }
    out = {k: dict(beta=b, share=b * base.trend / base.obs) for k, b in betas.items()}
    alt = [k for k in betas if k != "time_term"]
    out["range"] = dict(beta_rsst=[min(betas[k][0] for k in alt), max(betas[k][0] for k in alt)],
                        beta_rn34=[min(betas[k][1] for k in alt), max(betas[k][1] for k in alt)])
    return out


def end_year(d, y1, resp="ACE"):
    """The baseline numbers with the record ending in `y1`."""
    dp = m.period(d, 1980, y1)
    a = m.attribute(dp, resp)
    dec = m.decompose(dp, resp)
    return dict(obs_dec=10 * a.obs, share=a.share, pac_total=dec["pac_total"] / dec["obs"],
                atl_indep=dec["atl_indep"] / dec["obs"])


def run(source="rebuilt"):
    sst, tc, _ = load(source)
    res = {}
    for ref in REFS:
        d = m.build(sst, tc, ref=ref)
        res[ref] = dict(detrending=detrending(m.period(d, 1980)), end_2020=end_year(d, 2020))
    return res


def format_table(res, source):
    p = lambda x: f"{100 * x:.0f}%"
    L = [f"# Robustness checks ({source} data, ACE, ASO, 1980-2025)", "",
         "## Removing the trend", "",
         "Sensitivities per K (RSST / RN34), then shares of the observed ln(ACE) trend.", "",
         "| Approach | " + " | ".join(f"{r}: beta | {r}: shares" for r in REFS) + " |",
         "|---|" + "---|---|" * len(REFS)]
    for k in res[REFS[0]]["detrending"]:
        if k == "range":
            continue
        cells = []
        for ref in REFS:
            x = res[ref]["detrending"][k]
            cells += [f"{x['beta'][0]:.2f} / {x['beta'][1]:.2f}",
                      f"{p(x['share'][0])} / {p(x['share'][1])}"]
        L.append(f"| {k} | " + " | ".join(cells) + " |")
    L += ["", "## Record ending in 2020", ""]
    for ref in REFS:
        x = res[ref]["end_2020"]
        L.append(f"- {ref}: ln(ACE) trend {x['obs_dec']:+.3f}/decade; shares "
                 f"{p(x['share'][0])} / {p(x['share'][1])}; Pacific total {p(x['pac_total'])}")
    return "\n".join(L)
