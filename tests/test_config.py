"""Tests for mental_health_nlp.config, using synthetic configuration only."""

from __future__ import annotations

from pathlib import Path

import pytest

from mental_health_nlp.config import (
    ConfigError,
    DatasetConfig,
    assert_output_path_outside_raw_data,
    load_datasets_config,
    load_paths_config,
    resolve_repo_path,
)

VALID_PATHS_YAML = """
project_root: .
raw_data_dir: data/raw
interim_data_dir: data/interim
processed_data_dir: data/processed
audit_dir: results/audits
figure_dir: results/figures
report_dir: reports
"""

VALID_DATASETS_YAML = """
datasets:
  development:
    path: data/raw/dev.csv
    text_column: text
    label_column: label
    intended_role: development
    source_url: null
    license: null
    citation: null
"""


def _write(tmp_path: Path, name: str, content: str) -> Path:
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return path


def test_load_paths_config_valid(tmp_path: Path) -> None:
    config_path = _write(tmp_path, "paths.yaml", VALID_PATHS_YAML)
    config = load_paths_config(repo_root=tmp_path, config_path=config_path)
    assert config.raw_data_dir == Path("data/raw")


def test_load_paths_config_missing_field(tmp_path: Path) -> None:
    content = VALID_PATHS_YAML.replace("audit_dir: results/audits\n", "")
    config_path = _write(tmp_path, "paths.yaml", content)
    with pytest.raises(ConfigError):
        load_paths_config(repo_root=tmp_path, config_path=config_path)


def test_load_paths_config_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        load_paths_config(repo_root=tmp_path, config_path=tmp_path / "does_not_exist.yaml")


def test_load_datasets_config_valid(tmp_path: Path) -> None:
    config_path = _write(tmp_path, "datasets.yaml", VALID_DATASETS_YAML)
    datasets = load_datasets_config(repo_root=tmp_path, config_path=config_path)
    assert "development" in datasets
    assert isinstance(datasets["development"], DatasetConfig)
    assert datasets["development"].text_column == "text"


def test_load_datasets_config_blank_column_rejected(tmp_path: Path) -> None:
    content = VALID_DATASETS_YAML.replace("text_column: text", "text_column: ' '")
    config_path = _write(tmp_path, "datasets.yaml", content)
    with pytest.raises(ConfigError):
        load_datasets_config(repo_root=tmp_path, config_path=config_path)


def test_load_datasets_config_empty_mapping_rejected(tmp_path: Path) -> None:
    config_path = _write(tmp_path, "datasets.yaml", "datasets: {}\n")
    with pytest.raises(ConfigError):
        load_datasets_config(repo_root=tmp_path, config_path=config_path)


def test_resolve_repo_path_within_root(tmp_path: Path) -> None:
    resolved = resolve_repo_path(tmp_path, "data/raw")
    assert resolved == (tmp_path / "data" / "raw").resolve()


def test_resolve_repo_path_rejects_escape(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        resolve_repo_path(tmp_path, "../outside")


def test_assert_output_path_outside_raw_data_rejects_raw_dir(tmp_path: Path) -> None:
    config_path = _write(tmp_path, "paths.yaml", VALID_PATHS_YAML)
    paths_config = load_paths_config(repo_root=tmp_path, config_path=config_path)
    forbidden = tmp_path / "data" / "raw" / "output.json"
    with pytest.raises(ConfigError):
        assert_output_path_outside_raw_data(forbidden, paths_config, tmp_path)


def test_assert_output_path_outside_raw_data_allows_results_dir(tmp_path: Path) -> None:
    config_path = _write(tmp_path, "paths.yaml", VALID_PATHS_YAML)
    paths_config = load_paths_config(repo_root=tmp_path, config_path=config_path)
    allowed = tmp_path / "results" / "audits" / "data_audit.json"
    assert_output_path_outside_raw_data(allowed, paths_config, tmp_path)
