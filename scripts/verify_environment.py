#!/usr/bin/env python
"""Entry point: collect and save environment diagnostics for Phase 0.

Usage:
    uv run python scripts/verify_environment.py
"""

from __future__ import annotations

import json

from rich.console import Console
from rich.table import Table

from mental_health_nlp.config import (
    ConfigError,
    find_repo_root,
    load_paths_config,
    resolve_repo_path,
)
from mental_health_nlp.environment import collect_environment_report

console = Console()


def main() -> int:
    repo_root = find_repo_root()
    try:
        paths_config = load_paths_config(repo_root=repo_root)
    except ConfigError as exc:
        console.print(f"[red]Configuration error:[/red] {exc}")
        return 1

    report = collect_environment_report(repo_root)
    data = report.to_dict()

    audit_dir = resolve_repo_path(repo_root, paths_config.audit_dir)
    audit_dir.mkdir(parents=True, exist_ok=True)
    output_path = audit_dir / "environment.json"
    output_path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    table = Table(title="Environment Report")
    table.add_column("Field")
    table.add_column("Value")
    for key, value in data.items():
        table.add_row(key, "unknown" if value is None else str(value))
    console.print(table)
    console.print(f"\nSaved report to [bold]{output_path.relative_to(repo_root)}[/bold]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
