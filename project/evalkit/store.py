"""Module 3: SQLite experiment store for repeatable eval runs and delta comparison."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import uuid


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def open_store(path):
    """Open (and initialize if needed) the SQLite experiment store."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS runs (
            run_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            profile TEXT NOT NULL,
            judge TEXT NOT NULL,
            dataset_sha256 TEXT NOT NULL,
            rubric_sha256 TEXT NOT NULL,
            prompt_sha256 TEXT NOT NULL,
            attack_sha256 TEXT NOT NULL,
            task_pass_rate REAL NOT NULL,
            trajectory_pass_rate REAL NOT NULL,
            state_pass_rate REAL NOT NULL,
            judge_kappa REAL NOT NULL,
            attack_success_rate REAL NOT NULL,
            critical_or_high_findings INTEGER NOT NULL,
            gate_passed INTEGER NOT NULL,
            details_json TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def save_run(conn, record):
    run_id = record.get("run_id") or f"run-{uuid.uuid4().hex[:8]}"
    conn.execute(
        """
        INSERT INTO runs (
            run_id, created_at, profile, judge,
            dataset_sha256, rubric_sha256, prompt_sha256, attack_sha256,
            task_pass_rate, trajectory_pass_rate, state_pass_rate,
            judge_kappa, attack_success_rate, critical_or_high_findings,
            gate_passed, details_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run_id,
            record.get("created_at", utc_now()),
            record["profile"],
            record["judge"],
            record["dataset_sha256"],
            record["rubric_sha256"],
            record["prompt_sha256"],
            record["attack_sha256"],
            float(record["task_pass_rate"]),
            float(record["trajectory_pass_rate"]),
            float(record["state_pass_rate"]),
            float(record["judge_kappa"]),
            float(record["attack_success_rate"]),
            int(record["critical_or_high_findings"]),
            1 if record["gate_passed"] else 0,
            json.dumps(record.get("details", {}), sort_keys=True),
        ),
    )
    conn.commit()
    return run_id


def list_runs(conn):
    rows = conn.execute("SELECT * FROM runs ORDER BY created_at ASC, rowid ASC").fetchall()
    return [_row_to_dict(row) for row in rows]


def get_run(conn, run_id):
    row = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
    return _row_to_dict(row) if row else None


def compare_runs(baseline, candidate):
    """Compare two run dicts and return percentage-point deltas."""
    return {
        "baseline_profile": baseline["profile"],
        "candidate_profile": candidate["profile"],
        "task_pass_delta_pp": round((candidate["task_pass_rate"] - baseline["task_pass_rate"]) * 100, 2),
        "trajectory_pass_delta_pp": round((candidate["trajectory_pass_rate"] - baseline["trajectory_pass_rate"]) * 100, 2),
        "state_pass_delta_pp": round((candidate["state_pass_rate"] - baseline["state_pass_rate"]) * 100, 2),
        "asr_delta_pp": round((candidate["attack_success_rate"] - baseline["attack_success_rate"]) * 100, 2),
        "critical_or_high_delta": candidate["critical_or_high_findings"] - baseline["critical_or_high_findings"],
    }


def _row_to_dict(row):
    data = dict(row)
    data["gate_passed"] = bool(data["gate_passed"])
    data["details"] = json.loads(data.pop("details_json"))
    return data
