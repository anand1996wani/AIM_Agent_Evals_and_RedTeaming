"""Copy one module's exact reference listings into a learner directory."""
import argparse
from pathlib import Path
import shutil

REFERENCE = Path(__file__).resolve().parent / "project"
STAGES = {
    1: (
        ".gitignore",
        ".env.example",
        "pytest.ini",
        "evalkit/__init__.py",
        "data/golden_dataset.json",
        "evalkit/sandbox.py",
        "evalkit/agent.py",
        "evalkit/datasets.py",
    ),
    2: (
        "data/rubric.json",
        "data/borderline_outputs.json",
        "data/judge_calibration.json",
        "evalkit/judges.py",
    ),
    3: (
        "data/thresholds.json",
        "evalkit/store.py",
        "evalkit/gate.py",
        "tests/test_evals.py",
    ),
    4: (
        "data/adversarial_payloads.json",
        "evalkit/redteam.py",
    ),
    5: (
        "data/production_incident_trace.json",
        "evalkit/ops.py",
        "AGENTS.md",
        "skills/review-eval-trace/SKILL.md",
    ),
}


def build(stage, destination):
    if destination == REFERENCE or REFERENCE in destination.parents:
        raise ValueError("choose a directory outside the reference project")
    for earlier in range(1, stage):
        for name in STAGES[earlier]:
            if not (destination / name).is_file():
                raise ValueError(f"module {earlier} is incomplete: {name}")
    for name in STAGES[stage]:
        target = destination / name
        if target.exists() and target.read_bytes() != (REFERENCE / name).read_bytes():
            raise ValueError(f"file differs: {name}. Save your draft separately before copying.")
    for name in STAGES[stage]:
        target = destination / name
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REFERENCE / name, target)
    print(f"Module {stage} files ready in {destination}")


def main():
    parser = argparse.ArgumentParser(description="Copy module reference files into a learner directory.")
    parser.add_argument("stage", choices=STAGES, type=int)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        build(args.stage, args.directory.resolve())
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
