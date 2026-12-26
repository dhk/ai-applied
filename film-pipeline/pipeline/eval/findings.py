"""Recompute headline findings from scores, so they can be stress-tested."""
import copy
from statistics import mean

from ..io import PHASES


def overlay(film_scenes, codes):
    """Film scenes with one coding pass's scores laid over them (metadata kept)."""
    by = {s["id"]: s for s in codes["scenes"]}
    out = []
    for s in film_scenes:
        s2 = copy.deepcopy(s)
        for k, v in by.get(s["id"], {}).items():
            if k != "id":
                s2[k] = v
        out.append(s2)
    return out


def _emotion(scene, idx, phase):
    if phase == "mean":
        return mean(scene[f"emotions_{p}"][idx] for p in PHASES)
    return scene[f"emotions_{phase}"][idx]


def holds(check, scenes, emotions):
    kind = check["kind"]
    if kind == "peak":
        i = emotions.index(check["emotion"])
        ph = check.get("phase", "mean")
        target = next((s for s in scenes if s["id"] == check["scene_id"]), None)
        if target is None:
            return False
        tv = _emotion(target, i, ph)
        return all(_emotion(s, i, ph) < tv for s in scenes if s["id"] != target["id"])
    if kind == "top_k_drop":
        idx = [emotions.index(e) for e in check["emotions"]]
        drop = {s["id"]: sum(s["emotions_end"][i] for i in idx) - sum(s["emotions_start"][i] for i in idx)
                for s in scenes}
        if check["scene_id"] not in drop:
            return False
        tv = drop[check["scene_id"]]
        # worst-case rank: a tie counts against the claim
        worst_rank = 1 + sum(1 for sid, v in drop.items() if sid != check["scene_id"] and v <= tv)
        return worst_rank <= check["k"]
    if kind == "top_k_relative_drop":
        idx = [emotions.index(e) for e in check["emotions"]]

        def share_lost(s):
            start = sum(s["emotions_start"][i] for i in idx)
            end = sum(s["emotions_end"][i] for i in idx)
            return (start - end) / start if start else 0.0

        lost = {s["id"]: share_lost(s) for s in scenes}
        if check["scene_id"] not in lost:
            return False
        tv = lost[check["scene_id"]]
        worst_rank = 1 + sum(1 for sid, v in lost.items() if sid != check["scene_id"] and v >= tv)
        return worst_rank <= check["k"]
    if kind == "storyline_mean_max":
        f = check["field"]
        groups = {}
        for s in scenes:
            groups.setdefault(s["storyline"], []).append(s[f])
        if check["storyline"] not in groups:
            return False
        tv = mean(groups[check["storyline"]])
        return all(mean(v) < tv for k, v in groups.items() if k != check["storyline"])
    raise ValueError(f"unknown finding kind {kind}")


def fields_needed(check):
    kind = check["kind"]
    if kind == "peak":
        ph = check.get("phase", "mean")
        return [f"emotions_{p}" for p in (PHASES if ph == "mean" else (ph,))]
    if kind in ("top_k_drop", "top_k_relative_drop"):
        return ["emotions_start", "emotions_end"]
    if kind == "storyline_mean_max":
        return [check["field"]]
    raise ValueError(f"unknown finding kind {kind}")


def covered(check, film_scenes, codes):
    """True when the pass scores every field the finding needs on every scene of the film."""
    by = {s["id"]: s for s in codes["scenes"]}
    need = fields_needed(check)
    return all(s["id"] in by and all(f in by[s["id"]] for f in need) for s in film_scenes)


def evaluate(findings, scenes, emotions):
    return {f["id"]: holds(f["check"], scenes, emotions) for f in findings["findings"]}


def evaluate_pass(findings, film_scenes, codes, emotions):
    """Findings on one coding pass. None where the pass does not cover what the finding needs,
    so published scores never stand in for a pass's missing ones."""
    scenes = overlay(film_scenes, codes)
    return {f["id"]: (holds(f["check"], scenes, emotions) if covered(f["check"], film_scenes, codes) else None)
            for f in findings["findings"]}
