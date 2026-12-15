"""All headline numbers in one place (used by the CLI report and the regression tests)."""
import numpy as np

from . import model as m
from .data import load
from .oos import EARLY


def key_results(source="rebuilt", y0=1980, nboot=0):
    sst, tc, roni = load(source)
    d = m.period(m.build(sst, tc), y0)
    t = d.year.values
    r = {}

    r["trend_RSST_dec"] = 10 * m.slope(d.RSST, t)
    r["trend_RN34_dec"] = 10 * m.slope(d.RN34, t)
    # The tropical mean both indices are referenced to, and RN34 over the whole record
    trop = sst[(sst.year >= y0)]
    r["trend_trop20_dec"] = 10 * m.slope(trop.trop20_ASO, trop.year)
    d_all = m.period(m.build(sst, tc), 1950)
    r["trend_RN34_1950_dec"] = 10 * m.slope(d_all.RN34, d_all.year)
    r["corr_raw"] = np.corrcoef(d.RSST, d.RN34)[0, 1]
    r["corr_detrended"] = np.corrcoef(m.detrend(d.RSST.values, t), m.detrend(d.RN34.values, t))[0, 1]

    for k in m.METRICS:
        a = m.attribute(d, k)
        r[k] = dict(beta=a.beta, se=a.fit.bse[1:3], trend_dec=10 * a.trend,
                    contrib_dec=10 * a.contrib, obs_dec=10 * a.obs, share=a.share,
                    # The observed trend as a percentage change per decade
                    obs_pct_dec=np.expm1(10 * a.obs))
    r["beta_RN34_alone"] = m.single_predictor_beta(d, "ACE", "RN34")
    r["mediation"] = m.mediation(d)

    variants = {
        "satl": m.build(sst, tc, ref="satl"),
        "JASO": m.build(sst, tc, season="JASO"),
        "trop30": m.build(sst, tc, trop="trop30"),
        "cpc_roni": m.build(sst, tc, roni=roni),
    }
    var_att = {k: m.attribute(m.period(v, y0), "ACE") for k, v in variants.items()}
    r["variants"] = {k: a.share for k, a in var_att.items()}
    r["variant_detail"] = {k: dict(beta=a.beta, se=a.fit.bse[1:3], trend_dec=10 * a.trend,
                                   contrib_dec=10 * a.contrib, obs_dec=10 * a.obs, share=a.share)
                           for k, a in var_att.items()}
    full = m.build(sst, tc)
    sy_att = {s: m.attribute(m.period(full, s), "ACE") for s in (1970, 1975, 1980, 1985)}
    r["start_year"] = {s: a.share for s, a in sy_att.items()}
    r["start_year_detail"] = {s: dict(beta=a.beta, se=a.fit.bse[1:3], trend_dec=10 * a.trend,
                                      share=a.share) for s, a in sy_att.items()}

    # Non-overlapping decomposition and alternative estimators, for the baseline index and
    # MDR - S. Atlantic 0-60S
    dec_data = {"trop": d}
    if "satl60_ASO" in sst:
        dec_data["satl60"] = m.period(m.build(sst, tc, ref="satl60"), y0)
    r["decomposition"] = {k: m.decompose(v) for k, v in dec_data.items()}
    # The same components as shares of the observed trend (for citing in answers)
    r["decomposition_share"] = {k: {c: x[c] / x["obs"] for c in (*m.DECOMP_KEYS, "atl")}
                                for k, x in r["decomposition"].items()}
    r["alt_betas"] = {k: m.alt_betas(v) for k, v in dec_data.items()}

    # Out of sample (fit 1950-79): how much of the predicted 1980-2025 trend is Pacific
    early = m.period(full, *EARLY)
    fe = m.attribute(early, "ACE")
    late_trend_rn34 = m.slope(d.RN34, t)
    r["oos_pacific"] = dict(
        beta_rn34=fe.beta[1], beta_rn34_alone=m.single_predictor_beta(early, "ACE", "RN34"),
        share_direct=fe.beta[1] * late_trend_rn34 / r["ACE"]["obs_dec"] * 10,
        share_total=m.single_predictor_beta(early, "ACE", "RN34") * late_trend_rn34
        / r["ACE"]["obs_dec"] * 10)

    dr = m.period(m.build(sst, tc, roni=roni), y0)
    r["corr_RN34_RONI"] = np.corrcoef(d.set_index("year").RN34.loc[dr.year], dr.RN34)[0, 1]

    if nboot:
        r["bootstrap"] = {}
        for lab, dd in (("trop", d), ("satl", m.period(variants["satl"], y0))):
            for k in m.METRICS:
                c, ob = m.bootstrap(dd, k, nb=nboot)
                r["bootstrap"][(lab, k)] = dict(
                    contrib_dec=np.percentile(10 * c, [5, 50, 95], axis=0),
                    obs_dec=np.percentile(10 * ob, [5, 50, 95]),
                    p_rsst_gt_rn34=np.mean(c[:, 0] > c[:, 1]),
                    p_rn34_pos=np.mean(c[:, 1] > 0))
        # Decomposition ranges: components / point observed trend; block-length sensitivity
        r["decomp_boot"] = {}
        for lab, dd in dec_data.items():
            for L in (3, 5, 7, 10):
                c, _ = m.bootstrap_decomposition(dd, nb=nboot, L=L)
                r["decomp_boot"][(lab, L)] = dict(
                    share=np.percentile(c / r["decomposition"][lab]["obs"], [5, 95], axis=0),
                    p_pac_pos=np.mean(c[:, 1] > 0))
    return r


def format_report(r, source):
    pct = lambda s: f"{100 * s[0]:4.0f}% / {100 * s[1]:4.0f}%"
    L = [f"# Key results ({source} data, ASO, trop20, 1980-2025)", "",
         f"Trends: RSST {r['trend_RSST_dec']:+.3f} K/dec, RN34 {r['trend_RN34_dec']:+.3f} K/dec",
         f"corr(RSST, RN34): raw {r['corr_raw']:+.2f}, detrended {r['corr_detrended']:+.2f}",
         f"corr(RN34, CPC RONI): {r['corr_RN34_RONI']:.3f}", "",
         "| Metric | beta RSST | beta RN34 | obs ln trend/dec | RSST share | RN34 share |",
         "|---|---|---|---|---|---|"]
    for k in ["ACE", "HU", "MH", "TS"]:
        x = r[k]
        L.append(f"| {k} | {x['beta'][0]:.3f} | {x['beta'][1]:.3f} | {x['obs_dec']:.3f} | "
                 f"{100 * x['share'][0]:.0f}% | {100 * x['share'][1]:.0f}% |")
    md = r["mediation"]
    L += ["", f"RN34-only beta (ACE): {r['beta_RN34_alone']:.2f}/K",
          f"Mediation: gamma {md['gamma']:.2f}, {100 * md['frac_rsst_via_pacific']:.0f}% of RSST trend "
          f"via Pacific, Pacific total share {100 * md['pacific_share_total']:.0f}%", "",
          "ACE variants (RSST / RN34 share):"]
    L += [f"  {k:9s} {pct(v)}" for k, v in r["variants"].items()]
    L += ["ACE by start year (RSST / RN34 share):"]
    L += [f"  {k}-2025 {pct(v)}" for k, v in r["start_year"].items()]
    if "bootstrap" in r:
        L += ["", "Block bootstrap (5/50/95%, ln units per decade):"]
        for (lab, k), b in r["bootstrap"].items():
            c = b["contrib_dec"]
            L.append(f"  {lab:4s} {k:3s} RSST {np.round(c[:, 0], 3)} RN34 {np.round(c[:, 1], 3)} "
                     f"obs {np.round(b['obs_dec'], 3)} P(RSST>RN34)={b['p_rsst_gt_rn34']:.2f} "
                     f"P(RN34>0)={b['p_rn34_pos']:.2f}")
    p = lambda x: f"{100 * x:.0f}%"
    L += ["", "Non-overlapping decomposition of the ACE trend (shares of the observed trend):",
          "Atlantic net of Pacific + Pacific total (direct + via RSST) + fitted time term."]
    for lab, x in r["decomposition"].items():
        o = x["obs"]
        L.append(f"  {lab:6s} Atl. {p(x['atl_indep'] / o)} + Pac. total {p(x['pac_total'] / o)} "
                 f"+ time term {p(x['resid'] / o)} = {p((x['atl_indep'] + x['pac_total'] + x['resid']) / o)}"
                 f" (Pac. direct {p(x['pac_direct'] / o)})")
    if "decomp_boot" in r:
        L += ["5-95% ranges (components / point observed trend), by bootstrap block length L:"]
        for (lab, Lb), b in r["decomp_boot"].items():
            s = b["share"]
            L.append(f"  {lab:6s} L={Lb:2d}: " + ", ".join(
                f"{k} [{p(s[0, i])}, {p(s[1, i])}]" for i, k in enumerate(m.DECOMP_KEYS))
                + f"; P(Pac. total > 0) = {b['p_pac_pos']:.2f}")
    L += ["", "ACE sensitivities by estimator (RSST, RN34):"]
    for lab, b in r["alt_betas"].items():
        L.append(f"  {lab:6s} Gamma GLM {np.round(b['gamma_glm'], 2)}, OLS ln(ACE) {np.round(b['ols_log'], 2)}")
    op = r["oos_pacific"]
    L += ["", f"Out of sample (fit 1950-79): beta RN34 {op['beta_rn34']:.2f} (alone "
          f"{op['beta_rn34_alone']:.2f}) -> Pacific share of the 1980-2025 trend: direct "
          f"{p(op['share_direct'])}, total {p(op['share_total'])}"]
    return "\n".join(L)
