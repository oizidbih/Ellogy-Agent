"""
FastAPI main application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os
import asyncio

# Add DeepResearchAgent to path
deepresearch_path = os.path.join(os.path.dirname(__file__), "..", "..", "DeepResearchAgent")
if deepresearch_path not in sys.path:
    sys.path.insert(0, deepresearch_path)

from .core.config import settings
from .api.v1 import agents, sessions, tools, websockets

# Initialize DeepResearchAgent components on startup
async def initialize_deepresearch_agent():
    """Initialize DeepResearchAgent components"""
    try:
        from src.logger import logger
        from src.config import config
        from src.models import model_manager
        
        # Check if config file exists
        config_path = os.path.join(os.path.dirname(__file__), "..", "..", "DeepResearchAgent", "configs", "config_main.py")
        if not os.path.exists(config_path):
            print(f"Config file not found at: {config_path}")
            return False
        
        # Initialize the configuration with proper args
        from argparse import Namespace
        args = Namespace()
        args.cfg_options = None
        config.init_config(config_path, args)
        
        # Initialize the logger
        logger.init_logger(log_path=config.log_path)
        logger.info(f"| Logger initialized at: {config.log_path}")
        
        # Initialize models
        model_manager.init_models(use_local_proxy=False)  # Set to False to avoid local proxy issues
        logger.info("| Registered models: %s", ", ".join(model_manager.registed_models.keys()))
        
        return True
    except Exception as e:
        print(f"Failed to initialize DeepResearchAgent: {e}")
        import traceback
        traceback.print_exc()
        return False


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    debug=settings.debug
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(agents.router, prefix="/api/v1")
app.include_router(sessions.router, prefix="/api/v1")
app.include_router(tools.router, prefix="/api/v1")
app.include_router(websockets.router, prefix="/api/v1")


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    print("Starting DeepResearchAgent Web API...")
    
    # Initialize DeepResearchAgent
    success = await initialize_deepresearch_agent()
    if success:
        print("✅ DeepResearchAgent initialized successfully")
    else:
        print("❌ Failed to initialize DeepResearchAgent")
    
    print(f"🚀 Server starting on http://localhost:8000")
    print(f"📚 API docs available at http://localhost:8000/docs")
    print(f"🔌 WebSocket endpoint: ws://localhost:8000/api/v1/chat/stream")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("Shutting down DeepResearchAgent Web API...")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "DeepResearchAgent Web API",
        "version": settings.version,
        "docs": "/docs",
        "websocket": "/api/v1/chat/stream"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )