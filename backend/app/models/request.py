from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any, Literal
from datetime import datetime


class AgentCreateRequest(BaseModel):
    agent_type: str = Field(default="planning_agent", description="Type of agent to create")
    model_id: str = Field(default="gpt-4.1", description="Model ID to use")
    tools: List[str] = Field(default_factory=list, description="List of tool names")
    max_steps: int = Field(default=20, description="Maximum number of steps")
    description: Optional[str] = Field(None, description="Agent description")


class ChatMessageRequest(BaseModel):
    message: str = Field(..., description="User message")
    session_id: Optional[str] = Field(None, description="Session ID")
    images: Optional[List[str]] = Field(None, description="Base64 encoded images")
    additional_args: Optional[Dict[str, Any]] = Field(None, description="Additional arguments")


class SessionCreateRequest(BaseModel):
    agent_config: Optional[AgentCreateRequest] = Field(None, description="Agent configuration")
    session_name: Optional[str] = Field(None, description="Session name")


class ToolExecuteRequest(BaseModel):
    tool_name: str = Field(..., description="Name of the tool to execute")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Tool parameters")


class WebSocketMessage(BaseModel):
    type: Literal[
        "chat_message", 
        "agent_step", 
        "tool_call", 
        "agent_thinking", 
        "final_answer", 
        "error", 
        "session_status"
    ]
    data: Any
    timestamp: datetime = Field(default_factory=datetime.utcnow)