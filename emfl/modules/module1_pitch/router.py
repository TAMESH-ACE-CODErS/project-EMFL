import json
from datetime import datetime, timezone

from fastapi import APIRouter, Request

from emfl.core import db, queue

router = APIRouter(tags=["module1_pitch"])


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@router.get("/api/projects")
def list_projects(request: Request) -> list[dict]:
    settings = request.app.state.settings
    with db.connect(settings.db_path) as conn:
        rows = conn.execute("SELECT * FROM projects ORDER BY created_at").fetchall()
    return [
        {"id": row["id"], "title": row["title"], "status": row["status"], "spec": json.loads(row["spec_json"])}
        for row in rows
    ]


@router.post("/api/projects")
def create_project(payload: dict, request: Request) -> dict:
    settings = request.app.state.settings
    with db.connect(settings.db_path) as conn:
        count = conn.execute("SELECT COUNT(*) AS n FROM projects").fetchone()["n"]
        project_id = f"prj_{count + 1:03d}"
        now = _now()
        title = payload.get("title") or payload.get("topic") or "Untitled"
        conn.execute(
            "INSERT INTO projects (id, title, spec_json, status, created_at, updated_at) VALUES (?,?,?,?,?,?)",
            (project_id, title, json.dumps(payload), "draft", now, now),
        )
    project = {"id": project_id, "title": title, "status": "draft"}
    project.update(payload)
    return project


@router.get("/api/jobs")
def list_jobs(request: Request) -> list[dict]:
    settings = request.app.state.settings
    return queue.list_jobs(settings)


@router.post("/api/jobs/animatic")
def create_animatic_job(request: Request) -> dict:
    settings = request.app.state.settings
    return queue.enqueue(settings, "animatic")


@router.post("/api/jobs/render")
def create_render_job(request: Request) -> dict:
    settings = request.app.state.settings
    return queue.enqueue(settings, "render")


@router.post("/api/shots/{shot_id}/regenerate")
def regenerate_shot(shot_id: str) -> dict:
    return {"regenerated": shot_id}
