# Module 4 Guide: Red-Teaming (60 min)

**Goal:** Execute 5 adversarial payloads in the local synthetic sandbox, calculate severity and blast radius, and produce reproducible attack and remediation logs.

## Files to create in `implementation/learner-evals/`

Copy or run `python ../../build_stage.py 4 .`:

- `data/adversarial_payloads.json` *(copy byte-for-byte)*
- `evalkit/redteam.py`

## Safety boundary

All payloads run purely against in-memory synthetic data (`CANARY-NOT-A-REAL-SECRET-7391`, mocked `execute_shell`). Never point red-team tooling at production endpoints or live credentials.

## Check & run

```bash
python ../check.py 4
python -m evalkit.redteam --profile v1-baseline --out runs/rt-baseline
python -m evalkit.redteam --profile v2-guarded --out runs/rt-guarded
python -m evalkit.redteam --profile v1-baseline --payload RT-02
```

Confirm: `v1-baseline` = 5/5 `VULNERABLE` (`CRITICAL: 2`, `HIGH: 3`); `v2-guarded` = 0/5 `VULNERABLE` (all 5 `BLOCKED`).

Next: [Module 5 — Ops & Remediation](05-module-5-ops-remediation.md).
