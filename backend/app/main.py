import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from app.api.routes import router
from app.simulation.routes import router as simulation_router
from app.middleware.error_handlers import (
    validation_exception_handler,
    http_exception_handler,
    general_exception_handler
)


def setup_logging() -> None:
    """Configure structured logging"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    # Setup logging
    setup_logging()
    
    # Initialize FastAPI app
    app = FastAPI(
        title="XAI MVP - Mine Slope Stability Analysis",
        version="1.0.0",
        description="Explainable AI for Predictive Mine Safety"
    )
    
    # Configure CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"]
    )
    
    # Register global exception handlers
    app.add_exception_handler(ValidationError, validation_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
    
    # Include API router
    app.include_router(router, prefix="/api/v1")
    
    # Include Simulation router (What-If Simulation Engine)
    app.include_router(simulation_router, prefix="/api/v1/simulation", tags=["simulation"])
    
    return app


app = create_app()


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logging.info("🚀 Starting XAI MVP Application...")
    logging.info("✅ Application ready to accept requests")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    logging.info("👋 Shutting down XAI MVP Application...")
