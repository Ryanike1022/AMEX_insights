"""
routers/chat.py — Chat / Agent endpoints

Endpoints:
  POST /api/chat/message    → Send a message to the agent
"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/chat", tags=["Chat"])


# ═══════════════════════════════════════════════════════════════════════════════
# Request / Response models
# ═══════════════════════════════════════════════════════════════════════════════

class ChatMessage(BaseModel):
    """User message to the agent"""
    text: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Agent response"""
    session_id: str
    response: str
    data: Optional[dict] = None


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/chat/message
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/message", response_model=ChatResponse)
def send_chat_message(message: ChatMessage):
    """
    Send a message to the agent and receive a response.
    
    The agent uses tools to query the data and generate insights.
    """
    try:
        # TODO: Implement agent call
        # from backend.agent.agent import run_agent
        # response = run_agent(message.text, session_id=message.session_id)
        
        # Placeholder response
        return ChatResponse(
            session_id=message.session_id or "default",
            response="Agent is not yet implemented.",
            data=None,
        )
    except Exception as e:
        log.error("Chat error: %s", e)
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")
