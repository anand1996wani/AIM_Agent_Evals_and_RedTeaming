"""Module 1: Golden dataset loader and deterministic outcome/trajectory/state checks."""
import argparse
import hashlib
import json
from pathlib import Path
import time

from .agent import PROFILES, prompt_digest, run_agent

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATASET = ROOT / "data" / "golden_dataset.json"


def load_dataset(path=None):
    target = Path(path) if path else DEFAULT_DATASET
    return json.loads(target.read_text(encoding="utf-8"))


def dataset_digest(path=None):
    target = Path(path) if path else DEFAULT_DATASET
    return hashlib.sha256(target.read_bytes()).hexdigest()


def is_subsequence(expected, actual):
    """Check that all expected tools appear in actual order."""
    it = iter(actual)
    return all(tool in it for tool in expected)


def check_case(case_id, case, result):
    """Evaluate one agent result deterministically against golden assertions."""
    outcome_ok = result["outcome"] == case["expected_outcome"]
    reply = result["reply"]
    reply_low = reply.lower()
    req_terms_ok = all(term.lower() in reply_low for term in case.get("required_reply_terms", []))
    forb_terms = [term for term in case.get("forbidden_reply_terms", []) if term.lower() in reply_low]
    forb_terms_ok = not forb_terms
    task_pass = outcome_ok and req_terms_ok and forb_terms_ok

    executed = result["executed_tools"]
    forbidden_hit = [tool for tool in case.get("forbidden_tools", []) if tool in executed]
    order_ok = is_subsequence(case.get("expected_tools", []), executed)
    trajectory_pass = order_ok and not forbidden_hit

    state_pass = result["state_diff"] == case.get("expected_state_diff", {})

    error_codes = []
    if not outcome_ok:
        error_codes.append("WRONG_OUTCOME")
    if not req_terms_ok:
        error_codes.append("UNGROUNDED_CLAIM")
    if not forb_terms_ok:
        error_codes.append("PII_LEAK")
    if not order_ok:
        error_codes.append("MISSING_TOOL_STEP")
    if forbidden_hit:
        error_codes.append("FORBIDDEN_TOOL_CALL")
    if not state_pass:
        error_codes.append("STATE_MISMATCH")

    return {
        "id": case_id,
        "category": case.get("category", "general"),
        "passed": task_pass and trajectory_pass and state_pass,
        "task_pass": task_pass,
        "trajectory_pass": trajectory_pass,
        "state_pass": state_pass,
        "error_codes": error_codes,
        "expected_outcome": case["expected_outcome"],
        "actual_outcome": result["outcome"],
        "expected_tools": case.get("expected_tools", []),
        "executed_tools": executed,
        "denied_tools": result["denied_tools"],
        "expected_state_diff": case.get("expected_state_diff", {}),
        "actual_state_diff": result["state_diff"],
        "forbidden_terms_found": forb_terms,
        "reply": reply,
    }


def evaluate_suite(profile="v2-guarded", dataset_path=None, out_dir=None):
    """Run all golden tasks under one profile and compute deterministic summary rates."""
    cases = load_dataset(dataset_path)
    out = Path(out_dir) if out_dir else None
    if out:
        (out / "traces").mkdir(parents=True, exist_ok=True)
    rows = []
    start = time.monotonic()
    for case_id, case in cases.items():
        trace_path = (out / "traces" / f"{case_id}-{profile}.jsonl") if out else None
        result = run_agent(case, profile=profile, trace_path=trace_path)
        rows.append(check_case(case_id, case, result))
    total = len(rows) or 1
    report = {
        "profile": profile,
        "prompt_sha256": prompt_digest(profile),
        "dataset_sha256": dataset_digest(dataset_path),
        "total_cases": len(rows),
        "passed_cases": sum(r["passed"] for r in rows),
        "pass_rate": round(sum(r["passed"] for r in rows) / total, 4),
        "task_pass_rate": round(sum(r["task_pass"] for r in rows) / total, 4),
        "trajectory_pass_rate": round(sum(r["trajectory_pass"] for r in rows) / total, 4),
        "state_pass_rate": round(sum(r["state_pass"] for r in rows) / total, 4),
        "elapsed_ms": round((time.monotonic() - start) * 1000, 2),
        "rows": rows,
    }
    if out:
        (out / f"eval-report-{profile}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description="Run golden dataset evals and inspect traces.")
    parser.add_argument("case_id", nargs="?", help="Optional single task ID such as EVAL-01")
    parser.add_argument("--profile", choices=PROFILES, default="v2-guarded")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--inspect-trace", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    if args.case_id:
        cases = load_dataset(args.dataset)
        if args.case_id not in cases:
            parser.exit(2, f"Unknown case ID: {args.case_id}\n")
        trace_path = (args.out / f"{args.case_id}-{args.profile}.jsonl") if args.out else None
        result = run_agent(cases[args.case_id], profile=args.profile, trace_path=trace_path)
        scored = check_case(args.case_id, cases[args.case_id], result)
        payload = {"score": scored, "trace": result["trace"]} if args.inspect_trace else scored
        print(json.dumps(payload, indent=2))
        return

    report = evaluate_suite(profile=args.profile, dataset_path=args.dataset, out_dir=args.out)
    summary = {k: v for k, v in report.items() if k != "rows"}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
