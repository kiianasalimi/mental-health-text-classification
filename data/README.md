# Data Directory Policy

## Where raw datasets go

Place raw dataset files under `data/raw/`. Filenames and column names must
match what is configured in `configs/datasets.yaml`.

## Raw data is local and Git-ignored

Nothing under `data/raw/` is committed to version control (see `.gitignore`).
Every collaborator and every CI run is expected to provide their own copy of
the raw files locally; only the `.gitkeep` placeholder is tracked.

## Raw data is immutable

Code in this repository must never write into, rename, delete, or otherwise
modify files inside `data/raw/`. Scripts may only read from it. Any derived
data (cleaned, filtered, re-encoded, split, etc.) belongs in
`data/interim/` or `data/processed/`, never in `data/raw/`.

## Hashes identify exact dataset versions

`scripts/audit_data.py` computes a SHA-256 hash for every configured raw
file and records it in `results/audits/data_audit.json`. This hash is the
authoritative way to confirm that a given raw file is the exact version a
result was produced from.

## Sources, citations, and licenses must be documented

Every dataset's origin, license, and citation must be recorded in
`docs/DATA.md`. Do not assume permissive reuse; do not invent a citation or
license.

## Unknown provenance stays explicitly unknown

Where a fact has not been verified, `docs/DATA.md` and
`configs/datasets.yaml` must record it as `null` / "Unknown — manual
verification required" rather than a guess. Guessing provenance is worse
than leaving it unresolved.
