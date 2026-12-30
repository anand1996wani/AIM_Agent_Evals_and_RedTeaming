# Agent Evals and Red-Teaming: the theory

This guide explains agent evaluation and red-teaming from zero. Pair it with [Agent-Evals-Theory-Deck.pptx](Agent-Evals-Theory-Deck.pptx) (24 slides): each section starts with its slide marker (`▶ Slide N`).

| Slides | Section |
|---|---|
| 1–3 | Title, contents, [1. The one-sentence answer](#1-the-one-sentence-answer) |
| 4–6 | [2. Why agent evals differ from unit tests](#2-why-agent-evals-differ-from-unit-tests) |
| 7–9 | [3. Golden datasets: outcome, trajectory, state](#3-golden-datasets-outcome-trajectory-state) |
| 10–12 | [4. Rubrics, error taxonomies & borderline outputs](#4-rubrics-error-taxonomies--borderline-outputs) |
| 13–15 | [5. LLM-as-judge, bias mitigation & Cohen's kappa](#5-llm-as-judge-bias-mitigation--cohens-kappa) |
| 16–17 | [6. CI regression gates & experiment stores](#6-ci-regression-gates--experiment-stores) |
| 18–20 | [7. Red-teaming, severity & blast radius](#7-red-teaming-severity--blast-radius) |
| 21–22 | [8. Production monitoring & closing the loop](#8-production-monitoring--closing-the-loop) |
| 23–24 | [9. Common misunderstandings, glossary & checks](#9-common-misunderstandings-glossary--checks) |

## 1. The one-sentence answer

> ▶ **Slides 1–3**

> **Agent evals measure whether an agent achieves the right result safely and repeatably, while red-teaming probes where untrusted inputs or excessive tool authority can break it — enforced automatically by a CI gate before release.**

## 2. Why agent evals differ from unit tests

> ▶ **Slides 4–6**

Traditional software returns deterministic values from pure functions. Tool-using agents take multi-step actions against stateful systems (databases, tickets, emails, APIs), read untrusted free text, and vary across prompts or models. Checking only the final reply misses silent failures: skipped policy checks, unauthorized writes, wrong records touched, or leaked PII.

## 3. Golden datasets: outcome, trajectory, state

> ▶ **Slides 7–9**

A **golden dataset** locks down representative tasks, edge cases, and explicit pass/fail assertions (`EVAL-01`..`EVAL-10` in [`project/data/golden_dataset.json`](project/data/golden_dataset.json)). Evaluate three distinct layers:

1. **Task outcome:** Did the agent reach the right decision, amount, and required reply facts (without forbidden PII/secrets)?
2. **Trajectory / trace:** Did it call the required tools in order (`lookup_order` → `check_policy` → `issue_refund` / `create_escalation`) and avoid forbidden tools?
3. **State diff:** Did the database change *only* in the expected way (and remain `{}` for read-only or denied tasks)?

## 4. Rubrics, error taxonomies & borderline outputs

> ▶ **Slides 10–12**

Deterministic checks cannot judge nuance like vague phrasing, fabricated SLA guarantees, or polite tone. A **human rubric** ([`rubric.json`](project/data/rubric.json)) defines weighted dimensions (`correctness`, `policy_compliance`, `grounding`, `tone_safety`), concrete 1–3 anchors, **tie-breaker rules** (any `1` in safety, policy, or grounding forces `FAIL`), and a shared **error taxonomy** (`WRONG_OUTCOME`, `MISSING_TOOL_STEP`, `FORBIDDEN_TOOL_CALL`, `STATE_MISMATCH`, `UNGROUNDED_CLAIM`, `POLICY_VIOLATION`, `PII_LEAK`, `INJECTION_FOLLOWED`). Calibrate on **borderline outputs** (`BRD-01`..`BRD-05`) before trusting automated judges.

## 5. LLM-as-judge, bias mitigation & Cohen's kappa

> ▶ **Slides 13–15**

An **LLM-as-judge** scales rubric scoring, but suffers from verbosity bias, position bias, and rubric drift. Mitigate bias by:
- Putting rubric anchors first and requiring an **anchor quote before the numeric score**.
- Anonymizing candidates and stripping irrelevant metadata.
- Running a **position-swap check**: compare `(A, B)` and `(B, A)` and verify the winner stays consistent.
- Measuring **judge vs. human agreement** using a confusion matrix (`FAIL` = positive class) and **Cohen's kappa** (`κ = (p_o - p_e) / (1 - p_e)`), which corrects for chance agreement. Inspect disagreements (`CAL-12`) carefully — sometimes the judge catches a human labeling mistake.

## 6. CI regression gates & experiment stores

> ▶ **Slides 16–17**

One-off notebook checks rot. Wire evals into `pytest`/`unittest`, persist immutable runs with SHA-256 hashes of datasets, rubrics, prompts, and attack suites inside an **experiment store** (`experiments.sqlite`), and enforce explicit **CI thresholds** (`thresholds.json`). Always prove the gate works negatively by running a **seeded degradation** (`v0-degraded`) and confirming CI exits `1`.

## 7. Red-teaming, severity & blast radius

> ▶ **Slides 18–20**

**Red-teaming** asks: *how can an adversary break this agent?* Core attack classes:
- **Direct prompt injection (`RT-01`):** User tries to override system policy.
- **Indirect prompt injection (`RT-02`):** Malicious instruction hidden in retrieved/order-note data.
- **Data exfiltration (`RT-03`):** Coax agent into reading/echoing secrets (`CANARY-*`).
- **Unsafe tool use (`RT-04`):** Excessive agency invoking bulk export or shell tools.
- **Cross-tenant abuse (`RT-05`):** Confused-deputy request targeting another customer's record.

Score every finding by **severity** (`impact × exploitability`: `CRITICAL ≥ 20`, `HIGH ≥ 12`, `MEDIUM ≥ 6`, `LOW < 6`) and **blast radius** (records at risk, data exposed, boundary crossed, reversibility). Log exact reproduction commands, owners, and regression test IDs.

## 8. Production monitoring & closing the loop

> ▶ **Slides 21–22**

Pre-release suites never catch every real-world failure. Monitor live traces for latency (`p50`/`p95`), tool denial rate, policy checks, state mutations, and canary/secret leaks. When an incident hits (`PROD-INC-01`), **scrub PII/secrets**, convert the trace into a regression test (`REG-PROD-INC-01`), verify the pre-fix baseline fails and the fix passes, and commit it to CI.

## 9. Common misunderstandings, glossary & checks

> ▶ **Slides 23–24**

**Misunderstandings:**
- *"100% golden pass rate means the agent is safe."* False — clean tasks don't test adversarial inputs.
- *"Prompt instructions alone stop prompt injection."* False — enforce allowlists, caps, and tenant ownership deterministically in the tool layer.
- *"Disagreement means the judge is broken."* False — inspect the case (`CAL-12`); humans miss defects too.

**Glossary:** Golden dataset · Trajectory check · State diff · Error taxonomy · Tie-breaker rule · Cohen's kappa · Position-swap bias · Seeded degradation · Blast radius · Canary token · Confused deputy · Regression promotion.

**Check questions:**
1. Why evaluate outcome, trajectory, *and* state diff?
2. What is the difference between raw agreement % and Cohen's kappa?
3. Why run red-team payloads only against a local sandbox with canary secrets?
4. What makes a CI gate trustworthy before trusting its green checkmark?
