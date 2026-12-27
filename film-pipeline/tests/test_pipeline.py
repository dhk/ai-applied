"""Tests for the film pipeline. Run from the repo root:
    python3 -m unittest discover -s film-pipeline/tests
"""
import copy
import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipeline import blind_sample, gold, migrate_love_actually, validate  # noqa: E402
from pipeline.eval import disagreements, diff_report, metrics, retest, sensitivity  # noqa: E402
from pipeline.eval.alpha import alpha  # noqa: E402
from pipeline.eval.findings import evaluate  # noqa: E402
from pipeline.io import emotion_keys, load_json, write_json  # noqa: E402

FILM = ROOT / "films" / "love-actually"
EMO = emotion_keys()
N = None


class Alpha(unittest.TestCase):
    # Krippendorff (2011) worked example: 4 coders, 12 units.
    A = [1, 2, 3, 3, 2, 1, 4, 1, 2, N, N, N]
    B = [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, N, 3]
    C = [N, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, N]
    D = [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, N]

    def units(self):
        return list(zip(self.A, self.B, self.C, self.D))

    def test_published_values(self):
        self.assertAlmostEqual(alpha(self.units(), "nominal"), 0.743, places=3)
        self.assertAlmostEqual(alpha(self.units(), "ordinal"), 0.815, places=3)
        self.assertAlmostEqual(alpha(self.units(), "interval"), 0.849, places=3)

    def test_perfect_and_undefined(self):
        self.assertEqual(alpha([[1, 1], [2, 2], [3, 3]], "ordinal"), 1.0)
        self.assertIsNone(alpha([[2, 2], [2, 2]], "ordinal"))  # no variation
        self.assertIsNone(alpha([[1, None], [2, None]], "ordinal"))  # nothing pairable


def la_codes(kind="agent", cid="a", shift=0, ids=None):
    scenes = load_json(FILM / "scenes.json")["scenes"]
    out = []
    for s in scenes:
        if ids and s["id"] not in ids:
            continue
        o = {"id": s["id"], "closeness": s["closeness"], "tension": s["tension"]}
        for ph in ("start", "turn", "end"):
            o[f"emotions_{ph}"] = [max(0, min(5, v + shift)) for v in s[f"emotions_{ph}"]]
        out.append(o)
    edges = [{"a": e["a"], "b": e["b"], "types": e["types"]} for e in load_json(FILM / "relationships.json")["edges"]]
    return {"film_id": "love-actually", "codebook_version": "0.9.0", "synthetic": True,
            "coder": {"kind": kind, "id": cid, "blind": True if kind == "human" else None}, "scenes": out, "edges": edges}


class Validator(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.base = self.tmp / "love-actually"
        shutil.copytree(FILM, self.base)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def mutate(self, name, fn):
        p = self.base / name
        d = load_json(p)
        fn(d)
        write_json(p, d)
        return validate.validate_film("love-actually", self.base)[0]

    def test_die_hard_spine_passes_uncoded(self):
        errors, warnings = validate.validate_film("die-hard")
        self.assertEqual(errors, [])
        self.assertTrue(any("uncoded" in w for w in warnings))
        rels = load_json(ROOT / "films" / "die-hard" / "relationships.json")
        self.assertTrue(all(c.get("role") for c in rels["characters"]))

    def test_love_actually_passes(self):
        errors, warnings = validate.validate_film("love-actually")
        self.assertEqual(errors, [])
        self.assertFalse(any("tolerance_seconds" in w for w in warnings))

    def test_missing_tolerance_warns(self):
        p = self.base / "film.json"
        d = load_json(p)
        d["tolerance_seconds"] = None
        write_json(p, d)
        errors, warnings = validate.validate_film("love-actually", self.base)
        self.assertEqual(errors, [])
        self.assertTrue(any("tolerance_seconds" in w for w in warnings))

    def test_timestamps_must_be_monotonic(self):
        def f(d):
            d["scenes"][5]["start_min"] = 1
            d["scenes"][5]["normalized_time"] = round(1 / 134, 4)
        self.assertTrue(any("before scene" in e for e in self.mutate("scenes.json", f)))

    def test_timestamp_inside_runtime(self):
        def f(d):
            d["scenes"][-1]["start_min"] = 200
            d["scenes"][-1]["normalized_time"] = 1
        self.assertTrue(any("not inside runtime" in e for e in self.mutate("scenes.json", f)))

    def test_normalized_time_checked(self):
        self.assertTrue(any("normalized_time" in e for e in self.mutate("scenes.json", lambda d: d["scenes"][3].update(normalized_time=0.9))))

    def test_unknown_storyline(self):
        self.assertTrue(any("taxonomy" in e for e in self.mutate("scenes.json", lambda d: d["scenes"][0].update(storyline="nobody"))))

    def test_quoted_dialogue_rejected(self):
        def f(d):
            d["scenes"][0]["description"] = 'He says "this is a line from the film" at the gate.'
        self.assertTrue(any("quoted passage" in e for e in self.mutate("scenes.json", f)))

    def test_counts_must_match(self):
        self.assertTrue(any("counts.edges" in e for e in self.mutate("film.json", lambda d: d["counts"].update(edges=40))))

    def test_edge_needs_description(self):
        self.assertTrue(self.mutate("relationships.json", lambda d: d["edges"][0].update(description="")))

    def test_unknown_endpoint(self):
        self.assertTrue(any("unknown character" in e for e in self.mutate("relationships.json", lambda d: d["edges"][0].update(a="Nobody"))))

    def test_edge_outside_cut_needs_evidence(self):
        errs = self.mutate("relationships.json", lambda d: d["edges"][0].update(in_cut_coded=False))
        self.assertTrue(any("evidence" in e for e in errs))

    def test_type_must_be_in_codebook(self):
        self.assertTrue(any("not in the codebook" in e for e in self.mutate("relationships.json", lambda d: d["edges"][0].update(types=["rivalry"]))))

    def test_codebook_version_must_match(self):
        self.assertTrue(any("codebook_version" in e for e in self.mutate("film.json", lambda d: d.update(codebook_version="0.8.0"))))

    def test_single_storyline_film(self):
        def f(d):
            d["storylines"]["structure"] = "single"
        self.assertTrue(any("single-storyline" in e for e in self.mutate("film.json", f)))

    def test_commercial_use_blocks(self):
        self.assertTrue(any("Vercel Hobby" in e for e in self.mutate("film.json", lambda d: d.update(commercial_use=True))))

    def test_emotion_vector_length(self):
        self.assertTrue(any("emotions_turn has" in e for e in self.mutate("scenes.json", lambda d: d["scenes"][0].update(emotions_turn=[1, 2, 3]))))


class Migration(unittest.TestCase):
    def test_committed_files_match_the_exhibit(self):
        film, scenes, rels = migrate_love_actually.build(migrate_love_actually.embedded())
        committed = load_json(FILM / "film.json")
        film["human_review"] = committed["human_review"]
        self.assertEqual(film, committed)
        self.assertEqual(scenes, load_json(FILM / "scenes.json"))
        self.assertEqual(rels, load_json(FILM / "relationships.json"))

    def test_published_diff(self):
        s = load_json(FILM / "relationships.json")["summary"]
        self.assertEqual((s["characters"], s["edges"], s["added"], s["changed"]), (30, 41, 17, 4))


class BlindSample(unittest.TestCase):
    def test_covers_every_storyline_and_is_repeatable(self):
        scenes = load_json(FILM / "scenes.json")["scenes"]
        ids, picked = blind_sample.draw(scenes, 20, 1)
        self.assertEqual(len(ids), 20)
        self.assertEqual(set(picked), {s["storyline"] for s in scenes})
        self.assertTrue(all(len(v) >= 1 for v in picked.values()))
        self.assertEqual(ids, blind_sample.draw(scenes, 20, 1)[0])

    def test_committed_sample_matches_film_json(self):
        film = load_json(FILM / "film.json")
        sample = load_json(FILM / "review" / "blind-sample.json")
        self.assertEqual(film["human_review"]["sampled_scene_ids"], sample["sampled_scene_ids"])

    def test_sheet_carries_no_scores(self):
        with open(FILM / "review" / "blind-sheet.csv", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 20)
        for r in rows:
            self.assertNotIn("verdict", r)
            self.assertNotIn("arc_note", r)
            self.assertNotIn("relationship_state", r)
            self.assertTrue(all(r[k] == "" for k in r if k.endswith(("_start", "_turn", "_end")) or k in ("closeness", "tension")))

    def test_allocation_errors(self):
        with self.assertRaises(ValueError):
            blind_sample.allocate({"a": 3, "b": 3, "c": 3}, 2)


class Metrics(unittest.TestCase):
    def test_identical_passes(self):
        a, b = la_codes(cid="a"), la_codes(cid="b")
        rep = metrics.agreement([a, b], EMO, n_boot=50)
        self.assertEqual(rep["emotions"]["grief"]["alpha"], 1.0)
        self.assertEqual(rep["emotions"]["grief"]["within_1"], 1.0)
        self.assertEqual(rep["emotions"]["grief"]["mean_signed_bias"], 0)
        self.assertEqual(rep["relationship_types"]["alpha"], 1.0)

    def test_bias_sign_and_ci(self):
        human, agent = la_codes("human", "h"), la_codes(cid="a", shift=1)
        rep = metrics.agreement([human, agent], EMO, n_boot=200)
        g = rep["emotions"]["grief"]
        self.assertGreater(g["mean_signed_bias"], 0)  # agent minus human
        self.assertEqual(g["within_1"], 1.0)
        lo, hi = g["alpha_ci95"]
        self.assertLessEqual(lo, hi)


class ReviewFixes(unittest.TestCase):
    """Codex review on PR 8."""

    def test_partial_pass_does_not_borrow_published_scores(self):
        from pipeline.eval.findings import evaluate_pass
        scenes = load_json(FILM / "scenes.json")["scenes"]
        part = {"film_id": "love-actually", "codebook_version": "0.9.0", "coder": {"kind": "agent", "id": "x"},
                "scenes": [{"id": 1}]}
        res = evaluate_pass(load_json(FILM / "findings.json"), scenes, part, EMO)
        self.assertTrue(all(v is None for v in res.values()))

    def test_sensitivity_cli_marks_partial_pass_unevaluable(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "part.json"
            write_json(p, la_codes(ids={1, 2, 3}))
            r = subprocess.run([sys.executable, "-m", "pipeline", "sensitivity", "love-actually", "--codes", str(p),
                                "--json", "--draws", "5"], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(all(f["survives"] is None for f in json.loads(r.stdout)["findings"]))

    def test_codes_loader_rejects_short_vectors(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.json", Path(d) / "b.json"
            bad = la_codes(cid="a")
            bad["scenes"][0]["emotions_turn"] = [1]
            write_json(a, bad)
            write_json(b, la_codes(cid="b"))
            r = subprocess.run([sys.executable, "-m", "pipeline", "agreement", str(a), str(b), "--boot", "5"],
                               cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("codebook has 8 emotions", r.stdout + r.stderr)

    def test_units_with_two_ratings_are_kept(self):
        full = la_codes(cid="x")
        def subset(ids, cid):
            c = copy.deepcopy(full)
            c["coder"]["id"] = cid
            c["scenes"] = [s for s in c["scenes"] if s["id"] in ids]
            c["edges"] = []
            return c
        rep = metrics.agreement([subset({1, 3}, "a"), subset({1, 2}, "b"), subset({2, 3}, "c")], EMO, n_boot=0)
        self.assertEqual(rep["scenes_with_two_or_more_passes"], 3)
        self.assertEqual(rep["emotions"]["joy"]["alpha"], 1.0)

    def test_finding_field_must_be_a_score(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(FILM, tmp / "love-actually")
            p = tmp / "love-actually" / "findings.json"
            d = load_json(p)
            d["findings"][3]["check"]["field"] = "tensoin"
            write_json(p, d)
            errors = validate.validate_film("love-actually", tmp / "love-actually")[0]
            self.assertTrue(any("findings" in e for e in errors))
        finally:
            shutil.rmtree(tmp)


class SecondReviewFixes(unittest.TestCase):
    """Second Codex review on PR 8."""

    def test_cli_rejects_passes_from_different_films(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.json", Path(d) / "b.json"
            write_json(a, la_codes(cid="a"))
            other = la_codes(cid="b")
            other["film_id"] = "die-hard"
            write_json(b, other)
            r = subprocess.run([sys.executable, "-m", "pipeline", "agreement", str(a), str(b), "--boot", "5"],
                               cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("different films", r.stdout + r.stderr)
            r = subprocess.run([sys.executable, "-m", "pipeline", "sensitivity", "love-actually", "--codes", str(b)],
                               cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)

    def test_duplicate_runs_do_not_count(self):
        passes = []
        for para in ("p1", "p2", "p3"):
            for _ in range(5):
                c = la_codes(cid=f"{para}")
                c["coder"].update(model_id="m", run_index=1, paraphrase_id=para)
                passes.append(c)
        rep = retest.run(passes, EMO)
        self.assertEqual(rep["passes"], 3)
        self.assertTrue(any("more than once" in g for g in rep["gaps"]))
        self.assertTrue(any("1 run(s)" in g for g in rep["gaps"]))


class RelativeDrop(unittest.TestCase):
    def test_betrayal_loses_largest_share_but_not_most_points(self):
        from pipeline.eval.findings import holds
        scenes = load_json(FILM / "scenes.json")["scenes"]
        pos = ["joy", "love", "hope", "humour"]
        self.assertTrue(holds({"kind": "top_k_relative_drop", "scene_id": 11, "emotions": pos, "k": 1}, scenes, EMO))
        self.assertFalse(holds({"kind": "top_k_drop", "scene_id": 11, "emotions": pos, "k": 1}, scenes, EMO))


class Disagreements(unittest.TestCase):
    def test_tolerance(self):
        a, b = la_codes(cid="a"), la_codes(cid="b")
        b["scenes"][0]["emotions_turn"][4] = a["scenes"][0]["emotions_turn"][4] + 2 if a["scenes"][0]["emotions_turn"][4] <= 3 else 0
        b["scenes"][1]["closeness"] = min(5, a["scenes"][1]["closeness"] + 1)  # within tolerance
        b["edges"][0]["types"] = ["work"]
        res = disagreements.find(a, b, EMO, 1)
        kinds = [r["kind"] for r in res["rows"]]
        self.assertEqual(kinds.count("emotion"), 1)
        self.assertEqual(kinds.count("scale"), 0)
        self.assertEqual(kinds.count("edge"), 1)


class Sensitivity(unittest.TestCase):
    def test_love_actually(self):
        scenes = load_json(FILM / "scenes.json")["scenes"]
        rep = sensitivity.run(load_json(FILM / "findings.json"), scenes, EMO, draws=50)
        by = {r["id"]: r for r in rep["findings"]}
        self.assertTrue(by["F2"]["base"])  # largest share of positive emotion lost
        self.assertTrue(by["F3"]["survives"])
        self.assertIsNone(by["F1"]["drop_low"])
        self.assertFalse(rep["drop_low_ran"])

    def test_uncoded_spine_not_evaluable(self):
        scenes = load_json(ROOT / "films" / "die-hard" / "scenes.json")["scenes"]
        rep = sensitivity.run(load_json(ROOT / "films" / "die-hard" / "findings.json"), scenes, EMO, draws=5)
        self.assertEqual(rep["findings"], [])
        self.assertIn("uncoded", rep["note"])
        # Layer-switch anchor: 1:11:24 falls inside chapter 32.
        self.assertLess(scenes[31]["start_min"], 71.4)
        self.assertGreater(scenes[32]["start_min"], 71.4)

    def test_drop_low_runs_when_confidence_recorded(self):
        scenes = copy.deepcopy(load_json(FILM / "scenes.json")["scenes"])
        for s in scenes:
            s["confidence"] = {"level": "low" if s["id"] == 8 else "high", "basis": "test"}
        rep = sensitivity.run(load_json(FILM / "findings.json"), scenes, EMO, draws=10)
        f1 = next(r for r in rep["findings"] if r["id"] == "F1")
        self.assertFalse(f1["drop_low"])  # the funeral itself was dropped


class Retest(unittest.TestCase):
    def test_design_gaps(self):
        passes = []
        for i in range(2):
            c = la_codes(cid=f"r{i}")
            c["coder"].update(model_id="m", run_index=i + 1, paraphrase_id="p1")
            passes.append(c)
        rep = retest.run(passes, EMO)
        self.assertTrue(any("paraphrase" in g for g in rep["gaps"]))
        self.assertEqual(rep["run_to_run"]["p1"]["grief"], 1.0)


class DiffReport(unittest.TestCase):
    def test_sections(self):
        old = la_codes(cid="old")
        new = la_codes(cid="new", shift=-2)
        old["coder"]["model_id"], new["coder"]["model_id"] = "m1", "m2"
        new["edges"][0]["types"] = ["work"]
        rep = diff_report.build(old, new, EMO, load_json(FILM / "scenes.json")["scenes"], load_json(FILM / "findings.json"),
                                gold=la_codes("human", "gold", ids={5, 7, 8}), n_boot=20)
        self.assertEqual(rep["changed"], ["model_id"])
        self.assertTrue(rep["scene_changes_beyond_1"])
        self.assertEqual(len(rep["relationship_type_flips"]), 1)
        self.assertEqual(len(rep["findings"]), 4)
        md = diff_report.to_markdown(rep, EMO)
        for heading in ("## Passes", "## Per-emotion agreement", "## Scene changes beyond", "## Relationship-type flips",
                        "## Effect on headline findings", "Synthetic fixture data"):
            self.assertIn(heading, md)


class Gold(unittest.TestCase):
    def test_targets(self):
        self.assertEqual(gold.target(2), 40)
        self.assertEqual(gold.target(3), 60)
        self.assertEqual(gold.target(5), 100)

    def test_rerun_triggers(self):
        codes = la_codes()
        codes["coder"].update(model_id="m2", prompt_hash=None)
        last = {"model_id": "m1", "prompt_hash": None, "codebook_version": "0.9.0", "codebook_hash": None}
        self.assertEqual(gold.rerun_needed(last, codes), ["model_id"])
        self.assertEqual(gold.rerun_needed(None, codes), ["no eval on record"])


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "pipeline", *args], cwd=ROOT, capture_output=True, text=True)

    def test_validate_cli(self):
        r = self.run_cli("validate")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK love-actually", r.stdout)

    def test_agreement_cli_warns_on_synthetic(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.json", Path(d) / "b.json"
            write_json(a, la_codes("human", "h"))
            write_json(b, la_codes(cid="x", shift=1))
            r = self.run_cli("agreement", str(a), str(b), "--boot", "20")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("synthetic", r.stderr)
            self.assertIn("emotions", json.loads(r.stdout))


class ExistingValidator(unittest.TestCase):
    def test_extras_validator_still_passes(self):
        extras = ROOT.parent / "love-actually-relationship-map" / "extras"
        r = subprocess.run([sys.executable, "-I", "validate.py"], cwd=extras, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
