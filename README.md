# Agent Evals and Red-Teaming

Demonstrate agent functional quality and security boundaries through repeatable **golden datasets**, **calibrated judges**, **red-team attack suites**, and **CI release gates**. This repository implements **Course 06 — Agent Evals and Red-Teaming** (5 hours, 10 × 30 min) from the ADaSci Trainer Curriculum Plan (Courses 5 to 8), using a synthetic **refund-ops tool-using agent** (`project/`).

> **Videos:** Recorded course videos will be uploaded later. Complete presenter scripts are ready in [VIDEO-SCRIPT.md](VIDEO-SCRIPT.md), [RECORDING-SCRIPT-5H.md](RECORDING-SCRIPT-5H.md), and [RECORDING-SCRIPT-RUN-PROJECT.md](RECORDING-SCRIPT-RUN-PROJECT.md).

**New to agent evals and red-teaming?** Read [AGENT-EVALS-AND-REDTEAMING-THEORY.md](AGENT-EVALS-AND-REDTEAMING-THEORY.md) first (with [Agent-Evals-Theory-Deck.pptx](Agent-Evals-Theory-Deck.pptx)), then read [PROJECT-EXPLAINED.md](PROJECT-EXPLAINED.md) for every task, rubric dimension, payload, and module.

**Building from scratch?** Start at [implementation/README.md](implementation/README.md) — it builds the full project module by module inside `implementation/learner-evals/` with `check.py` and `compare.py`.

Start with the [project brief](PROJECT-BRIEF.md) and [setup instructions](BUILD.md#prerequisites-and-setup). Follow the five code-along chapters, [STEP-BY-STEP.md](STEP-BY-STEP.md), or the [verified offline walkthrough](WALKTHROUGH.md).

| Module | Time | Code-along | What you build |
|---|---:|---|---|
| M1. Golden Datasets | 60 min | [01 Golden Datasets](code-along/01-golden-datasets.md) | 10-task golden dataset, stateful sandbox, trace capture, deterministic outcome/trajectory/state checks |
| M2. Rubrics & Judges | 60 min | [02 Rubrics & Judges](code-along/02-rubrics-judges.md) | Unambiguous rubric & error taxonomy, 5 borderline calibration cases, anti-bias judge, Cohen's kappa & swap check |
| M3. CI Regression | 60 min | [03 CI Regression](code-along/03-ci-regression.md) | `pytest`/`unittest` suite, SQLite experiment store, CI release gate blocking seeded degradations |
| M4. Red-Teaming | 60 min | [04 Red-Teaming](code-along/04-red-teaming.md) | 5 adversarial payloads (prompt injection, data exfiltration, unsafe tools, cross-tenant), severity & remediation log |
| M5. Ops & Remediation | 30 min | [05 Ops & Remediation](code-along/05-ops-remediation.md) | Production trace KPI monitor, incident-to-regression converter (`PROD-INC-01` → `REG-PROD-INC-01`) |
| Capstone Workshop | 30 min | [CAPSTONE.md](CAPSTONE.md) | Regression + adversarial suite scoping, CI rule verification, grading rubric & evidence checklist |

Additional references: [COURSE.md](COURSE.md) (5-hour syllabus), [HLD.md](HLD.md) (architecture & trust boundaries), [LLD.md](LLD.md) (contracts & CLI), [BUILD.md](BUILD.md) (short build guide), [evidence/VERIFICATION.md](evidence/VERIFICATION.md) (real verified offline results), [Agent-Evals-Teaching-Deck.pptx](Agent-Evals-Teaching-Deck.pptx) (teaching deck), and [`.github/workflows/eval-gate.yml`](.github/workflows/eval-gate.yml) (CI workflow).

## Run the finished reference

Python 3.12+ (no packages required for offline mode; `pytest` optional and used in CI):

```bash
cd project
python -m unittest discover -s tests -v
python -m evalkit.datasets --profile v2-guarded
python -m evalkit.judges --mode agreement
python -m evalkit.redteam --profile v1-baseline
python -m evalkit.redteam --profile v2-guarded
python -m evalkit.gate --profile v2-guarded --store runs/experiments.sqlite --out runs/gate-pass
python -m evalkit.gate --profile v0-degraded --baseline runs/gate-pass/gate-report-v2-guarded.json --store runs/experiments.sqlite --out runs/gate-block
python -m evalkit.ops promote data/production_incident_trace.json --out runs/promoted/REG-PROD-INC-01.json
```

All commands run offline and deterministically using `replay-judge-v1`. To run the judge against a live OpenAI-compatible API, copy `project/.env.example` to `project/.env`, add `OPENAI_API_KEY`, and pass `--judge <model-id>`.
