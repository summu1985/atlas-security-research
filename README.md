# ATLAS — Adaptive Transaction-Level Authorization and Security

**Independent exploratory research by Sumit Mukherjee · v0.2**

Can time be a security control? ATLAS explores whether an independently enforced
execution-time decision, with bounded holds and scoped containment, complements
adaptive authorization. This is a reproducible **offline simulation**, not a
bank implementation, production security control, or claim of validated efficacy.

Read the companion article: [Can Time Be a Security Control?](https://summu1985.github.io/research/atlas-week-1/).

## What is compared?

| Policy | Behavior |
|---|---|
| Static | Mandatory identity and approval checks, then execute |
| Reactive adaptive | Respond to observed flags, scoped alerts and risk outages |
| Blanket hold | Precautionary high-value dwell and incident holds across all scopes |
| ATLAS scoped hold | Same dwell and review rules, incident holds restricted to affected scope |

All policies receive the same synthetic workload for each seed. Ground-truth
labels are kept outside the decision engine.

## Quick start

Python 3.10+; no external packages, credentials, network access or payment
integration are needed for the simulation and tests. Tested using CPython 3.12.

```bash
git clone https://github.com/summu1985/atlas-security-research.git
cd atlas-security-research
git checkout v0.2
python3 -m unittest -v test_atlas_sim.py
python3 atlas_sim.py --demo
python3 atlas_sim.py --seeds 30 --out reproduced
python3 verify_results.py results reproduced
```

Use `python` instead of `python3` on Windows if needed. For a visual walkthrough,
open [demo.html](demo.html) locally (no server needed). The demo is a deterministic
illustration, not an additional experiment. The full simulation may take a few
minutes.

Optional charts: install matplotlib (tested with 3.10.8), then run
`python3 make_figures.py`. The script reads the supplied `results/` and
writes PNG/SVG files to `figures/`.

## Experiment design

- 5 scenarios × 30 paired seeds × 4 policies = **600 core runs**.
- 360 dwell/review-capacity sensitivity runs and 240 alert-lag runs = **600 additional runs**.
- Virtual minutes, synthetic INR amounts, assumed signal and review quality.
- Eight tests cover core state transitions, idempotency, mandatory checks,
  outage expiration, delayed alerts, scope, and separation of policy from labels.
- See [research protocol](RESEARCH_PROTOCOL.md) and [configuration](results/config.json)
  for assumptions, definitions, and limitations.

### Illustrative default incident results

Means across 30 paired synthetic seeds, not pooled transaction rates.

| Policy | Unauthorized executed value (fictional INR) | Legitimate completion | Legitimate held | Mean per-run p95 delay (virtual min) |
|---|---:|---:|---:|---:|
| Static | 531,000 | 99.59% | 0.00% | 0.00 |
| Reactive adaptive | 142,833.33 | 97.70% | 8.58% | 2.37 |
| Blanket hold | 90,000 | 76.56% | 54.48% | 29.00 |
| ATLAS scoped hold | 119,500 | 97.44% | 39.17% | 6.17 |

Scoped holds reduced mean unauthorized executed value by 16.3% compared with
reactive policy under these assumptions, with increased holds and delay.
The normal scenario's 35.49% scoped hold rate motivates testing more selective
eligibility. Unauthorized executed value is **not net financial loss**. These
results do not establish real-world prevention or compliance.

## Repository contents

- `atlas_sim.py`: simulator and command-line entry point
- `test_atlas_sim.py`: eight invariant tests
- `demo.html`: self-contained trace replay
- `make_figures.py`: optional figure generator
- `verify_results.py`: compare regenerated CSV/JSON outputs to released results
- `RESEARCH_PROTOCOL.md`: design, metric definitions and research limitations
- `results/`: synthetic per-run results, summaries, paired effects, sensitivity,
  detection-lag comparisons and exact configuration (see its README)
- `CITATION.cff`: preferred citation metadata

## Scope and limitations

No real customer information, credentials, transactions or bank system
implementation is included. The prototype is single-process and in-memory.
It does not validate atomic distributed persistence, real review quality,
production scalability, regulatory compliance or AI detection. The numerical
findings are conditional on this model; future work should validate more
selective hold eligibility and externally governed execution control.

## Cite

Mukherjee, S. (2026). *ATLAS: Adaptive Transaction-Level Authorization and Security*
(v0.2) [Research software]. https://github.com/summu1985/atlas-security-research/tree/v0.2

Independent research; views are personal. Public visibility does not imply a
license for redistribution or derivative works. A reuse license has not yet
been selected.

## Follow-up: hands-on execution-time labs (December 2026)

The original v0.2 research and tagged results remain reproducible as described
above. For the separate SecurePay v0.1 and Policy Studio / Incident Designer v0.5
experiments, see [ATLAS Labs, source, downloads and reproducibility](ATLAS_LABS.md).
