"""Load and validate project configuration files.

Reads `configs/paths.yaml` and `configs/datasets.yaml`, resolves paths
relative to the repository root, and rejects configuration that would let a
script write into `data/raw` or escape the repository.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError, field_validator


class ConfigError(Exception):
    """Raised when a configuration file is missing, malformed, or fails validation."""


def find_repo_root(start: Path | None = None) -> Path:
    """Walk upward from `start` (default: this file's location) to find the repo root.

    The repository root is identified by the presence of `pyproject.toml`.
    """
    current = (start or Path(__file__).resolve()).parent
    for candidate in (current, *current.parents):
        if (candidate / "pyproject.toml").is_file():
            return candidate
    raise ConfigError(
        "Could not locate the repository root (no pyproject.toml found in any parent directory)."
    )


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"Configuration file not found: {path}")
    with path.open(encoding="utf-8") as handle:
        content = yaml.safe_load(handle)
    if content is None:
        raise ConfigError(f"Configuration file is empty: {path}")
    if not isinstance(content, dict):
        raise ConfigError(f"Configuration file must contain a mapping at the top level: {path}")
    return content


def resolve_repo_path(repo_root: Path, relative: str | Path, *, must_exist: bool = False) -> Path:
    """Resolve `relative` against `repo_root`, rejecting paths that escape the repository."""
    repo_root_resolved = repo_root.resolve()
    candidate = (repo_root_resolved / Path(relative)).resolve()
    try:
        candidate.relative_to(repo_root_resolved)
    except ValueError as exc:
        raise ConfigError(
            f"Path '{relative}' resolves outside the repository root '{repo_root_resolved}'."
        ) from exc
    if must_exist and not candidate.exists():
        raise ConfigError(f"Configured path does not exist: {candidate}")
    return candidate


class PathsConfig(BaseModel):
    """Validated contents of configs/paths.yaml."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    project_root: Path
    raw_data_dir: Path
    interim_data_dir: Path
    processed_data_dir: Path
    audit_dir: Path
    figure_dir: Path
    report_dir: Path


class DatasetConfig(BaseModel):
    """Validated configuration for a single dataset entry in configs/datasets.yaml."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    path: Path
    text_column: str
    label_column: str
    intended_role: str
    source_url: str | None = None
    license: str | None = None
    citation: str | None = None

    @field_validator("text_column", "label_column", "intended_role")
    @classmethod
    def _not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value


def load_paths_config(
    repo_root: Path | None = None, config_path: Path | None = None
) -> PathsConfig:
    """Load and validate configs/paths.yaml."""
    root = repo_root or find_repo_root()
    path = config_path or (root / "configs" / "paths.yaml")
    raw = _read_yaml(path)
    try:
        return PathsConfig(**raw)
    except ValidationError as exc:
        raise ConfigError(f"Invalid paths configuration in {path}:\n{exc}") from exc


def load_datasets_config(
    repo_root: Path | None = None, config_path: Path | None = None
) -> dict[str, DatasetConfig]:
    """Load and validate configs/datasets.yaml, keyed by dataset id."""
    root = repo_root or find_repo_root()
    path = config_path or (root / "configs" / "datasets.yaml")
    raw = _read_yaml(path)

    datasets = raw.get("datasets")
    if not isinstance(datasets, dict) or not datasets:
        raise ConfigError(f"'datasets' must be a non-empty mapping in {path}")

    parsed: dict[str, DatasetConfig] = {}
    for dataset_id, entry in datasets.items():
        if not isinstance(entry, dict):
            raise ConfigError(f"Dataset entry '{dataset_id}' must be a mapping in {path}")
        try:
            parsed[dataset_id] = DatasetConfig(**entry)
        except ValidationError as exc:
            raise ConfigError(
                f"Invalid configuration for dataset '{dataset_id}' in {path}:\n{exc}"
            ) from exc
    return parsed


def assert_output_path_outside_raw_data(
    path: Path, paths_config: PathsConfig, repo_root: Path
) -> None:
    """Reject any output path that lives inside the configured raw data directory."""
    raw_dir = resolve_repo_path(repo_root, paths_config.raw_data_dir)
    resolved = path.resolve()
    if resolved == raw_dir or raw_dir in resolved.parents:
        raise ConfigError(f"Refusing to write to a path inside the raw data directory: {resolved}")
