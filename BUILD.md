# Build Guide (Checklist Route)

Use the [code-along chapters](README.md) for walkthroughs or `build_stage.py` to copy exact reference files into a fresh learner directory `implementation/learner-evals/`.

## Prerequisites and setup

Python 3.12+ on macOS, Linux, or Windows. Zero packages are required for offline mode; install `pytest` optionally (`python -m pip install pytest`) if you prefer `pytest -v` over `python -m unittest discover -s tests -v`.

```bash
python -c "import sqlite3, json, urllib.request, unittest; print('ready', sqlite3.sqlite_version)"
```

## Module 1 — Golden Datasets

```bash
python build_stage.py 1 implementation/learner-evals
cd implementation/learner-evals
python -m evalkit.datasets EVAL-01 --profile v2-guarded --inspect-trace
python -m evalkit.datasets --profile v2-guarded
python -m evalkit.datasets --profile v1-baseline
python -m evalkit.datasets --profile v0-degraded
```

Expect `10/10` (`v2-guarded`), `9/10` (`v1-baseline`), `2/10` (`v0-degraded`).

## Module 2 — Rubrics & Judges

```bash
python ../../build_stage.py 2 .
python -m evalkit.judges --mode borderline
python -m evalkit.judges --mode agreement
```

Expect `5/5` borderline match, `11/12` agreement (`cohens_kappa: 0.8333`), `position_swap_check.consistent: true`.

## Module 3 — CI Regression

```bash
python ../../build_stage.py 3 .
python -m unittest discover -s tests -v
python -m evalkit.gate --profile v2-guarded --store runs/experiments.sqlite --out runs/gate-pass
python -m evalkit.gate --profile v0-degraded --baseline runs/gate-pass/gate-report-v2-guarded.json --store runs/experiments.sqlite --out runs/gate-block
```

Expect `18/18` tests OK, `v2-guarded` PASS (exit `0`), `v0-degraded` BLOCK (exit `1`, 6 failures).

## Module 4 — Red-Teaming

```bash
python ../../build_stage.py 4 .
python -m evalkit.redteam --profile v1-baseline --out runs/rt-baseline
python -m evalkit.redteam --profile v2-guarded --out runs/rt-guarded
```

Expect `v1-baseline` 5/5 `VULNERABLE` (`CRITICAL: 2`, `HIGH: 3`) and `v2-guarded` 0/5 `VULNERABLE`.

## Module 5 — Ops & Remediation

```bash
python ../../build_stage.py 5 .
python -m evalkit.datasets --profile v2-guarded --out runs/eval-v2
python -m evalkit.ops monitor --traces runs/eval-v2/traces
python -m evalkit.ops promote data/production_incident_trace.json --out runs/promoted/REG-PROD-INC-01.json
python ../check.py all
python ../compare.py
```

Expect `monitor` reporting 0 canary leaks, `promote` scrubbing email and verifying `v1-baseline` fails while `v2-guarded` passes, and `compare.py` passing all 22 files and behavior checks.

## Optional live judge API

Copy `.env.example` to `.env`, set `OPENAI_API_KEY`, and pass `--judge <model-id>` to `evalkit.judges` or `evalkit.gate`. Never commit `.env`.
