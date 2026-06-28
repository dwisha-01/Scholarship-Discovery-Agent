import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User, ChatSession, ChatMessage
from app.utils.security import get_current_user
from app.agents.orchestrator import orchestrator

router = APIRouter(prefix="/api/chat", tags=["chat"])

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    force_agent: Optional[str] = None  # UI button to manually switch agent state

class ChatMessageOut(BaseModel):
    sender: str
    message: str
    created_at: str

class ChatResponse(BaseModel):
    session_id: str
    response: str
    active_agent: str
    sender: str

class ChatSessionOut(BaseModel):
    id: str
    active_agent: str
    created_at: str

@router.post("", response_model=ChatResponse)
def post_chat_message(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Determine session_id
    session_id = payload.session_id
    if not session_id or session_id.strip() == "":
        session_id = str(uuid.uuid4())

    # 2. Process message using the Orchestrator
    try:
        response_text = orchestrator.process_message(
            db=db,
            session_id=session_id,
            user_id=current_user.id,
            user_message=payload.message,
            force_agent=payload.force_agent
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent Error: {str(e)}"
        )

    # 3. Retrieve updated session state and the actual message sender
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    
    last_msg = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id, ChatMessage.sender != "user")
        .order_by(ChatMessage.created_at.desc())
        .first()
    )
    sender = last_msg.sender if last_msg else (session.active_agent if session else "profile_collector")
    
    return {
        "session_id": session_id,
        "response": response_text,
        "active_agent": session.active_agent if session else "profile_collector",
        "sender": sender
    }

@router.get("/sessions", response_model=List[ChatSessionOut])
def get_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.created_at.desc())
        .all()
    )
    return [
        {
            "id": s.id,
            "active_agent": s.active_agent,
            "created_at": s.created_at.isoformat()
        }
        for s in sessions
    ]

@router.get("/history/{session_id}")
def get_session_history(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Authenticate that this session belongs to the current user
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id).first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found or access denied"
        )
    
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    
    return [
        {
            "sender": msg.sender,
            "message": msg.message,
            "created_at": msg.created_at.isoformat()
        }
        for msg in messages
    ]
