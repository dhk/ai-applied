"""Rebuild films/love-actually/ from the data embedded in the published exhibit.

The exhibit (love-actually/index.html) is the source of record for dataset
1.1.0. This script reads its embedded JSON and writes the pipeline's three
files, adding the fields the cross-film model needs. It changes no scores.
Run from film-pipeline/:  python3 -m pipeline migrate-love-actually
"""
import json

from . import ROOT
from .io import film_dir, load_json, write_json

EXHIBIT = ROOT.parent / "love-actually" / "index.html"
FILM_ID = "love-actually"
DATASET_VERSION = "1.2.0"
CODEBOOK_VERSION = "0.9.0"
SCHEMA_VERSION = "0.9.0"
UNCERTAINTY = ("Scores are interpretive coding on a 0-5 scale, not measurements of the film. "
               "Timestamps are approximate and editions vary. Per-scene confidence was not recorded "
               "for this dataset, and no blind double-code has been done yet.")


def embedded(path=EXHIBIT):
    s = path.read_text(encoding="utf-8")
    marker = 'id="scene-data-fallback">'
    i = s.index(marker) + len(marker)
    return json.loads(s[i:s.index("</script>", i)])


def build(data):
    meta, mats = data["meta"], data["matrices"]
    runtime = meta["runtime_minutes"]
    label_to_key = {c["label"]: c["key"] for c in mats["categories"]}
    assert set(label_to_key.values()) == {"romance", "family", "work", "friendship", "unrequited", "flirtation"}

    scenes = []
    for s in data["scenes"]:
        scenes.append({
            "id": s["id"],
            "title": s["title"],
            "storyline": s["storyline"],
            "start_min": s["start_min"],
            "normalized_time": round(s["start_min"] / runtime, 4),
            "characters": [c.strip() for c in s["characters"].split("·")],
            "description": s["description"],
            "relationship_state": s["relationship_state"],
            "closeness": s["closeness"],
            "tension": s["tension"],
            "emotions_start": s["emotions_start"],
            "emotions_turn": s["emotions_turn"],
            "emotions_end": s["emotions_end"],
            "expressed_sentiment": s["expressed_sentiment"],
            "audience_sentiment": s["audience_sentiment"],
            "arc_note": s["arc_note"],
            "verdict": s["verdict"],
            "confidence": {"level": None, "basis": "not recorded in dataset 1.1.0"},
        })

    original = {(e["a"], e["b"]): e for e in mats["original"]["edges"]}
    char_story = {}
    for pair, key in mats["storyline_map"].items():
        for name in pair.split("|"):
            char_story.setdefault(name, key)
    baseline = set(mats["characters_original"])
    characters = [{"id": c, "in_baseline": c in baseline, "in_cut_coded": True,
                   **({"storyline": char_story[c]} if c in char_story else {})}
                  for c in mats["characters_original"] + mats["characters_added"]]
    edges, added, changed = [], 0, 0
    for e in mats["expanded"]["edges"]:
        key = (e["a"], e["b"])
        out = {"a": e["a"], "b": e["b"], "types": e["types"], "description": e["description"],
               "in_cut_coded": True}
        if key not in original:
            out["status"] = "added"
            added += 1
        elif original[key]["types"] != e["types"]:
            out["status"] = "changed"
            out["baseline_types"] = original[key]["types"]
            changed += 1
        else:
            out["status"] = "baseline"
        for k in ("directed_from", "note"):
            if k in e:
                out[k] = e[k]
        edges.append(out)

    relationships = {
        "film_id": FILM_ID, "dataset_version": DATASET_VERSION, "codebook_version": CODEBOOK_VERSION,
        "baseline_note": ("Baseline is the original 22-character grid as first posted on Dec 25. "
                          "All 30 characters appear in the theatrical cut per the source data, so no edge "
                          "needs evidence. Deleted-scene and fan-edit ties live in "
                          "love-actually-relationship-map/extras/."),
        "characters": characters, "sources": [], "edges": edges,
        "summary": {"characters": len(characters), "edges": len(edges), "baseline": len(original),
                    "added": added, "changed": changed},
    }

    film = {
        "film_id": FILM_ID,
        "title": "Love Actually",
        "year": 2003,
        "director": "Richard Curtis",
        "runtime_minutes": runtime,
        "cut_coded": "theatrical",
        "script_source_version": {
            "kind": "timestamp_index",
            "description": "Nine-part timestamp index of the film. Metadata only; no script text is stored.",
            "version": None, "parts": 9, "line_count": None, "part_ranges": [],
        },
        "codebook_version": CODEBOOK_VERSION,
        "schema_version": SCHEMA_VERSION,
        "dataset_version": DATASET_VERSION,
        "coder": {
            "kind": "agent_with_human_spot_checks", "model_id": None, "prompt_hash": None,
            "run_date": "2026-12-25", "temperature": None, "runs": 1,
            "notes": "Model id, prompt and temperature were not recorded for dataset 1.1.0. The method note says the coding was spot-checked against key scenes.",
        },
        "human_review": {"status": "spot_checked", "sampled_scene_ids": [], "blind": False,
                         "sample_seed": None,
                         "notes": "No blind double-code yet. Draw one with: python3 -m pipeline blind-sample love-actually"},
        "timestamp_method": meta["method"],
        "tolerance_seconds": 120,  # Dave, 2026-12-25: one-minute resolution plus a minute for index error
        "storylines": {"structure": "ensemble",
                       "items": [{"key": k, "label": v["label"], "color": v["color"]}
                                 for k, v in meta["storylines"].items()]},
        "license": {"code": "MIT", "data": "MIT",
                    "note": "Data currently ships under the repository's MIT license. Choose a data license before the first DOI."},
        "release_doi": None,
        "counts": {"scenes": len(scenes), "characters": len(characters), "edges": len(edges)},
        "uncertainty_notice": UNCERTAINTY,
        "files": {"scenes": "scenes.json", "relationships": "relationships.json", "findings": "findings.json"},
        "related_datasets": [{"path": "../../../love-actually-relationship-map/extras/relationships.extended.json",
                              "description": "Theatrical cut plus deleted scenes and a fan edit, with evidence per edge."}],
        "commercial_use": False,
    }
    scenes_doc = {"film_id": FILM_ID, "dataset_version": DATASET_VERSION, "codebook_version": CODEBOOK_VERSION,
                  "uncertainty_notice": UNCERTAINTY, "scenes": scenes}
    return film, scenes_doc, relationships


def main(argv=None):
    film, scenes, rels = build(embedded())
    d = film_dir(FILM_ID)
    existing = d / "film.json"
    if existing.exists():  # keep review state recorded since the migration
        film["human_review"] = load_json(existing)["human_review"]
    write_json(d / "film.json", film)
    write_json(d / "scenes.json", scenes)
    write_json(d / "relationships.json", rels)
    print(f"wrote {d}: {film['counts']}")
    return 0
