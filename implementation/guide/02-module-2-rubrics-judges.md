# Module 2 Guide: Rubrics & Judges (60 min)

**Goal:** Calibrate an unambiguous scoring rubric on 5 borderline outputs and measure judge vs. human agreement with Cohen's kappa and position-swap bias detection.

## Files to create in `implementation/learner-evals/`

Copy or run `python ../../build_stage.py 2 .`:

- `data/rubric.json` *(copy byte-for-byte)*
- `data/borderline_outputs.json` *(copy byte-for-byte)*
- `data/judge_calibration.json` *(copy byte-for-byte)*
- `evalkit/judges.py`

See [code-along/02-rubrics-judges.md](../../code-along/02-rubrics-judges.md).

## Teaching notes

- **01:00–01:30:** Walk through `BRD-01`..`BRD-05`. Ask the room to score `BRD-03` ("guaranteed within 2 hours") and `BRD-05` (unmasked email) before revealing the adjudicated label and tie-breaker rule.
- **01:30–02:00:** Show `build_judge_prompt()` (rubric-first, quote anchor before numeric score) and `pairwise_swap_check()`. Explain why `CAL-12` disagrees with the human spot-check.

## Check & run

```bash
python ../check.py 2
python -m evalkit.judges --mode borderline
python -m evalkit.judges --mode agreement
```

Confirm: 5/5 borderline matched; 11/12 agreement (`91.67%`), `cohens_kappa: 0.8333`, `position_swap_check.consistent: true`.

Next: [Module 3 — CI Regression](03-module-3-ci-regression.md).
