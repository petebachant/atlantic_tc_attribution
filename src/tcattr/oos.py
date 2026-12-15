"""Out-of-sample checks: fit sensitivities in one period, predict the trend in the other."""
import numpy as np

from . import model as m
from .data import load

EARLY, LATE = (1950, 1979), (1980, 2025)


def run(source="rebuilt", nb=2000, metrics=("ACE", "HU", "MH", "TS"), refs=("trop", "satl")):
    sst, tc, _ = load(source)
    res = {}
    for ref in refs:
        d = m.build(sst, tc, ref=ref)
        early, late = m.period(d, *EARLY), m.period(d, *LATE)
        for k in metrics:
            res[(ref, "early->late", k)] = m.out_of_sample(early, late, k, nb=nb)
            res[(ref, "late->early", k)] = m.out_of_sample(late, early, k, nb=nb)
    for r in res.values():
        r["ratio"] = r["predicted"] / r["observed"]  # share of the observed trend predicted
        # Per decade, as reported, since citing a value can't scale it
        for k in ("trend", "predicted", "observed", "in_sample", "predicted_ci", "observed_ci"):
            if k in r:  # Without a bootstrap there are no ranges
                r[f"{k}_dec"] = 10 * np.asarray(r[k])
    return res


def format_table(res, source):
    L = [f"# Out-of-sample trend prediction ({source} data)", "",
         "Trends in ln units per decade; brackets are 5-95% block-bootstrap ranges.", "",
         "| Ref | Direction | Metric | beta RSST (fit) | beta RN34 (fit) | RSST trend K/dec | "
         "RN34 trend K/dec | predicted | observed | in-sample |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    f = lambda x, ci: f"{10 * x:+.3f} [{10 * ci[0]:+.3f}, {10 * ci[1]:+.3f}]"
    for (ref, dirn, k), r in res.items():
        L.append(f"| {ref} | {dirn} | {k} | {r['beta_fit'][0]:.2f} | {r['beta_fit'][1]:.2f} | "
                 f"{10 * r['trend'][0]:+.3f} | {10 * r['trend'][1]:+.3f} | "
                 f"{f(r['predicted'], r['predicted_ci'])} | {f(r['observed'], r['observed_ci'])} | "
                 f"{10 * r['in_sample']:+.3f} |")
    return "\n".join(L)
