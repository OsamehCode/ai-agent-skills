---
name: ml-experiment-tracking
description: Run ML experiments reproducibly — versioned data and code, logged configs/seeds/metrics, honest baselines, and comparable results. Use when training or tuning a model, comparing approaches, or reporting metrics anyone else must be able to reproduce.
---

# ML Experiment Tracking

An experiment you cannot reproduce is an anecdote. If the number matters,
the run that produced it must be reconstructable months later.

## When to use

- Training, fine-tuning, or hyperparameter-searching a model.
- Comparing architectures, features, preprocessing, or datasets.
- Reporting a metric in a paper, README, demo, or stakeholder update.
- Not for: one-off data exploration — but log the moment exploration turns
  into a claim.

## Workflow

1. **Define the question and the metric before training.** Primary metric,
   the split it is measured on, and what improvement would actually matter.
   Changing the metric after seeing results is how teams fool themselves.
2. **Freeze the data.** Version or hash the dataset; record source,
   filtering, and split strategy (random/stratified/group/time-based) with
   the split seed. Check for leakage: duplicates across splits, future
   information in features, target-derived columns, preprocessing fit on
   the full dataset instead of train-only.
3. **Establish a dumb baseline first.** Majority class, mean predictor,
   last-value, or a simple logistic regression. Every fancy result is
   reported *relative to* this number.
4. **Log every run completely.** Code commit, config (all hyperparameters,
   not just the ones you changed), seed(s), data version, environment
   (library versions, hardware), training time, and metrics per epoch —
   not only the final number. A config file in the repo beats flags typed
   in a terminal.
5. **Change one thing per experiment.** When several changes land together
   and the metric moves, you have learned nothing attributable. Ablate
   additions that claim to help.
6. **Treat the test set as sacred.** Tune on validation; touch test once
   per major decision. Repeated test-set peeking quietly overfits it.
   For small datasets, use cross-validation and report mean ± std.
7. **Inspect failures, not just aggregates.** Confusion matrix, worst
   examples, slices by subgroup/source/time. Aggregate metrics hide
   exactly the failures that matter in deployment.
8. **Record the conclusion with the run.** What you tried, what happened,
   what you decided, and the link/ID of the run. Negative results are
   results — write them down so nobody repeats them.
9. **Package the winner reproducibly.** Saved weights + exact preprocessing
   + config + inference code versioned together; a fresh checkout plus the
   documented command reproduces the headline metric within tolerance.

## Checklist

- [ ] Primary metric and evaluation split defined before training
- [ ] Dataset versioned/hashed; split strategy and seed recorded
- [ ] Leakage checks done (duplicates, future data, fit-on-train only)
- [ ] Dumb baseline measured and reported alongside results
- [ ] Every run logs commit, full config, seed, data version, environment
- [ ] One variable changed per experiment; ablations for claimed gains
- [ ] Test set untouched during tuning; variance reported (CV or seeds)
- [ ] Failure/slice analysis done, not only aggregate metrics
- [ ] Conclusion and negative results recorded with run IDs

## Anti-patterns

- **Best-run cherry-picking** — reporting the luckiest seed as "the
  accuracy" without variance.
- **Tuning on the test set** — each peek makes the estimate more
  optimistic and less true.
- **Notebook-only experiments** — state hidden in cell order; nobody,
  including future you, can rerun it.
- **Metric without a baseline** — "92% accuracy" on a 95%-majority dataset
  is worse than guessing.
- **Silent data changes** — filtering "bad" rows after seeing errors,
  without versioning the change, invalidates every comparison.

## Verification

- Re-run the winning configuration from a clean checkout and confirm the
  metric reproduces within the reported variance.
- Confirm the reported number traces to a specific logged run ID, commit,
  and data version — no hand-copied metrics.
- Sanity-check predictions on a handful of raw examples end to end through
  the exact inference path that will ship.
