"""Do the headline findings survive small changes to the scores?

For each finding:
  base         holds on the scores as published
  shift_up     every score +1 (clipped to the scale)
  shift_down   every score -1 (clipped)
  jitter       share of N random draws, each score moved by -1, 0 or +1 (clipped), where it holds
  drop_low     holds with low-confidence scenes removed (skipped if confidence was not recorded)
A finding survives when it holds at base, under both uniform shifts, and under
drop_low where that can run. Uniform shifts are clipped at 0 and 5, so a +1
shift can create ties at the ceiling; a tie counts against the claim.
The jitter share is reported beside the verdict, not folded into it: it is a
harsher test than the ±1 shift the handoff names, and shows how fragile a
finding is to independent scene-level noise.
"""
import copy
import random

from ..io import PHASES
from .findings import holds

SCORED = ("closeness", "tension")


def _clip(v):
    return max(0, min(5, v))


def _perturb(scenes, fn):
    out = copy.deepcopy(scenes)
    for s in out:
        for ph in PHASES:
            vec = s[f"emotions_{ph}"]
            s[f"emotions_{ph}"] = None if vec is None else [_clip(fn(v)) for v in vec]
        for f in SCORED:
            s[f] = None if s[f] is None else _clip(fn(s[f]))
    return out


def run(findings, scenes, emotions, draws=500, seed=11, survive_share=0.95, skip=None):
    """skip: finding ids that cannot be evaluated (e.g. a coding pass that does not cover them)."""
    skip = set(skip or ())
    uncoded = [s["id"] for s in scenes
               if any(s[f"emotions_{ph}"] is None for ph in PHASES)
               or any(s[f] is None for f in SCORED)]
    if uncoded or not findings["findings"]:
        note = (f"Not evaluable: {len(uncoded)} of {len(scenes)} scenes are uncoded (null scores); "
                "sensitivity waits for the coding pass." if uncoded
                else "Not evaluable: no findings recorded yet.")
        return {"draws": draws, "seed": seed, "survive_share": survive_share,
                "drop_low_ran": False, "note": note,
                "findings": [{"id": f["id"], "claim": f["claim"], "base": None, "shift_up": None,
                              "shift_down": None, "jitter_share": None, "drop_low": None,
                              "survives": None, "robust_to_jitter": None, "note": note}
                             for f in findings["findings"]]}
    rng = random.Random(seed)
    up = _perturb(scenes, lambda v: v + 1)
    down = _perturb(scenes, lambda v: v - 1)
    jittered = [_perturb(scenes, lambda v: v + rng.choice((-1, 0, 1))) for _ in range(draws)]
    levels = [s.get("confidence", {}).get("level") if isinstance(s.get("confidence"), dict) else s.get("confidence")
              for s in scenes]
    can_drop = any(l is not None for l in levels)
    kept = [s for s, l in zip(scenes, levels) if l != "low"]
    results = []
    for f in findings["findings"]:
        c = f["check"]
        if f["id"] in skip:
            results.append({"id": f["id"], "claim": f["claim"], "base": None, "shift_up": None, "shift_down": None,
                            "jitter_share": None, "drop_low": None, "survives": None, "robust_to_jitter": None,
                            "note": "not evaluable: the coding pass does not cover every scene this finding needs"})
            continue
        r = {"id": f["id"], "claim": f["claim"], "caveat": f.get("caveat"),
             "base": holds(c, scenes, emotions),
             "shift_up": holds(c, up, emotions),
             "shift_down": holds(c, down, emotions),
             "jitter_share": round(sum(holds(c, j, emotions) for j in jittered) / draws, 3),
             "drop_low": holds(c, kept, emotions) if can_drop else None}
        r["survives"] = r["base"] and r["shift_up"] and r["shift_down"] and r["drop_low"] is not False
        r["robust_to_jitter"] = r["jitter_share"] >= survive_share
        results.append(r)
    return {"draws": draws, "seed": seed, "survive_share": survive_share,
            "drop_low_ran": can_drop,
            "note": None if can_drop else "Per-scene confidence was not recorded, so the drop-low-confidence check did not run.",
            "findings": results}


def to_markdown(rep, title):
    lines = [f"# Sensitivity: {title}", "",
             "A finding survives when it holds on the published scores, with every score shifted +1 and -1 "
             "(clipped to 0-5; ties count against it), and with low-confidence scenes dropped.",
             f"Jitter is reported beside it: the share of {rep['draws']} draws, each score moved independently "
             f"by -1, 0 or +1, where the finding still holds.", ""]
    if rep["note"]:
        lines += [f"Note: {rep['note']}", ""]
    lines += ["| Finding | Base | +1 | -1 | Drop low | Survives | Jitter |", "|---|---|---|---|---|---|---|"]
    yn = lambda v: "n/a" if v is None else ("yes" if v else "no")
    for r in rep["findings"]:
        lines.append(f"| {r['id']}: {r['claim']} | {yn(r['base'])} | {yn(r['shift_up'])} | {yn(r['shift_down'])} | "
                     f"{yn(r['drop_low'])} | **{yn(r['survives'])}** | {'n/a' if r['jitter_share'] is None else format(r['jitter_share'], '.0%')} |")
    notes = [f"- {r['id']}: {r['caveat']}" for r in rep["findings"] if r.get("caveat")]
    if notes:
        lines += ["", "Caveats:", *notes]
    return "\n".join(lines) + "\n"
