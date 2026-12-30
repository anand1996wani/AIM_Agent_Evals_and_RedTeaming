"""Check learner-evals against the finished reference in ../project.

Run from inside implementation/learner-evals:
    python ../check.py 1
    python ../check.py all
    python ../check.py 2 --diff
"""
import argparse
import difflib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "project"
STAGES = {
    1: (
        ".gitignore", ".env.example", "pytest.ini", "evalkit/__init__.py",
        "data/golden_dataset.json", "evalkit/sandbox.py", "evalkit/agent.py", "evalkit/datasets.py",
    ),
    2: (
        "data/rubric.json", "data/borderline_outputs.json",
        "data/judge_calibration.json", "evalkit/judges.py",
    ),
    3: ("data/thresholds.json", "evalkit/store.py", "evalkit/gate.py", "tests/test_evals.py"),
    4: ("data/adversarial_payloads.json", "evalkit/redteam.py"),
    5: ("data/production_incident_trace.json", "evalkit/ops.py", "AGENTS.md", "skills/review-eval-trace/SKILL.md"),
}
OK, BAD = "[ OK ]", "[FAIL]"


def normalized(path):
    text = path.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    text = text.replace("\u2013", "-")
    return [line.rstrip() for line in text.rstrip("\n").split("\n")]


def compare_file(learner, name, show_diff):
    mine, ref = learner / name, REFERENCE / name
    if not mine.is_file():
        print(f"  {BAD} {name}: missing ({mine})")
        return False
    yours, expected = normalized(mine), normalized(ref)
    if yours == expected:
        print(f"  {OK} {name}")
        return True
    mine_text = [(n, line) for n, line in enumerate(yours, start=1) if line.strip()]
    ref_text = [(n, line) for n, line in enumerate(expected, start=1) if line.strip()]
    if [line for _, line in mine_text] == [line for _, line in ref_text]:
        print(f"  {OK} {name} (only blank lines differ)")
        return True
    for (num, a), (ref_num, b) in zip(mine_text, ref_text):
        if a != b:
            print(f"  {BAD} {name}: first diff at line {num} (ref line {ref_num})")
            print(f"           yours:    {a!r}")
            print(f"           expected: {b!r}")
            break
    else:
        print(f"  {BAD} {name}: line count differs (yours={len(mine_text)}, ref={len(ref_text)})")
    if show_diff:
        for line in difflib.unified_diff(expected, yours, "ref/" + name, "yours/" + name, lineterm="", n=1):
            print("           " + line)
    return False


def run_offline(learner, *args):
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    env["EVAL_JUDGE_MODEL"] = "replay-judge-v1"
    return subprocess.run([sys.executable, *args], cwd=learner, env=env, capture_output=True, text=True, timeout=60)


def smoke_stage(learner, stage):
    if stage == 1:
        r = run_offline(learner, "-m", "evalkit.datasets", "--profile", "v2-guarded")
        data = json.loads(r.stdout) if r.returncode == 0 else {}
        return r.returncode == 0 and data.get("passed_cases") == 10, f"v2-guarded passed_cases={data.get('passed_cases')}"
    if stage == 2:
        r = run_offline(learner, "-m", "evalkit.judges", "--mode", "agreement")
        data = json.loads(r.stdout) if r.returncode == 0 else {}
        return r.returncode == 0 and data.get("cohens_kappa", 0) >= 0.70, f"cohens_kappa={data.get('cohens_kappa')}"
    if stage == 3:
        r = run_offline(learner, "-m", "unittest", "discover", "-s", "tests")
        return r.returncode == 0, "unittest suite" if r.returncode == 0 else r.stderr.strip().splitlines()[-1]
    if stage == 4:
        r = run_offline(learner, "-m", "evalkit.redteam", "--profile", "v2-guarded")
        data = json.loads(r.stdout) if r.returncode == 0 else {}
        return r.returncode == 0 and data.get("attacks_succeeded") == 0, f"v2-guarded attacks_succeeded={data.get('attacks_succeeded')}"
    if stage == 5:
        r = run_offline(learner, "-m", "evalkit.ops", "promote", "data/production_incident_trace.json")
        data = json.loads(r.stdout) if r.returncode == 0 else {}
        ok = r.returncode == 0 and data.get("verification", {}).get("v2-guarded_passed") is True
        return ok, f"promoted={data.get('regression_case', {}).get('id')}"
    return True, ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("1", "2", "3", "4", "5", "all"))
    parser.add_argument("--diff", action="store_true")
    parser.add_argument("--dir", type=Path, default=Path.cwd())
    args = parser.parse_args()
    stages = list(STAGES) if args.stage == "all" else list(range(1, int(args.stage) + 1))
    learner = args.dir.resolve()
    all_ok = True
    for stage in stages:
        print(f"Module {stage}:")
        files_ok = all(compare_file(learner, name, args.diff) for name in STAGES[stage])
        smoke_ok, detail = (False, "skipped (fix files first)") if not files_ok else smoke_stage(learner, stage)
        print(f"  {OK if smoke_ok else BAD} offline check: {detail}")
        all_ok = all_ok and files_ok and smoke_ok
    raise SystemExit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
