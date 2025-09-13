from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from typing import Optional
import sys
import os

# Add the DeepResearchAgent path to sys.path
deepresearch_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "DeepResearchAgent")
if deepresearch_path not in sys.path:
    sys.path.insert(0, deepresearch_path)

try:
    from src.config import config
    from src.models import model_manager
    from src.agent import create_agent
    DEEPRESEARCH_AVAILABLE = True
except ImportError as e:
    print(f"Warning: DeepResearchAgent not available: {e}")
    DEEPRESEARCH_AVAILABLE = False
    config = None
    model_manager = None
    
    async def create_agent(config):
        raise HTTPException(
            status_code=503,
            detail="DeepResearchAgent is not properly configured"
        )
from .config import settings


security = HTTPBearer(auto_error=False)


async def get_current_user(token: Optional[str] = Depends(security)):
    """Get current user from JWT token (simplified for demo)"""
    # TODO: Implement proper JWT validation
    return {"user_id": "demo_user", "username": "demo"}


def get_agent_config():
    """Get the default agent configuration"""
    # Use the existing DeepResearchAgent configuration
    return config


def get_model_manager():
    """Get the initialized model manager"""
    return model_manager


async def create_default_agent():
    """Create a default agent instance"""
    try:
        agent = await create_agent(config)
        return agent
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create agent: {str(e)}"
        )