# EMFL

EMFL — Erster Mond Frères Lumière. Stage 1 is a local web app: FastAPI + SQLite + a static HTML/CSS/JS UI. No React, no Next, no Node bundler.

## Pratham 3-step onboarding

1. Setup: `setup.bat` creates `.venv` with Python 3.12, installs `requirements.txt`, and copies `.env.example` to `.env`.
2. Run: `run.bat` starts uvicorn on `127.0.0.1:8000`, or `python -m uvicorn emfl.server:app`.
3. Test: `.venv\Scripts\python.exe -m pytest -q`

## Layout

- `emfl/` application code: core (config, db, queue, log, routes), providers, modules, pipeline.
- `web/` static UI (index.html, styles.css, app.js).
- `config/` feature flags and provider profiles.
- `tests/` pytest suite.
- Root docs: `ARCHITECTURE.md`, `PROJECT_BIBLE.md`.

## Notes

- The worker venv pins Python 3.12.
- Data lives outside the repo (default `%USERPROFILE%\EMFL\`).
- Hard `$0` budget: all providers default to mock; paid APIs are rejected by the provider registry.
