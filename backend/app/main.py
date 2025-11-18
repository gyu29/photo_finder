from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from contextlib import asynccontextmanager
import logging
from datetime import datetime

from app.config import settings
from app.database import init_db
from app.schemas import HealthCheckResponse, ErrorResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events.
    """
    # Startup
    logger.info("Starting Photo Finder API...")
    
    # Initialize database
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
    
    # Load AI model
    try:
        from app.services.ai_service import get_ai_service
        ai_service = get_ai_service()
        logger.info(f"AI model loaded on device: {ai_service.device}")
    except Exception as e:
        logger.error(f"Failed to load AI model: {e}")
    
    # Load vector store
    try:
        from app.services.vector_store import get_vector_store
        vector_store = get_vector_store()
        stats = vector_store.get_stats()
        logger.info(f"Vector store loaded: {stats}")
    except Exception as e:
        logger.error(f"Failed to load vector store: {e}")
    
    # Initialize S3 service
    try:
        from app.services.s3_service import get_s3_service
        s3_service = get_s3_service()
        logger.info(f"S3 service initialized for bucket: {s3_service.bucket_name}")
    except Exception as e:
        logger.error(f"Failed to initialize S3 service: {e}")
    
    logger.info("Photo Finder API started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Photo Finder API...")
    
    # Save vector store
    try:
        from app.services.vector_store import get_vector_store
        vector_store = get_vector_store()
        vector_store.save()
        logger.info("Vector store saved")
    except Exception as e:
        logger.error(f"Failed to save vector store: {e}")
    
    logger.info("Photo Finder API stopped")


# Create FastAPI app
app = FastAPI(
    title="Photo Finder API",
    description="AI-powered photo search and management API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count", "X-Page", "X-Page-Size"]
)


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "body": exc.body}
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors."""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


# Middleware for request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests."""
    start_time = datetime.utcnow()
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = (datetime.utcnow() - start_time).total_seconds()
    
    # Log
    logger.info(
        f"{request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Duration: {duration:.3f}s"
    )
    
    return response


# Health check endpoint
@app.get("/health", response_model=HealthCheckResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns the status of all services.
    """
    status_data = {
        "status": "healthy",
        "database": False,
        "ai_model": False,
        "vector_store": False,
        "s3": False,
        "timestamp": datetime.utcnow()
    }
    
    # Check database
    try:
        from app.database import SessionLocal
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        status_data["database"] = True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
    
    # Check AI model
    try:
        from app.services.ai_service import get_ai_service
        ai_service = get_ai_service()
        if ai_service.model is not None:
            status_data["ai_model"] = True
    except Exception as e:
        logger.error(f"AI model health check failed: {e}")
    
    # Check vector store
    try:
        from app.services.vector_store import get_vector_store
        vector_store = get_vector_store()
        if vector_store.index is not None:
            status_data["vector_store"] = True
    except Exception as e:
        logger.error(f"Vector store health check failed: {e}")
    
    # Check S3
    try:
        from app.services.s3_service import get_s3_service
        s3_service = get_s3_service()
        s3_service.s3_client.head_bucket(Bucket=s3_service.bucket_name)
        status_data["s3"] = True
    except Exception as e:
        logger.error(f"S3 health check failed: {e}")
    
    # Determine overall status
    all_healthy = all([
        status_data["database"],
        status_data["ai_model"],
        status_data["vector_store"],
        status_data["s3"]
    ])
    status_data["status"] = "healthy" if all_healthy else "degraded"
    
    return HealthCheckResponse(**status_data)


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Photo Finder API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


# Include routers
from app.api import auth, photos, search, users

app.include_router(auth.router, prefix="/api")
app.include_router(photos.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(users.router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
