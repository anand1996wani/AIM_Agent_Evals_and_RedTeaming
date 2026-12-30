# Implementation: build the Agent Evals and Red-Teaming suite step by step

**Start here.** Build the complete evaluation and red-teaming project from an empty folder inside `implementation/learner-evals`, one module at a time. When you finish, `check.py` and `compare.py` confirm your build matches the reference in `project/`.

Every terminal command works offline with Python 3.12+ and zero paid API keys (`replay-judge-v1`). Optional live judge support (`ChatJudge`) uses `.env` and stdlib `urllib`.

---

## Folder layout

```text
AIM_Agent_Evals_and_RedTeaming/
├── project/                       the finished answer key: read it, never edit it
├── build_stage.py                 copies one module's exact reference files
└── implementation/                ← you are here
    ├── README.md                  this page
    ├── check.py                   progress checker (run after every module)
    ├── compare.py                 file + behavior comparator vs project/
    ├── guide/
    │   ├── 00-setup.md
    │   ├── 01-module-1-golden-datasets.md
    │   ├── 02-module-2-rubrics-judges.md
    │   ├── 03-module-3-ci-regression.md
    │   ├── 04-module-4-red-teaming.md
    │   ├── 05-module-5-ops-remediation.md
    │   ├── 06-finish-and-compare.md
    │   ├── 07-run-the-finished-project.md
    │   ├── 08-walkthrough-offline-run.md
    │   ├── COMMANDS-macOS-vs-Windows.md
    │   ├── TROUBLESHOOTING.md
    │   └── walkthrough/
    └── learner-evals/             ← YOUR CODE goes here (created in Step 0)
```

## Module progression

| # | Guide | Course time | Files created | Milestone |
|---|---|---:|---|---|
| 0 | [Setup](guide/00-setup.md) | 10 min | workspace & venv | Python ready in VS Code |
| 1 | [Golden Datasets](guide/01-module-1-golden-datasets.md) | 60 min | `.gitignore`, `.env.example`, `pytest.ini`, `evalkit/__init__.py`, `data/golden_dataset.json`*, `sandbox.py`, `agent.py`, `datasets.py` | 10/10 guarded, 9/10 baseline, 2/10 degraded |
| 2 | [Rubrics & Judges](guide/02-module-2-rubrics-judges.md) | 60 min | `data/rubric.json`*, `borderline_outputs.json`*, `judge_calibration.json`*, `judges.py` | 5/5 borderline calibrated, kappa = 0.8333 |
| 3 | [CI Regression](guide/03-module-3-ci-regression.md) | 60 min | `data/thresholds.json`*, `store.py`, `gate.py`, `tests/test_evals.py` | 18/18 tests, gate PASS (exit 0) / BLOCK (exit 1) |
| 4 | [Red-Teaming](guide/04-module-4-red-teaming.md) | 60 min | `data/adversarial_payloads.json`*, `redteam.py` | 5/5 baseline vulnerable, 0/5 guarded |
| 5 | [Ops & Remediation](guide/05-module-5-ops-remediation.md) | 30 min | `data/production_incident_trace.json`*, `ops.py`, `AGENTS.md`, `skills/review-eval-trace/SKILL.md` | Monitor traces + promote `PROD-INC-01` |
| 6 | [Finish and compare](guide/06-finish-and-compare.md) | 10 min | nothing | Prove replica matches `project/` |
| 7 | [Run the finished project](guide/07-run-the-finished-project.md) | 15 min | nothing | Run full workflow end to end |
| 8 | [Walkthrough: offline run](guide/08-walkthrough-offline-run.md) | 10 min | nothing | Verified screenshots & expected outputs |

\* Copy JSON data files byte-for-byte so SHA-256 digests and scores match the reference reports.

## Check every module

From inside `implementation/learner-evals`:

```bash
python ../check.py 1        # check Module 1
python ../check.py 3        # check Modules 1–3
python ../check.py all      # check every module
python ../check.py 2 --diff # show exact line diffs on mismatch
```

Begin with [Step 0: Setup](guide/00-setup.md).
