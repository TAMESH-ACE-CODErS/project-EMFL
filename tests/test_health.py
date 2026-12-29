def test_health_alias(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "profile": "TEAM_MOCK"}


def test_api_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_favicon(client):
    r = client.get("/favicon.ico")
    assert r.status_code == 204
    assert not r.content


def test_features(client):
    r = client.get("/api/features")
    assert r.status_code == 200
    modules = {m["name"]: m for m in r.json()["modules"]}
    assert modules["module1_pitch"]["status"] == "mounted"
    assert modules["module2_creation"]["status"] == "mounted"
    assert modules["module3_editor"]["status"] == "disabled"
    assert modules["analytics"]["status"] == "disabled"
