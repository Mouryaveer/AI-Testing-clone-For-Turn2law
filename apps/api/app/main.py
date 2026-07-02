import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging, get_logger, log_event
from app.db.base import Base
from app.db.session import engine
from app.utils.errors import AppError
from app.utils.responses import error_response, success_response

configure_logging()
logger = get_logger(__name__)
settings.resolved_files_dir.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.resolved_files_dir.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    
    from app.db.session import SessionLocal
    from app.services.retrieval_service import seed_legal_knowledge
    from app.services.template_service import seed_default_templates, seed_mock_lawyers
    
    with SessionLocal() as db:
        try:
            seed_default_templates(db)
            seed_mock_lawyers(db)
            seed_legal_knowledge(db)
            db.commit()
            log_event(logger, logging.INFO, "database_seeded_successfully")
        except Exception as exc:
            db.rollback()
            log_event(logger, logging.ERROR, "database_seeding_failed", error=str(exc))
            
    yield

app = FastAPI(
    title="Turn2Law API",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


@app.get("/health", tags=["health"])
async def healthcheck() -> dict:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return success_response({"status": "ok", "environment": settings.environment})


@app.middleware("http")
async def log_requests(request: Request, call_next):
    started_at = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log_event(logger, logging.ERROR, "request_failed", method=request.method, path=request.url.path)
        raise

    duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
    log_event(
        logger,
        logging.INFO,
        "request_completed",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    return response


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content=error_response(exc.message))


@app.exception_handler(Exception)
async def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
    log_event(logger, logging.ERROR, "unhandled_error", error=str(exc))
    return JSONResponse(status_code=500, content=error_response("Internal server error"))


app.mount(settings.files_url_prefix, StaticFiles(directory=settings.resolved_files_dir), name="files")
app.include_router(api_router, prefix=settings.api_v1_prefix)
