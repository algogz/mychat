from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

from app.database import get_db, ChatSession, ChatMessage

router = APIRouter()

# Pydantic models
class ChatMessageCreate(BaseModel):
    content: str
    role: str = "user"

class ChatMessageResponse(BaseModel):
    id: int
    content: str
    role: str
    timestamp: datetime

class ChatSessionResponse(BaseModel):
    id: int
    session_id: str
    title: str
    created_at: datetime
    updated_at: datetime

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    message: str
    session_id: str
    messages: List[ChatMessageResponse]

@router.post("/send", response_model=ChatResponse)
async def send_message(request: ChatRequest, db: Session = Depends(get_db)):
    """Send a message and get AI response"""
    
    # Create or get session
    if request.session_id:
        session = db.query(ChatSession).filter(ChatSession.session_id == request.session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        session_id = str(uuid.uuid4())
        session = ChatSession(session_id=session_id, title=request.message[:50] + "..." if len(request.message) > 50 else request.message)
        db.add(session)
        db.commit()
        db.refresh(session)
    
    # Save user message
    user_message = ChatMessage(
        session_id=session.session_id,
        role="user",
        content=request.message
    )
    db.add(user_message)
    
    # Generate AI response (mock for now)
    ai_response_content = f"I received your message: '{request.message}'. This is a mock response from the AI assistant."
    
    ai_message = ChatMessage(
        session_id=session.session_id,
        role="assistant",
        content=ai_response_content
    )
    db.add(ai_message)
    
    # Update session timestamp
    session.updated_at = datetime.utcnow()
    db.commit()
    
    # Get all messages for this session
    messages = db.query(ChatMessage).filter(ChatMessage.session_id == session.session_id).order_by(ChatMessage.timestamp).all()
    
    return ChatResponse(
        message=ai_response_content,
        session_id=session.session_id,
        messages=[ChatMessageResponse(
            id=msg.id,
            content=msg.content,
            role=msg.role,
            timestamp=msg.timestamp
        ) for msg in messages]
    )

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_sessions(db: Session = Depends(get_db)):
    """Get all chat sessions"""
    sessions = db.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()
    return sessions

@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_session_messages(session_id: str, db: Session = Depends(get_db)):
    """Get messages for a specific session"""
    messages = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.timestamp).all()
    return messages

@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str, db: Session = Depends(get_db)):
    """Delete a chat session and all its messages"""
    # Delete messages first
    db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
    
    # Delete session
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db.delete(session)
    db.commit()
    
    return {"message": "Session deleted successfully"}
