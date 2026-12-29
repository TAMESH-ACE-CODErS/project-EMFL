def test_providers_default(client):
    r = client.get("/api/providers")
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 6
    caps = {i["capability"] for i in items}
    assert caps == {"llm", "image", "video", "tts", "stt", "media_assembler"}
    for item in items:
        assert item["status"] == "healthy"
        assert item["mode"] == "mock"
        assert item["cost"] == "₹0.00"


def test_providers_office_profile(settings):
    from dataclasses import replace
    from fastapi.testclient import TestClient

    from emfl.app import create_app

    settings2 = replace(settings, profile="OFFICE_CPU")
    with TestClient(create_app(settings2)) as c:
        r = c.get("/api/providers")
        items = r.json()
        llm = next(i for i in items if i["capability"] == "llm")
        assert llm["requested"] == "openrouter_free"
        assert llm["mode"] == "mock"
        assert llm["cost"] == "₹0.00"
