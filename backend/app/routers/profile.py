import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User, StudentProfile, Memory
from app.utils.security import get_current_user
from app.mcp.mcp_server import save_student_profile as mcp_save_profile, search_scholarships as mcp_search_scholarships

router = APIRouter(prefix="/api/profile", tags=["profile"])

class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    gpa: Optional[float] = None
    family_income: Optional[float] = None
    major: Optional[str] = None
    state: Optional[str] = None
    category: Optional[str] = None
    extracurriculars: Optional[str] = None
    interests: Optional[str] = None
    documents_available: Optional[str] = None
    college_name: Optional[str] = None
    college_fees: Optional[float] = None

@router.get("")
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id, profile_complete_pct=0)
        db.add(profile)
        db.commit()
        db.refresh(profile)
        
    return {
        "full_name": profile.full_name,
        "gpa": profile.gpa,
        "family_income": profile.family_income,
        "major": profile.major,
        "state": profile.state,
        "category": profile.category,
        "extracurriculars": profile.extracurriculars,
        "interests": profile.interests,
        "documents_available": profile.documents_available,
        "college_name": profile.college_name,
        "college_fees": profile.college_fees,
        "profile_complete_pct": profile.profile_complete_pct
    }

@router.put("")
def update_profile(
    profile_in: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Route through our MCP tool for profile saving logic
    result_str = mcp_save_profile(
        user_id=current_user.id,
        full_name=profile_in.full_name,
        gpa=profile_in.gpa,
        family_income=profile_in.family_income,
        major=profile_in.major,
        state=profile_in.state,
        category=profile_in.category,
        extracurriculars=profile_in.extracurriculars,
        interests=profile_in.interests,
        documents_available=profile_in.documents_available,
        college_name=profile_in.college_name,
        college_fees=profile_in.college_fees
    )
    result = json.loads(result_str)
    if result.get("status") == "error":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result.get("message")
        )
    return result

@router.get("/memories")
def get_memories(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    memories = db.query(Memory).filter(Memory.user_id == current_user.id).all()
    return [{"key": m.memory_key, "value": m.memory_value} for m in memories]

@router.delete("/memories/{key}")
def delete_memory(
    key: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    memory = db.query(Memory).filter(Memory.user_id == current_user.id, Memory.memory_key == key).first()
    if not memory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Memory not found"
        )
    db.delete(memory)
    db.commit()
    return {"status": "success", "message": f"Memory '{key}' deleted"}

@router.get("/scholarships")
def get_matched_scholarships(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result_str = mcp_search_scholarships(user_id=current_user.id)
    return json.loads(result_str)
