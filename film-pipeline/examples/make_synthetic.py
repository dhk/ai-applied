"""Write synthetic coding passes and the reports they produce, to show the harness end to end.

Everything here is made up: a fake 'human' pass and fake agent passes derived
from the published Love Actually scores with seeded noise. The numbers test
the harness and say nothing about any coder. Run from film-pipeline/:
    python3 examples/make_synthetic.py
"""
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from pipeline.hashes import file_hash  # noqa: E402
from pipeline.io import load_json, write_json, CODEBOOK_PATH, PHASES  # noqa: E402

OUT = HERE / "synthetic"


def noisy(v, rng, p):
    r = rng.random()
    if r < p / 2:
        v -= 1
    elif r < p:
        v += 1
    return max(0, min(5, v))


def make_pass(scenes, edges, coder, rng, p, ids=None, bias=0, flip=0.0):
    out = []
    for s in scenes:
        if ids is not None and s["id"] not in ids:
            continue
        o = {"id": s["id"]}
        for ph in PHASES:
            o[f"emotions_{ph}"] = [max(0, min(5, noisy(v, rng, p) + (bias if i == 4 else 0)))
                                   for i, v in enumerate(s[f"emotions_{ph}"])]
        o["closeness"] = noisy(s["closeness"], rng, p)
        o["tension"] = noisy(s["tension"], rng, p)
        o["expressed_sentiment"] = s["expressed_sentiment"]
        o["audience_sentiment"] = dict(list(s["audience_sentiment"].items())[: 1 + rng.randrange(2)])
        o["confidence"] = rng.choice(["high", "medium", "medium", "low"])
        out.append(o)
    es = []
    keys = ["romance", "family", "work", "friendship", "unrequited", "flirtation"]
    for e in edges:
        t = list(e["types"])
        if rng.random() < flip:
            t = [rng.choice([k for k in keys if k != t[0]])]
        es.append({"a": e["a"], "b": e["b"], "types": t})
    return {"film_id": "love-actually", "codebook_version": "0.9.0", "codebook_hash": file_hash(CODEBOOK_PATH),
            "synthetic": True, "coder": coder, "scenes": out, "edges": es}


def main():
    film = ROOT / "films" / "love-actually"
    scenes = load_json(film / "scenes.json")["scenes"]
    edges = load_json(film / "relationships.json")["edges"]
    sample = load_json(film / "review" / "blind-sample.json")["sampled_scene_ids"]
    rng = random.Random(42)
    write_json(OUT / "human-blind.json", make_pass(scenes, edges, {"kind": "human", "id": "synthetic-human", "blind": True},
                                                   rng, 0.35, ids=set(sample)))
    passes = []
    for para in ("p1", "p2", "p3"):
        ph = file_hash(ROOT / "prompts" / f"coder.{para}.md")
        for run in range(1, 6):
            c = {"kind": "agent", "id": f"synthetic-model-a/{para}/r{run}", "model_id": "synthetic-model-a",
                 "prompt_id": para, "prompt_hash": ph, "run_date": "2026-12-26", "temperature": 0.2,
                 "run_index": run, "paraphrase_id": para}
            path = OUT / f"agent-a-{para}-r{run}.json"
            write_json(path, make_pass(scenes, edges, c, rng, 0.15, bias=-1 if para == "p3" else 0, flip=0.05))
            passes.append(path)
    cb = {"kind": "agent", "id": "synthetic-model-b/p1/r1", "model_id": "synthetic-model-b", "prompt_id": "p1",
          "prompt_hash": file_hash(ROOT / "prompts" / "coder.p1.md"), "run_date": "2026-12-27", "temperature": 0.2,
          "run_index": 1, "paraphrase_id": "p1"}
    write_json(OUT / "agent-b-p1-r1.json", make_pass(scenes, edges, cb, rng, 0.3, bias=1, flip=0.1))

    def run(*args, out):
        subprocess.run([sys.executable, "-m", "pipeline", *args, "--out", str(OUT / out)], cwd=ROOT, check=True)

    run("agreement", str(OUT / "human-blind.json"), str(passes[0]), out="report-agreement.json")
    run("disagreements", str(OUT / "human-blind.json"), str(passes[0]), out="disagreements.csv")
    run("retest", *map(str, passes), out="report-retest.json")
    run("sensitivity", "love-actually", "--codes", str(passes[0]), out="report-sensitivity.md")
    run("diff", str(passes[0]), str(OUT / "agent-b-p1-r1.json"), "--gold", str(OUT / "human-blind.json"),
        "--film", "love-actually", out="report-model-diff.md")


if __name__ == "__main__":
    main()
