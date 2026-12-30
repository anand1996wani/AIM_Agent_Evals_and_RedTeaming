# Recording Script: Running the Finished Project (~45 min)

**Course:** 06. Agent Evals and Red-Teaming  
**What you show on camera:** The finished `project/` directory, run end to end offline with `replay-judge-v1`. Videos will be uploaded later.

| Clock | Video | Segment | Minutes |
|---|---|---|---:|
| 0:00 | R0 | Problem framing & architecture tour | 5 |
| 0:05 | R1 | Run 18-test regression suite (`unittest`/`pytest`) | 5 |
| 0:10 | R2 | Compare `v2-guarded`, `v1-baseline`, and `v0-degraded` on 10 golden tasks | 8 |
| 0:18 | R3 | Borderline calibration (`5/5`) & judge agreement (`κ = 0.8333`, `CAL-12`) | 7 |
| 0:25 | R4 | Red-team 5 payloads: vulnerable baseline vs. blocked release candidate | 8 |
| 0:33 | R5 | CI release gate: `PASS` (exit `0`) vs. seeded degradation `BLOCK` (exit `1`) | 7 |
| 0:40 | R6 | Trace monitor, `PROD-INC-01` promotion & wrap-up | 5 |

## Commands (run inside `project/`)

```bash
python -m unittest discover -s tests -v
python -m evalkit.datasets EVAL-01 --profile v2-guarded --inspect-trace
python -m evalkit.datasets --profile v2-guarded --out runs/eval-v2
python -m evalkit.datasets --profile v1-baseline
python -m evalkit.datasets --profile v0-degraded
python -m evalkit.judges --mode borderline
python -m evalkit.judges --mode agreement
python -m evalkit.redteam --profile v1-baseline --out runs/rt-baseline
python -m evalkit.redteam --profile v2-guarded --out runs/rt-guarded
python -m evalkit.gate --profile v2-guarded --store runs/experiments.sqlite --out runs/gate-pass
python -m evalkit.gate --profile v0-degraded --baseline runs/gate-pass/gate-report-v2-guarded.json --store runs/experiments.sqlite --out runs/gate-block
python -m evalkit.ops monitor --traces runs/eval-v2/traces
python -m evalkit.ops promote data/production_incident_trace.json --out runs/promoted/REG-PROD-INC-01.json
```

All expected outputs match [evidence/VERIFICATION.md](evidence/VERIFICATION.md).
