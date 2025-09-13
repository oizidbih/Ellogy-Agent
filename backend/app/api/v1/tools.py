"""
Tools and system information API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List
from datetime import datetime
import sys
import os

# Add DeepResearchAgent to path
deepresearch_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "DeepResearchAgent")
if deepresearch_path not in sys.path:
    sys.path.insert(0, deepresearch_path)

from ...models.response import HealthResponse, ToolInfo, ModelInfo
from ...core.dependencies import get_current_user, get_model_manager
from ...core.config import settings

try:
    from src.tools.default_tools import TOOL_MAPPING
except ImportError:
    TOOL_MAPPING = {}

router = APIRouter(tags=["tools"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version=settings.version,
        services={
            "deepresearch_agent": "healthy",
            "websocket": "healthy",
            "session_manager": "healthy"
        }
    )


@router.get("/tools", response_model=List[ToolInfo])
async def list_tools(current_user: dict = Depends(get_current_user)):
    """List available tools"""
    tools = []
    
    for tool_name, tool_class in TOOL_MAPPING.items():
        try:
            # Create tool instance to get info
            tool_instance = tool_class()
            tools.append(ToolInfo(
                name=tool_name,
                description=getattr(tool_instance, 'description', f'{tool_name} tool'),
                parameters=getattr(tool_instance, 'inputs', {}),
                output_type=getattr(tool_instance, 'output_type', 'string')
            ))
        except Exception:
            # If tool can't be instantiated, add basic info
            tools.append(ToolInfo(
                name=tool_name,
                description=f'{tool_name} tool',
                parameters={},
                output_type='string'
            ))
    
    return tools


@router.get("/tools/{tool_name}", response_model=ToolInfo)
async def get_tool(
    tool_name: str,
    current_user: dict = Depends(get_current_user)
):
    """Get tool details"""
    if tool_name not in TOOL_MAPPING:
        raise HTTPException(status_code=404, detail=f"Tool {tool_name} not found")
    
    try:
        tool_class = TOOL_MAPPING[tool_name]
        tool_instance = tool_class()
        return ToolInfo(
            name=tool_name,
            description=getattr(tool_instance, 'description', f'{tool_name} tool'),
            parameters=getattr(tool_instance, 'inputs', {}),
            output_type=getattr(tool_instance, 'output_type', 'string')
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading tool: {str(e)}")


@router.get("/models", response_model=List[ModelInfo])
async def list_models():
    """List available models"""
    try:
        model_manager = get_model_manager()
        models = []
        
        for model_id in model_manager.registed_models.keys():
            models.append(ModelInfo(
                model_id=model_id,
                provider="unknown",
                available=True,
                description=f"Model {model_id}"
            ))
        
        return models
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing models: {str(e)}")


@router.get("/system/info")
async def get_system_info():
    """Get system information"""
    return {
        "app_name": settings.app_name,
        "version": settings.version,
        "debug": settings.debug,
        "max_concurrent_sessions": settings.max_concurrent_sessions,
        "session_timeout": settings.session_timeout_seconds,
        "cors_origins": settings.backend_cors_origins
    }