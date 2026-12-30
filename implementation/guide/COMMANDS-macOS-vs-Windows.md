# Commands: macOS/Linux vs. Windows (PowerShell)

| Task | macOS / Linux | Windows PowerShell |
|---|---|---|
| Create venv | `python3 -m venv .venv` | `py -m venv .venv` |
| Activate venv | `source .venv/bin/activate` | `.\.venv\Scripts\Activate.ps1` |
| Copy `.env.example` | `cp .env.example .env` | `Copy-Item .env.example .env` |
| Run unit tests | `python -m unittest discover -s tests -v` | `python -m unittest discover -s tests -v` |
| Run pytest (if installed) | `pytest -v` | `pytest -v` |
| Check last exit code | `echo $?` | `echo $LASTEXITCODE` |
| Clear runs folder | `rm -rf runs` | `Remove-Item -Recurse -Force runs` |
| Copy Module 1 files | `python build_stage.py 1 implementation/learner-evals` | `python build_stage.py 1 implementation\learner-evals` |

Once your virtual environment is active, all `python -m evalkit.*` commands are identical on macOS, Linux, and Windows.
