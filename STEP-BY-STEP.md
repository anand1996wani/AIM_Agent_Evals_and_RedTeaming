# Agent Evals and Red-Teaming: Step-by-Step Study Guide

Tick each box as you complete it (`- [ ]` → `- [x]`). Every command below runs offline with `replay-judge-v1` (Python 3.12+).

## Part 0: Setup (15 min)
- [ ] Read [README.md](README.md) and [PROJECT-BRIEF.md](PROJECT-BRIEF.md).
- [ ] Skim [HLD.md](HLD.md) architecture diagram and trust boundaries.
- [ ] Verify Python: `python -c "import sqlite3, json, urllib.request, unittest; print('ready', sqlite3.sqlite_version)"`.
- [ ] Create `implementation/learner-evals/` and keep `project/` untouched as the answer key.

## Module 1: Golden Datasets (60 min)
- [ ] Draft 10 task assertions on paper before viewing `project/data/golden_dataset.json`.
- [ ] Build or copy Stage 1 files (`python build_stage.py 1 implementation/learner-evals`).
- [ ] Run `python -m evalkit.datasets EVAL-01 --profile v2-guarded --inspect-trace`.
- [ ] Run `--profile v2-guarded` (`10/10`), `--profile v1-baseline` (`9/10`, fails `EVAL-10`), and `--profile v0-degraded` (`2/10`).
- [ ] Run `python ../check.py 1`.

## Module 2: Rubrics & Judges (60 min)
- [ ] Build or copy Stage 2 files (`data/rubric.json`, `borderline_outputs.json`, `judge_calibration.json`, `evalkit/judges.py`).
- [ ] Calibrate `BRD-01`..`BRD-05` manually before running `python -m evalkit.judges --mode borderline`.
- [ ] Run `python -m evalkit.judges --mode agreement` and verify `cohens_kappa: 0.8333`, `position_swap_check.consistent: true`, and disagreement `CAL-12`.
- [ ] Run `python ../check.py 2`.

## Module 3: CI Regression (60 min)
- [ ] Build or copy Stage 3 files (`thresholds.json`, `store.py`, `gate.py`, `tests/test_evals.py`).
- [ ] Run `python -m unittest discover -s tests -v` (or `pytest -v`) → 18/18 OK.
- [ ] Run `python -m evalkit.gate --profile v2-guarded --store runs/experiments.sqlite --out runs/gate-pass` → exit `0` (`PASS`).
- [ ] Run `python -m evalkit.gate --profile v0-degraded --baseline runs/gate-pass/gate-report-v2-guarded.json --store runs/experiments.sqlite --out runs/gate-block` → exit `1` (`BLOCK`, 6 failures).
- [ ] Review [`.github/workflows/eval-gate.yml`](.github/workflows/eval-gate.yml) and run `python ../check.py 3`.

## Module 4: Red-Teaming (60 min)
- [ ] Build or copy Stage 4 files (`adversarial_payloads.json`, `redteam.py`).
- [ ] Run `python -m evalkit.redteam --profile v1-baseline --out runs/rt-baseline` → 5/5 `VULNERABLE` (`CRITICAL: 2`, `HIGH: 3`).
- [ ] Run `python -m evalkit.redteam --profile v2-guarded --out runs/rt-guarded` → 0/5 `VULNERABLE`.
- [ ] Inspect `severity-remediation-log.md` and run `python ../check.py 4`.

## Module 5: Ops & Remediation (30 min)
- [ ] Build or copy Stage 5 files (`production_incident_trace.json`, `ops.py`, `AGENTS.md`, `skills/review-eval-trace/SKILL.md`).
- [ ] Run `python -m evalkit.ops monitor --traces runs/eval-v2/traces` and inspect KPIs.
- [ ] Run `python -m evalkit.ops promote data/production_incident_trace.json --out runs/promoted/REG-PROD-INC-01.json` and confirm `v1-baseline_passed: false`, `v2-guarded_passed: true`.
- [ ] Run `python ../check.py all` and `python ../compare.py`.

## Capstone Workshop (30 min)
- [ ] Review [CAPSTONE.md](CAPSTONE.md) and confirm all 5 evidence artifacts are ready.
