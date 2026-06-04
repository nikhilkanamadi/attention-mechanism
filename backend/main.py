from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, Optional

from backend.attention import analyze_request


class AnalyzeRequest(BaseModel):
    mode: str
    text: Optional[str] = None
    question: Optional[str] = None
    context: Optional[str] = None
    series: Optional[str] = None
    nodes: Optional[str] = None
    edges: Optional[str] = None
    sequence: Optional[str] = None
    top_k: Optional[int] = 5


class AnalyzeResponse(BaseModel):
    mode: str
    result: Dict[str, Any]


app = FastAPI(title="Attention Visualizer API", version="0.1.0")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
    data = analyze_request(payload.dict())
    if data.get("error"):
        raise HTTPException(status_code=400, detail=data["error"])
    return AnalyzeResponse(mode=data["mode"], result=data["result"])
