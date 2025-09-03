"""
FastAPI main application for the Natural Language Todo List.
"""
import time
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from .models import init_database
from .api import todos_router, chat_router
from .utils.config import config
from .utils.logging import setup_logging, get_logger, log_request, log_error


# Setup logging
logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting up Natural Language Todo List API...")
    
    # Validate configuration
    if not config.validate_config():
        logger.error("Configuration validation failed!")
        raise RuntimeError("Invalid configuration")
    
    # Initialize database
    try:
        init_database()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Natural Language Todo List API...")


# Create FastAPI application
app = FastAPI(
    title="Natural Language Todo List API",
    description="""
    A sophisticated todo list application that enables users to create and manage tasks 
    through natural language conversation using LangChain and OpenRouter integration.
    
    ## Features
    
    * **Natural Language Processing**: Create todos using conversational AI
    * **Smart Task Extraction**: Automatic priority and due date detection
    * **RESTful API**: Complete CRUD operations for todos
    * **Chat History**: Persistent conversation tracking
    * **Confirmation Workflow**: Review AI-generated tasks before creation
    
    ## Usage
    
    1. Use the `/api/chat/message` endpoint to send natural language requests
    2. Review extracted todo information in the response
    3. Confirm todo creation using `/api/chat/confirm`
    4. Manage todos with standard CRUD endpoints under `/api/todos`
    """,
    version="1.0.0",
    contact={
        "name": "Todo List API Support",
        "email": "support@todolist.dev",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
)

# Add trusted host middleware for security
if config.ENVIRONMENT == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "*.herokuapp.com", "*.vercel.app"]
    )


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests"""
    start_time = time.time()
    
    # Call the endpoint
    response = await call_next(request)
    
    # Calculate duration
    duration_ms = (time.time() - start_time) * 1000
    
    # Log the request
    log_request(
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms
    )
    
    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    log_error(exc, {
        "method": request.method,
        "url": str(request.url),
        "client_ip": request.client.host if request.client else "unknown"
    })
    
    if config.DEBUG:
        # In development, return detailed error information
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Internal server error",
                "detail": str(exc),
                "type": type(exc).__name__
            }
        )
    else:
        # In production, return generic error message
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Internal server error"
            }
        )


# Include API routers
app.include_router(todos_router)
app.include_router(chat_router)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "environment": config.ENVIRONMENT
    }


# Configuration endpoint
@app.get("/config")
async def get_configuration():
    """Get application configuration (excluding sensitive data)"""
    return {
        "success": True,
        "message": "Configuration retrieved successfully",
        "data": config.get_all_config()
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Natural Language Todo List API",
        "version": "1.0.0",
        "documentation": "/docs",
        "health": "/health",
        "config": "/config"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=config.DEBUG,
        log_level=config.LOG_LEVEL.lower()
    )
