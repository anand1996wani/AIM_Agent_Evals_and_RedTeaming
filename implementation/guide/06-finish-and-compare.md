# Step 6: Finish and compare

Verify that your `implementation/learner-evals/` build matches the reference in `project/` both file by file and behaviorally.

From inside `implementation/learner-evals/`:

```bash
python ../check.py all
python ../compare.py
```

Expected summary:
- All 22 reference files report `identical`.
- `tests exit == 0`
- `v2-guarded gate exit == 0`
- `v0-degraded gate exit == 1`
- Dataset, rubric, and attack SHA-256 hashes match exactly.
- `v2-guarded` pass rates (`1.0`, `1.0`, `1.0`) and `v1-baseline` ASR (`1.0`) match.

Next: [Step 7 — Run the finished project](07-run-the-finished-project.md).
