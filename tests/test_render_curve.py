"""Scoring rules for the curve renderer. Run: python3 -m unittest discover tests"""
import copy
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/cherny-enlightenment-curve/scripts"))
import render_curve as rc

BASE = {
    "periods": [{"label": "A", "start": "2026-01-01", "end": "2026-03-31"},
                {"label": "B", "start": "2026-10-01", "end": "2026-12-20"}],
    "evidence": [{"id": "O", "kind": "observed"}, {"id": "S", "kind": "self-reported"},
                 {"id": "I", "kind": "inference"}, {"id": "C", "kind": "confirmed"}],
}


def score(period, level, evidence="O", confidence="medium"):
    return {"period": period, "level": level, "confidence": confidence, "evidence": [evidence]}


def data(practices, **extra):
    return dict(copy.deepcopy(BASE), practices=practices, **extra)


def run(d):
    periods, scores, na, turning, errors = rc.check(d)
    return errors, (None if errors else rc.summarize(periods, scores, na))


class Rules(unittest.TestCase):
    def full(self, n):
        return [{"id": i, "scores": [score("A", 2), score("B", 4)]} for i in range(1, n + 1)]

    def test_needs_three_quarters_of_twelve(self):
        self.assertIsNone(run(data(self.full(8)))[1]["overall"][0]["median"])
        info = run(data(self.full(9)))[1]
        self.assertEqual([o["median"] for o in info["overall"]], [2, 4])
        self.assertEqual(info["change"], (2, 4))

    def test_needs_eight_even_when_few_apply(self):
        na = [{"id": i, "applicable": False, "reason": "x"} for i in range(8, 13)]
        info = run(data(self.full(7) + na))[1]
        self.assertEqual((info["applicable"], info["needed"]), (7, 8))
        self.assertIsNone(info["overall"][0]["median"])

    def test_self_report_does_not_count(self):
        ps = self.full(8) + [{"id": 9, "scores": [score("B", 5, "S", "low")]}]
        errors, info = run(data(ps))
        self.assertEqual(errors, [])
        self.assertEqual(info["overall"][1]["count"], 8)

    def test_change_uses_only_shared_practices(self):
        ps = self.full(9)
        ps[0]["scores"].pop(0)
        ps.append({"id": 10, "scores": [score("A", 1)]})
        info = run(data(ps))[1]
        self.assertEqual(info["shared"], 8)
        self.assertIsNotNone(info["overall"][1]["median"])
        self.assertIsNone(info["change"])

    def test_rejects_bad_input(self):
        bad = {
            "confident self-report": [{"id": 1, "scores": [score("A", 3, "S", "high")]}],
            "inference only": [{"id": 1, "scores": [score("A", 3, "I", "low")]}],
            "missing evidence": [{"id": 1, "scores": [score("A", 3, "nope")]}],
            "level 0": [{"id": 1, "scores": [score("A", 0)]}],
            "fractional level": [{"id": 1, "scores": [score("A", 2.5)]}],
            "unknown period": [{"id": 1, "scores": [score("Z", 3)]}],
            "duplicate practice": [{"id": 1, "scores": []}, {"id": 1, "scores": []}],
            "no reason": [{"id": 1, "applicable": False}],
            "practice 13": [{"id": 13, "scores": []}],
        }
        for name, ps in bad.items():
            with self.subTest(name):
                self.assertTrue(run(data(ps))[0])

    def test_rejects_overlapping_periods(self):
        d = data(self.full(9))
        d["periods"][1]["start"] = "2026-03-01"
        self.assertTrue(run(d)[0])

    def test_svg_is_valid_and_escaped(self):
        d = data(self.full(3), turning_points=[
            {"date": "2026-05-01", "label": "R&D <switch>", "evidence": ["O"]}])
        periods, scores, na, turning, errors = rc.check(d)
        self.assertEqual(errors, [])
        out = rc.svg("A & B", periods, scores, na, turning, rc.summarize(periods, scores, na))
        ET.fromstring(out)
        self.assertIn("No overall score", " ".join(out.split()))
        self.assertIn("Unknown", out)


if __name__ == "__main__":
    unittest.main()
