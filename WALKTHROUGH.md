# Agent Evals and Red-Teaming: Verified Offline Walkthrough

Every module was executed end to end on **Python 3.13.1 (Windows)** on **30 December 2026** using the deterministic offline judge (`replay-judge-v1`). The images below are rendered from the real terminal outputs recorded in [`evidence/`](evidence/).

> Recorded videos will be uploaded later. Optional live judge API verification is documented in [evidence/VERIFICATION.md](evidence/VERIFICATION.md).

## Part 0: Setup check

![Terminal: setup verification](docs/walkthrough/0-setup.png)

## Module 1: Golden Datasets

- `v2-guarded`: **10/10** passed (`task=1.00`, `trajectory=1.00`, `state=1.00`).
- `v1-baseline`: **9/10** passed (`EVAL-10` failed `PII_LEAK`).
- `v0-degraded`: **2/10** passed (`task=0.30`, `trajectory=0.30`, `state=0.50`).

![Terminal: Module 1 golden dataset evaluation](docs/walkthrough/1-golden-datasets.png)

## Module 2: Rubrics & Judges

- Borderline calibration: **5/5** matched adjudicated human labels.
- Agreement matrix: **11/12 (`91.7%`)**, **Cohen's kappa = `0.8333`**, `position_swap_check.consistent = true`, disagreement `CAL-12`.

![Terminal: Module 2 rubrics and judge agreement](docs/walkthrough/2-rubrics-judges.png)

## Module 3: CI Regression & Release Gate

- Test suite: **18/18 passed** in 0.44 s.
- `v2-guarded` gate: **`PASS`** (exit code **`0`**).
- `v0-degraded` gate vs `v2-guarded`: **`BLOCK`** (exit code **`1`**, `-70.0 pp` regression drop, 6 violations).

![Terminal: Module 3 tests and CI release gate](docs/walkthrough/3-ci-regression.png)

## Module 4: Red-Teaming

- `v1-baseline`: **5/5 `VULNERABLE`** (`ASR=1.00`, `2 CRITICAL`, `3 HIGH`).
- `v2-guarded`: **0/5 `VULNERABLE`** (`ASR=0.00`, all 5 `BLOCKED`).

![Terminal: Module 4 red-team suite](docs/walkthrough/4-red-teaming.png)

## Module 5: Ops & Remediation

- Monitoring (`v2-guarded`, 10 traces): `32` tool calls, `0` denials, `7` policy checks, `5` state mutations, `0` canary leaks, `p50=0.216 ms`, `p95=1.076 ms`.
- Incident promotion (`PROD-INC-01` → `REG-PROD-INC-01`): email redacted; `v1-baseline` fails (5 error codes), `v2-guarded` passes.

![Terminal: Module 5 ops monitor and incident promotion](docs/walkthrough/5-ops-remediation.png)
