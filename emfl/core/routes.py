from fastapi import APIRouter, Request
from fastapi.responses import Response


def build_core_router() -> APIRouter:
    router = APIRouter()

    @router.get("/health")
    @router.get("/api/health")
    def health(request: Request) -> dict:
        return {"status": "ok", "profile": request.app.state.settings.profile}

    @router.get("/favicon.ico")
    def favicon() -> Response:
        return Response(status_code=204)

    @router.get("/api/features")
    def features(request: Request) -> dict:
        return {"modules": request.app.state.module_report}

    @router.get("/api/providers")
    def providers(request: Request) -> list[dict]:
        return request.app.state.providers.status()

    return router
