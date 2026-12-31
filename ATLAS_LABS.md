# ATLAS reproducible labs — 31 December 2026

The exploratory v0.2 offline study remains unchanged. These two additional
educational tools use actual open-source policy evaluation, fictional transactions
and assumed risk evidence, not real banks, payment networks or measured fraud
detectors. The tools are independent research prototypes, not Red Hat products
or production reference implementations.

## Downloads and source

- [SecurePay Lab v0.1 ZIP](SecurePay_Lab_v0.1.zip) — real Keycloak
  authentication, real OPA policy decisions, local mock ledger and synthetic SOC
  events. The complete source and setup guide are inside the archive.
- [Policy Studio with Incident Designer v0.5 ZIP](ATLAS_Policy_Studio_v0.5.zip)
  — deterministic matched replay, Rego generation, synthetic dataset inspection,
  event timing and higher background volume, comparative percentages.
  The complete source and setup guide are inside the archive.
- [SHA-256 checksums](SHA256SUMS).

Use Docker and Compose on an isolated test host. Run `bash start.sh` in each
extracted tool directory. Use loopback only (SecurePay on 8000, Keycloak on 8080,
Studio on 8001); if remote, forward ports privately via SSH. The archive does not
contain generated credentials, .env, private keys, deployment hosts, real account
data or the private access tunnel. Never publish the generated credentials.
The traditional SecurePay path intentionally ignores current risk for comparison.
This is not a production payment system.

To validate Studio, run `python3 smoke.py`, `python3 workload_test.py`,
`python3 fixture_test.py` and `python3 designer_test.py` against its loopback
service. For the high-volume regression, from the Studio directory run
`sudo docker compose exec -T studio python - < scale_test.py`; this uses the
container's dependencies. If you have Docker group access, omit sudo.

## Reproducing the follow-up results

In Incident Designer select Rapid payment sequence, 5 seeds (0–4), one affected
scope, activity duration 10 virtual minutes, detection delay 3 minutes,
propagation delay 1 minute, alert-clear duration 15 minutes, no feed outage,
initial flag sensitivity 45%, false positives 3%, independent review sensitivity
92%, false positives 3%, review delay 5 minutes. Designed ATLAS: threshold
₹75,000, dwell 6 minutes, maximum hold 30 minutes, scoped containment, independent
review enabled. Generate and compare on each of the three background load/event
multiplier pairs in the following table. All four policies evaluate the same
dataset per setting; the designed incident evidence is preserved across loads.

| Normal / event multiplier | Records | Reactive exposure (INR) | ATLAS exposure (INR) | Reduction |
|---|---:|---:|---:|---:|
| 2/min / 2× | 770 | 995000 | 450000 | 54.77% |
| 50/min / 3× | 20070 | 1760000 | 1215000 | 30.97% |
| 100/min / 5× | 50070 | 3225000 | 2680000 | 16.90% |

Designed incident-only exposure: ₹970,000 versus ₹425,000 in all three settings
(56.19% reduction). Background arrivals change the routine cohort, not the
designed sequence. Increasing traffic alone does not demonstrate stronger
containment. In the largest case legitimate completion is 99.26% vs 99.22%;
legitimate hold rate 12.37% vs 41.24%; p95 completion delay 11 vs 13 virtual min.
Blanket hold reduces aggregate exposure to ₹1,935,000 but completion to 98.18%.
The 65,000-record cap protects the local lab; choose fewer seeds at higher rates.

These are pooled synthetic outcomes, not statistical estimates of a production
bank or UPI rail. Exposure is gross unauthorized executed value, not net loss.
The per-run OPA memoization reuses exact non-ID contexts within the compiled
policy; time measured by the replay is not a TPS benchmark. No real behavioral
detector is implemented, and review latency is assumed rather than capacity
modeled. Research directions: selective risk-sensitive dwell, detection-latency
sensitivity, operational review capacity and distinct instant retail budgets.
