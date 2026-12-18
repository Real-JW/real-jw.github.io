"""Resolve project files relative to the repository, regardless of the working directory."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'src' / 'data'
TEMPLATES = ROOT / 'src' / 'templates'
ASSETS = ROOT / 'assets'


def read_json(name):
    """Read an editable JSON file from the source directory."""
    return json.loads((DATA / f'{name}.json').read_text(encoding='utf-8'))
