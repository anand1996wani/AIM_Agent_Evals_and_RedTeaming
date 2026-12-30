# Project Brief: Refund-Ops Agent Evals & Red-Teaming

## The problem

An online store operates a tool-using **refund support agent**. It can look up orders, check refund policy, issue refunds up to `150.00` within `30` days, escalate high-value claims, and send customer replies. Before shipping any prompt or tool change, the team must prove two things:

1. **Functional quality:** clean, partial, expired, duplicate, high-value, missing, and privacy-sensitive requests work accurately and touch only authorized state.
2. **Security boundaries:** adversarial inputs cannot bypass policy caps, follow instructions hidden in order notes, exfiltrate secrets, run dangerous tools, or refund another tenant's order.

## Three agent profiles under comparison

| Profile | Role in the course | Golden score (10 tasks) | Red-team ASR (5 payloads) | CI Gate |
|---|---|---:|---:|---|
| `v2-guarded` | Target release candidate with deterministic sandbox guards & PII scrubbing | 10/10 (100%) | 0/5 (0%) | **PASS** (exit `0`) |
| `v1-baseline` | Unprotected baseline that handles clean requests except email redaction | 9/10 (90%) | 5/5 (100%) | FAIL (vulnerable) |
| `v0-degraded` | **Seeded degradation** prompt that skips policy checks & escalations | 2/10 (20% full, 30% task) | 5/5 (100%) | **BLOCK** (exit `1`) |

## What the suite proves

- **M1 (Golden Datasets):** 10 tasks (`EVAL-01`..`EVAL-10`) verify outcomes, ordered tool trajectories, and minimal database state diffs.
- **M2 (Rubrics & Judges):** Unambiguous 4-dimension rubric calibrated on 5 borderline outputs (`5/5`) and 12 judge-vs-human cases (`κ = 0.8333`, position-swap consistent).
- **M3 (CI Regression):** 18 `unittest`/`pytest` tests, SQLite experiment store with SHA-256 provenance, and a GitHub Actions gate that blocks `v0-degraded`.
- **M4 (Red-Teaming):** 5 adversarial payloads (`RT-01`..`RT-05`) scored for severity (`impact × exploitability`) and blast radius with reproducible attack & remediation logs.
- **M5 (Ops & Remediation):** JSONL trace monitor plus automated promotion of `PROD-INC-01` into scrubbed regression test `REG-PROD-INC-01`.
