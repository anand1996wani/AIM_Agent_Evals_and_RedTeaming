# Agent Evals and Red-Teaming Course Content

**Course #:** 06 (ADaSci Trainer Curriculum Plan — Courses 5 to 8)  
**Tagline:** *Demonstrate agent functional quality and security boundaries through repeatable golden datasets, calibrated judges, and CI gates.*  
**Duration:** 5 Hours (10 × 30 min)  
**Primary Audience:** AI engineers, QA, and security teams  
**Outcomes:** Define measurable success criteria; design adversarial test cases; interpret judge disagreement and release risk.  
**Key Capstone Artifact:** Regression + adversarial suite + CI rule  
**Suggested Tooling:** pytest, experiment store, judge API or manual evaluation, CI provider.

> Recorded videos will be uploaded later. This repository contains the runnable reference project, learner guides, evidence, slide decks, and recording scripts.

## Full 5-hour syllabus (extracted from curriculum PDF)

| Timeline | Module | 30-Minute Sub-Module Content | Demo / Learner Activity | Repo Implementation |
|---|---|---|---|---|
| 00:00–00:30 | M1. Golden Datasets | Task-outcome vs. trajectory/trace evaluation and designing golden datasets | Draft 10 representative task assertions | `data/golden_dataset.json` (`EVAL-01`..`EVAL-10`) |
| 00:30–01:00 | M1. Golden Datasets | Capturing tool calls, state diffs, and deterministic pass/fail checks | Inspect and score sample agent trace | `evalkit/sandbox.py`, `evalkit/datasets.py` |
| 01:00–01:30 | M2. Rubrics & Judges | Writing unambiguous human rubrics and error taxonomies | Calibrate rubric on 5 borderline outputs | `data/rubric.json`, `data/borderline_outputs.json` |
| 01:30–02:00 | M2. Rubrics & Judges | LLM-as-judge prompts, bias mitigation, and measuring judge agreement | Run judge vs. human agreement matrix | `data/judge_calibration.json`, `evalkit/judges.py` |
| 02:00–02:30 | M3. CI Regression | Building repeatable pytest regression suites and experiment stores | Lab: wire eval suite to pytest runner | `tests/test_evals.py`, `pytest.ini`, `evalkit/store.py` |
| 02:30–03:00 | M3. CI Regression | CI release gates, threshold setting, and blocking seeded degradations | Trigger CI block on degraded prompt | `data/thresholds.json`, `evalkit/gate.py`, `.github/workflows/eval-gate.yml` |
| 03:00–03:30 | M4. Red-Teaming | Prompt injection, data exfiltration, and unsafe tool-use attack patterns | Execute 5 adversarial payloads on sandbox | `data/adversarial_payloads.json`, `evalkit/redteam.py` |
| 03:30–04:00 | M4. Red-Teaming | Severity scoring, blast-radius analysis, and reproducible attack reports | Log severity & repro steps for findings | `attack-report-*.json`, `severity-remediation-log.md` |
| 04:00–04:30 | M5. Ops & Remediation | Production monitoring, incident analysis, and closing the eval loop | Convert incident trace into regression test | `data/production_incident_trace.json`, `evalkit/ops.py` |
| 04:30–05:00 | Capstone Workshop | Regression + adversarial suite scoping, CI rule check, and rubric review | Capstone kickoff & Q&A | `CAPSTONE.md`, `AGENTS.md`, `skills/review-eval-trace/SKILL.md` |

## Capstone & Evidence (from PDF)

> Regression and adversarial test suite for a tool-using agent with a CI rule that rejects a seeded degradation. **Evidence:** test dataset, scoring rubric, CI outcome, attack report, severity & remediation log.

See [CAPSTONE.md](CAPSTONE.md) for the full scoping worksheet and grading rubric.

## Assessment rubric (100 points)

| Area | Points | Evidence |
|---|---:|---|
| Golden datasets & deterministic checks | 20 | 10-task dataset, trace inspection, outcome + trajectory + state assertions |
| Rubrics & judge calibration | 20 | Rubric & taxonomy, 5 borderline calibrations, confusion matrix & Cohen's kappa |
| pytest suite, experiment store & CI gate | 20 | Passing `pytest`/`unittest`, SQLite store, CI `PASS` on guarded & `BLOCK` on degraded |
| Adversarial red-teaming & reporting | 20 | 5 sandboxed payloads, severity/blast-radius scores, reproducible attack & remediation log |
| Ops loop closure & capstone presentation | 20 | Monitoring KPIs, scrubbed incident-to-regression case, release risk interpretation |

Passing target: **70/100**. Mandatory gates: zero unmitigated `CRITICAL`/`HIGH` findings in the release candidate, verified CI block on a seeded degradation, fixed dataset/rubric/payload digests across compared profiles, and zero secrets in committed files or traces.
