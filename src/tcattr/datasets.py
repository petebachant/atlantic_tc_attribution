"""Ranges across the three SST datasets, read from each dataset's outputs, so a sentence
like "24-31% across datasets" cites one value rather than a minimum taken by hand."""
import json

SOURCES = ("rebuilt", "hadisst", "cobe")


def _get(d, key):
    for part in key.split("."):
        d = d[int(part)] if isinstance(d, list) else d[part]
    return d


def summarize(outputs):
    """Min and max over datasets of the quantities the paper compares across them."""
    files = {
        "key": "key_results_{}.json",
        "oos": "out_of_sample_{}.json",
        "indices": "atlantic_index_variants_{}.json",
    }
    data = {s: {k: json.loads((outputs / f.format(s)).read_text()) for k, f in files.items()}
            for s in SOURCES}
    quantities = {
        "trend_RSST_dec": ("key", "trend_RSST_dec"),
        "beta_rsst": ("key", "ACE.beta.0"),
        "pac_total": ("key", "decomposition_share.trop.pac_total"),
        "pac_total_oos": ("key", "oos_pacific.share_total"),
        "oos_fwd_baseline": ("oos", "trop_early->late_ACE.ratio"),
        "oos_fwd_satl60": ("indices", "indices.mdr_satl60.oos_fwd"),
    }
    out = {}
    for name, (kind, key) in quantities.items():
        vals = [_get(data[s][kind], key) for s in SOURCES]
        out[name] = [min(vals), max(vals)]
    # Both indices that pass the forward test, in every dataset
    out["oos_fwd_both"] = [min(out["oos_fwd_baseline"][0], out["oos_fwd_satl60"][0]),
                           max(out["oos_fwd_baseline"][1], out["oos_fwd_satl60"][1])]
    return out
