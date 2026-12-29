# ARCHITECTURE

## Locked constraints

- UI copy and all film content are 100% English. French appears only in the fixed brand lockup and style preset labels.
- Hard `$0` ceiling: only free/local providers; the provider registry never selects a paid model.
- The media worker venv pins Python 3.12.
- Repo stays tiny: code, configs, and static UI only. Data and model caches live outside the repo (default `%USERPROFILE%\EMFL\`).
- Sync uses a portable file/folder queue (`jobs/pending/` → `jobs/done/`), not Git as a media store.

## Layout

```text
project-EMFL/
├─ emfl/
│  ├─ app.py            # create_app factory, storage bootstrap
│  ├─ server.py        # uvicorn entry point
│  ├─ core/            # config, db, queue, log, routes, migrations
│  ├─ providers/       # base protocols, mock providers, registry
│  ├─ modules/         # dynamic module loader (module1_pitch, module2_creation, ...)
│  └─ pipeline/        # step order, stub steps, checkpoints, runner
├─ web/                # static index.html, styles.css, app.js
├─ config/             # features.json, profiles.json
└─ tests/
```

## Data layout

- SQLite at `<data_root>/data/emfl.db` (projects, schema from `emfl/core/migrations/0001_init.sql`).
- Job queue under `<data_root>/jobs/` with `pending/`, `claimed/`, `done/`, `failed/`, `control/`.
- Checkpoints under `<data_root>/jobs/checkpoints/`.
- Logs under `<data_root>/logs/`.

## Modules

- `module1_pitch`: project CRUD, job enqueue (animatic, render), shot regenerate stub.
- `module2_creation`: status scaffold.
- `module3_editor`, `analytics`: feature-flag disabled in `config/features.json`.

## Profiles

`TEAM_MOCK`, `OFFICE_CPU`, `STUDIO_4070` in `config/profiles.json`. The registry maps requested capabilities to mock or named provider implementations; unknown names fall back to the mock for that capability.
