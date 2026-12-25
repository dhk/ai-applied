#!/usr/bin/env python3
"""Check retrospective scores, then draw the Cherny Enlightenment Curve.

Usage: render_curve.py results.json [--svg curve.svg] [--table curve.md]
Needs Python 3.8+ and nothing else. Exits 2 and lists every problem if the input
breaks a scoring rule.

Input:
{
  "title": "Checkout service",                       (optional)
  "periods": [                                       (2 to 4, oldest first)
    {"label": "Early 2026", "start": "2026-01-01", "end": "2026-03-31"},
    {"label": "Late 2026",  "start": "2026-10-01", "end": "2026-12-20"}
  ],
  "evidence": [
    {"id": "E1", "kind": "observed", "date": "2026-02-03",
     "source": "PR 41", "note": "Step-by-step task description"}
  ],                                    kind: observed | self-reported |
                                              confirmed | inference
  "practices": [                        (ids 1 to 12; leave out unknown ones)
    {"id": 6, "scores": [
      {"period": "Early 2026", "level": 2, "confidence": "medium",
       "evidence": ["E1"]}
    ]},
    {"id": 2, "applicable": false, "reason": "Data must stay on site"}
  ],                                    confidence: high | medium | low
  "turning_points": [                   (optional)
    {"date": "2026-05-10", "label": "First agent review", "evidence": ["E1"]}
  ]
}
"""
import argparse
import json
import math
import sys
from datetime import date
from html import escape
from statistics import median

PRACTICES = [
    "Work through projects", "Run in the cloud", "Automate permissions",
    "Let the agent check its work", "Schedule recurring work",
    "Say what, not how", "Share tools and context", "Write principles down",
    "Automate review and landing", "Delegate optimization",
    "Ask for explanations", "Ask for hard things",
]
LEVELS = ["Assistance", "Directed", "Outcome", "Orchestrated", "Sustained"]
KINDS = {"observed", "self-reported", "confirmed", "inference"}
STRONG = {"observed", "confirmed"}
# One hue, light to dark: later periods are darker.
RAMPS = {2: ["#6da7ec", "#104281"], 3: ["#86b6ef", "#2a78d6", "#0d366b"],
         4: ["#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]}
INK, MUTED, GRID = "#1f1f1d", "#5f5e59", "#dedcd5"


def parse_date(value, where, errors):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        errors.append(f"{where}: '{value}' is not a YYYY-MM-DD date")
        return None


def check(data):
    """Return (periods, scores, not_applicable, turning_points, errors).

    scores maps practice id -> {period label: score dict with 'strong' added}.
    """
    errors = []
    periods = []
    for p in data.get("periods", []):
        label = str(p.get("label", "")).strip()
        start = parse_date(p.get("start"), f"period '{label}' start", errors)
        end = parse_date(p.get("end"), f"period '{label}' end", errors)
        if start and end:
            if end < start:
                errors.append(f"period '{label}' ends before it starts")
            if periods and start <= periods[-1][2]:
                errors.append(f"period '{label}' must start after the previous one ends")
            periods.append((label, start, end))
    labels = [p[0] for p in periods]
    if not 2 <= len(periods) <= 4:
        errors.append("give two to four valid periods, oldest first")
    if len(set(labels)) != len(labels) or "" in labels:
        errors.append("every period needs its own label")

    evidence = {}
    for e in data.get("evidence", []):
        eid = e.get("id")
        if not eid or eid in evidence:
            errors.append(f"evidence id '{eid}' is missing or repeated")
        if e.get("kind") not in KINDS:
            errors.append(f"evidence {eid}: kind must be one of {', '.join(sorted(KINDS))}")
        evidence[eid] = e.get("kind")

    def cited(ids, where):
        if not isinstance(ids, list) or not ids:
            errors.append(f"{where}: cite at least one evidence id")
            return set()
        for i in ids:
            if i not in evidence:
                errors.append(f"{where}: evidence '{i}' is not in the register")
        return {evidence.get(i) for i in ids}

    scores, not_applicable = {}, {}
    for pr in data.get("practices", []):
        pid = pr.get("id")
        if type(pid) is not int or not 1 <= pid <= 12:
            errors.append(f"practice id '{pid}' must be a whole number from 1 to 12")
            continue
        if pid in scores or pid in not_applicable:
            errors.append(f"practice {pid} appears twice")
        if pr.get("applicable", True) is False:
            if not pr.get("reason"):
                errors.append(f"practice {pid}: say why it is not applicable")
            if pr.get("scores"):
                errors.append(f"practice {pid}: not applicable, so it cannot have scores")
            not_applicable[pid] = pr.get("reason", "")
            continue
        scores[pid] = {}
        for s in pr.get("scores", []):
            where = f"practice {pid}, {s.get('period')}"
            if s.get("period") not in labels:
                errors.append(f"{where}: unknown period")
            if s.get("period") in scores[pid]:
                errors.append(f"{where}: scored twice")
            if type(s.get("level")) is not int or not 1 <= s["level"] <= 5:
                errors.append(f"{where}: level must be 1 to 5; leave out unknown scores")
                continue
            if s.get("confidence") not in ("high", "medium", "low"):
                errors.append(f"{where}: confidence must be high, medium or low")
            kinds = cited(s.get("evidence"), where)
            strong = bool(kinds & STRONG)
            if kinds and not strong:
                if "self-reported" not in kinds:
                    errors.append(f"{where}: an unconfirmed inference cannot support a level")
                elif s.get("confidence") != "low":
                    errors.append(f"{where}: self-report alone must have low confidence")
            scores[pid][s.get("period")] = dict(s, strong=strong)

    turning = []
    for t in data.get("turning_points", []):
        where = f"turning point '{t.get('label')}'"
        if not str(t.get("label") or "").strip():
            errors.append("every turning point needs a label")
        when = parse_date(t.get("date"), where, errors)
        cited(t.get("evidence"), where)
        if when:
            turning.append((when, str(t.get("label"))))
    return periods, scores, not_applicable, sorted(turning), errors


def summarize(periods, scores, not_applicable):
    """Overall median per period, plus the first-to-last comparison."""
    applicable = 12 - len(not_applicable)
    needed = max(8, math.ceil(0.75 * applicable))

    def supported(label):
        return {i for i, s in scores.items() if label in s and s[label]["strong"]}

    overall = []
    for label, _, _ in periods:
        ids = supported(label)
        enough = len(ids) >= needed
        overall.append({"count": len(ids), "median":
                        median(scores[i][label]["level"] for i in ids) if enough else None})
    first, last = periods[0][0], periods[-1][0]
    shared = supported(first) & supported(last)
    change = None
    if len(shared) >= needed:
        change = tuple(median(scores[i][p]["level"] for i in shared) for p in (first, last))
    return {"applicable": applicable, "needed": needed, "overall": overall,
            "shared": len(shared), "change": change}


def sentences(periods, info):
    out = []
    for (label, _, _), o in zip(periods, info["overall"]):
        if o["median"] is None:
            why = (f"{o['count']} of {info['applicable']} applicable practices have "
                   f"observed or confirmed evidence; {info['needed']} are needed")
            out.append(f"{label}: no overall score ({why}).")
        else:
            out.append(f"{label}: median level {o['median']:g}, from {o['count']} "
                       f"of {info['applicable']} applicable practices.")
    if info["change"]:
        a, b = info["change"]
        out.append(f"On the {info['shared']} practices supported in both the first and "
                   f"last periods, the median went from {a:g} to {b:g}.")
    else:
        out.append(f"No overall change is given: {info['shared']} practices are "
                   f"supported in both the first and last periods; {info['needed']} are needed.")
    return out


def table(periods, scores, not_applicable, info):
    rows = ["| Practice | " + " | ".join(p[0].replace("|", "/") for p in periods) + " |",
            "|---|" + "---|" * len(periods)]
    for i, name in enumerate(PRACTICES, 1):
        cells = []
        for label, _, _ in periods:
            s = scores.get(i, {}).get(label)
            if i in not_applicable:
                cells.append("not applicable")
            elif not s:
                cells.append("unknown")
            else:
                note = "" if s["strong"] else ", self-reported"
                cells.append(f"{s['level']} ({s['confidence']}{note}; {', '.join(s['evidence'])})")
        rows.append(f"| {i}. {name} | " + " | ".join(cells) + " |")
    lines = rows + [""] + [f"- {s}" for s in sentences(periods, info)]
    lines += [f"- {PRACTICES[i - 1]} is not applicable: {why}"
              for i, why in sorted(not_applicable.items())]
    return "\n".join(lines) + "\n"


def wrap(text, width):
    lines = [""]
    for word in text.split():
        if lines[-1] and len(lines[-1]) + len(word) + 1 > width:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    return lines


def svg(title, periods, scores, not_applicable, turning, info):
    colors = RAMPS[len(periods)]
    out, W, left, right = [], 920, 300, 860

    def text(x, y, s, size=13, fill=INK, anchor="start", weight=400):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
                   f'text-anchor="{anchor}" font-weight="{weight}" stroke="#fff" '
                   f'stroke-width="4" stroke-linejoin="round" paint-order="stroke">'
                   f'{escape(str(s))}</text>')

    def line(x1, y1, x2, y2, color=GRID, width=1, extra=""):
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   f'stroke="{color}" stroke-width="{width}" {extra}/>')

    text(40, 42, "The Cherny Enlightenment Curve", 22, weight=600)
    if title:
        text(40, 64, title, 14, MUTED)
    x = 40
    for (label, _, _), c in zip(periods, colors):
        out.append(f'<circle cx="{x + 6}" cy="88" r="6" fill="{c}"/>')
        text(x + 18, 92.5, label, 13)
        x += 44 + 7.5 * len(label)
    out.append(f'<circle cx="{x + 6}" cy="88" r="5" fill="#fff" stroke="{MUTED}" '
               'stroke-width="2" stroke-dasharray="3 2"/>')
    text(x + 18, 92.5, "Low confidence", 13)

    # Overall panel: one bar per period, deliberately not joined up.
    text(40, 132, "Overall, over time", 15, weight=600)
    top, bottom = 150, 290
    ly = lambda v: bottom - (v - 1) * (bottom - top) / 4
    for v in range(1, 6):
        line(left, ly(v), right, ly(v))
        text(left - 12, ly(v) + 4, f"{v} {LEVELS[v - 1]}", 12, MUTED, "end")
    days = [p[1] for p in periods] + [p[2] for p in periods] + [t[0] for t in turning]
    lo, hi = min(days), max(days)
    dx = lambda d: left + 10 + (d - lo).days * (right - left - 20) / max(1, (hi - lo).days)
    # Labels sit at period centres, pushed apart when periods are short or close.
    centers = [(dx(s) + dx(e)) / 2 for _, s, e in periods]
    gap = (right - left) / len(periods)
    place = [max(left + gap / 2 + i * gap - gap / 3,
                 min(c, left + gap / 2 + i * gap + gap / 3)) for i, c in enumerate(centers)]
    for n, (when, _) in enumerate(turning, 1):
        line(dx(when), top - 6, dx(when), top + 12, MUTED, 2)
        text(dx(when), top - 12 - 11 * ((n - 1) % 2), n, 11, MUTED, "middle", 600)
    chars = max(12, int(gap / 7))
    for (label, start, end), o, c, tx in zip(periods, info["overall"], colors, place):
        a, b = dx(start), max(dx(end), dx(start) + 6)
        line(a, bottom + 6, b, bottom + 6, c, 4, 'stroke-linecap="round"')
        for k, part in enumerate(wrap(label, chars)[:2]):
            text(tx, bottom + 26 + 14 * k, part, 12, INK, "middle")
        if o["median"] is None:
            note = f"No overall score: {o['count']} supported, {info['needed']} needed"
            parts = wrap(note, min(chars, 20))
            for k, part in enumerate(parts):
                yy = (top + bottom) / 2 + 4 + 15 * (k - (len(parts) - 1) / 2)
                text(tx, yy, part, 12, MUTED, "middle")
        else:
            y = ly(o["median"])
            line(a, y, b, y, c, 6, 'stroke-linecap="round"')
            text((a + b) / 2, y - 9 if y > top + 12 else y + 20,
                 f"{o['median']:g}", 13, INK, "middle", 600)
    y = bottom + 58
    for n, (when, label) in enumerate(turning, 1):
        for k, part in enumerate(wrap(f"{n}. {when.isoformat()}  {label}", 88)):
            text(left, y, part, 12, MUTED)
            y += 17

    # Practice panel: one row each.
    y += 24
    text(40, y, "By practice", 15, weight=600)
    lx = lambda v: left + 50 + (v - 1) * (right - left - 100) / 4
    for v in range(1, 6):
        text(lx(v), y, f"{v} {LEVELS[v - 1]}", 12, MUTED, "middle")
    y += 12
    row, grid_end = 32, y + 32 * 12
    for v in range(1, 6):
        line(lx(v), y, lx(v), grid_end)
    big, small = 11, 6
    for i, name in enumerate(PRACTICES, 1):
        cy = y + row * (i - 0.5)
        text(40, cy + 4.5, f"{i}. {name}", 13)
        got = [(k, scores.get(i, {}).get(p[0])) for k, p in enumerate(periods)]
        got = [(k, s) for k, s in got if s]
        missing = [p[0] for p in periods if p[0] not in scores.get(i, {})]
        if not got:
            word = "Not applicable" if i in not_applicable else "Unknown"
            out.append(f'<rect x="{left + 4}" y="{cy - 12:.1f}" width="110" height="24" fill="#fff"/>')
            text(left + 8, cy + 4.5, word, 12, MUTED)
            continue
        if len(got) > 1:
            xs = [lx(s["level"]) for _, s in got]
            line(min(xs), cy, max(xs), cy, "#b9b7af", 2)
        for k, s in got:
            r = big - (big - small) * k / (len(periods) - 1)
            tip = f"{periods[k][0]}: level {s['level']}, {s['confidence']} confidence"
            low = s["confidence"] == "low"
            look = (f'fill="#fff" stroke="{colors[k]}" stroke-width="2.5" stroke-dasharray="3 2"'
                    if low else f'fill="{colors[k]}" stroke="#fff" stroke-width="2"')
            out.append(f'<circle cx="{lx(s["level"]):.1f}" cy="{cy:.1f}" r="{r:.1f}" {look}>'
                       f'<title>{escape(tip)}</title></circle>')
        if missing:
            far = max(lx(s["level"]) for _, s in got) + 18
            note = f"{', '.join(missing)}: unknown"
            wide = len(note) * 6.2
            tx = far if far + wide < W - 10 else min(lx(s["level"]) for _, s in got) - 18 - wide
            out.append(f'<rect x="{tx - 3:.1f}" y="{cy - 9:.1f}" width="{wide + 6:.1f}" '
                       'height="18" fill="#fff"/>')
            text(tx, cy + 4, note, 11, MUTED)
    y = grid_end + 28
    for s in ("A higher level means broader delegation, not better work. Unknown means no "
              "evidence, not a low level.",
              "The scale is an experimental interpretation. Boris Cherny did not propose "
              "or endorse it."):
        text(40, y, s, 12, MUTED)
        y += 17
    H = y + 12
    alt = " ".join(sentences(periods, info))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" '
            f'height="{H:.0f}" role="img" font-family="system-ui, -apple-system, Segoe UI, '
            f'Helvetica, Arial, sans-serif"><title>The Cherny Enlightenment Curve</title>'
            f'<desc>{escape(alt)}</desc><rect width="100%" height="100%" fill="#fff"/>'
            + "\n".join(out) + "</svg>\n")


def main():
    ap = argparse.ArgumentParser(description="Check scores and draw the curve.")
    ap.add_argument("results")
    ap.add_argument("--svg")
    ap.add_argument("--table")
    args = ap.parse_args()
    try:
        with open(args.results, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"Could not read {args.results}: {e}")
    periods, scores, na, turning, errors = check(data)
    if errors:
        print("Fix these before drawing the curve:", file=sys.stderr)
        for e in errors:
            print(f"- {e}", file=sys.stderr)
        sys.exit(2)
    info = summarize(periods, scores, na)
    tbl = table(periods, scores, na, info)
    if args.svg:
        with open(args.svg, "w", encoding="utf-8") as f:
            f.write(svg(data.get("title", ""), periods, scores, na, turning, info))
    if args.table:
        with open(args.table, "w", encoding="utf-8") as f:
            f.write(tbl)
    print(tbl)


if __name__ == "__main__":
    main()
