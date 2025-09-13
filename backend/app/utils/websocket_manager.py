"""
WebSocket connection manager for real-time agent communication
"""
import json
import asyncio
from typing import Dict, List, Optional
from fastapi import WebSocket
import uuid
from datetime import datetime

from .adapters import agent_adapter


class ConnectionManager:
    """Manages WebSocket connections and broadcasting"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_sessions: Dict[str, str] = {}  # connection_id -> session_id
        self.session_connections: Dict[str, List[str]] = {}  # session_id -> [connection_ids]
    
    async def connect(self, websocket: WebSocket) -> str:
        """Accept WebSocket connection and return connection ID"""
        await websocket.accept()
        connection_id = str(uuid.uuid4())
        self.active_connections[connection_id] = websocket
        return connection_id
    
    def disconnect(self, connection_id: str):
        """Remove WebSocket connection"""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        # Clean up session mapping
        if connection_id in self.connection_sessions:
            session_id = self.connection_sessions[connection_id]
            del self.connection_sessions[connection_id]
            
            if session_id in self.session_connections:
                self.session_connections[session_id].remove(connection_id)
                if not self.session_connections[session_id]:
                    del self.session_connections[session_id]
    
    def associate_session(self, connection_id: str, session_id: str):
        """Associate connection with session"""
        self.connection_sessions[connection_id] = session_id
        if session_id not in self.session_connections:
            self.session_connections[session_id] = []
        self.session_connections[session_id].append(connection_id)
    
    async def send_personal_message(self, message: dict, connection_id: str):
        """Send message to specific connection"""
        if connection_id in self.active_connections:
            websocket = self.active_connections[connection_id]
            try:
                await websocket.send_text(json.dumps(message))
            except:
                # Connection is broken, remove it
                self.disconnect(connection_id)
    
    async def send_to_session(self, message: dict, session_id: str):
        """Send message to all connections in a session"""
        if session_id in self.session_connections:
            connection_ids = self.session_connections[session_id].copy()
            for connection_id in connection_ids:
                await self.send_personal_message(message, connection_id)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connections"""
        connection_ids = list(self.active_connections.keys())
        for connection_id in connection_ids:
            await self.send_personal_message(message, connection_id)


class SessionManager:
    """Manages chat sessions and agent instances"""
    
    def __init__(self):
        self.sessions: Dict[str, Dict] = {}
    
    def create_session(self, agent_config: Optional[Dict] = None) -> str:
        """Create new chat session"""
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "session_id": session_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "status": "active",
            "messages": [],
            "agent_id": None,
            "agent_config": agent_config or {}
        }
        return session_id
    
    async def get_or_create_agent(self, session_id: str) -> str:
        """Get or create agent for session"""
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
        
        session = self.sessions[session_id]
        
        if session["agent_id"] is None:
            # Create new agent instance
            agent_config = session["agent_config"]
            agent_id = await agent_adapter.create_agent_instance(agent_config)
            session["agent_id"] = agent_id
        
        return session["agent_id"]
    
    def add_message(self, session_id: str, role: str, content: str, metadata: Optional[Dict] = None):
        """Add message to session history"""
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        
        self.sessions[session_id]["messages"].append(message)
        self.sessions[session_id]["updated_at"] = datetime.utcnow()
    
    def get_session(self, session_id: str) -> Dict:
        """Get session information"""
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
        return self.sessions[session_id]
    
    def list_sessions(self) -> List[Dict]:
        """List all sessions"""
        return [
            {
                "session_id": session_id,
                "status": session["status"],
                "created_at": session["created_at"].isoformat(),
                "updated_at": session["updated_at"].isoformat(),
                "message_count": len(session["messages"]),
                "agent_config": session["agent_config"]
            }
            for session_id, session in self.sessions.items()
        ]
    
    def end_session(self, session_id: str):
        """End session and cleanup agent"""
        if session_id in self.sessions:
            session = self.sessions[session_id]
            if session["agent_id"]:
                agent_adapter.remove_agent(session["agent_id"])
            session["status"] = "completed"


# Global managers
connection_manager = ConnectionManager()
session_manager = SessionManager()