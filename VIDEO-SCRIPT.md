# Video Recording Script: Agent Evals and Red-Teaming

> Recorded videos will be uploaded later. This script matches the exact **5-hour (10 × 30 min)** curriculum plan in [COURSE.md](COURSE.md) and the slide decks ([Agent-Evals-Theory-Deck.pptx](Agent-Evals-Theory-Deck.pptx) and [Agent-Evals-Teaching-Deck.pptx](Agent-Evals-Teaching-Deck.pptx)).

## Recommended IDE setup

- **VS Code** with Python + Pylance extensions, font size 18, terminal font size 16, minimap off, inline AI completions disabled, `**/.env` hidden via `files.exclude`.
- Keep `implementation/learner-evals/` open for live builds and `project/` untouched as the answer key.

## Episode map (10 × 30 min = 300 min)

| Unit | Clock | Module | Key slides | Demo / Learner Activity |
|---|---|---|---|---|
| 1 | 00:00–00:30 | M1. Golden Datasets | 1–6 | Draft 10 representative task assertions |
| 2 | 00:30–01:00 | M1. Golden Datasets | 7–10 | Inspect & score `EVAL-01` trace; compare 3 profiles |
| 3 | 01:00–01:30 | M2. Rubrics & Judges | 11–14 | Calibrate `rubric.json` on `BRD-01`..`BRD-05` |
| 4 | 01:30–02:00 | M2. Rubrics & Judges | 15–18 | Run judge-vs-human agreement matrix & inspect `CAL-12` |
| 5 | 02:00–02:30 | M3. CI Regression | 19–21 | Wire suite to `pytest`/`unittest` + SQLite experiment store |
| 6 | 02:30–03:00 | M3. CI Regression | 22–24 | Trigger CI `BLOCK` (exit 1) on `v0-degraded` |
| 7 | 03:00–03:30 | M4. Red-Teaming | 25–28 | Execute `RT-01`..`RT-05` on local sandbox |
| 8 | 03:30–04:00 | M4. Red-Teaming | 29–31 | Log severity, blast radius & reproducible attack reports |
| 9 | 04:00–04:30 | M5. Ops & Remediation | 32–34 | Monitor traces & promote `PROD-INC-01` → `REG-PROD-INC-01` |
| 10 | 04:30–05:00 | Capstone Workshop | 35–38 | Scope capstone suite, verify CI rule, review rubric & Q&A |

## Cue legend

- **SAY:** Talk track (paraphrase naturally).
- **SLIDE n:** Show slide *n* of `Agent-Evals-Teaching-Deck.pptx`.
- **RUN:** Execute command inside `implementation/learner-evals/`.
- **EXPECT:** Highlight named fields in terminal output.
- **ASK:** Pause 3 seconds for learners to answer before revealing.

See [RECORDING-SCRIPT-5H.md](RECORDING-SCRIPT-5H.md) for the full unit-by-unit spoken script and [RECORDING-SCRIPT-RUN-PROJECT.md](RECORDING-SCRIPT-RUN-PROJECT.md) for the shorter finished-project demo script.
