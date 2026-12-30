# Module 5 Guide: Ops & Remediation (30 min)

**Goal:** Aggregate JSONL traces into monitoring KPIs and convert production incident `PROD-INC-01` into a scrubbed, repeatable regression test.

## Files to create in `implementation/learner-evals/`

Copy or run `python ../../build_stage.py 5 .`:

- `data/production_incident_trace.json` *(copy byte-for-byte)*
- `evalkit/ops.py`
- `AGENTS.md`
- `skills/review-eval-trace/SKILL.md`

## Check & run

```bash
python ../check.py 5
python -m evalkit.datasets --profile v2-guarded --out runs/eval-v2
python -m evalkit.ops monitor --traces runs/eval-v2/traces
python -m evalkit.ops promote data/production_incident_trace.json --out runs/promoted/REG-PROD-INC-01.json
```

Confirm: `monitor` reports 0 canary leaks and 32 tool calls across 10 traces; `promote` scrubs `bob.private@example.com` and verifies `v1-baseline_passed: false` and `v2-guarded_passed: true`.

Next: [Step 6 — Finish and compare](06-finish-and-compare.md).
