"""FastAPI endpoints for the QueryPilot agent."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .agent import ask

app=FastAPI(title="QueryPilot",version="0.1.0",description="Read-only sales text-to-SQL assistant")
class AskRequest(BaseModel):
    question: str=Field(min_length=3,max_length=1000)
class AskResponse(BaseModel):
    answer: str
    sql: str | None = None
    rows: list[dict] = []
    row_count: int = 0
    error: str | None = None

@app.get("/health")
def health(): return {"status":"ok"}

@app.post("/ask",response_model=AskResponse)
def ask_question(request: AskRequest):
    try:
        state=ask(request.question)
        result=state.get("result",{})
        return AskResponse(answer=state.get("answer",""),sql=state.get("sql"),rows=result.get("rows",[]),row_count=result.get("row_count",0),error=state.get("error") or None)
    except FileNotFoundError as exc: raise HTTPException(status_code=503,detail=str(exc))
    except Exception as exc: raise HTTPException(status_code=502,detail=f"Agent request failed: {exc}")
