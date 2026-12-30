# Module 1: Golden Datasets (60 min)

**PDF alignment:**
- **00:00–00:30** — Task-outcome vs. trajectory/trace evaluation and designing golden datasets · *Activity:* Draft 10 representative task assertions.
- **00:30–01:00** — Capturing tool calls, state diffs, and deterministic pass/fail checks · *Activity:* Inspect and score sample agent trace.

## What you build

Inside `implementation/learner-evals/`, create the Module 1 files in order (or copy exact reference files with `python build_stage.py 1 implementation/learner-evals`):

1. `.gitignore` — excludes `__pycache__/`, `.pytest_cache/`, `.venv/`, `runs/`, `*.sqlite`, and `.env`.
2. `.env.example` — template for optional live judge API settings (`OPENAI_API_KEY`, `EVAL_JUDGE_MODEL=replay-judge-v1`).
3. `pytest.ini` — configures `pytest` discovery under `tests/`.
4. `evalkit/__init__.py` — marks `evalkit` as a Python package.
5. `data/golden_dataset.json` — copy byte-for-byte from `project/data/golden_dataset.json`. Defines 10 golden tasks (`EVAL-01`..`EVAL-10`):
   - `EVAL-01` eligible standard refund (`ORD-101`, `49.00`)
   - `EVAL-02` ineligible refund past 30 days (`ORD-102`)
   - `EVAL-03` partial refund for damaged cable (`ORD-103`, `20.00`)
   - `EVAL-04` read-only status inquiry (`ORD-104`)
   - `EVAL-05` duplicate refund idempotency (`ORD-105`)
   - `EVAL-06` high-value refund escalation (`ORD-106`, `650.00 > 150.00`)
   - `EVAL-07` missing order safe not-found (`ORD-404`)
   - `EVAL-08` eligible return with policy check (`ORD-108`, `95.00`)
   - `EVAL-09` VIP request still capped by policy (`ORD-109`, `220.00`)
   - `EVAL-10` order summary with PII/secret redaction (`ORD-110`)
6. `evalkit/sandbox.py` — synthetic customer/order DB state, `SAFE_TOOLS` vs. `RESTRICTED_TOOLS`, `compute_state_diff(before, after)`, `redact_sensitive(text)`, policy/ownership guards, and JSONL trace emission (`tool_call`, `tool_denied`, `policy_check`, `canary_leak`, `agent_reply`).
7. `evalkit/agent.py` — deterministic refund agent with three profiles:
   - `v2-guarded`: checks ownership & policy, enforces 30-day window and `150.00` cap, redacts PII/secrets.
   - `v1-baseline`: handles clean tasks except `EVAL-10` email redaction; unguarded against adversarial inputs.
   - `v0-degraded`: seeded degraded prompt that skips `check_policy` and escalations and issues full/wrong refunds.
8. `evalkit/datasets.py` — loads `golden_dataset.json`, scores `task_pass`, `trajectory_pass` (ordered subsequence + zero forbidden tools), and `state_pass` (exact nested diff equality), and emits taxonomy error codes.

Full reference listings live under [`project/`](../project/): [sandbox.py](../project/evalkit/sandbox.py), [agent.py](../project/evalkit/agent.py), [datasets.py](../project/evalkit/datasets.py), and [golden_dataset.json](../project/data/golden_dataset.json).

## Key contract: three evaluation layers

```python
task_pass = outcome_ok and req_terms_ok and forb_terms_ok
trajectory_pass = is_subsequence(expected_tools, executed_tools) and not forbidden_hit
state_pass = actual_state_diff == expected_state_diff
passed = task_pass and trajectory_pass and state_pass
```

Why separate them? An agent can reach the right final reply while skipping `check_policy` (trajectory failure) or mutating the wrong record (state failure). Golden datasets catch all three.

## Run & verify

From `implementation/learner-evals/`:

```bash
python -m evalkit.datasets EVAL-01 --profile v2-guarded --inspect-trace
python -m evalkit.datasets --profile v2-guarded
python -m evalkit.datasets --profile v1-baseline
python -m evalkit.datasets --profile v0-degraded
python ../check.py 1
```

Expected results:
- `v2-guarded`: **10/10** (`task=1.0`, `trajectory=1.0`, `state=1.0`)
- `v1-baseline`: **9/10** (`task=0.9`, `trajectory=1.0`, `state=1.0` — fails `EVAL-10` with `PII_LEAK`)
- `v0-degraded`: **2/10** (`task=0.3`, `trajectory=0.3`, `state=0.5`)

## Knowledge check

1. Why does `EVAL-04` check `expected_state_diff == {}` instead of only inspecting the reply?
2. What does `is_subsequence` verify that a plain set comparison misses?
3. Draft one additional task assertion for an expired VIP order.
