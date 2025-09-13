from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any, Literal
from datetime import datetime


class TokenUsage(BaseModel):
    input_tokens: int
    output_tokens: int


class ToolCall(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]
    result: Optional[Any] = None
    error: Optional[str] = None


class AgentStep(BaseModel):
    step_number: int
    step_type: Literal["planning", "action", "final_answer"]
    content: str
    tool_calls: Optional[List[ToolCall]] = None
    token_usage: Optional[TokenUsage] = None
    timestamp: datetime
    timing: Optional[Dict[str, float]] = None


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None


class SessionInfo(BaseModel):
    session_id: str
    agent_id: Optional[str] = None
    status: Literal["active", "completed", "error"]
    created_at: datetime
    updated_at: datetime
    message_count: int
    agent_config: Optional[Dict[str, Any]] = None


class AgentInfo(BaseModel):
    agent_id: str
    agent_type: str
    model_id: str
    status: Literal["active", "inactive", "error"]
    created_at: datetime
    tools: List[str]
    description: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    services: Dict[str, str]


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime


class ChatResponse(BaseModel):
    message: str
    session_id: str
    agent_steps: List[AgentStep]
    token_usage: Optional[TokenUsage] = None
    timing: Optional[Dict[str, float]] = None


class ToolInfo(BaseModel):
    name: str
    description: str
    parameters: Dict[str, Any]
    output_type: str


class ModelInfo(BaseModel):
    model_id: str
    provider: str
    available: bool
    description: Optional[str] = None