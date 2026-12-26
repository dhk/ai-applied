"""Content hashes that pin a coding run to the exact codebook and prompt it used."""
import hashlib
from pathlib import Path


def file_hash(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()
