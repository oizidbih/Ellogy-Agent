"""
Session management API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List

from ...models.request import SessionCreateRequest, ChatMessageRequest
from ...models.response import SessionInfo, ChatResponse
from ...utils.websocket_manager import session_manager
from ...utils.adapters import agent_adapter
from ...core.dependencies import get_current_user

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=dict)
async def create_session(
    request: SessionCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """Create a new chat session"""
    try:
        agent_config = request.agent_config.dict() if request.agent_config else {}
        session_id = session_manager.create_session(agent_config)
        
        return {
            "session_id": session_id,
            "status": "created",
            "agent_config": agent_config
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{session_id}", response_model=SessionInfo)
async def get_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get session details and history"""
    try:
        session = session_manager.get_session(session_id)
        return SessionInfo(
            session_id=session["session_id"],
            agent_id=session["agent_id"],
            status=session["status"],
            created_at=session["created_at"],
            updated_at=session["updated_at"],
            message_count=len(session["messages"]),
            agent_config=session["agent_config"]
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{session_id}")
async def end_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """End a chat session"""
    try:
        session_manager.end_session(session_id)
        return {"status": "ended"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[SessionInfo])
async def list_sessions(current_user: dict = Depends(get_current_user)):
    """List all sessions for the current user"""
    try:
        sessions = session_manager.list_sessions()
        return [
            SessionInfo(
                session_id=session["session_id"],
                status=session["status"],
                created_at=session["created_at"],
                updated_at=session["updated_at"],
                message_count=session["message_count"],
                agent_config=session["agent_config"]
            )
            for session in sessions
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/message", response_model=ChatResponse)
async def send_message(
    request: ChatMessageRequest,
    current_user: dict = Depends(get_current_user)
):
    """Send a message to an agent (non-streaming)"""
    try:
        # Create session if not provided
        session_id = request.session_id
        if not session_id:
            session_id = session_manager.create_session()
        
        # Add user message
        session_manager.add_message(session_id, "user", request.message)
        
        # Get or create agent
        agent_id = await session_manager.get_or_create_agent(session_id)
        
        # Execute agent (collect all steps)
        steps = []
        final_answer = ""
        
        async for response in agent_adapter.stream_agent_execution(
            agent_id=agent_id,
            task=request.message,
            images=request.images,
            additional_args=request.additional_args
        ):
            if response["type"] == "agent_step":
                steps.append(response["data"])
            elif response["type"] == "final_answer":
                final_answer = response["data"]
        
        # Add assistant response
        session_manager.add_message(session_id, "assistant", final_answer)
        
        return ChatResponse(
            message=final_answer,
            session_id=session_id,
            agent_steps=steps
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))