from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from emfl.core.db import init_db
from emfl.core.log import setup_logging
from emfl.core.routes import build_core_router
from emfl.modules.loader import mount_modules
from emfl.providers.registry import build_registry


def init_storage(settings) -> None:
    """Create the data root, run the schema migration, and prepare queue dirs."""
    settings.data_root.mkdir(parents=True, exist_ok=True)
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    init_db(settings.db_path)
    settings.jobs_dir.mkdir(parents=True, exist_ok=True)


def create_app(settings=None) -> FastAPI:
    if settings is None:
        from emfl.core.config import load_settings

        settings = load_settings()
    init_storage(settings)
    setup_logging(settings)
    app = FastAPI(title="EMFL")
    app.state.settings = settings
    app.state.providers = build_registry(settings)
    app.include_router(build_core_router())
    mount_modules(app, settings.features_file)
    app.mount("/", StaticFiles(directory=settings.web_dir, html=True), name="web")
    return app
