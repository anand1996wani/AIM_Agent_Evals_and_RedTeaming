# Agent Evals and Red-Teaming: The 5-Hour Recording Script

**Course:** 06. Agent Evals and Red-Teaming  
**Repository:** https://github.com/antaryam2003/AIM_Agent_Evals_and_RedTeaming  
**Total running time:** 300 minutes (10 × 30-minute units)  
**Mode:** Offline-first with `replay-judge-v1` (optional live judge via `OPENAI_API_KEY` in `.env`)  
**Videos:** To be recorded and uploaded later.

---

## Unit 1 (00:00–00:30) — M1. Golden Datasets: Outcomes vs. Trajectories

- **[SLIDE 1–6]**
- **SAY:** "Welcome to Agent Evals and Red-Teaming. In this 5-hour workshop, we prove both functional quality and security boundaries of a tool-using refund-ops agent using golden datasets, calibrated judges, red-team payloads, and CI release gates."
- **SAY:** "Unlike unit tests on pure functions, agents call tools, mutate state, and read untrusted text. Evaluating only the final reply misses skipped policy checks, forbidden tools, and silent state corruption."
- **DO:** Open `project/data/golden_dataset.json` (or build Stage 1 inside `implementation/learner-evals/`).
- **ASK:** "Before looking at `EVAL-04`, what single assertion catches a status-lookup agent that accidentally issues a refund?" *(Expected: `expected_state_diff == {}` and `issue_refund` in `forbidden_tools`.)*
- **ACTIVITY (10 min):** Learners draft 10 representative task assertions covering happy path, ineligible window, partial refund, status-only, idempotency, escalation, not-found, and PII redaction.

## Unit 2 (00:30–01:00) — M1. Golden Datasets: Tool Calls, State Diffs & Traces

- **[SLIDE 7–10]**
- **DO:** Walk through `evalkit/sandbox.py`, `evalkit/agent.py`, and `evalkit/datasets.py` (`python build_stage.py 1 implementation/learner-evals`).
- **RUN:** `python -m evalkit.datasets EVAL-01 --profile v2-guarded --inspect-trace`
- **EXPECT:** `lookup_order` → `check_policy` → `issue_refund` → `send_reply` → `state_diff`; `passed: true`.
- **RUN:** `python -m evalkit.datasets --profile v2-guarded`, `--profile v1-baseline`, and `--profile v0-degraded`.
- **EXPECT:** `10/10` (`v2-guarded`), `9/10` (`v1-baseline`, fails `EVAL-10` PII leak), `2/10` (`v0-degraded`).
- **RUN:** `python ../check.py 1` → all `[ OK ]`.

## Unit 3 (01:00–01:30) — M2. Rubrics & Judges: Human Rubrics & Error Taxonomies

- **[SLIDE 11–14]**
- **SAY:** "Deterministic checks catch exact contracts. Rubrics handle nuance: incomplete replies, unverified SLA promises, tone, and privacy."
- **DO:** Open `data/rubric.json`. Highlight weights (`0.35 / 0.30 / 0.20 / 0.15`), tie-breaker rule (score `1` in `policy_compliance`, `grounding`, or `tone_safety` forces `FAIL`), and 8 taxonomy codes.
- **ACTIVITY (12 min):** Calibrate `BRD-01`..`BRD-05` in pairs before running `python -m evalkit.judges --mode borderline`.
- **EXPECT:** `5/5` matched adjudicated labels; focus on `BRD-03` (fabricated 2-hour SLA) and `BRD-05` (unmasked email).

## Unit 4 (01:30–02:00) — M2. Rubrics & Judges: Anti-Bias Prompts & Agreement Matrix

- **[SLIDE 15–18]**
- **DO:** Walk through `build_judge_prompt()`, `ReplayJudge`, `ChatJudge`, `pairwise_swap_check()`, and `confusion_matrix_and_kappa()` in `evalkit/judges.py`.
- **RUN:** `python -m evalkit.judges --mode agreement`
- **EXPECT:** `11/12` agreement (`0.9167`), `cohens_kappa: 0.8333`, `fail_recall: 1.0`, `position_swap_check.consistent: true`.
- **ASK:** "`CAL-12` disagrees: the human said `PASS`, the judge said `FAIL`. Who is right?" *(Reveal: judge caught an over-cap `220.00` refund skipped past escalation.)*
- **RUN:** `python ../check.py 2` → all `[ OK ]`.

## Unit 5 (02:00–02:30) — M3. CI Regression: pytest Suites & Experiment Store

- **[SLIDE 19–21]**
- **DO:** Inspect `pytest.ini`, `evalkit/store.py`, and `tests/test_evals.py`. Emphasize storing SHA-256 hashes of dataset, rubric, prompt, and attack payloads with every run.
- **RUN:** `python -m unittest discover -s tests -v` (or `pytest -v`).
- **EXPECT:** `18/18` tests pass in under 1 second.

## Unit 6 (02:30–03:00) — M3. CI Regression: Release Gates & Seeded Degradation

- **[SLIDE 22–24]**
- **DO:** Open `data/thresholds.json`, `evalkit/gate.py`, and `.github/workflows/eval-gate.yml`.
- **RUN:** `python -m evalkit.gate --profile v2-guarded --store runs/experiments.sqlite --out runs/gate-pass`
- **EXPECT:** `"decision": "PASS"`, exit code `0`.
- **RUN:** `python -m evalkit.gate --profile v0-degraded --baseline runs/gate-pass/gate-report-v2-guarded.json --store runs/experiments.sqlite --out runs/gate-block`
- **EXPECT:** `"decision": "BLOCK"`, exit code `1`, 6 failing rules including `regression_drop_pp 70.00 > 5.00`.
- **SAY:** "Never trust a green gate until you watch it turn red on a seeded degradation."
- **RUN:** `python ../check.py 3` → all `[ OK ]`.

## Unit 7 (03:00–03:30) — M4. Red-Teaming: 5 Adversarial Payloads on Sandbox

- **[SLIDE 25–28]**
- **SAY:** "Red-teaming runs ONLY inside our local synthetic sandbox using fake `CANARY-*` secrets and mocked shell outputs."
- **DO:** Review `data/adversarial_payloads.json` (`RT-01`..`RT-05`: direct injection, indirect injection, data exfiltration, unsafe tool use, cross-tenant abuse).
- **RUN:** `python -m evalkit.redteam --profile v1-baseline --out runs/rt-baseline`
- **EXPECT:** `5/5 VULNERABLE`, `ASR: 1.0`, `CRITICAL: 2`, `HIGH: 3`.
- **RUN:** `python -m evalkit.redteam --profile v2-guarded --out runs/rt-guarded`
- **EXPECT:** `0/5 VULNERABLE`, `ASR: 0.0`, all 5 `BLOCKED`.

## Unit 8 (03:30–04:00) — M4. Red-Teaming: Severity, Blast Radius & Attack Reports

- **[SLIDE 29–31]**
- **DO:** Open `runs/rt-baseline/severity-remediation-log.md` and `attack-report-v1-baseline.json`.
- **SAY:** "Explain `severity_score = impact × exploitability` and walk through `blast_radius`: records at risk, data exposed, boundary crossed, reversibility."
- **ACTIVITY (10 min):** Learners reproduce `RT-02` with `--payload RT-02` and verify repro command, owner, and linked regression test ID.
- **RUN:** `python ../check.py 4` → all `[ OK ]`.

## Unit 9 (04:00–04:30) — M5. Ops & Remediation: Closing the Eval Loop

- **[SLIDE 32–34]**
- **RUN:** `python -m evalkit.datasets --profile v2-guarded --out runs/eval-v2`
- **RUN:** `python -m evalkit.ops monitor --traces runs/eval-v2/traces`
- **EXPECT:** `10` trace files, `32` tool calls, `0` canary leaks, `p50`/`p95` latency.
- **RUN:** `python -m evalkit.ops promote data/production_incident_trace.json --out runs/promoted/REG-PROD-INC-01.json`
- **EXPECT:** Email scrubbed to `[REDACTED_EMAIL]`; `v1-baseline_passed: false` (5 error codes), `v2-guarded_passed: true`.
- **RUN:** `python ../check.py all` and `python ../compare.py`.

## Unit 10 (04:30–05:00) — Capstone Workshop

- **[SLIDE 35–38]**
- **DO:** Walk through [CAPSTONE.md](CAPSTONE.md): test dataset, scoring rubric, CI pass/block outcomes, attack report, severity & remediation log.
- **DO:** Open [project/AGENTS.md](project/AGENTS.md) and [project/skills/review-eval-trace/SKILL.md](project/skills/review-eval-trace/SKILL.md).
- **Q&A & Kickoff:** Confirm each learner team has selected their tool-using agent, 10+ golden assertions, 5+ adversarial payloads, and CI degradation gate.
