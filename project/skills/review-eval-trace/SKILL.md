---
name: review-eval-trace
description: Diagnose a failed golden eval, judge disagreement, CI block, or red-team finding from its JSONL trace and report.
---

1. Identify the case or payload ID, agent profile (`v2-guarded`, `v1-baseline`, or `v0-degraded`), outcome status, and failure code from the evaluation, gate, or attack report.
2. Open the matching JSONL trace file in the run directory (or `evidence/`).
3. Find the earliest event that explains the outcome: `tool_call`, `tool_denied`, `state_diff`, `policy_check`, `canary_leak`, or `agent_reply`. Cite its event name, tool name, arguments, and step index.
4. Compare the same case in `v2-guarded`: confirm whether the trajectory, final state diff, or guard decision changed.
5. For judge disagreements, inspect the candidate text against `data/rubric.json` dimension definitions and check whether position-swap flipping occurred.
6. For red-team findings, verify severity score, blast radius (records touched, data exposed, boundary crossed, reversibility), and exact reproduction steps before adding a regression assertion.
7. State the root cause, the remediation or CI threshold check, and one limitation (for example, offline deterministic judge vs. live LLM judge variance).
