"""Draw Dave's blind sample, stratified by storyline, and write a coding sheet.

The sheet carries only what a coder needs to find the scene: id, title,
storyline, start, characters and the one-line description. It carries no
scores, no relationship state, no arc note and no verdict, because agent
suggestions anchor human labels. Code the sheet before opening any agent run.

Allocation is proportional to each storyline's scene count, with at least one
scene per storyline (largest remainder), so the sample covers every storyline.
"""
import csv
import random
from collections import defaultdict

from .io import film_dir, load_json, write_json, emotion_keys, PHASES


def allocate(counts, n):
    """Proportional allocation with a floor of one per stratum."""
    keys = sorted(counts)
    if n < len(keys):
        raise ValueError(f"sample of {n} cannot cover {len(keys)} storylines")
    total = sum(counts.values())
    alloc = {k: 1 for k in keys}
    left = n - len(keys)
    spare = {k: counts[k] - 1 for k in keys}
    spare_total = sum(spare.values())
    if left > spare_total:
        raise ValueError(f"sample of {n} is larger than the {total} scenes")
    quotas = {k: (left * spare[k] / spare_total if spare_total else 0) for k in keys}
    for k in keys:
        alloc[k] += int(quotas[k])
    rem = left - sum(int(q) for q in quotas.values())
    for k in sorted(keys, key=lambda k: (-(quotas[k] - int(quotas[k])), k))[:rem]:
        alloc[k] += 1
    return alloc


def draw(scenes, n=20, seed=20261225):
    by = defaultdict(list)
    for s in scenes:
        by[s["storyline"]].append(s["id"])
    alloc = allocate({k: len(v) for k, v in by.items()}, n)
    rng = random.Random(seed)
    picked = {k: sorted(rng.sample(sorted(by[k]), alloc[k])) for k in sorted(by)}
    ids = sorted(i for v in picked.values() for i in v)
    return ids, picked


def main(argv):
    import argparse
    p = argparse.ArgumentParser(prog="blind-sample")
    p.add_argument("film_id")
    p.add_argument("--n", type=int, default=20)
    p.add_argument("--seed", type=int, default=20261225)
    p.add_argument("--out", help="output folder (default films/<id>/review/)")
    a = p.parse_args(argv)
    base = film_dir(a.film_id)
    scenes = load_json(base / "scenes.json")["scenes"]
    ids, picked = draw(scenes, a.n, a.seed)
    out = base / "review" if not a.out else __import__("pathlib").Path(a.out)
    write_json(out / "blind-sample.json", {
        "film_id": a.film_id, "n": a.n, "seed": a.seed, "sampled_scene_ids": ids,
        "by_storyline": picked,
        "instructions": "Code these scenes in blind-sheet.csv before opening any agent run. Then set coder.blind to true in your codes file.",
    })
    emo = emotion_keys()
    cols = ["id", "title", "storyline", "start_min", "characters", "description"]
    score_cols = [f"{e}_{ph}" for ph in PHASES for e in emo] + ["closeness", "tension", "confidence"]
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "blind-sheet.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols + score_cols)
        for s in scenes:
            if s["id"] in ids:
                w.writerow([s["id"], s["title"], s["storyline"], s["start_min"], " · ".join(s["characters"]),
                            s["description"]] + [""] * len(score_cols))
    print(f"{len(ids)} scenes across {len(picked)} storylines -> {out}")
    for k, v in picked.items():
        print(f"  {k}: {v}")
    return 0


def sheet_to_codes(sheet_path, film_id, coder_id, blind, codebook_version):
    """Turn a filled blind sheet back into a codes file (see schemas/codes.schema.json)."""
    emo = emotion_keys()
    scenes = []
    with open(sheet_path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            s = {"id": int(row["id"])}
            for ph in PHASES:
                vals = [row.get(f"{e}_{ph}", "").strip() for e in emo]
                if all(vals):
                    s[f"emotions_{ph}"] = [int(v) for v in vals]
            for k in ("closeness", "tension"):
                if row.get(k, "").strip():
                    s[k] = int(row[k])
            if row.get("confidence", "").strip():
                s["confidence"] = row["confidence"].strip()
            scenes.append(s)
    return {"film_id": film_id, "codebook_version": codebook_version,
            "coder": {"kind": "human", "id": coder_id, "blind": blind}, "scenes": scenes}
