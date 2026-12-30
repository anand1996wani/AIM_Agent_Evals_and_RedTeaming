# Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'evalkit'` | Running outside `project/` or `implementation/learner-evals/` | `cd project` (or `cd implementation/learner-evals`) before running `python -m evalkit.*`. |
| `pytest: command not found` | `pytest` not installed in active environment | Run `python -m unittest discover -s tests -v` (zero installs needed), or run `python -m pip install pytest`. |
| `Judge error: OPENAI_API_KEY is not set` | Passed a live `--judge` model without `.env` or shell key | Use `--judge replay-judge-v1` for offline mode, or copy `.env.example` to `.env` and set `OPENAI_API_KEY`. |
| `file differs: ...` from `build_stage.py` | Existing draft differs from reference file | Move your draft aside or inspect differences with `python ../check.py <stage> --diff`. |
| `evalkit.gate` exits with code `1` on `v0-degraded` | Expected behavior! | That is the CI release gate blocking the seeded degradation. Verify `failures` lists the breached thresholds. |
| PowerShell blocks `Activate.ps1` | Script execution policy | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` or invoke `.venv\Scripts\python.exe` directly. |
| `check.py` fails on `data/*.json` | JSON edited or reformatted | Copy JSON data files byte-for-byte from `project/data/` so SHA-256 hashes match. |
