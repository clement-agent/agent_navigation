"""Point d'entree de l'application FastAPI (V0 pre-MVP).

Responsabilites :
- creer un client HTTP partage (lifespan) reutilise par tous les services ;
- exposer le frontend statique et la route API ``/api/navigation/ask`` ;
- traduire les exceptions metier en codes HTTP explicites.
"""

from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.navigation import router as navigation_router
from app.core.config import settings
from app.services.errors import CommandParseError, ExternalServiceError

BASE_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = BASE_DIR / settings.frontend_dir
INDEX_FILE = FRONTEND_DIR / "index.html"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Cree et ferme proprement le client HTTP partage."""

    app.state.http_client = httpx.AsyncClient(timeout=30.0)
    try:
        yield
    finally:
        await app.state.http_client.aclose()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(CommandParseError)
async def _handle_parse_error(request: Request, exc: CommandParseError) -> JSONResponse:
    """Question mal formee -> 400 Bad Request."""

    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(ExternalServiceError)
async def _handle_service_error(request: Request, exc: ExternalServiceError) -> JSONResponse:
    """Echec d'une API tierce -> 502 Bad Gateway."""

    return JSONResponse(status_code=502, content={"detail": str(exc)})


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

app.include_router(navigation_router, prefix=settings.api_prefix)


@app.get("/")
async def home() -> FileResponse:
    """Sert la page d'accueil HTML."""

    return FileResponse(INDEX_FILE)


@app.get("/health")
async def health() -> dict[str, str]:
    """Sonde de sante (monitoring / Docker healthcheck)."""

    return {"status": "ok"}
