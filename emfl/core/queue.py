import json
import os
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_dirs(settings) -> None:
    for sub in ("pending", "claimed", "done", "failed", "control"):
        (settings.jobs_dir / sub).mkdir(parents=True, exist_ok=True)
    settings.checkpoints_dir.mkdir(parents=True, exist_ok=True)


def _atomic_write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _existing_ids(settings) -> list[str]:
    ids: list[str] = []
    for sub in ("pending", "claimed", "done", "failed"):
        for path in (settings.jobs_dir / sub).glob("*.json"):
            ids.append(path.stem)
    return ids


def enqueue(settings, kind: str, payload: dict | None = None) -> dict:
    ensure_dirs(settings)
    job_id = f"job_{len(_existing_ids(settings)) + 1:03d}"
    job = {"id": job_id, "kind": kind, "status": "queued", "created_at": _now()}
    if payload:
        job.update(payload)
    path = settings.jobs_dir / "pending" / f"{job_id}.json"
    _atomic_write(path, job)
    return job


def claim(settings) -> dict | None:
    ensure_dirs(settings)
    for path in sorted((settings.jobs_dir / "pending").glob("*.json")):
        target = settings.jobs_dir / "claimed" / path.name
        if target.exists():
            continue
        os.rename(path, target)
        return json.loads(target.read_text(encoding="utf-8"))
    return None


_STATUS_BY_DIR = {"pending": "queued", "claimed": "running", "done": "done", "failed": "failed"}


def list_jobs(settings) -> list[dict]:
    ensure_dirs(settings)
    jobs: list[dict] = []
    for sub, status in _STATUS_BY_DIR.items():
        directory = settings.jobs_dir / sub
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.json")):
            job = json.loads(path.read_text(encoding="utf-8"))
            job["status"] = status
            jobs.append(job)
    return jobs


def complete(settings, job_id: str) -> dict | None:
    src = settings.jobs_dir / "claimed" / f"{job_id}.json"
    if not src.exists():
        return None
    data = json.loads(src.read_text(encoding="utf-8"))
    data["status"] = "done"
    data["finished_at"] = _now()
    dst = settings.jobs_dir / "done" / src.name
    os.replace(src, dst)
    return data


def fail(settings, job_id: str, error: str) -> dict | None:
    src = settings.jobs_dir / "claimed" / f"{job_id}.json"
    if not src.exists():
        return None
    data = json.loads(src.read_text(encoding="utf-8"))
    data["status"] = "failed"
    data["error"] = error
    dst = settings.jobs_dir / "failed" / src.name
    os.replace(src, dst)
    return data


def pause_path(settings, job_id: str) -> Path:
    return settings.jobs_dir / "control" / f"{job_id}.pause"


def is_paused(settings, job_id: str) -> bool:
    return pause_path(settings, job_id).exists()


def request_pause(settings, job_id: str) -> Path:
    path = pause_path(settings, job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch()
    return path
