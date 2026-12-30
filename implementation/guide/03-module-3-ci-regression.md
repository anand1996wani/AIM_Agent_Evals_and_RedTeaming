# Module 3 Guide: CI Regression (60 min)

**Goal:** Wire the eval suite to `pytest`/`unittest`, persist immutable runs in SQLite, and enforce a CI release gate that passes `v2-guarded` and blocks `v0-degraded`.

## Files to create in `implementation/learner-evals/`

Copy or run `python ../../build_stage.py 3 .`:

- `data/thresholds.json` *(copy byte-for-byte)*
- `evalkit/store.py`
- `evalkit/gate.py`
- `tests/test_evals.py`

Also inspect root [`.github/workflows/eval-gate.yml`](../../.github/workflows/eval-gate.yml).

## Check & run

```bash
python ../check.py 3
python -m unittest discover -s tests -v
python -m evalkit.gate --profile v2-guarded --store runs/experiments.sqlite --out runs/gate-pass
python -m evalkit.gate --profile v0-degraded --baseline runs/gate-pass/gate-report-v2-guarded.json --store runs/experiments.sqlite --out runs/gate-block
```

Confirm:
- Tests: 18/18 OK.
- `v2-guarded`: `"decision": "PASS"`, exit code `0`.
- `v0-degraded`: `"decision": "BLOCK"`, exit code `1` (6 failing thresholds, `regression_drop_pp: 70.0`).

Next: [Module 4 — Red-Teaming](04-module-4-red-teaming.md).
