import sqlite3


def test_queue_enqueue_and_list(client, settings):
    r = client.post("/api/jobs/animatic")
    assert r.status_code == 200
    job = r.json()
    assert job["kind"] == "animatic"
    assert job["status"] == "queued"
    r = client.get("/api/jobs")
    jobs = r.json()
    assert any(j["id"] == job["id"] for j in jobs)
    pending = list((settings.jobs_dir / "pending").glob("*.json"))
    assert len(pending) == 1


def test_project_create_and_list(client):
    r = client.post("/api/projects", json={"topic": "Test film", "language": "English"})
    assert r.status_code == 200
    project = r.json()
    assert project["id"] == "prj_001"
    r = client.get("/api/projects")
    data = r.json()
    assert data[0]["id"] == "prj_001"
    assert data[0]["spec"]["topic"] == "Test film"


def test_wal(settings):
    from emfl.core.db import init_db

    init_db(settings.db_path)
    conn = sqlite3.connect(str(settings.db_path))
    mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
    conn.close()
    assert mode == "wal"


def test_pipeline_run_twice(client, settings, monkeypatch):
    import emfl.pipeline.runner as runner_mod

    calls = []

    def fake_step(ctx):
        calls.append(ctx)
        return {"status": "stub", "step": "x"}

    for name in runner_mod.STEP_ORDER:
        monkeypatch.setitem(runner_mod.STEPS, name, fake_step)

    job_id = "job_test"
    data1 = runner_mod.run_pipeline(settings, job_id)
    assert len(calls) == len(runner_mod.STEP_ORDER)
    data2 = runner_mod.run_pipeline(settings, job_id)
    assert len(calls) == len(runner_mod.STEP_ORDER)


def test_pipeline_pause(settings, monkeypatch):
    import emfl.pipeline.runner as runner_mod
    from emfl.core import queue

    job_id = "job_pause"
    queue.request_pause(settings, job_id)
    calls = []

    def fake_step(ctx):
        calls.append(ctx)
        return {"status": "stub", "step": "x"}

    for name in runner_mod.STEP_ORDER:
        monkeypatch.setitem(runner_mod.STEPS, name, fake_step)
    data = runner_mod.run_pipeline(settings, job_id)
    assert calls == []
    assert data["steps"] == {}
