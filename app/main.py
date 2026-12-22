import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.assistant import MAX_LOG_LENGTH, ProviderError, analyze_log

logger = logging.getLogger(__name__)
app = FastAPI(
    title="OpsBuddy — DevOps Incident Assistant",
    version="1.0.0",
    description="Practice diagnosing sanitized CI/CD and Kubernetes error logs.",
)


class Incident(BaseModel):
    log: str = Field(min_length=1, max_length=MAX_LOG_LENGTH)


class Diagnosis(BaseModel):
    mode: str
    analysis: str


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/analyze", response_model=Diagnosis)
def analyze(incident: Incident):
    if not incident.log.strip():
        raise HTTPException(status_code=422, detail="Enter a non-empty log.")
    try:
        return analyze_log(incident.log)
    except ProviderError as exc:
        # Never log request text, API key, or upstream response.
        logger.warning("Analysis provider unavailable")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
