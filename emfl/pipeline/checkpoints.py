import json
from pathlib import Path


def checkpoint_path(settings, job_id: str) -> Path:
    return settings.checkpoints_dir / f"{job_id}.json"


def load_checkpoint(settings, job_id: str) -> dict:
    path = checkpoint_path(settings, job_id)
    if not path.exists():
        return {"job_id": job_id, "steps": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def save_checkpoint(settings, job_id: str, data: dict) -> None:
    path = checkpoint_path(settings, job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def mark_done(data: dict, step: str, result: dict) -> None:
    data.setdefault("steps", {})[step] = {"status": "done", "result": result}
