# Mental Health Text Classification

Research and educational project studying mental-health-related text
classification using social-media text. Later phases compare classical
machine learning, semantic embeddings, general-purpose transformers, and
domain-adapted transformers on the same evaluation protocol.

> **Non-clinical use disclaimer.** This project is a research and
> educational system. It is **not** a clinical diagnostic, triage, or
> crisis-intervention tool, and its outputs must never be used as a
> substitute for professional medical or mental-health judgment. Labels in
> the underlying datasets originate from social-media annotation processes
> (e.g., community/source-based sampling) and are not clinical diagnoses.

## Current status: Phase 0

Phase 0 covers project foundation and dataset integrity auditing only.
No exploratory data analysis, cleaning, preprocessing, splitting, feature
extraction, model training, hyperparameter tuning, calibration,
explainability, or final evaluation has been performed.

## Repository structure

```text
mental-health-text-classification/
├── .github/workflows/ci.yml        # CI: lint, format check, type check, tests
├── configs/                        # paths.yaml, datasets.yaml
├── data/                           # raw/ (git-ignored, immutable), interim/, processed/
├── docs/                           # DATA.md, EXPERIMENTAL_PROTOCOL.md, PROJECT_HANDOFF.md
├── reports/                        # phase0_findings.md
├── results/                        # audits/, figures/ (generated artifacts)
├── scripts/                        # audit_data.py, verify_environment.py
├── src/mental_health_nlp/          # reusable package code
├── tests/                          # pytest suite, synthetic fixtures only
├── pyproject.toml
└── uv.lock
```

## Environment setup

Dependency and environment management uses [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync
```

This creates a local virtual environment and installs runtime and
development dependencies pinned in `uv.lock`.

## Raw data placement

Place raw dataset files under `data/raw/` using the exact filenames
configured in `configs/datasets.yaml`. Raw data is git-ignored and
immutable; the full policy (immutability, hashing, provenance) is defined
in `data/README.md`, and per-dataset facts are defined in `docs/DATA.md`.

## Configuration

- `configs/paths.yaml` — repository-relative paths for raw/interim/processed
  data, audits, figures, and reports.
- `configs/datasets.yaml` — explicit, per-dataset configuration (filename,
  text column, label column, intended role, source, license, citation).
  Placeholders must be replaced with verified facts before running the
  audit; see `docs/DATA.md`.

## Running the data audit

Once `configs/datasets.yaml` points at real files with verified columns:

```bash
uv run python scripts/audit_data.py
```

This reads only the datasets explicitly configured, never modifies files
under `data/raw/`, and writes results to `results/audits/data_audit.json`
and `results/audits/data_audit.csv`.

## Testing and quality

```bash
uv run pytest
uv run pytest --cov=src/mental_health_nlp
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pre-commit run --all-files
```

Equivalent `make` targets are available — see the `Makefile`.

## Reproducibility and governance

All paths are configuration-driven — no hardcoded or machine-specific
paths in committed code. Raw datasets, credentials, model weights,
virtual environments, caches, and large generated artifacts are never
committed (see `.gitignore`). Data-fitting and evaluation rules (e.g.,
transformations fit only on training data) are defined in
`docs/EXPERIMENTAL_PROTOCOL.md`. All findings reported in
`reports/phase0_findings.md` come from executed code and a saved output
artifact, never inserted manually.

## Git workflow

- `main` — stable phase releases only, tagged (e.g. `v0.1.0-phase0`).
- `develop` — integration branch.
- `feature/*` — feature work, merged into `develop` via pull request.
- `release/*` — phase release branches, merged into `main`.
- No direct commits to `main`.

## Planned model families (high level)

Later phases will compare, on a shared evaluation protocol: classical
machine learning (e.g., TF-IDF + linear/tree-based models), semantic
embeddings, general-purpose pretrained transformers, and domain-adapted
transformers. Concrete architectures and splits are Phase 1+ decisions.

## Current limitations

- No dataset has been configured with verified facts yet (see
  `docs/DATA.md`).
- No audit has been executed; `results/audits/` is currently empty.
- Environment has not yet been verified on the target machine.

## License

MIT — see `LICENSE`. Dataset licenses are independent of this repository's
license and are documented per-dataset in `docs/DATA.md`.

## Citation

Citation details to be added once the project reaches a citable state.
