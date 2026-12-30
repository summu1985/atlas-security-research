# Synthetic experiment outputs

All records here are fictional aggregate or per-run simulation outputs. No real
transaction or customer-level data is included.

- `config.json`: exact defaults and seeds 0–29.
- `runs.csv`: 600 scenario/seed/policy rows.
- `summary.csv`: 20 scenario/policy aggregate rows.
- `paired_effects.csv`: within-seed scoped-minus-comparator effects and seeded
  percentile bootstrap intervals.
- `sensitivity.csv`: 12 dwell/capacity aggregates (30 runs each).
- `detection_lag.csv`: 8 lag/policy aggregates (30 runs each).

See [research protocol](../RESEARCH_PROTOCOL.md) for units, definitions and
limitations. Regenerate all six files without overwriting these reference outputs
with `python3 atlas_sim.py --seeds 30 --out reproduced` from the repository root,
then compare with `python3 verify_results.py results reproduced`.
