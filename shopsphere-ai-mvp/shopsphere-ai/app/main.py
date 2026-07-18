from fastapi import FastAPI
from app.api.routes import router
from app.core.config import get_settings

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Backend-only Agentic Web shopping MVP using FastAPI, LangGraph, Amazon Bedrock, and Exa.",
)
app.include_router(router)


@app.get("/")
def root() -> dict:
    return {"name": settings.app_name, "docs": "/docs", "health": "/api/v1/health"}
