"""FastAPI app: /health and /api/check. Run: uvicorn backend.main:app --reload"""
from fastapi import FastAPI
from pydantic import BaseModel

from backend.orchestrator import check_url

app = FastAPI(title="TrustMirror", version="0.1.0")


class CheckRequest(BaseModel):
    """Body of POST /api/check."""
    url: str


@app.get("/health")
def health():
    """Liveness check used before demos (Render sleeps)."""
    return {"status": "ok"}


@app.post("/api/check")
def api_check(req: CheckRequest):
    """Check one shop link. Always 200 with a result state, never an error page."""
    return check_url(req.url)
