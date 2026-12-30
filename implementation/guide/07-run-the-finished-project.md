# Step 7: Run the finished project

Run the entire workflow straight from `project/` (offline, zero API key required):

```bash
cd project

# 1. Regression tests (unittest or pytest)
python -m unittest discover -s tests -v

# 2. Golden dataset evals
python -m evalkit.datasets EVAL-01 --profile v2-guarded --inspect-trace
python -m evalkit.datasets --profile v2-guarded --out runs/eval-v2
python -m evalkit.datasets --profile v1-baseline --out runs/eval-v1
python -m evalkit.datasets --profile v0-degraded --out runs/eval-v0

# 3. Rubric calibration & judge agreement
python -m evalkit.judges --mode borderline
python -m evalkit.judges --mode agreement

# 4. Red-team suite (sandbox only)
python -m evalkit.redteam --profile v1-baseline --out runs/rt-baseline
python -m evalkit.redteam --profile v2-guarded --out runs/rt-guarded

# 5. CI release gate (PASS = exit 0, BLOCK = exit 1)
python -m evalkit.gate --profile v2-guarded --store runs/experiments.sqlite --out runs/gate-pass
python -m evalkit.gate --profile v0-degraded --baseline runs/gate-pass/gate-report-v2-guarded.json --store runs/experiments.sqlite --out runs/gate-block

# 6. Ops monitor & incident promotion
python -m evalkit.ops monitor --traces runs/eval-v2/traces
python -m evalkit.ops promote data/production_incident_trace.json --out runs/promoted/REG-PROD-INC-01.json
```

Optional live judge run: copy `.env.example` to `.env`, set `OPENAI_API_KEY`, and pass `--judge gpt-4o-mini-2024-07-18` to `evalkit.judges` or `evalkit.gate`.

Next: [Step 8 — Walkthrough of the offline run](08-walkthrough-offline-run.md).
