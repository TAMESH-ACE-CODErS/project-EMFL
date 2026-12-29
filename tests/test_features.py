def test_projects_empty(client):
    r = client.get("/api/projects")
    assert r.status_code == 200
    assert r.json() == []


def test_creation_status(client):
    r = client.get("/api/creation/status")
    assert r.status_code == 200
    assert r.json()["status"] == "scaffold"


def test_editor_status_404(client):
    r = client.get("/api/editor/status")
    assert r.status_code == 404


def test_analytics_status_404(client):
    r = client.get("/api/analytics/status")
    assert r.status_code == 404
