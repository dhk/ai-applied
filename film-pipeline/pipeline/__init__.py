"""Film-as-data pipeline: codebook, schemas, validator and eval harness.

Stdlib only, plus jsonschema for schema checks. Run from film-pipeline/:
    python3 -m pipeline --help
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
__all__ = ["ROOT"]
