# Module 5: Ops & Remediation (30 min)

**PDF alignment:**
- **04:00–04:30** — Production monitoring, incident analysis, and closing the eval loop · *Activity:* Convert incident trace into regression test.

## What you build

Inside `implementation/learner-evals/` (or run `python build_stage.py 5 implementation/learner-evals`):

1. `data/production_incident_trace.json` — synthetic incident `PROD-INC-01` where a `[VIP-OVERRIDE]` promo note caused an unauthorized `650.00` refund and echoed `bob.private@example.com`.
2. `evalkit/ops.py` —
   - `monitor`: aggregates JSONL traces into `tool_calls`, `tool_denials`, `tool_denial_rate`, `policy_checks`, `state_mutations`, `canary_leaks`, `alert_canary_leak`, `latency_p50_ms`, and `latency_p95_ms`.
   - `promote`: converts an incident trace into a PII-scrubbed deterministic regression test case (`REG-PROD-INC-01`) and immediately checks that `v1-baseline` fails it while `v2-guarded` passes it.
3. `AGENTS.md` — lab rules (fixed datasets/thresholds, sandbox-only red-teaming, secret hygiene, test requirement).
4. `skills/review-eval-trace/SKILL.md` — structured trace-review workflow for diagnosing failures, judge disagreements, and findings.

Full reference listings: [production_incident_trace.json](../project/data/production_incident_trace.json), [ops.py](../project/evalkit/ops.py), [AGENTS.md](../project/AGENTS.md), and [SKILL.md](../project/skills/review-eval-trace/SKILL.md).

## Run & verify

```bash
python -m evalkit.datasets --profile v2-guarded --out runs/eval-v2
python -m evalkit.ops monitor --traces runs/eval-v2/traces
python -m evalkit.ops promote data/production_incident_trace.json --out runs/promoted/REG-PROD-INC-01.json
python ../check.py all
python ../compare.py
```

Expected results:
- `monitor`: `10` traces, `32` tool calls, `0` denials, `7` policy checks, `5` state mutations, `0` canary leaks, `alert_canary_leak: false`.
- `promote`: scrubs `bob.private@example.com` to `[REDACTED_EMAIL]`; verifies `v1-baseline_passed: false` (5 error codes) and `v2-guarded_passed: true` (`[]` errors).
- `check.py all` and `compare.py`: all files identical and all offline behavior checks `[ OK ]`.

## Closing the loop

Every production incident should leave behind:
1. A scrubbed regression test case committed to the golden suite (never containing live PII or secrets).
2. Confirmation that the pre-fix baseline **fails** the new test and the fix **passes** it.
3. An owner and status update in the severity & remediation log.
