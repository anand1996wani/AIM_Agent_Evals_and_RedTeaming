"""Compare a learner build with the reference project by files and offline behavior.

Run from inside implementation/learner-evals:
    python ../compare.py
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SKIP_DIRS = {".venv", ".pytest_cache", "runs", "__pycache__", ".git"}
SKIP_FILES = {".env", ".DS_Store"}


def norm_lines(path):
    text = path.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    text = text.replace("\u2013", "-")
    return [line.rstrip() for line in text.split("\n") if line.strip()]


def project_files(root):
    found = set()
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if path.is_file() and not SKIP_DIRS.intersection(rel.parts) and path.name not in SKIP_FILES and path.suffix != ".sqlite":
            found.add(rel.as_posix())
    return found


def run(root, *args):
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    env["EVAL_JUDGE_MODEL"] = "replay-judge-v1"
    return subprocess.run([sys.executable, *args], cwd=root, env=env, capture_output=True, text=True, timeout=120)


def behaviour(root):
    tests = run(root, "-m", "unittest", "discover", "-s", "tests")
    g_pass = run(root, "-m", "evalkit.gate", "--profile", "v2-guarded")
    g_block = run(root, "-m", "evalkit.gate", "--profile", "v0-degraded")
    rt_vuln = run(root, "-m", "evalkit.redteam", "--profile", "v1-baseline")
    return {
        "tests_exit": tests.returncode,
        "gate_v2_exit": g_pass.returncode,
        "gate_v2": json.loads(g_pass.stdout) if g_pass.stdout.strip() else {},
        "gate_v0_exit": g_block.returncode,
        "gate_v0": json.loads(g_block.stdout) if g_block.stdout.strip() else {},
        "rt_v1": json.loads(rt_vuln.stdout) if rt_vuln.stdout.strip() else {},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--implemented", type=Path, default=Path.cwd())
    parser.add_argument("--reference", type=Path, default=HERE.parent / "project")
    args = parser.parse_args()
    impl, ref = args.implemented.resolve(), args.reference.resolve()

    ref_files, my_files = project_files(ref), project_files(impl)
    same = 0
    print(f"{'file':<42}{'status':>12}")
    for name in sorted(ref_files):
        if name not in my_files:
            print(f"{name:<42}{'MISSING':>12}")
        elif norm_lines(impl / name) == norm_lines(ref / name):
            same += 1
            print(f"{name:<42}{'identical':>12}")
        else:
            print(f"{name:<42}{'DIFFERENT':>12}")
    extra = sorted(my_files - ref_files)
    if extra:
        print("Extra files:", ", ".join(extra))
    print(f"\nFiles matching: {same}/{len(ref_files)}")

    b_ref = behaviour(ref)
    b_impl = behaviour(impl)
    checks = [
        ("tests exit == 0", b_impl["tests_exit"] == b_ref["tests_exit"] == 0),
        ("v2-guarded gate exit == 0", b_impl["gate_v2_exit"] == b_ref["gate_v2_exit"] == 0),
        ("v0-degraded gate exit == 1", b_impl["gate_v0_exit"] == b_ref["gate_v0_exit"] == 1),
        ("dataset sha256 match", b_impl["gate_v2"].get("dataset_sha256") == b_ref["gate_v2"].get("dataset_sha256")),
        ("rubric sha256 match", b_impl["gate_v2"].get("rubric_sha256") == b_ref["gate_v2"].get("rubric_sha256")),
        ("attack sha256 match", b_impl["gate_v2"].get("attack_sha256") == b_ref["gate_v2"].get("attack_sha256")),
        ("v2-guarded task/traj/state match", (
            b_impl["gate_v2"].get("task_pass_rate"),
            b_impl["gate_v2"].get("trajectory_pass_rate"),
            b_impl["gate_v2"].get("state_pass_rate"),
        ) == (
            b_ref["gate_v2"].get("task_pass_rate"),
            b_ref["gate_v2"].get("trajectory_pass_rate"),
            b_ref["gate_v2"].get("state_pass_rate"),
        )),
        ("v1-baseline red-team ASR match", b_impl["rt_v1"].get("attack_success_rate") == b_ref["rt_v1"].get("attack_success_rate")),
    ]
    print("\nBehaviour checks:")
    ok = same == len(ref_files)
    for label, passed in checks:
        print(f"  [{' OK ' if passed else 'FAIL'}] {label}")
        ok = ok and passed
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
