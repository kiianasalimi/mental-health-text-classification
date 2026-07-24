# Experimental Protocol

This document defines the methodological principles that later phases
(classical ML, semantic embeddings, general-purpose transformers,
domain-adapted transformers) must follow. It does not define concrete
splits, hyperparameters, or model architectures — those are Phase 1+
decisions made after the Phase 0 data audit is complete.

## Data roles

- **Training data** is used to fit model parameters.
- **Model-selection data** (a held-out portion of development data, or
  cross-validation folds within it) is used to choose between architectures,
  features, or hyperparameters.
- **Calibration data** is used only to fit post-hoc calibration
  (e.g., temperature scaling, isotonic regression), never to select a model.
- **Internal test data** measures generalization within the same source
  distribution as development data.
- **External test data** measures generalization to a different source
  distribution and is the strongest evidence of real-world generalization.

These roles must remain distinct. A single example must not silently serve
two roles across an experiment.

## Test-data isolation

Test data (internal or external) must not influence, at any point:

- architecture selection;
- hyperparameter tuning;
- calibration fitting;
- decision-threshold selection;
- ensemble design or weighting.

Any statistic computed from test data may be *reported*, but must never feed
back into a decision that changes the model.

## Fitting transformations

All data-dependent transformations — vectorizers, scalers, embeddings
fitted or fine-tuned on project data, imputers, label encoders, vocabulary
built from term frequency, etc. — must be fit only on training data and
applied (not refit) to validation, calibration, and test data.

## Evaluation protocol

- Every final model, regardless of family, must be evaluated under the same
  final protocol so results are comparable.
- Per-example predictions must be saved (not just aggregate metrics), so
  errors can be audited after the fact.
- Uncertainty intervals must be reported alongside point estimates for
  headline metrics.
- Per-class metrics must be reported, not only micro/macro aggregates —
  class imbalance is expected in this domain.
- Internal generalization (same-source test data) and cross-source
  generalization (external test data) must be reported and discussed
  separately; a model that generalizes internally is not assumed to
  generalize externally.

## Label interpretation

Labels in these datasets originate from social-media annotation processes
(self-report, keyword/community-based sampling, crowd or heuristic
labeling — the specifics depend on each dataset's documented provenance in
`docs/DATA.md`). These labels must not be treated as clinical diagnoses.
Any discussion of results must describe what the label actually measures
(e.g., "posted in a subreddit associated with X") rather than asserting a
clinical construct the data does not support.

## Scope note

This document defines principles only. Concrete train/validation/test
splits, cross-validation schemes, and dataset-specific decisions are made
in Phase 1 and documented there — not here.
