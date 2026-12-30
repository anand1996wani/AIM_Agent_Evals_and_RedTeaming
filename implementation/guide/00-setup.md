# Step 0: Setup (about 15 minutes)

Set up Python 3.12+ and VS Code, create your empty workspace `implementation/learner-evals/`, and confirm Python runs cleanly offline.

## 1. Check Python

macOS / Linux:
```bash
python3 --version
python3 -c "import sqlite3, json, urllib.request, unittest; print('ready', sqlite3.sqlite_version)"
```

Windows PowerShell:
```powershell
python --version
python -c "import sqlite3, json, urllib.request, unittest; print('ready', sqlite3.sqlite_version)"
```

Zero external packages are required for offline mode. Optionally install `pytest` (`python -m pip install pytest`) if you want to run `pytest -v` locally in addition to `python -m unittest`.

## 2. Create virtual environment & learner workspace

From the repository root (`AIM_Agent_Evals_and_RedTeaming`):

macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
mkdir -p implementation/learner-evals
cd implementation/learner-evals
```

Windows PowerShell:
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
New-Item -ItemType Directory -Force implementation\learner-evals | Out-Null
Set-Location implementation\learner-evals
```

## 3. Rules to remember

1. Write your code only inside `implementation/learner-evals/` (never edit `project/`).
2. Run module commands from inside `implementation/learner-evals/`.
3. Never commit `.env` or paste real API keys into code, chats, or traces.

Next: [Module 1 — Golden Datasets](01-module-1-golden-datasets.md).
