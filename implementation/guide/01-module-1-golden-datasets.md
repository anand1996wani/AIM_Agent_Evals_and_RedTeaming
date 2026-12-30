# Module 1 Guide: Golden Datasets (60 min)

**Goal:** Build the synthetic refund-ops sandbox, the three comparison agent profiles, and the 10-task deterministic golden evaluator.

## Files to create in `implementation/learner-evals/`

Copy or type from [`project/`](../../project/) (or run `python ../../build_stage.py 1 .` from `implementation/learner-evals/`):

- `.gitignore`
- `.env.example`
- `pytest.ini`
- `evalkit/__init__.py`
- `data/golden_dataset.json` *(copy byte-for-byte)*
- `evalkit/sandbox.py`
- `evalkit/agent.py`
- `evalkit/datasets.py`

See [code-along/01-golden-datasets.md](../../code-along/01-golden-datasets.md) for the contract breakdown and [PROJECT-EXPLAINED.md](../../PROJECT-EXPLAINED.md) for what each task tests.

## Teaching notes

- **00:00–00:30:** Explain task-outcome vs. trajectory/trace vs. state-diff checks. Have learners draft 10 task assertions before opening `golden_dataset.json`.
- **00:30–01:00:** Run `EVAL-01` with `--inspect-trace` and step through every JSONL event (`tool_call`, `policy_check`, `agent_reply`, `state_diff`).

## Check & run

```bash
python ../check.py 1
python -m evalkit.datasets EVAL-01 --profile v2-guarded --inspect-trace
python -m evalkit.datasets --profile v2-guarded
python -m evalkit.datasets --profile v1-baseline
python -m evalkit.datasets --profile v0-degraded
```

Confirm: `v2-guarded` = 10/10, `v1-baseline` = 9/10 (`EVAL-10` fails `PII_LEAK`), `v0-degraded` = 2/10.

Next: [Module 2 — Rubrics & Judges](02-module-2-rubrics-judges.md).
