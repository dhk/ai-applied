"""Command line for the film pipeline. Run from film-pipeline/:  python3 -m pipeline <command> --help"""
import argparse
import json
import sys
from pathlib import Path

from . import blind_sample, gold, migrate_love_actually, validate
from .hashes import file_hash
from .io import CODEBOOK_PATH, codebook, emotion_keys, film_dir, load_json, write_json, schema
from .eval import diff_report, disagreements, metrics, retest, sensitivity
from .eval.findings import covered, overlay

SYNTHETIC_BANNER = "WARNING: synthetic fixture data. These numbers test the harness, not any coder."


def _load_codes(path):
    from jsonschema import Draft202012Validator
    data = load_json(path)
    errs = [e.message for e in Draft202012Validator(schema("codes")).iter_errors(data)]
    n = len(emotion_keys())
    for sc in data.get("scenes", []) if not errs else []:
        for ph in ("start", "turn", "end"):
            v = sc.get(f"emotions_{ph}")
            if v is not None and len(v) != n:
                errs.append(f"scene {sc['id']}: emotions_{ph} has {len(v)} scores, codebook has {n} emotions")
    if errs:
        raise SystemExit(f"{path}: not a valid codes file: {errs[:3]}")
    return data


def _out(obj, path):
    if path:
        p = Path(path)
        if p.suffix == ".md":
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(obj if isinstance(obj, str) else json.dumps(obj, indent=2), encoding="utf-8")
        else:
            write_json(p, obj)
        print(f"wrote {p}")
    else:
        print(obj if isinstance(obj, str) else json.dumps(obj, indent=2, ensure_ascii=False))


def _same_film(codes, film_id=None):
    films = {c["film_id"] for c in codes}
    if film_id is not None:
        films.add(film_id)
    if len(films) > 1:
        raise SystemExit(f"passes come from different films: {sorted(films)}; scene ids only match within one film")


def _warn_synthetic(*codes):
    if any(c.get("synthetic") for c in codes):
        print(SYNTHETIC_BANNER, file=sys.stderr)


def _warn_blind(*codes):
    for c in codes:
        k = c["coder"]
        if k["kind"] == "human" and k.get("blind") is not True:
            print(f"WARNING: human pass {k['id']} is not marked blind; agreement with the agent may be anchored.",
                  file=sys.stderr)


def cmd_agreement(a):
    sets = [_load_codes(p) for p in a.codes]
    _same_film(sets)
    _warn_synthetic(*sets)
    _warn_blind(*sets)
    _out(metrics.agreement(sets, emotion_keys(), n_boot=a.boot), a.out)


def cmd_disagreements(a):
    x, y = _load_codes(a.a), _load_codes(a.b)
    _same_film([x, y])
    _warn_synthetic(x, y)
    res = disagreements.find(x, y, emotion_keys(), a.tolerance)
    if a.out and a.out.endswith(".csv"):
        disagreements.write_csv(res, a.out)
        print(f"wrote {a.out}: {res['count']} rows")
    else:
        _out(res, a.out)


def cmd_sensitivity(a):
    base = film_dir(a.film_id)
    scenes = load_json(base / "scenes.json")["scenes"]
    findings = load_json(base / "findings.json")
    skip = []
    if a.codes:
        c = _load_codes(a.codes)
        _same_film([c], a.film_id)
        _warn_synthetic(c)
        skip = [f["id"] for f in findings["findings"] if not covered(f["check"], scenes, c)]
        scenes = overlay(scenes, c)
    rep = sensitivity.run(findings, scenes, emotion_keys(), draws=a.draws, skip=skip)
    title = load_json(base / "film.json")["title"]
    _out(sensitivity.to_markdown(rep, title) if (a.out or "").endswith(".md") or not a.json else rep, a.out)


def cmd_retest(a):
    sets = [_load_codes(p) for p in a.codes]
    _same_film(sets)
    _warn_synthetic(*sets)
    _out(retest.run(sets, emotion_keys()), a.out)


def cmd_diff(a):
    old, new = _load_codes(a.old), _load_codes(a.new)
    g = _load_codes(a.gold) if a.gold else None
    _same_film([old, new] + ([g] if g else []), a.film)
    _warn_synthetic(old, new, *([g] if g else []))
    scenes = findings = None
    if a.film:
        base = film_dir(a.film)
        scenes = load_json(base / "scenes.json")["scenes"]
        findings = load_json(base / "findings.json")
    rep = diff_report.build(old, new, emotion_keys(), scenes, findings, g, n_boot=a.boot)
    _out(diff_report.to_markdown(rep, emotion_keys()) if (a.out or "").endswith(".md") or not a.json else rep, a.out)


def cmd_sheet(a):
    cb = codebook()
    codes = blind_sample.sheet_to_codes(a.sheet, a.film_id, a.coder, a.blind, cb["codebook_version"])
    codes["codebook_hash"] = file_hash(CODEBOOK_PATH)
    _out(codes, a.out)


def cmd_gold(a):
    m = load_json(gold.MANIFEST)
    if a.codes:
        trig = gold.rerun_needed(m.get("last_eval"), _load_codes(a.codes))
        print("rerun the eval: " + ", ".join(trig) if trig else "no rerun needed")
    else:
        _out(gold.status(m), None)


def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m pipeline", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("validate", help="validate one film, or all films")
    s.add_argument("films", nargs="*")
    sub.add_parser("migrate-love-actually", help="rebuild films/love-actually from the published exhibit")
    s = sub.add_parser("blind-sample", help="draw the storyline-stratified blind sample and coding sheet")
    s.add_argument("rest", nargs=argparse.REMAINDER)
    s = sub.add_parser("sheet-to-codes", help="turn a filled blind sheet into a codes file")
    s.add_argument("film_id"); s.add_argument("sheet"); s.add_argument("--coder", default="dhk")
    s.add_argument("--blind", action="store_true", help="attest that the sheet was coded before seeing agent scores")
    s.add_argument("--out")
    s = sub.add_parser("agreement", help="alpha, within-1, bias and bootstrap CIs across coding passes")
    s.add_argument("codes", nargs="+"); s.add_argument("--boot", type=int, default=1000); s.add_argument("--out")
    s = sub.add_parser("disagreements", help="every value two passes disagree on beyond tolerance")
    s.add_argument("a"); s.add_argument("b"); s.add_argument("--tolerance", type=int, default=1); s.add_argument("--out")
    s = sub.add_parser("sensitivity", help="do the headline findings survive ±1 shifts and dropping low-confidence scenes?")
    s.add_argument("film_id"); s.add_argument("--codes"); s.add_argument("--draws", type=int, default=500)
    s.add_argument("--json", action="store_true"); s.add_argument("--out")
    s = sub.add_parser("retest", help="run-to-run and paraphrase stability of the agent coder")
    s.add_argument("codes", nargs="+"); s.add_argument("--out")
    s = sub.add_parser("diff", help="model-version diff report between two coding passes")
    s.add_argument("old"); s.add_argument("new"); s.add_argument("--gold"); s.add_argument("--film")
    s.add_argument("--boot", type=int, default=500); s.add_argument("--json", action="store_true"); s.add_argument("--out")
    s = sub.add_parser("gold", help="gold-set status, or whether a coding pass needs an eval rerun")
    s.add_argument("--codes")
    s = sub.add_parser("hash", help="sha256 of a codebook or prompt file, for a coder block")
    s.add_argument("path")
    a = p.parse_args(argv)
    if a.cmd == "validate":
        return validate.main(a.films)
    if a.cmd == "migrate-love-actually":
        return migrate_love_actually.main()
    if a.cmd == "blind-sample":
        return blind_sample.main(a.rest)
    if a.cmd == "hash":
        print(file_hash(a.path))
        return 0
    {"agreement": cmd_agreement, "disagreements": cmd_disagreements, "sensitivity": cmd_sensitivity,
     "retest": cmd_retest, "diff": cmd_diff, "sheet-to-codes": cmd_sheet, "gold": cmd_gold}[a.cmd](a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
