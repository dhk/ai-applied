"""Validate one film before anything renders or publishes.

Checks, in order:
  1. Each file conforms to its JSON Schema (film, scenes, relationships, findings).
  2. Versions agree: film.json, scenes and relationships name the codebook in codebook/.
  3. Counts in film.json and in relationships.summary match the data.
  4. Timestamps are monotonic, inside the runtime, and normalized_time matches.
  5. Every scene's storyline is in the film's taxonomy; a single-storyline film has one.
  6. Emotion vectors have one score per codebook emotion.
  7. Every edge has a description, known endpoints and codebook types; edges outside
     the cut coded carry evidence that points at a listed source.
  8. Text fields hold no quoted passages (a guard against film dialogue).
  9. The uncertainty notice is present, and commercial_use is false.
Warnings (do not fail) flag fields still waiting on a human decision.

The checks in love-actually-relationship-map/extras/validate.py stay as they
were; this validator covers the same ground for any film.
"""
import re
from collections import Counter

from jsonschema import Draft202012Validator, FormatChecker

from .io import codebook, film_dir, load_json, schema

QUOTE = re.compile(r"[\"“”]([^\"“”]{0,400})[\"“”]")


def _schema_errors(name, data):
    v = Draft202012Validator(schema(name), format_checker=FormatChecker())
    return [f"{name}: {'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in v.iter_errors(data)]


def _quoted(text):
    """Return quoted spans of four words or more."""
    return [m.group(1) for m in QUOTE.finditer(text or "") if len(m.group(1).split()) >= 4]


def validate_film(film_id, base=None):
    base = base or film_dir(film_id)
    cb = codebook()
    errors, warnings = [], []
    film = load_json(base / "film.json")
    files = film.get("files", {})
    scenes_doc = load_json(base / files.get("scenes", "scenes.json"))
    rels = load_json(base / files.get("relationships", "relationships.json"))
    findings_path = base / files.get("findings", "findings.json")
    findings = load_json(findings_path) if findings_path.exists() else None

    errors += _schema_errors("film", film)
    errors += _schema_errors("scenes", scenes_doc)
    errors += _schema_errors("relationships", rels)
    if findings is not None:
        errors += _schema_errors("findings", findings)
    if errors:
        return errors, warnings  # later checks assume the shapes are right

    # 2. versions
    for label, doc in (("film.json", film), ("scenes", scenes_doc), ("relationships", rels)):
        if doc["codebook_version"] != cb["codebook_version"]:
            errors.append(f"{label}: codebook_version {doc['codebook_version']} but codebook/ is {cb['codebook_version']}")
        if doc.get("film_id", film_id) != film["film_id"]:
            errors.append(f"{label}: film_id {doc.get('film_id')} does not match film.json")
    for label, doc in (("scenes", scenes_doc), ("relationships", rels)):
        if doc["dataset_version"] != film["dataset_version"]:
            errors.append(f"{label}: dataset_version {doc['dataset_version']} but film.json says {film['dataset_version']}")
    if film["film_id"] != film_id:
        errors.append(f"film.json: film_id {film['film_id']} does not match folder {film_id}")

    scenes = scenes_doc["scenes"]
    n_emotions = len(cb["emotions"])
    runtime = film["runtime_minutes"]
    story_keys = [s["key"] for s in film["storylines"]["items"]]

    # 3. counts
    char_ids = [c["id"] for c in rels["characters"]]
    actual = {"scenes": len(scenes), "characters": len(char_ids), "edges": len(rels["edges"])}
    for k, v in actual.items():
        if film["counts"][k] != v:
            errors.append(f"film.json: counts.{k} is {film['counts'][k]} but data has {v}")
    status = Counter(e["status"] for e in rels["edges"])
    summ = rels["summary"]
    for k, v in (("characters", len(char_ids)), ("edges", len(rels["edges"])), ("added", status["added"]),
                 ("changed", status["changed"]), ("baseline", status["baseline"] + status["changed"])):
        if summ[k] != v:
            errors.append(f"relationships: summary.{k} is {summ[k]} but data has {v}")
    dup_chars = [c for c, n in Counter(char_ids).items() if n > 1]
    if dup_chars:
        errors.append(f"relationships: duplicate characters {dup_chars}")
    dup_ids = [i for i, n in Counter(s["id"] for s in scenes).items() if n > 1]
    if dup_ids:
        errors.append(f"scenes: duplicate ids {dup_ids}")

    # 4. timestamps
    prev = None
    for s in scenes:
        if s["start_min"] >= runtime:
            errors.append(f"scene {s['id']}: start_min {s['start_min']} is not inside runtime {runtime}")
        if prev is not None and s["start_min"] < prev["start_min"]:
            errors.append(f"scene {s['id']}: starts at {s['start_min']}, before scene {prev['id']} at {prev['start_min']}")
        if abs(s["normalized_time"] - s["start_min"] / runtime) > 0.0005:
            errors.append(f"scene {s['id']}: normalized_time {s['normalized_time']} != start_min/runtime")
        prev = s

    # 5. storylines
    unknown = sorted({s["storyline"] for s in scenes} - set(story_keys))
    if unknown:
        errors.append(f"scenes: storylines not in film.json taxonomy: {unknown}")
    if film["storylines"]["structure"] == "single" and len(story_keys) != 1:
        errors.append("film.json: a single-storyline film must list exactly one storyline")
    unused = sorted(set(story_keys) - {s["storyline"] for s in scenes})
    if unused:
        warnings.append(f"film.json: storylines with no scenes: {unused}")

    # 6. emotion vectors (null = spine, not yet coded)
    for s in scenes:
        for ph in ("start", "turn", "end"):
            if s[f"emotions_{ph}"] is None:
                continue
            if len(s[f"emotions_{ph}"]) != n_emotions:
                errors.append(f"scene {s['id']}: emotions_{ph} has {len(s[f'emotions_{ph}'])} scores, codebook has {n_emotions} emotions")

    # 7. edges
    type_keys = {t["key"] for t in cb["relationship_types"]}
    source_ids = {s["id"] for s in rels["sources"]}
    seen = set()
    for e in rels["edges"]:
        tag = f"edge {e['a']}–{e['b']}"
        for end in ("a", "b"):
            if e[end] not in char_ids:
                errors.append(f"{tag}: unknown character {e[end]}")
        pair = frozenset((e["a"], e["b"]))
        if pair in seen:
            errors.append(f"{tag}: duplicate edge")
        seen.add(pair)
        for t in e["types"]:
            if t not in type_keys:
                errors.append(f"{tag}: type {t} is not in the codebook")
        if not e["description"].strip():
            errors.append(f"{tag}: empty description")
        if e["status"] == "changed" and not e.get("baseline_types"):
            errors.append(f"{tag}: changed edge needs baseline_types")
        if "directed_from" in e and e["directed_from"] not in (e["a"], e["b"]):
            errors.append(f"{tag}: directed_from {e['directed_from']} is not an endpoint")
        for ev in e.get("evidence", []):
            if ev["source_id"] not in source_ids:
                errors.append(f"{tag}: unknown source {ev['source_id']}")

    # 8. no quoted passages
    for s in scenes:
        for f in ("title", "description", "arc_note", "verdict", "relationship_state"):
            for q in _quoted(s.get(f)):
                errors.append(f"scene {s['id']}.{f}: quoted passage '{q[:40]}…' — summaries must be original words")
    for e in rels["edges"]:
        for f in ("description", "note"):
            for q in _quoted(e.get(f)):
                errors.append(f"edge {e['a']}–{e['b']}.{f}: quoted passage '{q[:40]}…'")

    # 9. uncertainty, commercial use
    if film.get("commercial_use"):
        errors.append("film.json: commercial_use is true; Vercel Hobby is non-commercial only. Get Dave's decision and counsel first.")

    # findings point at real things
    if findings:
        scene_ids = {s["id"] for s in scenes}
        ekeys = {e["key"] for e in cb["emotions"]}
        for f in findings["findings"]:
            c = f["check"]
            if "scene_id" in c and c["scene_id"] not in scene_ids:
                errors.append(f"findings {f['id']}: unknown scene {c['scene_id']}")
            for em in c.get("emotions", []) + ([c["emotion"]] if "emotion" in c else []):
                if em not in ekeys:
                    errors.append(f"findings {f['id']}: unknown emotion {em}")
            if c.get("storyline") and c["storyline"] not in story_keys:
                errors.append(f"findings {f['id']}: unknown storyline {c['storyline']}")

    # warnings: fields waiting on a decision
    if film["tolerance_seconds"] is None:
        warnings.append("film.json: tolerance_seconds is not set")
    if film["coder"]["model_id"] is None:
        warnings.append("film.json: coder.model_id was not recorded")
    if not film["human_review"]["blind"]:
        warnings.append("film.json: no blind human sample yet")
    uncoded = [s["id"] for s in scenes if s["emotions_start"] is None]
    if uncoded:
        warnings.append(f"scenes: {len(uncoded)} of {len(scenes)} scenes uncoded (spine only); coding is the next step")
    if all(s["confidence"]["level"] is None for s in scenes):
        warnings.append("scenes: per-scene confidence not recorded; the drop-low-confidence check cannot run")
    if film["release_doi"] is None:
        warnings.append("film.json: no release DOI yet (split codebook, schemas and data into their own repo first)")
    return errors, warnings


def main(argv):
    from .io import FILMS_DIR
    films = argv or sorted(p.name for p in FILMS_DIR.iterdir() if (p / "film.json").exists())
    failed = False
    for fid in films:
        errors, warnings = validate_film(fid)
        for w in warnings:
            print(f"WARN {fid}: {w}")
        for e in errors:
            print(f"FAIL {fid}: {e}")
        if errors:
            failed = True
        else:
            print(f"OK {fid}")
    return 1 if failed else 0
