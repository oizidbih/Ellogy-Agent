"""
Adapter classes to integrate DeepResearchAgent with FastAPI
"""
import asyncio
import uuid
from typing import Dict, Any, Optional, AsyncGenerator
from datetime import datetime
import sys
import os

# Add DeepResearchAgent to path
deepresearch_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "DeepResearchAgent")
if deepresearch_path not in sys.path:
    sys.path.insert(0, deepresearch_path)

try:
    from src.agent import create_agent
    from src.config import config
    from src.memory import ActionStep, PlanningStep, FinalAnswerStep
    from src.models import ChatMessageStreamDelta
except ImportError as e:
    print(f"Warning: Could not import DeepResearchAgent modules: {e}")
    print("Please ensure DeepResearchAgent is properly installed and configured.")
    # Create dummy classes for development
    class DummyConfig:
        pass
    config = DummyConfig()
    
    async def create_agent(config):
        raise Exception("DeepResearchAgent not properly configured")
    
    class ActionStep:
        pass
    class PlanningStep:
        pass
    class FinalAnswerStep:
        pass
    class ChatMessageStreamDelta:
        pass

from ..models.response import AgentStep, ToolCall, TokenUsage


class DeepResearchAgentAdapter:
    """Adapter to integrate DeepResearchAgent with FastAPI WebSocket streaming"""
    
    def __init__(self):
        self.active_agents: Dict[str, Any] = {}
        self.agent_configs: Dict[str, Dict] = {}
    
    async def create_agent_instance(self, agent_config: Dict[str, Any]) -> str:
        """Create a new agent instance and return agent ID"""
        agent_id = str(uuid.uuid4())
        
        try:
            # Create agent using DeepResearchAgent factory
            agent = await create_agent(config)
            
            self.active_agents[agent_id] = {
                "agent": agent,
                "created_at": datetime.utcnow(),
                "status": "active",
                "config": agent_config
            }
            self.agent_configs[agent_id] = agent_config
            
            return agent_id
            
        except Exception as e:
            raise Exception(f"Failed to create agent: {str(e)}")
    
    def get_agent(self, agent_id: str):
        """Get agent instance by ID"""
        agent_info = self.active_agents.get(agent_id)
        if not agent_info:
            raise ValueError(f"Agent {agent_id} not found")
        return agent_info["agent"]
    
    def remove_agent(self, agent_id: str):
        """Remove agent instance"""
        if agent_id in self.active_agents:
            del self.active_agents[agent_id]
        if agent_id in self.agent_configs:
            del self.agent_configs[agent_id]
    
    async def stream_agent_execution(
        self, 
        agent_id: str, 
        task: str, 
        images: Optional[list] = None,
        additional_args: Optional[Dict[str, Any]] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Stream agent execution steps as WebSocket messages"""
        
        agent = self.get_agent(agent_id)
        
        try:
            # Execute agent with streaming
            # Initialize required attributes for streaming
            agent.task = task
            agent.interrupt_switch = False
            if additional_args is not None:
                agent.state.update(additional_args)
            
            # Use _run_stream directly for real streaming
            async for step in agent._run_stream(
                task=task, 
                max_steps=20,
                images=images
            ):
                # Convert DeepResearchAgent steps to WebSocket messages
                if isinstance(step, ChatMessageStreamDelta):
                    yield {
                        "type": "agent_thinking",
                        "data": step.content or "",
                        "timestamp": datetime.utcnow().isoformat()
                    }
                
                elif isinstance(step, PlanningStep):
                    yield {
                        "type": "agent_step",
                        "data": self._convert_planning_step(step),
                        "timestamp": datetime.utcnow().isoformat()
                    }
                
                elif isinstance(step, ActionStep):
                    yield {
                        "type": "agent_step", 
                        "data": self._convert_action_step(step),
                        "timestamp": datetime.utcnow().isoformat()
                    }
                
                elif isinstance(step, FinalAnswerStep):
                    yield {
                        "type": "final_answer",
                        "data": step.output,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                    
        except Exception as e:
            yield {
                "type": "error",
                "data": {
                    "error": str(e),
                    "detail": f"Agent execution failed: {str(e)}"
                },
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _convert_planning_step(self, step: PlanningStep) -> Dict[str, Any]:
        """Convert PlanningStep to API format"""
        return {
            "step_number": getattr(step, 'step_number', 0),
            "step_type": "planning",
            "content": step.plan,
            "token_usage": self._convert_token_usage(step.token_usage) if step.token_usage else None,
            "timestamp": datetime.utcnow().isoformat(),
            "timing": {
                "start_time": step.timing.start_time if step.timing else None,
                "end_time": step.timing.end_time if step.timing else None
            } if step.timing else None
        }
    
    def _convert_action_step(self, step: ActionStep) -> Dict[str, Any]:
        """Convert ActionStep to API format"""
        tool_calls = []
        if hasattr(step, 'tool_calls') and step.tool_calls:
            for tool_call in step.tool_calls:
                tool_calls.append({
                    "tool_name": tool_call.name,
                    "parameters": tool_call.arguments,
                    "result": getattr(tool_call, 'result', None),
                    "error": getattr(tool_call, 'error', None)
                })
        
        return {
            "step_number": step.step_number,
            "step_type": "final_answer" if step.is_final_answer else "action",
            "content": getattr(step, 'action_output', '') or getattr(step, 'content', ''),
            "tool_calls": tool_calls if tool_calls else None,
            "token_usage": self._convert_token_usage(step.token_usage) if step.token_usage else None,
            "timestamp": datetime.utcnow().isoformat(),
            "timing": {
                "start_time": step.timing.start_time if step.timing else None,
                "end_time": step.timing.end_time if step.timing else None
            } if step.timing else None
        }
    
    def _convert_token_usage(self, token_usage) -> Dict[str, int]:
        """Convert token usage to API format"""
        return {
            "input_tokens": token_usage.input_tokens,
            "output_tokens": token_usage.output_tokens
        }
    
    def get_agent_info(self, agent_id: str) -> Dict[str, Any]:
        """Get agent information"""
        agent_info = self.active_agents.get(agent_id)
        if not agent_info:
            raise ValueError(f"Agent {agent_id} not found")
        
        return {
            "agent_id": agent_id,
            "agent_type": agent_info["config"].get("agent_type", "unknown"),
            "model_id": agent_info["config"].get("model_id", "unknown"),
            "status": agent_info["status"],
            "created_at": agent_info["created_at"].isoformat(),
            "tools": agent_info["config"].get("tools", []),
            "description": agent_info["config"].get("description")
        }
    
    def list_active_agents(self) -> list[Dict[str, Any]]:
        """List all active agents"""
        return [
            self.get_agent_info(agent_id) 
            for agent_id in self.active_agents.keys()
        ]


# Global adapter instance
agent_adapter = DeepResearchAgentAdapter()