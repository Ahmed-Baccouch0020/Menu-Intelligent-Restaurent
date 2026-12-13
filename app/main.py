import logging
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.config import settings
from app.agent import run_agent
BASE = Path(__file__).resolve().parent.parent

app = FastAPI(title="Salta Berger")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[dict] = []


@app.get("/")
def home():
    return FileResponse(BASE / "templates" / "index.html")


@app.get("/api/health")
def health():
    return {"configured": bool(settings.openai_api_key and settings.pinecone_api_key)}


@app.post("/api/chat")
@app.post("/api/chat")
def chat(req: ChatRequest, authorization: str = Header(default="")):
    if settings.api_token and authorization != f"Bearer {settings.api_token}":
        raise HTTPException(401, "Token invalide")
    try:
        result = run_agent(req.message, req.history)
    except Exception:
        logging.exception("Erreur du chatbot")
        raise HTTPException(500, "Erreur du serveur, voir le terminal")
    return {"answer": result["answer"], "sources": []}