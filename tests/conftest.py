from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def settings(tmp_path):
    from emfl.core.config import Settings

    return Settings(
        root=REPO,
        data_root=tmp_path / "data",
        profile="TEAM_MOCK",
        features_file=REPO / "config" / "features.json",
        profiles_file=REPO / "config" / "profiles.json",
        web_dir=REPO / "web",
    )


@pytest.fixture
def client(settings):
    from emfl.app import create_app

    with TestClient(create_app(settings)) as c:
        yield c
