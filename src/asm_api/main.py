from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from asm_api.config import APP_NAME, APP_VERSION, Settings, load_settings
from asm_api.schemas import (
    ExtractRequest,
    ExtractResponse,
    HealthResponse,
    InspectRequest,
    InspectResponse,
    RomsRequest,
    RomsResponse,
    StorageMapRequest,
    StorageMapResponse,
)
from asm_api import services


def create_app(settings: Settings | None = None) -> FastAPI:
    effective_settings = settings or load_settings()
    app = FastAPI(title=APP_NAME, version=APP_VERSION)
    app.state.settings = effective_settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(effective_settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
    )

    @app.get("/health", response_model=HealthResponse)
    def health() -> dict:
        return services.health(app.state.settings)

    @app.post("/inspect", response_model=InspectResponse)
    def inspect(request: InspectRequest) -> dict:
        return _run_service(lambda: services.inspect_image(request))

    @app.post("/storage-map", response_model=StorageMapResponse)
    def storage_map(request: StorageMapRequest) -> dict:
        return _run_service(lambda: services.storage_map_image(request))

    @app.post("/roms", response_model=RomsResponse)
    def roms(request: RomsRequest) -> dict:
        return _run_service(lambda: services.roms_from_image(request))

    @app.post("/extract", response_model=ExtractResponse)
    def extract(request: ExtractRequest) -> dict:
        return _run_service(lambda: services.extract_from_image(request, app.state.settings))

    return app


def _run_service(action):
    try:
        return action()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


app = create_app()
