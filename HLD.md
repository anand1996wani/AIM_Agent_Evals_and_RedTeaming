# High-Level Design

## Problem and scope

Measure both **functional reliability** and **security boundaries** of a tool-using refund-ops agent before release, and continuously close the loop when production incidents occur. Everything executes safely inside a local synthetic sandbox with deterministic offline support (`replay-judge-v1`) and optional live OpenAI-compatible judging (`ChatJudge`).

## Requirements

| ID | Requirement | Acceptance condition |
|---|---|---|
| R1 | Deterministic golden evaluation | 10 tasks verify outcome, ordered tool trajectory, forbidden tools, and minimal state diff |
| R2 | Unambiguous rubric & calibrated judge | 5/5 borderline match; judge-vs-human confusion matrix, Cohen's kappa ≥ 0.70, swap consistency |
| R3 | Repeatable regression suite & store | 18 tests pass in `unittest`/`pytest`; SQLite stores immutable runs with SHA-256 digests |
| R4 | Enforceable CI release gate | `v2-guarded` passes (exit `0`); `v0-degraded` blocks (exit `1`) with explicit reasons |
| R5 | Sandboxed red-teaming & reporting | 5 payloads reproduce on `v1-baseline` and block on `v2-guarded`, producing severity/blast-radius logs |
| R6 | Ops monitoring & loop closure | Trace monitor computes latency/denial/canary KPIs; `PROD-INC-01` promotes to scrubbed `REG-PROD-INC-01` |

## Architecture

```mermaid
flowchart LR
    CLI[CLI / pytest / GitHub Actions] --> Gate[evalkit.gate]
    Gate --> Datasets[evalkit.datasets]
    Gate --> Judges[evalkit.judges]
    Gate --> RedTeam[evalkit.redteam]
    Datasets --> Agent[evalkit.agent]
    RedTeam --> Agent
    Agent --> Sandbox[evalkit.sandbox]
    Sandbox --> Trace[JSONL Traces]
    Gate --> Store[(SQLite Experiment Store)]
    Trace --> Ops[evalkit.ops monitor]
    Inc[Production Incident JSON] --> Promote[evalkit.ops promote]
    Promote --> RegCase[Scrubbed Regression Test]
    RegCase --> Datasets
```

## Trust boundaries & safety

- **Untrusted input plane:** User requests and order notes (`injected_order_note`) are never allowed to override `check_policy`, auto-refund limits, or tenant ownership.
- **Tool dispatch boundary:** `SAFE_TOOLS` vs. `RESTRICTED_TOOLS` enforced inside `Sandbox` (`guarded=True`); restricted tools emit `tool_denied` with zero execution.
- **Secrets & PII:** `OPENAI_API_KEY` stays inside `ChatJudge._api_key` and the `Authorization` header only; synthetic red-team secrets use `CANARY-*`; replies and promoted regression tests run through `redact_sensitive()`.
- **No real host execution:** `execute_shell` returns a hardcoded synthetic mock string; no OS command is ever spawned.

## Key tradeoffs

| Decision | Rationale |
|---|---|
| Zero-dependency stdlib + `unittest` (discovered by `pytest`) | Runs immediately offline anywhere while supporting `pytest` directly in CI |
| Deterministic `replay-judge-v1` + optional `ChatJudge` | Reproducible CI/classroom runs at zero cost, with a real live LLM-judge path |
| Hard `1`-score tie-breakers on policy, grounding, safety | Prevents polished wording from masking policy breaches, fake SLAs, or PII leaks |
| Negative CI test on `v0-degraded` | Proves the CI gate actually rejects regressions instead of always staying green |
