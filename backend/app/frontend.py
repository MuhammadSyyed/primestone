from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"

_RESERVED_EXACT = {"docs", "redoc", "openapi.json", "docs/oauth2-redirect"}


def mount_frontend(app: FastAPI) -> None:
    """Serve the built React app from the same FastAPI process."""
    if not FRONTEND_DIST.is_dir() or not (FRONTEND_DIST / "index.html").is_file():
        return

    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="frontend-assets")

    index_file = FRONTEND_DIST / "index.html"
    dist_root = FRONTEND_DIST.resolve()

    @app.get("/")
    def spa_index():
        return FileResponse(index_file)

    @app.get("/{full_path:path}")
    def spa_fallback(full_path: str):
        if full_path.startswith("api/") or full_path in _RESERVED_EXACT:
            raise HTTPException(status_code=404, detail="Not Found")

        candidate = (FRONTEND_DIST / full_path).resolve()
        try:
            candidate.relative_to(dist_root)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail="Not Found") from exc

        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(index_file)
