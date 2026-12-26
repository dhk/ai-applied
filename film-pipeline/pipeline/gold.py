"""Gold set bookkeeping: how many gold scenes each film owes, and when to rerun the eval.

Policy (handoff, 2026-12-25): about 40 gold scenes across the first two films,
then about 20 more per film. Dave decided the same day that Love Actually is a
calibration check, not gold, so the first two gold films are Die Hard and film 3. Gold scenes are Dave's blind codes: a calibration
anchor, not ground truth. Rerun the eval on any change of model id, prompt
hash or codebook version/hash.
"""
from .io import ROOT, load_json

MANIFEST = ROOT / "gold" / "manifest.json"
TRIGGERS = ("model_id", "prompt_hash", "codebook_version", "codebook_hash")


def target(n_films, initial=40, initial_films=2, per_film=20):
    if n_films <= initial_films:
        return round(initial * n_films / initial_films)
    return initial + per_film * (n_films - initial_films)


def status(manifest=None):
    m = manifest or load_json(MANIFEST)
    films = m["films"]
    have = sum(len(f["scene_ids"]) for f in films)
    return {"films": len(films), "gold_scenes": have, "target": target(len(films)) if films else m["policy"]["initial_target"],
            "short_by": max(0, (target(len(films)) if films else m["policy"]["initial_target"]) - have)}


def rerun_needed(last_eval, codes):
    """Return the triggers that changed between the last eval and this coding pass."""
    if not last_eval:
        return ["no eval on record"]
    now = {"model_id": codes["coder"].get("model_id"), "prompt_hash": codes["coder"].get("prompt_hash"),
           "codebook_version": codes["codebook_version"], "codebook_hash": codes.get("codebook_hash")}
    return [k for k in TRIGGERS if last_eval.get(k) != now[k]]
