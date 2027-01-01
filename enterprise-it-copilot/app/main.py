import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.logger import setup_logging
from app.db.database import initialize_database
from app.graph.workflow import build_graph
from app.api.chat import router as chat_router
from app.core.exceptions import global_exception_handler
from app.api.documents import router as document_router
from fastapi.middleware.cors import CORSMiddleware
from app.core.model_warmup import warmup_models

# Initialize application settings
settings = get_settings()

# Initialize logging
setup_logging()

logger = logging.getLogger(__name__)


# Application lifecycle management
@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting Enterprise IT Copilot")

    # Initialize database
    initialize_database()

    # Preload and warm up models
    warmup_models()

    # Build and compile LangGraph workflow
    app.state.graph = build_graph()

    logger.info("Application initialized successfully")

    yield

    logger.info("Shutting down Enterprise IT Copilot")

# Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="Enterprise IT Support Agentic RAG Copilot",
    version="1.0.0",
    lifespan=lifespan
)

# Allowed frontend origins
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"]
)

# Register global exception handler
app.add_exception_handler(
    Exception,
    global_exception_handler
)

# Register API routers
app.include_router(chat_router)
app.include_router(document_router)


# Health check endpoint
@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": settings.app_name,
        "environment": settings.app_env
    }


@app.get("/test-error")
def test_error():
    raise RuntimeError("Testing global exception handling")