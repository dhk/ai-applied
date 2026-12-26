"""Loading helpers shared by the validator and the eval harness."""
import json
from pathlib import Path

from . import ROOT

CODEBOOK_PATH = ROOT / "codebook" / "codebook.json"
SCHEMA_DIR = ROOT / "schemas"
FILMS_DIR = ROOT / "films"
PHASES = ("start", "turn", "end")


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def codebook(path=CODEBOOK_PATH):
    return load_json(path)


def emotion_keys(cb=None):
    cb = cb or codebook()
    return [e["key"] for e in cb["emotions"]]


def schema(name):
    return load_json(SCHEMA_DIR / f"{name}.schema.json")


def film_dir(film_id):
    return FILMS_DIR / film_id
