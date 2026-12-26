"""Retest stability of the agent coder: repeat runs and prompt paraphrases.

Design per film: 5 repeat runs x 3 prompt paraphrases = 15 coding passes.
  run_to_run   all runs of one paraphrase treated as raters (one alpha per paraphrase)
  paraphrase   run 1 of each paraphrase treated as raters
  overall      all passes as raters
Target: ordinal alpha >= 0.80 run-to-run before agent codes are compared with
Dave's. Stability is necessary, not sufficient: a stable coder can be stably wrong.
"""
from collections import defaultdict

from .metrics import emotion_units, field_units, shared_scene_ids
from .alpha import alpha

TARGET = 0.80
DESIGN = {"runs": 5, "paraphrases": 3}


def _alphas(code_sets, emotions):
    ids = shared_scene_ids(code_sets)
    out = {}
    for i, e in enumerate(emotions):
        a = alpha([r for _, r in emotion_units(code_sets, i, ids)], "ordinal")
        out[e] = None if a is None else round(a, 3)
    for f in ("closeness", "tension"):
        a = alpha([r for _, r in field_units(code_sets, f, ids)], "ordinal")
        out[f] = None if a is None else round(a, 3)
    return out


def run(code_sets, emotions):
    gaps = []
    films = sorted({c["film_id"] for c in code_sets})
    if len(films) > 1:
        raise ValueError(f"passes come from different films: {films}")
    by_para = defaultdict(list)
    seen = set()
    for c in code_sets:
        para = c["coder"].get("paraphrase_id") or "p1"
        run_idx = c["coder"].get("run_index")
        if run_idx is None:
            gaps.append(f"paraphrase {para}: a pass ({c['coder']['id']}) has no run_index and was left out")
            continue
        if (para, run_idx) in seen:
            gaps.append(f"paraphrase {para}: run {run_idx} supplied more than once; the duplicate was left out")
            continue
        seen.add((para, run_idx))
        by_para[para].append(c)
    for v in by_para.values():
        v.sort(key=lambda c: c["coder"]["run_index"])
    if len(by_para) < DESIGN["paraphrases"]:
        gaps.append(f"{len(by_para)} paraphrase(s); the design calls for {DESIGN['paraphrases']}")
    for p, v in sorted(by_para.items()):
        if len(v) < DESIGN["runs"]:
            gaps.append(f"paraphrase {p}: {len(v)} run(s); the design calls for {DESIGN['runs']}")
    models = sorted({c["coder"].get("model_id") or "unknown" for c in code_sets})
    if len(models) > 1:
        gaps.append(f"passes come from more than one model: {models}; retest should hold the model fixed")
    rep = {"target": TARGET, "design": DESIGN, "passes": sum(len(v) for v in by_para.values()), "models": models, "gaps": gaps,
           "run_to_run": {p: _alphas(v, emotions) for p, v in sorted(by_para.items()) if len(v) >= 2},
           "paraphrase": _alphas([v[0] for _, v in sorted(by_para.items())], emotions) if len(by_para) >= 2 else None,
           "overall": _alphas([c for v in by_para.values() for c in v], emotions)}
    below = sorted({k for p in rep["run_to_run"].values() for k, a in p.items() if a is not None and a < TARGET})
    rep["below_target_run_to_run"] = below
    return rep
