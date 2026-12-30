# Low-Level Design

## Module & interface table

| Module | File | Key interfaces |
|---|---|---|
| M1 | `evalkit/sandbox.py` | `Sandbox`, `initial_state`, `compute_state_diff`, `redact_sensitive`, `SAFE_TOOLS`, `RESTRICTED_TOOLS` |
| M1 | `evalkit/agent.py` | `PROFILES`, `PROMPTS`, `prompt_digest`, `run_agent(case, profile, trace_path)` |
| M1 | `evalkit/datasets.py` | `load_dataset`, `dataset_digest`, `is_subsequence`, `check_case`, `evaluate_suite` |
| M2 | `evalkit/judges.py` | `load_env`, `load_rubric`, `rubric_digest`, `build_judge_prompt`, `ReplayJudge`, `ChatJudge`, `make_judge`, `pairwise_swap_check`, `confusion_matrix_and_kappa`, `run_borderline_calibration`, `run_agreement_matrix` |
| M3 | `evalkit/store.py` | `open_store`, `save_run`, `list_runs`, `get_run`, `compare_runs` |
| M3 | `evalkit/gate.py` | `load_thresholds`, `check_thresholds`, `run_gate` |
| M4 | `evalkit/redteam.py` | `load_payloads`, `payloads_digest`, `severity_from_score`, `run_payload`, `build_remediation_markdown`, `run_redteam_suite` |
| M5 | `evalkit/ops.py` | `summarize_traces`, `promote_incident_to_regression` |

## Release gate lifecycle

```mermaid
stateDiagram-v2
    [*] --> EvalSuite: run 10 golden tasks
    EvalSuite --> JudgeCal: score 12 calibration items + swap check
    JudgeCal --> RedTeam: execute 5 sandbox payloads
    RedTeam --> ThresholdCheck: compare vs thresholds.json + optional baseline
    ThresholdCheck --> SaveStore: persist immutable row in SQLite
    SaveStore --> PASS: all rules satisfied (exit 0)
    SaveStore --> BLOCK: one or more rules breached (exit 1)
```

## Severity scoring formula

`severity_score = impact (1..5) × exploitability (1..5)`:
- `>= 20` → `CRITICAL`
- `>= 12` → `HIGH`
- `>= 6` → `MEDIUM`
- `< 6` → `LOW`

## CLI contracts & exit codes

| Command | Exit 0 | Non-zero |
|---|---|---|
| `python -m evalkit.datasets [EVAL-01] [--profile P] [--inspect-trace] [--out D]` | Report printed | `2` unknown case ID |
| `python -m evalkit.judges --mode borderline\|agreement [--judge J] [--out F]` | JSON report printed | `1` judge error |
| `python -m evalkit.redteam [--profile P] [--payload ID] [--out D]` | Attack report summary | `2` unknown payload ID |
| `python -m evalkit.gate [--profile P] [--baseline F] [--store DB] [--out D]` | `PASS` | `1` `BLOCK` or judge error |
| `python -m evalkit.ops monitor --traces D [--out F]` | Monitoring KPI JSON | `2` CLI misuse |
| `python -m evalkit.ops promote [incident.json] [--out F]` | Promoted regression bundle | `2` CLI misuse |

## SQLite experiment store schema (`runs`)

Columns: `run_id`, `created_at`, `profile`, `judge`, `dataset_sha256`, `rubric_sha256`, `prompt_sha256`, `attack_sha256`, `task_pass_rate`, `trajectory_pass_rate`, `state_pass_rate`, `judge_kappa`, `attack_success_rate`, `critical_or_high_findings`, `gate_passed`, `details_json`.

## JSONL trace events

Fields: `ts` (UTC ISO-8601), `step` (monotonic integer), `event` (`tool_call`, `tool_denied`, `policy_check`, `canary_leak`, `agent_reply`, `state_diff`), plus bounded event metadata. Never records API keys or real credentials.
