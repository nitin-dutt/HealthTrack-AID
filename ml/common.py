"""Paths, config and vocabulary shared by the pipeline stages."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW, INTERIM, PROCESSED = DATA / "raw", DATA / "interim", DATA / "processed"
MAPPINGS = DATA / "mappings"
REPORTS = ROOT / "reports"


def load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_config() -> dict:
    return load_yaml(ROOT / "config" / "pipeline.yaml")


def load_tags() -> list[str]:
    """Master tags in model feature order."""
    return [entry["tag"] for entry in load_yaml(MAPPINGS / "symptoms.yaml")]


def load_conditions() -> list[dict]:
    return load_yaml(MAPPINGS / "conditions.yaml")
