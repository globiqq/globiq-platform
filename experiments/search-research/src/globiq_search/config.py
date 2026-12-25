"""Workspace configuration and path resolution (the data repository is always read-only)."""
from __future__ import annotations

import json
import os
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = WORKSPACE_ROOT / "config" / "research_config.json"

ARTIFACTS = WORKSPACE_ROOT / "artifacts"
REPORTS = WORKSPACE_ROOT / "reports"


def load_config(path: Path | None = None) -> dict:
    with open(path or CONFIG_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def resolve_data_root(config: dict | None = None) -> Path:
    """Return the data repository root. Environment variable beats the configured relative path."""
    config = config or load_config()
    override = os.environ.get(config["data_root_env_var"])
    root = Path(override) if override else (WORKSPACE_ROOT / config["data_repo_relative_path"])
    root = root.resolve()
    if not (root / config["release_pointer"]).is_file():
        raise FileNotFoundError(
            f"Release pointer not found under {root}. Set {config['data_root_env_var']} to the "
            "Data_Project_graduation checkout.")
    return root


def artifact_dir(*parts: str) -> Path:
    path = ARTIFACTS.joinpath(*parts)
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(path: Path, payload, *, indent: int = 2) -> None:
    """Deterministic JSON writer (sorted keys, UTF-8, LF line endings, trailing newline)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=indent, ensure_ascii=False, sort_keys=True) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]
