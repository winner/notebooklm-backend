import os
import sys
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from api.core.health import router as health_router
from api.routers.documents import router as documents_router
from api.routers.chat import router as chat_router
from config.langsmith import setup_langsmith
from config.phoenix import setup_phoenix_tracing, log_phoenix_status

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting NotebookLM API...")
    
    setup_langsmith(quiet=True)
    
    phoenix_enabled = setup_phoenix_tracing()
    if phoenix_enabled:
        log_phoenix_status()
    
    logger.info("NotebookLM API initialized")
    
    yield
    
    logger.info("NotebookLM API shutting down")


app = FastAPI(
    title="NotebookLM Backend API",
    description="LangGraph-powered document Q&A system",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(documents_router, prefix="/api")
app.include_router(chat_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    
    print(f"""
    ================================================================
    NotebookLM Backend API
    ================================================================
    
    Server: http://0.0.0.0:{port}
    Docs:   http://localhost:{port}/docs
    
    Endpoints:
    - GET  /health              - Health check
    - POST /api/documents/upload - Upload document
    - GET  /api/documents       - List documents
    - DELETE /api/documents/id  - Delete document
    - POST /api/chat            - Chat with documents
    
    Observability:
    LangSmith: {os.getenv("LANGCHAIN_TRACING_V2", "false")}
    Phoenix:   {"Enabled" if os.getenv("PHOENIX_COLLECTOR_ENDPOINT") else "Disabled"}
    
    Press CTRL+C to stop
    ================================================================
    """)
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )
