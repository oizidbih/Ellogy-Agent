"""
WebSocket handlers for real-time agent communication
"""
import json
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Any

from ...utils.websocket_manager import connection_manager, session_manager
from ...utils.adapters import agent_adapter
from ...models.request import WebSocketMessage

router = APIRouter()


@router.websocket("/chat/stream")
async def websocket_chat_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time agent chat"""
    connection_id = await connection_manager.connect(websocket)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Handle different message types
            if message_data.get("type") == "chat_message":
                await handle_chat_message(connection_id, message_data, websocket)
            elif message_data.get("type") == "create_session":
                await handle_create_session(connection_id, message_data, websocket)
            elif message_data.get("type") == "join_session":
                await handle_join_session(connection_id, message_data, websocket)
                
    except WebSocketDisconnect:
        connection_manager.disconnect(connection_id)
    except Exception as e:
        await connection_manager.send_personal_message(
            {
                "type": "error",
                "data": {"error": str(e)},
                "timestamp": "2024-01-01T00:00:00"
            },
            connection_id
        )
        connection_manager.disconnect(connection_id)


async def handle_chat_message(connection_id: str, message_data: Dict[str, Any], websocket: WebSocket):
    """Handle incoming chat message"""
    try:
        user_message = message_data["data"]["message"]
        session_id = message_data["data"].get("session_id")
        images = message_data["data"].get("images")
        additional_args = message_data["data"].get("additional_args")
        
        if not session_id:
            # Create new session if not provided
            session_id = session_manager.create_session()
            connection_manager.associate_session(connection_id, session_id)
            
            # Notify client of new session
            await connection_manager.send_personal_message(
                {
                    "type": "session_status",
                    "data": {
                        "session_id": session_id,
                        "status": "created"
                    },
                    "timestamp": "2024-01-01T00:00:00"
                },
                connection_id
            )
        
        # Add user message to session
        session_manager.add_message(session_id, "user", user_message)
        
        # Get or create agent for session
        agent_id = await session_manager.get_or_create_agent(session_id)
        
        # Stream agent response
        async for response in agent_adapter.stream_agent_execution(
            agent_id=agent_id,
            task=user_message,
            images=images,
            additional_args=additional_args
        ):
            # Send response to session
            response["session_id"] = session_id
            await connection_manager.send_to_session(response, session_id)
            
            # If final answer, add to session messages
            if response["type"] == "final_answer":
                session_manager.add_message(session_id, "assistant", response["data"])
                
    except Exception as e:
        await connection_manager.send_personal_message(
            {
                "type": "error",
                "data": {"error": f"Chat error: {str(e)}"},
                "timestamp": "2024-01-01T00:00:00"
            },
            connection_id
        )


async def handle_create_session(connection_id: str, message_data: Dict[str, Any], websocket: WebSocket):
    """Handle session creation request"""
    try:
        agent_config = message_data["data"].get("agent_config", {})
        session_id = session_manager.create_session(agent_config)
        connection_manager.associate_session(connection_id, session_id)
        
        await connection_manager.send_personal_message(
            {
                "type": "session_status",
                "data": {
                    "session_id": session_id,
                    "status": "created",
                    "agent_config": agent_config
                },
                "timestamp": "2024-01-01T00:00:00"
            },
            connection_id
        )
        
    except Exception as e:
        await connection_manager.send_personal_message(
            {
                "type": "error",
                "data": {"error": f"Session creation error: {str(e)}"},
                "timestamp": "2024-01-01T00:00:00"
            },
            connection_id
        )


async def handle_join_session(connection_id: str, message_data: Dict[str, Any], websocket: WebSocket):
    """Handle join existing session request"""
    try:
        session_id = message_data["data"]["session_id"]
        session = session_manager.get_session(session_id)
        connection_manager.associate_session(connection_id, session_id)
        
        # Send session history to new connection
        await connection_manager.send_personal_message(
            {
                "type": "session_history",
                "data": {
                    "session_id": session_id,
                    "messages": session["messages"]
                },
                "timestamp": "2024-01-01T00:00:00"
            },
            connection_id
        )
        
    except Exception as e:
        await connection_manager.send_personal_message(
            {
                "type": "error",
                "data": {"error": f"Join session error: {str(e)}"},
                "timestamp": "2024-01-01T00:00:00"
            },
            connection_id
        )