"""
Agent management API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List
import sys
import os

# Add DeepResearchAgent to path
deepresearch_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "DeepResearchAgent")
if deepresearch_path not in sys.path:
    sys.path.insert(0, deepresearch_path)

from ...models.request import AgentCreateRequest
from ...models.response import AgentInfo, HealthResponse, ModelInfo, ToolInfo
from ...utils.adapters import agent_adapter
from ...core.dependencies import get_current_user, get_model_manager

try:
    from src.tools.default_tools import TOOL_MAPPING
except ImportError:
    TOOL_MAPPING = {}

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/create", response_model=dict)
async def create_agent(
    request: AgentCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """Create a new agent instance"""
    try:
        agent_config = {
            "agent_type": request.agent_type,
            "model_id": request.model_id,
            "tools": request.tools,
            "max_steps": request.max_steps,
            "description": request.description
        }
        
        agent_id = await agent_adapter.create_agent_instance(agent_config)
        return {"agent_id": agent_id, "status": "created"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{agent_id}", response_model=AgentInfo)
async def get_agent(
    agent_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get agent details"""
    try:
        agent_info = agent_adapter.get_agent_info(agent_id)
        return AgentInfo(**agent_info)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{agent_id}")
async def terminate_agent(
    agent_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Terminate agent instance"""
    try:
        agent_adapter.remove_agent(agent_id)
        return {"status": "terminated"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[AgentInfo])
async def list_agents(current_user: dict = Depends(get_current_user)):
    """List all active agents"""
    try:
        agents = agent_adapter.list_active_agents()
        return [AgentInfo(**agent) for agent in agents]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/types/available")
async def get_agent_types():
    """Get available agent types"""
    return {
        "agent_types": [
            {
                "type": "planning_agent",
                "name": "Planning Agent",
                "description": "A hierarchical agent that plans and coordinates other agents"
            },
            {
                "type": "deep_researcher_agent", 
                "name": "Deep Researcher",
                "description": "Agent specialized in conducting deep web research"
            },
            {
                "type": "deep_analyzer_agent",
                "name": "Deep Analyzer", 
                "description": "Agent specialized in systematic analysis"
            },
            {
                "type": "browser_use_agent",
                "name": "Browser Use Agent",
                "description": "Agent that can interact with web browsers"
            },
            {
                "type": "general_agent",
                "name": "General Agent",
                "description": "General-purpose agent for various tasks"
            }
        ]
    }