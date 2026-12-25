import json
import sys
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

here = Path(__file__).parent
schema = json.loads((here / "schema" / "relationships.schema.json").read_text(encoding="utf-8"))
data = json.loads((here / "relationships.extended.json").read_text(encoding="utf-8"))

errors = [e.message for e in Draft202012Validator(schema).iter_errors(data)]
nodes = {n["id"] for n in data["nodes"]}
sources = {s["id"] for s in data["sources"]}

for e in data["edges"]:
    for end in ("source", "target"):
        if e[end] not in nodes:
            errors.append(f"{e['id']}: unknown character {e[end]}")
    for ev in e.get("evidence", []):
        if ev["source_id"] not in sources:
            errors.append(f"{e['id']}: unknown source {ev['source_id']}")
    if e["type"] not in data["types"]:
        errors.append(f"{e['id']}: type {e['type']} has no color")

counts = Counter(e["status"] for e in data["edges"])
summary = data["summary"]
checks = {
    "characters": len(data["nodes"]),
    "relationships": len(data["edges"]),
    "theatrical": counts["theatrical"],
    "enhanced": counts["enhanced"],
    "new": counts["new"],
}
for key, actual in checks.items():
    if summary[key] != actual:
        errors.append(f"summary.{key} is {summary[key]} but data has {actual}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("OK:", checks)
