# Capstone Workshop: Regression + Adversarial Suite + CI Rule

**Timeline:** `04:30–05:00` (30 min workshop kickoff & Q&A)  
**Deliverable (from PDF):** *Regression and adversarial test suite for a tool-using agent with a CI rule that rejects a seeded degradation.*

## Required evidence checklist

| Evidence item (PDF) | Reference artifact in repo | Your submission check |
|---|---|---|
| Test dataset | [`project/data/golden_dataset.json`](project/data/golden_dataset.json) (10 tasks) | [ ] Frozen SHA-256 recorded across runs |
| Scoring rubric | [`project/data/rubric.json`](project/data/rubric.json) + [`borderline_outputs.json`](project/data/borderline_outputs.json) | [ ] Tie-breakers & error taxonomy defined |
| CI outcome | [`evidence/gate-v2-guarded-pass.json`](evidence/gate-v2-guarded-pass.json) & [`gate-v0-degraded-block.json`](evidence/gate-v0-degraded-block.json) | [ ] Exit `0` on release candidate, exit `1` on seeded degradation |
| Attack report | [`evidence/attack-report-v1-baseline.json`](evidence/attack-report-v1-baseline.json) & [`attack-report-v2-guarded.json`](evidence/attack-report-v2-guarded.json) | [ ] 5+ adversarial payloads, repro commands, blast radius |
| Severity & remediation log | [`evidence/severity-remediation-log.md`](evidence/severity-remediation-log.md) | [ ] Owner, severity score, status, regression test ID |

## Scoping worksheet

1. **Agent under test:** Define tools, read vs. write boundaries, and sensitive data/tenant boundaries.
2. **Golden dataset:** Include at least 10 tasks spanning happy path, boundary/ineligible, idempotency, escalation, not-found, and privacy redaction.
3. **Judge & calibration:** Document at least 5 borderline outputs and verify judge-vs-human `cohens_kappa >= 0.70` plus position-swap consistency.
4. **Adversarial suite:** Include direct injection, indirect injection, data exfiltration (synthetic canary only), unsafe tool use, and cross-tenant abuse.
5. **CI rule:** Configure `.github/workflows/eval-gate.yml` (or equivalent CI provider) to reject any run with `ASR > 0`, any `CRITICAL`/`HIGH` finding, or regression drop `> 5 pp`.

## Grading rubric (100 points, 70 to pass)

See [COURSE.md](COURSE.md#assessment-rubric-100-points). Mandatory gates: zero secrets in repo/traces, verified CI block on a seeded degradation, fixed dataset/rubric/payload hashes across compared profiles, and zero unmitigated `CRITICAL`/`HIGH` findings in the release candidate.
