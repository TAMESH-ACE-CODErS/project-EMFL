from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

WEB_DIR = Path(__file__).resolve().parent.parent / "web"

app = FastAPI(title="EMFL")

_projects: list[dict[str, Any]] = []
_jobs: list[dict[str, Any]] = []


def _next_id(prefix: str, items: list[dict[str, Any]]) -> str:
    return f"{prefix}_{len(items) + 1:03d}"


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "profile": "OFFICE_CPU"}


@app.get("/api/providers")
def providers() -> list[dict[str, str]]:
    return [
        {"name": "OpenRouter Free", "status": "healthy", "cost": "₹0.00"},
        {"name": "Ollama", "status": "available", "cost": "₹0.00"},
        {"name": "ComfyUI", "status": "available", "cost": "₹0.00"},
        {"name": "Kokoro TTS", "status": "available", "cost": "₹0.00"},
        {"name": "faster-whisper", "status": "available", "cost": "₹0.00"},
        {"name": "FFmpeg", "status": "available", "cost": "₹0.00"},
    ]


@app.get("/api/projects")
def list_projects() -> list[dict[str, Any]]:
    return _projects


@app.post("/api/projects")
def create_project(payload: dict[str, Any]) -> dict[str, Any]:
    project = {"id": _next_id("prj", _projects), **payload}
    _projects.append(project)
    return project


@app.get("/api/jobs")
def list_jobs() -> list[dict[str, Any]]:
    return _jobs


@app.post("/api/jobs/animatic")
def create_animatic_job() -> dict[str, Any]:
    job = {
        "id": _next_id("job", _jobs),
        "kind": "animatic",
        "status": "queued",
    }
    _jobs.append(job)
    return job


@app.post("/api/jobs/render")
def create_render_job() -> dict[str, Any]:
    job = {
        "id": _next_id("job", _jobs),
        "kind": "render",
        "status": "queued",
    }
    _jobs.append(job)
    return job


@app.post("/api/shots/{shot_id}/regenerate")
def regenerate_shot(shot_id: str) -> dict[str, str]:
    return {"regenerated": shot_id}


app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
