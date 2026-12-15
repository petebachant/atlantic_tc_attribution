"""Sensitivity of the attribution to the Atlantic index: Atlantic region x reference region.

RN34 (Nino3.4 - 20S-20N mean) is held fixed throughout.
"""
import itertools

import numpy as np
import pandas as pd

from . import model as m
from .data import load
from .oos import EARLY, LATE

ATL = {"mdr": "MDR (10-20N)", "natl": "N. Atlantic (0-60N)"}
REF = {"trop": "tropical mean (20S-20N)", "glob60": "global mean (60S-60N)",
       "satl": "S. Atlantic (0-20S)", "satl60": "S. Atlantic (0-60S)"}


def grid(source="rebuilt", nb=1000, y0=1980):
    sst, tc, _ = load(source)
    rows = []
    for atl, ref in itertools.product(ATL, REF):
        d = m.build(sst, tc, atl=atl, ref=ref)
        dp = m.period(d, y0)
        t = dp.year.values
        a = m.attribute(dp, "ACE")
        md = m.mediation(dp)
        dec = m.decompose(dp)
        row = dict(atl=atl, ref=ref,
                   b_rsst=a.beta[0], se_rsst=a.fit.bse[1], b_rn34=a.beta[1], se_rn34=a.fit.bse[2],
                   b_rn34_alone=m.single_predictor_beta(dp, "ACE", "RN34"),
                   trend_rsst=10 * a.trend[0], sd_rsst=m.detrend(dp.RSST.values, t).std(),
                   corr_detr=np.corrcoef(m.detrend(dp.RSST.values, t),
                                         m.detrend(dp.RN34.values, t))[0, 1],
                   gamma=md["gamma"], ace_rsst=a.share[0], ace_rn34=a.share[1],
                   ace_pac_total=md["pacific_share_total"],
                   ace_atl_indep=dec["atl_indep"] / dec["obs"], ace_resid=dec["resid"] / dec["obs"],
                   r2_dev=1 - a.fit.deviance / a.fit.null_deviance)
        for k in ("HU", "MH", "TS"):
            s = m.attribute(dp, k).share
            row[f"{k.lower()}_rsst"], row[f"{k.lower()}_rn34"] = s
        if nb:
            c, ob = m.bootstrap(dp, "ACE", nb=nb)
            row["ace_rsst_ci"] = np.percentile(c[:, 0] / ob, [5, 95])
            row["p_rn34_pos"] = np.mean(c[:, 1] > 0)
            cd, _ = m.bootstrap_decomposition(dp, "ACE", nb=nb)
            row["ace_atl_indep_ci"] = np.percentile(cd[:, 0] / dec["obs"], [5, 95])
            row["ace_pac_total_ci"] = np.percentile(cd[:, 1] / dec["obs"], [5, 95])
        early, late = m.period(d, *EARLY), m.period(d, *LATE)
        for lab, (fit, pred) in (("fwd", (early, late)), ("rev", (late, early))):
            o = m.out_of_sample(fit, pred, "ACE", nb=0)
            row[f"oos_{lab}"] = o["predicted"] / o["observed"]
            row[f"oos_{lab}_b"] = o["beta_fit"]
        rows.append(row)
    return pd.DataFrame(rows)


RANGE_FIELDS = ("b_rsst", "corr_detr", "ace_rn34", "ace_pac_total", "ace_atl_indep", "ace_resid",
                "oos_fwd", "oos_rev")


def to_dict(g):
    """The grid keyed by "<atl>_<ref>", e.g., "mdr_trop", with the range of each quantity over
    all eight indices and over those for each Atlantic region, for citing ranges directly."""
    rows = {f"{r.atl}_{r.ref}": {k: v for k, v in r.items() if k not in ("atl", "ref")}
            for _, r in g.iterrows()}

    def ranges(sub):
        out = {k: [sub[k].min(), sub[k].max()] for k in RANGE_FIELDS}
        for k in ("ace_atl_indep_ci", "ace_pac_total_ci"):
            if k in sub:
                lo, hi = np.stack(sub[k].values).T
                out[k] = [lo.min(), hi.max()]
        return out

    summary = {"all": ranges(g), **{atl: ranges(g[g.atl == atl]) for atl in ATL}}
    return {"indices": rows, "range": summary}


def format_table(g, source):
    p = lambda x: f"{100 * x:.0f}%"
    ci2 = lambda r, k: (f" [{p(r[k][0])}, {p(r[k][1])}]" if k in r and isinstance(r[k], np.ndarray)
                        else "")
    L = [f"# Atlantic-index sensitivity ({source} data, ASO, 1980-2025)", "",
         "RN34 = Nino3.4 - 20S-20N mean throughout. Shares are fractions of the observed "
         "ln(ACE) trend. 'Pac. total' adds the RN34 -> RSST pathway (mediation). OOS = predicted/"
         "observed ACE trend when fitting on 1950-79 and predicting 1980-2025 (fwd) or the "
         "reverse (rev). Non-overlapping split: 'Atl. net' = Atlantic net of the Pacific-related "
         "part of RSST; Atl. net + Pac. total + time term ~ 100%. Its brackets are 5-95% ranges "
         "of the component divided by the observed trend; the older 'ACE: Atl.' brackets divide "
         "by each resample's own trend.", "",
         "| Atlantic region | Reference | β RSST | β RN34 (alone) | RSST trend K/dec | "
         "detr. corr w/ RN34 | ACE: Atl. | ACE: Pac. | Pac. total | HU Atl./Pac. | "
         "MH Atl./Pac. | TS Atl./Pac. | OOS fwd | OOS rev | Atl. net | Pac. total [5-95%] | "
         "time term |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in g.iterrows():
        ci = (f" [{p(r.ace_rsst_ci[0])}, {p(r.ace_rsst_ci[1])}]" if "ace_rsst_ci" in r
              and isinstance(r.ace_rsst_ci, np.ndarray) else "")
        L.append(f"| {ATL[r.atl]} | {REF[r.ref]} | {r.b_rsst:.2f} ± {r.se_rsst:.2f} | "
                 f"{r.b_rn34:.2f} ({r.b_rn34_alone:.2f}) | {r.trend_rsst:+.3f} | "
                 f"{r.corr_detr:+.2f} | {p(r.ace_rsst)}{ci} | {p(r.ace_rn34)} | "
                 f"{p(r.ace_pac_total)} | {p(r.hu_rsst)}/{p(r.hu_rn34)} | "
                 f"{p(r.mh_rsst)}/{p(r.mh_rn34)} | {p(r.ts_rsst)}/{p(r.ts_rn34)} | "
                 f"{p(r.oos_fwd)} | {p(r.oos_rev)} | {p(r.ace_atl_indep)}{ci2(r, 'ace_atl_indep_ci')} | "
                 f"{p(r.ace_pac_total)}{ci2(r, 'ace_pac_total_ci')} | {p(r.ace_resid)} |")
    return "\n".join(L)
