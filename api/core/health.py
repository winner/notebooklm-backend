import os
from fastapi import APIRouter

from api.schemas import HealthResponse
from config.langsmith import is_langsmith_enabled

router = APIRouter(tags=["health"])


@router.get("/")
async def root():
    return {
        "message": "NotebookLM Backend API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@router.get("/health", response_model=HealthResponse)
async def health_check():
    phoenix_enabled = bool(
        os.getenv("PHOENIX_COLLECTOR_ENDPOINT") or 
        os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    )
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        langsmith=is_langsmith_enabled(),
        phoenix=phoenix_enabled
    )
