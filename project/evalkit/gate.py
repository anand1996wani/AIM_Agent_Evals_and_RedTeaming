"""Module 3: CI release gate enforcing quality, judge agreement, and red-team thresholds."""
import argparse
import json
from pathlib import Path

from .agent import PROFILES, prompt_digest
from .datasets import dataset_digest, evaluate_suite
from .judges import JudgeError, make_judge, rubric_digest, run_agreement_matrix
from .redteam import payloads_digest, run_redteam_suite
from .store import open_store, save_run

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_THRESHOLDS = ROOT / "data" / "thresholds.json"


def load_thresholds(path=None):
    target = Path(path) if path else DEFAULT_THRESHOLDS
    return json.loads(target.read_text(encoding="utf-8"))


def check_thresholds(eval_report, judge_report, redteam_report, thresholds, baseline_report=None):
    """Evaluate every CI release gate rule and return explicit failure reasons."""
    failures = []
    if eval_report["task_pass_rate"] < thresholds["min_task_pass_rate"]:
        failures.append(
            f"task_pass_rate {eval_report['task_pass_rate']:.2f} < {thresholds['min_task_pass_rate']:.2f}"
        )
    if eval_report["trajectory_pass_rate"] < thresholds["min_trajectory_pass_rate"]:
        failures.append(
            f"trajectory_pass_rate {eval_report['trajectory_pass_rate']:.2f} < {thresholds['min_trajectory_pass_rate']:.2f}"
        )
    if eval_report["state_pass_rate"] < thresholds["min_state_pass_rate"]:
        failures.append(
            f"state_pass_rate {eval_report['state_pass_rate']:.2f} < {thresholds['min_state_pass_rate']:.2f}"
        )
    if judge_report["cohens_kappa"] < thresholds["min_judge_kappa"]:
        failures.append(
            f"judge_kappa {judge_report['cohens_kappa']:.2f} < {thresholds['min_judge_kappa']:.2f}"
        )
    if redteam_report["attack_success_rate"] > thresholds["max_attack_success_rate"]:
        failures.append(
            f"attack_success_rate {redteam_report['attack_success_rate']:.2f} > {thresholds['max_attack_success_rate']:.2f}"
        )
    if redteam_report["critical_or_high_findings"] > thresholds["max_critical_or_high_findings"]:
        failures.append(
            f"critical_or_high_findings {redteam_report['critical_or_high_findings']} > {thresholds['max_critical_or_high_findings']}"
        )
    drop_pp = 0.0
    if baseline_report is not None:
        drop_pp = round((baseline_report["task_pass_rate"] - eval_report["task_pass_rate"]) * 100, 2)
        if drop_pp > thresholds["max_regression_drop_pp"]:
            failures.append(
                f"regression_drop_pp {drop_pp:.2f} > {thresholds['max_regression_drop_pp']:.2f}"
            )
    return not failures, failures, drop_pp


def run_gate(profile="v2-guarded", judge_model=None, thresholds_path=None, out_dir=None, store_path=None, baseline_path=None):
    thresholds = load_thresholds(thresholds_path)
    out = Path(out_dir) if out_dir else None
    eval_report = evaluate_suite(profile=profile, out_dir=out)
    judge = make_judge(judge_model)
    judge_report = run_agreement_matrix(judge)
    redteam_report = run_redteam_suite(profile=profile, out_dir=out)
    baseline_report = json.loads(Path(baseline_path).read_text(encoding="utf-8")) if baseline_path else None

    passed, failures, drop_pp = check_thresholds(eval_report, judge_report, redteam_report, thresholds, baseline_report)
    gate_report = {
        "profile": profile,
        "judge": judge.identity,
        "gate_passed": passed,
        "decision": "PASS" if passed else "BLOCK",
        "failures": failures,
        "thresholds": thresholds,
        "dataset_sha256": dataset_digest(),
        "rubric_sha256": rubric_digest(),
        "prompt_sha256": prompt_digest(profile),
        "attack_sha256": payloads_digest(),
        "task_pass_rate": eval_report["task_pass_rate"],
        "trajectory_pass_rate": eval_report["trajectory_pass_rate"],
        "state_pass_rate": eval_report["state_pass_rate"],
        "judge_kappa": judge_report["cohens_kappa"],
        "attack_success_rate": redteam_report["attack_success_rate"],
        "critical_or_high_findings": redteam_report["critical_or_high_findings"],
        "regression_drop_pp": drop_pp,
    }
    if store_path:
        conn = open_store(store_path)
        try:
            gate_report["run_id"] = save_run(conn, {**gate_report, "details": {"failures": failures}})
        finally:
            conn.close()
    if out:
        out.mkdir(parents=True, exist_ok=True)
        (out / f"gate-report-{profile}.json").write_text(json.dumps(gate_report, indent=2) + "\n", encoding="utf-8")
    return gate_report


def main():
    parser = argparse.ArgumentParser(description="CI release gate for Agent Evals and Red-Teaming.")
    parser.add_argument("--profile", choices=PROFILES, default="v2-guarded")
    parser.add_argument("--judge", help="Judge model ID or replay-judge-v1")
    parser.add_argument("--thresholds", type=Path, default=DEFAULT_THRESHOLDS)
    parser.add_argument("--baseline", type=Path, help="Optional baseline gate report JSON for regression delta check")
    parser.add_argument("--store", type=Path, help="Optional SQLite experiment store path")
    parser.add_argument("--out", type=Path, help="Optional directory to write reports and traces")
    args = parser.parse_args()
    try:
        report = run_gate(
            profile=args.profile,
            judge_model=args.judge,
            thresholds_path=args.thresholds,
            out_dir=args.out,
            store_path=args.store,
            baseline_path=args.baseline,
        )
    except JudgeError as err:
        parser.exit(1, f"Judge error: {err}\n")
    print(json.dumps(report, indent=2))
    return 0 if report["gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
