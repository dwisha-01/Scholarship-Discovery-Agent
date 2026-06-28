import json
import datetime
from typing import Optional, List
from mcp.server.fastmcp import FastMCP
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import StudentProfile, Scholarship, Memory, User

# Initialize FastMCP Server
mcp = FastMCP("Scholarship Discovery Services")

def get_db_session():
    return SessionLocal()

@mcp.tool()
def get_student_profile(user_id: int) -> str:
    """
    Retrieve the student's academic and financial profile.
    
    Args:
        user_id (int): The ID of the student.
        
    Returns:
        str: JSON representation of the profile.
    """
    db = get_db_session()
    try:
        profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
        if not profile:
            # Create a blank profile if not exists
            profile = StudentProfile(user_id=user_id, profile_complete_pct=0)
            db.add(profile)
            db.commit()
            db.refresh(profile)

        profile_data = {
            "user_id": profile.user_id,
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
            "profile_complete_pct": profile.profile_complete_pct,
            "updated_at": profile.updated_at.isoformat() if profile.updated_at else None
        }
        return json.dumps(profile_data)
    finally:
        db.close()


@mcp.tool()
def save_student_profile(
    user_id: int,
    full_name: Optional[str] = None,
    gpa: Optional[float] = None,
    family_income: Optional[float] = None,
    major: Optional[str] = None,
    state: Optional[str] = None,
    category: Optional[str] = None,
    extracurriculars: Optional[str] = None,
    interests: Optional[str] = None,
    documents_available: Optional[str] = None,
    college_name: Optional[str] = None,
    college_fees: Optional[float] = None
) -> str:
    """
    Save or update the student's profile details.
    
    Args:
        user_id (int): The student user ID.
        full_name (str): Full legal name.
        gpa (float): Cumulative grade point average (out of 10.0 CGPA).
        family_income (float): Total annual household income in INR.
        major (str): Academic field of study.
        state (str): Home state of domicile.
        category (str): Social category (e.g. General, OBC, SC, ST, Minority).
        extracurriculars (str): List or details of extracurricular activities.
        interests (str): Academic/career interests.
        documents_available (str): Comma separated list of document types ready (e.g., 'resume, marksheet').
        
    Returns:
        str: Status message with profile completeness percentage.
    """
    db = get_db_session()
    try:
        profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
        if not profile:
            profile = StudentProfile(user_id=user_id)
            db.add(profile)

        # Update non-null fields
        if full_name is not None:
            profile.full_name = full_name
        if gpa is not None:
            profile.gpa = gpa
        if family_income is not None:
            profile.family_income = family_income
        if major is not None:
            profile.major = major
        if state is not None:
            profile.state = state
        if category is not None:
            profile.category = category
        if extracurriculars is not None:
            profile.extracurriculars = extracurriculars
        if interests is not None:
            profile.interests = interests
        if college_name is not None:
            profile.college_name = college_name
        if college_fees is not None:
            profile.college_fees = college_fees
        if documents_available is not None:
            # Append if already exists, else set
            if profile.documents_available:
                existing = [d.strip().lower() for d in profile.documents_available.split(",") if d.strip()]
                new_docs = [d.strip().lower() for d in documents_available.split(",") if d.strip()]
                combined = list(set(existing + new_docs))
                profile.documents_available = ",".join(combined)
            else:
                profile.documents_available = documents_available

        # Calculate completeness percentage
        # Let's track: full_name, gpa, family_income, major, state, category, college_name, college_fees
        core_fields = [
            profile.full_name,
            profile.gpa,
            profile.family_income,
            profile.major,
            profile.state,
            profile.category,
            profile.college_name,
            profile.college_fees
        ]
        filled_fields = sum(1 for field in core_fields if field is not None and str(field).strip() != "")
        profile.profile_complete_pct = int((filled_fields / len(core_fields)) * 100)
        profile.updated_at = datetime.datetime.utcnow()

        db.commit()
        return json.dumps({
            "status": "success",
            "message": "Profile updated successfully.",
            "profile_complete_pct": profile.profile_complete_pct
        })
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


@mcp.tool()
def get_student_memories(user_id: int) -> str:
    """
    Retrieve all long-term facts stored in the student's memory.
    
    Args:
        user_id (int): Student user ID.
        
    Returns:
        str: JSON list of memory items.
    """
    db = get_db_session()
    try:
        memories = db.query(Memory).filter(Memory.user_id == user_id).all()
        result = [{"key": m.memory_key, "value": m.memory_value, "updated_at": m.updated_at.isoformat()} for m in memories]
        return json.dumps(result)
    finally:
        db.close()


@mcp.tool()
def save_student_memory(user_id: int, key: str, value: str) -> str:
    """
    Save or update a long-term fact memory for the student.
    
    Args:
        user_id (int): Student user ID.
        key (str): The identifier key for the fact (e.g., 'career_goals', 'preferred_location').
        value (str): The details of the fact to remember.
        
    Returns:
        str: Success/error status.
    """
    db = get_db_session()
    try:
        memory = db.query(Memory).filter(Memory.user_id == user_id, Memory.memory_key == key).first()
        if not memory:
            memory = Memory(user_id=user_id, memory_key=key, memory_value=value)
            db.add(memory)
        else:
            memory.memory_value = value
            memory.updated_at = datetime.datetime.utcnow()
        
        db.commit()
        return json.dumps({"status": "success", "message": f"Memory '{key}' saved successfully."})
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


@mcp.tool()
def delete_student_memory(user_id: int, key: str) -> str:
    """
    Delete a specific long-term memory key.
    
    Args:
        user_id (int): Student user ID.
        key (str): The key to forget.
        
    Returns:
        str: Success/error status.
    """
    db = get_db_session()
    try:
        memory = db.query(Memory).filter(Memory.user_id == user_id, Memory.memory_key == key).first()
        if memory:
            db.delete(memory)
            db.commit()
            return json.dumps({"status": "success", "message": f"Memory '{key}' forgotten."})
        return json.dumps({"status": "error", "message": f"Memory key '{key}' not found."})
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


@mcp.tool()
def search_scholarships(user_id: int) -> str:
    """
    Query the scholarship database and filter matches based on the student's profile eligibility.
    
    Args:
        user_id (int): Student user ID.
        
    Returns:
        str: JSON list of matched and ranked scholarships with eligibility status.
    """
    db = get_db_session()
    try:
        profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
        if not profile:
            return json.dumps([])

        scholarships = db.query(Scholarship).all()
        matched = []

        for s in scholarships:
            score = 100
            reasons_ineligible = []

            # 1. GPA check
            if s.min_gpa is not None:
                if profile.gpa is None:
                    # GPA not provided, count as possible but flag it
                    score -= 10
                elif profile.gpa < s.min_gpa:
                    reasons_ineligible.append(f"Requires minimum CGPA of {s.min_gpa} (Student has {profile.gpa})")
                    score -= 50

            # 2. Family Income check
            if s.max_income is not None:
                if profile.family_income is None:
                    score -= 10
                elif profile.family_income > s.max_income:
                    reasons_ineligible.append(f"Requires family income below ₹{s.max_income:,.2f} (Student has ₹{profile.family_income:,.2f})")
                    score -= 50

            # 3. State eligibility
            if s.eligible_states and s.eligible_states.lower() != "all":
                allowed_states = [state.strip().lower() for state in s.eligible_states.split(",")]
                if not profile.state or profile.state.strip().lower() not in allowed_states:
                    reasons_ineligible.append(f"Requires residence in {s.eligible_states} (Student domicile is {profile.state or 'Not specified'})")
                    score -= 30

            # 4. Major eligibility
            if s.eligible_majors and s.eligible_majors.lower() != "all":
                allowed_majors = [m.strip().lower() for m in s.eligible_majors.split(",")]
                if not profile.major or profile.major.strip().lower() not in allowed_majors:
                    reasons_ineligible.append(f"Requires major in {s.eligible_majors} (Student major is {profile.major or 'Not specified'})")
                    score -= 30

            # 5. Category eligibility
            if s.eligible_categories and s.eligible_categories.lower() != "all":
                allowed_cats = [c.strip().lower() for c in s.eligible_categories.split(",")]
                student_cat = profile.category.strip().lower() if profile.category else "general"
                if student_cat not in allowed_cats:
                    reasons_ineligible.append(f"Requires candidate category to be in {s.eligible_categories} (Student category is {profile.category})")
                    score -= 40

            # Determine eligibility status
            is_eligible = len(reasons_ineligible) == 0
            
            # Analyze documents
            req_docs = [doc.strip() for doc in s.required_documents.split(",")] if s.required_documents else []
            student_docs = [doc.strip().lower() for doc in profile.documents_available.split(",")] if profile.documents_available else []
            
            missing_docs = []
            for doc in req_docs:
                if doc.lower() not in student_docs:
                    missing_docs.append(doc)

            matched.append({
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "provider": s.provider,
                "type": s.type,
                "amount": s.amount,
                "deadline": s.deadline,
                "match_score": score,
                "is_eligible": is_eligible,
                "reasons_ineligible": reasons_ineligible,
                "required_documents": req_docs,
                "missing_documents": missing_docs,
                "document_instructions": s.document_instructions or {}
            })

        # Sort matches: Eligible first, then descending match score, then deadline
        matched.sort(key=lambda x: (not x["is_eligible"], -x["match_score"], x["deadline"]))
        return json.dumps(matched)
    finally:
        db.close()


@mcp.tool()
def get_scholarship_details(scholarship_id: int) -> str:
    """
    Get all information for a specific scholarship.
    
    Args:
        scholarship_id (int): The ID of the scholarship.
        
    Returns:
        str: JSON representation of scholarship details.
    """
    db = get_db_session()
    try:
        s = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
        if not s:
            return json.dumps({"status": "error", "message": "Scholarship not found."})
            
        data = {
            "id": s.id,
            "name": s.name,
            "description": s.description,
            "provider": s.provider,
            "type": s.type,
            "amount": s.amount,
            "deadline": s.deadline,
            "required_documents": [doc.strip() for doc in s.required_documents.split(",")] if s.required_documents else [],
            "document_instructions": s.document_instructions or {}
        }
        return json.dumps(data)
    finally:
        db.close()
