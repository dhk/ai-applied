"""Agreement between two or more coding passes.

Units: every (scene, phase) is one unit per emotion, so an emotion's alpha
pools start, turn and end. closeness and tension are one unit per scene.
Relationship types use the primary type of each edge, one unit per pair.

Reported per measure: ordinal alpha, within-1 agreement, mean signed bias
(second coder minus first, i.e. agent minus human when the human comes first),
and a percentile bootstrap 95% CI on alpha and within-1, resampling scenes.
"""
import random
from statistics import mean

from .alpha import alpha
from ..io import PHASES

DEFAULT_BOOT = 1000


def _index(codes):
    return {s["id"]: s for s in codes["scenes"]}


def emotion_units(code_sets, emotion_idx, scene_ids):
    """Rows of [value per coder] for one emotion, with the scene each row belongs to."""
    idx = [_index(c) for c in code_sets]
    rows = []
    for sid in scene_ids:
        for ph in PHASES:
            row = []
            for ix in idx:
                s = ix.get(sid, {})
                v = s.get(f"emotions_{ph}")
                row.append(v[emotion_idx] if v is not None else None)
            rows.append((sid, row))
    return rows


def field_units(code_sets, field, scene_ids):
    idx = [_index(c) for c in code_sets]
    return [(sid, [ix.get(sid, {}).get(field) for ix in idx]) for sid in scene_ids]


def edge_units(code_sets):
    maps = []
    for c in code_sets:
        maps.append({frozenset((e["a"], e["b"])): e["types"][0] for e in c.get("edges", [])})
    pairs = sorted(set().union(*maps), key=lambda p: sorted(p)) if maps else []
    return [(" – ".join(sorted(p)), [m.get(p) for m in maps]) for p in pairs]


def within_one(rows):
    pairs = [(r[0], r[1]) for _, r in rows if r[0] is not None and r[1] is not None]
    if not pairs:
        return None
    return sum(abs(a - b) <= 1 for a, b in pairs) / len(pairs)


def signed_bias(rows):
    pairs = [(r[0], r[1]) for _, r in rows if r[0] is not None and r[1] is not None]
    if not pairs:
        return None
    return mean(b - a for a, b in pairs)


def _boot(rows, stat, n_boot, seed):
    groups = {}
    for sid, r in rows:
        groups.setdefault(sid, []).append(r)
    keys = sorted(groups, key=str)
    if len(keys) < 2:
        return None
    rng = random.Random(seed)
    vals = []
    for _ in range(n_boot):
        sample = []
        for k in (rng.choice(keys) for _ in keys):
            sample.extend((k, r) for r in groups[k])
        v = stat(sample)
        if v is not None:
            vals.append(v)
    if len(vals) < n_boot * 0.5:
        return None
    vals.sort()
    return [round(vals[int(0.025 * (len(vals) - 1))], 3), round(vals[int(0.975 * (len(vals) - 1))], 3)]


def summarize(rows, metric="ordinal", n_boot=DEFAULT_BOOT, seed=7, pairwise=True):
    a_fn = lambda rs: alpha([r for _, r in rs], metric)
    out = {"metric": metric, "units": sum(1 for _, r in rows if sum(v is not None for v in r) >= 2)}
    a = a_fn(rows)
    out["alpha"] = None if a is None else round(a, 3)
    out["alpha_ci95"] = _boot(rows, a_fn, n_boot, seed) if n_boot else None
    if pairwise and metric != "nominal":
        w = within_one(rows)
        out["within_1"] = None if w is None else round(w, 3)
        out["within_1_ci95"] = _boot(rows, within_one, n_boot, seed + 1) if n_boot else None
        b = signed_bias(rows)
        out["mean_signed_bias"] = None if b is None else round(b, 3)
    if pairwise and metric == "nominal":
        pairs = [(r[0], r[1]) for _, r in rows if r[0] is not None and r[1] is not None]
        out["percent_agreement"] = round(sum(a == b for a, b in pairs) / len(pairs), 3) if pairs else None
    return out


def _labels(d):
    return {k.strip().lower() for k in (d or {})}


def sentiment_overlap(a, b, field, scene_ids):
    """Mean Jaccard overlap of sentiment labels. Descriptive only: labels are free text."""
    ia, ib = _index(a), _index(b)
    vals = []
    for sid in scene_ids:
        la, lb = _labels(ia.get(sid, {}).get(field)), _labels(ib.get(sid, {}).get(field))
        if la and lb:
            vals.append(len(la & lb) / len(la | lb))
    return {"scenes": len(vals), "mean_jaccard": round(mean(vals), 3) if vals else None}


def shared_scene_ids(code_sets):
    """Scenes coded by at least two passes. Units with fewer than two values drop out in alpha."""
    from collections import Counter
    counts = Counter(sid for c in code_sets for sid in _index(c))
    return sorted(sid for sid, n in counts.items() if n >= 2)


def agreement(code_sets, emotions, n_boot=DEFAULT_BOOT, seed=7):
    """Full agreement table for two or more coding passes over their shared scenes."""
    scene_ids = shared_scene_ids(code_sets)
    pairwise = len(code_sets) == 2
    report = {"coders": [c["coder"]["id"] for c in code_sets], "scenes_with_two_or_more_passes": len(scene_ids),
              "emotions": {}, "scales": {}}
    for i, e in enumerate(emotions):
        report["emotions"][e] = summarize(emotion_units(code_sets, i, scene_ids), "ordinal", n_boot, seed + i, pairwise)
    for f in ("closeness", "tension"):
        report["scales"][f] = summarize(field_units(code_sets, f, scene_ids), "ordinal", n_boot, seed + 50, pairwise)
    edges = edge_units(code_sets)
    if edges:
        report["relationship_types"] = summarize(edges, "nominal", n_boot, seed + 99, pairwise)
    if pairwise:
        report["sentiment_overlap"] = {f: sentiment_overlap(code_sets[0], code_sets[1], f, scene_ids)
                                       for f in ("expressed_sentiment", "audience_sentiment")}
    return report
