"""
Global Error Handling Middleware
Centralized exception handling for all API endpoints
"""
import logging
import traceback
from datetime import datetime
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from app.models.schemas import OutputEnvelope, OutputMeta, OutputStatus

# Configure logger
logger = logging.getLogger(__name__)


def extract_request_id(request: Request) -> str:
    """
    Extract request_id from request body if available
    
    Args:
        request: FastAPI request object
        
    Returns:
        str: request_id or "unknown"
    """
    try:
        # Try to get from request state (set during processing)
        if hasattr(request.state, "request_id"):
            return request.state.request_id
        return "unknown"
    except:
        return "unknown"


def create_error_envelope(
    request_id: str,
    error_message: str,
    processing_time_ms: int = 0
) -> dict:
    """
    Create standardized error response envelope
    
    Args:
        request_id: Request identifier
        error_message: Error description
        processing_time_ms: Processing time in milliseconds
        
    Returns:
        dict: Error envelope
    """
    envelope = OutputEnvelope(
        meta=OutputMeta(
            request_id=request_id,
            timestamp=datetime.utcnow().isoformat() + "Z",
            source="xai_mvp",
            version="1.0",
            processing_time_ms=processing_time_ms
        ),
        result=None,
        context=None,
        status=OutputStatus(
            success=False,
            error=error_message
        )
    )
    return envelope.model_dump()


async def validation_exception_handler(request: Request, exc: ValidationError) -> JSONResponse:
    """
    Handle Pydantic ValidationError exceptions
    Returns 400 Bad Request with structured error response
    
    Args:
        request: FastAPI request object
        exc: ValidationError exception
        
    Returns:
        JSONResponse: 400 response with error envelope
    """
    request_id = extract_request_id(request)
    
    # Format validation errors
    error_details = []
    for error in exc.errors():
        field_path = " -> ".join(str(loc) for loc in error['loc'])
        error_details.append(f"{field_path}: {error['msg']}")
    
    error_message = "Validation failed: " + "; ".join(error_details)
    
    # Log the error
    logger.warning(
        f"Validation error for request_id={request_id}: {error_message}",
        extra={"request_id": request_id, "error_type": "ValidationError"}
    )
    
    return JSONResponse(
        status_code=400,
        content=create_error_envelope(request_id, error_message)
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Handle FastAPI HTTPException
    Returns appropriate status code with structured error response
    
    Args:
        request: FastAPI request object
        exc: HTTPException exception
        
    Returns:
        JSONResponse: Response with error envelope
    """
    request_id = extract_request_id(request)
    
    error_message = f"HTTP {exc.status_code}: {exc.detail}"
    
    # Log the error
    logger.warning(
        f"HTTP exception for request_id={request_id}: {error_message}",
        extra={"request_id": request_id, "status_code": exc.status_code, "error_type": "HTTPException"}
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=create_error_envelope(request_id, error_message)
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handle all unhandled exceptions
    Returns 500 Internal Server Error with structured error response
    
    Args:
        request: FastAPI request object
        exc: Exception
        
    Returns:
        JSONResponse: 500 response with error envelope
    """
    request_id = extract_request_id(request)
    
    # Get exception details
    error_type = type(exc).__name__
    error_message = f"Internal server error: {error_type} - {str(exc)}"
    
    # Log the full traceback
    logger.error(
        f"Unhandled exception for request_id={request_id}: {error_message}",
        extra={
            "request_id": request_id,
            "error_type": error_type,
            "traceback": traceback.format_exc()
        }
    )
    
    # Return generic error message (don't expose internal details)
    public_error_message = "Internal server error occurred. Please contact support."
    
    return JSONResponse(
        status_code=500,
        content=create_error_envelope(request_id, public_error_message)
    )
