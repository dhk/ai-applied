"""Every scene value and edge where two coders differ beyond tolerance.

Published next to the dataset so readers can inspect the uncertainty instead
of taking the headline numbers on trust. Ordinal tolerance defaults to 1
(a difference of 2 or more is listed). Any difference in relationship type,
or an edge one coder has and the other lacks, is listed.
"""
import csv

from ..io import PHASES


def find(a, b, emotions, tolerance=1):
    ia = {s["id"]: s for s in a["scenes"]}
    ib = {s["id"]: s for s in b["scenes"]}
    rows = []
    for sid in sorted(set(ia) & set(ib)):
        sa, sb = ia[sid], ib[sid]
        for ph in PHASES:
            va, vb = sa.get(f"emotions_{ph}"), sb.get(f"emotions_{ph}")
            if va is None or vb is None:
                continue
            for i, e in enumerate(emotions):
                if abs(va[i] - vb[i]) > tolerance:
                    rows.append({"kind": "emotion", "scene_id": sid, "field": f"{e}_{ph}",
                                 "a": va[i], "b": vb[i], "difference": vb[i] - va[i]})
        for f in ("closeness", "tension"):
            if sa.get(f) is not None and sb.get(f) is not None and abs(sa[f] - sb[f]) > tolerance:
                rows.append({"kind": "scale", "scene_id": sid, "field": f, "a": sa[f], "b": sb[f],
                             "difference": sb[f] - sa[f]})
    ea = {frozenset((e["a"], e["b"])): e["types"] for e in a.get("edges", [])}
    eb = {frozenset((e["a"], e["b"])): e["types"] for e in b.get("edges", [])}
    if ea or eb:
        for p in sorted(set(ea) | set(eb), key=lambda p: sorted(p)):
            ta, tb = ea.get(p), eb.get(p)
            if ta is None or tb is None or ta[0] != tb[0]:
                rows.append({"kind": "edge", "scene_id": None, "field": " – ".join(sorted(p)),
                             "a": "/".join(ta) if ta else "(no edge)", "b": "/".join(tb) if tb else "(no edge)",
                             "difference": None})
    return {"coder_a": a["coder"]["id"], "coder_b": b["coder"]["id"], "tolerance": tolerance,
            "count": len(rows), "rows": rows}


def write_csv(result, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["kind", "scene_id", "field", "a", "b", "difference"])
        w.writeheader()
        w.writerows(result["rows"])
