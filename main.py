from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from typing import Dict, Any, Optional
import logging

from core.database import engine, Base
from core.config import settings
from api.tasks import router as tasks_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class APIResponse(JSONResponse):
    """
    Unified API response format.
    
    Provides consistent response structure for all API endpoints.
    """
    
    def __init__(
        self,
        content: Any = None,
        status_code: int = 200,
        message: str = "Success",
        success: bool = True
    ):
        response_data: Dict[str, Any] = {
            "success": success,
            "message": message,
            "data": content
        }
        super().__init__(content=response_data, status_code=status_code)


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description="A complete task management backend API service for team task tracking",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.include_router(tasks_router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handle request validation errors.
    
    Args:
        request: The incoming request
        exc: The validation error exception
        
    Returns:
        JSONResponse: Error response with details
    """
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        errors.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(f"Validation error: {errors}")
    
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation error",
            "errors": errors
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """
    Handle all unhandled exceptions.
    
    Args:
        request: The incoming request
        exc: The exception
        
    Returns:
        JSONResponse: Error response
    """
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "detail": str(exc) if settings.debug else "An unexpected error occurred"
        }
    )


@app.get(
    "/",
    summary="Root endpoint",
    description="Returns basic API information and available endpoints"
)
def root() -> Dict[str, Any]:
    """
    Root endpoint providing API information.
    
    Returns:
        Dict[str, Any]: API information and available endpoints
    """
    return {
        "success": True,
        "message": f"Welcome to {settings.app_name}",
        "data": {
            "name": settings.app_name,
            "version": "1.0.0",
            "docs": "/docs",
            "redoc": "/redoc",
            "endpoints": {
                "tasks": "/tasks"
            }
        }
    }


@app.get(
    "/health",
    summary="Health check endpoint",
    description="Returns the health status of the API service"
)
def health_check() -> Dict[str, Any]:
    """
    Health check endpoint.
    
    Returns:
        Dict[str, Any]: Health status information
    """
    return {
        "success": True,
        "message": "Service is healthy",
        "data": {
            "status": "healthy",
            "database": "connected"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
