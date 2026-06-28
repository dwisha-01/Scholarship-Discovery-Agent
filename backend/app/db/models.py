import datetime
import uuid
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from app.db.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    profile = relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    memories = relationship("Memory", back_populates="user", cascade="all, delete-orphan")
    chat_sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Profile information
    full_name = Column(String, nullable=True)
    gpa = Column(Float, nullable=True)
    family_income = Column(Float, nullable=True)
    major = Column(String, nullable=True)
    state = Column(String, nullable=True)
    category = Column(String, nullable=True, default="General")  # General, OBC, SC, ST, Minority, etc.
    extracurriculars = Column(Text, nullable=True)  # Comma separated or descriptive
    interests = Column(Text, nullable=True)
    documents_available = Column(Text, nullable=True)  # Comma-separated list of files user has: "transcript, income_certificate"
    college_name = Column(String, nullable=True)
    college_fees = Column(Float, nullable=True)
    profile_complete_pct = Column(Integer, default=0)
    
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="profile")


class Scholarship(Base):
    __tablename__ = "scholarships"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    provider = Column(String, nullable=False)  # e.g., "Ministry of Education", "Google", "Tata Foundation"
    type = Column(String, nullable=False)  # "Government" or "Private"
    amount = Column(String, nullable=False)  # e.g., "$10,000 per year", "Full tuition waiver"
    deadline = Column(String, nullable=False)  # e.g., "2026-09-30" or "September 30, 2026"
    
    # Eligibility filters
    min_gpa = Column(Float, nullable=True)
    max_income = Column(Float, nullable=True)
    eligible_states = Column(String, nullable=True)  # Comma-separated or "All"
    eligible_majors = Column(String, nullable=True)  # Comma-separated or "All"
    eligible_categories = Column(String, nullable=True)  # Comma-separated or "All" (General, OBC, SC, ST, Minority)
    
    # Documentation & Advisor requirements
    required_documents = Column(Text, nullable=True)  # Comma-separated list of document types
    document_instructions = Column(JSON, nullable=True)  # Key-value JSON: {"Income Certificate": "Must be signed by local revenue officer..."}

    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Memory(Base):
    __tablename__ = "memories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    memory_key = Column(String, nullable=False, index=True)
    memory_value = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="memories")


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    active_agent = Column(String, default="profile_collector")  # "profile_collector", "scholarship_finder", "advisor"
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("chat_sessions.id"), nullable=False)
    sender = Column(String, nullable=False)  # "user", "profile_collector", "scholarship_finder", "advisor"
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    session = relationship("ChatSession", back_populates="messages")
