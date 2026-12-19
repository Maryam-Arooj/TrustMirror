"""FastAPI app: JSON API + web pages. Run: uvicorn backend.main:app --reload"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend import config
from backend.orchestrator import check_url
from backend.web import router as web_router

app = FastAPI(title="TrustMirror", version="0.2.0")
app.mount("/static", StaticFiles(directory=str(config.FRONTEND_DIR / "static")), name="static")
app.include_router(web_router)


class CheckRequest(BaseModel):
    """Body of POST /api/check."""
    url: str


@app.get("/health")
def health():
    """Liveness check used before demos."""
    return {"status": "ok"}


@app.post("/api/check")
def api_check(req: CheckRequest):
    """Check one shop link. Always 200 with a result state, never an error page."""
    return check_url(req.url)
