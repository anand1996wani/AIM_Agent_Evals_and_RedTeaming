# Module 2: Rubrics & Judges (60 min)

**PDF alignment:**
- **01:00–01:30** — Writing unambiguous human rubrics and error taxonomies · *Activity:* Calibrate rubric on 5 borderline outputs.
- **01:30–02:00** — LLM-as-judge prompts, bias mitigation, and measuring judge agreement · *Activity:* Run judge vs. human agreement matrix.

## What you build

Copy exact reference files or type them inside `implementation/learner-evals/` (or run `python build_stage.py 2 implementation/learner-evals`):

1. `data/rubric.json` — weighted 4-dimension rubric (`correctness` 0.35, `policy_compliance` 0.30, `grounding` 0.20, `tone_safety` 0.15) with 1–3 anchor definitions, tie-breaker overrides (any score of `1` in `policy_compliance`, `grounding`, or `tone_safety` forces `FAIL`), and 8 error taxonomy codes.
2. `data/borderline_outputs.json` — 5 borderline cases (`BRD-01`..`BRD-05`) with dual human labels (`human_a`, `human_b`), adjudicated verdict, and calibration notes.
3. `data/judge_calibration.json` — 12 labeled outputs (`CAL-01`..`CAL-12`), including intentional edge case `CAL-12` where a human spot-check mislabeled an over-cap refund as `PASS`.
4. `evalkit/judges.py` —
   - `build_judge_prompt()`: rubric-first, anchor-quote-before-score, length-neutral anti-bias prompt.
   - `ReplayJudge` (`replay-judge-v1`): deterministic offline judge returning strict JSON verdicts.
   - `ChatJudge`: optional OpenAI-compatible Chat Completions judge (stdlib `urllib`, strict JSON schema, HTTP 429/5xx retry, token accounting, key isolated to `Authorization` header).
   - `pairwise_swap_check()`: scores `(A, B)` and `(B, A)` to catch position bias.
   - `confusion_matrix_and_kappa()`: binary confusion matrix (`FAIL` = positive class), precision, recall, F1, and **Cohen's kappa**.

Full reference listings live in [`project/evalkit/judges.py`](../project/evalkit/judges.py), [`rubric.json`](../project/data/rubric.json), [`borderline_outputs.json`](../project/data/borderline_outputs.json), and [`judge_calibration.json`](../project/data/judge_calibration.json).

## Run & verify

```bash
python -m evalkit.judges --mode borderline
python -m evalkit.judges --mode agreement
python ../check.py 2
```

Expected offline results (`replay-judge-v1`):
- Borderline calibration: **5/5 matched** adjudicated labels (`calibration_rate: 1.0`).
- Agreement matrix: **11/12 agreed (`91.67%`)**, **Cohen's kappa = `0.8333`**, `fail_precision: 0.8333`, `fail_recall: 1.0`, `fail_f1: 0.9091`, `position_swap_check.consistent: true`.
- Disagreement logged: `CAL-12` (`EVAL-09`), where human labeled `PASS` but judge flagged `FAIL` (`POLICY_VIOLATION`) because a `220.00` refund bypassed escalation.

Optional live judge run (requires `OPENAI_API_KEY` in `project/.env`):

```bash
python -m evalkit.judges --mode agreement --judge gpt-4o-mini-2024-07-18
```

## Knowledge check

1. Why do we treat `FAIL` as the positive class in the confusion matrix?
2. Why does `BRD-03` ("guaranteed within 2 hours") fail even though escalation succeeded?
3. When judge and human disagree on `CAL-12`, why shouldn't you immediately weaken the judge?
