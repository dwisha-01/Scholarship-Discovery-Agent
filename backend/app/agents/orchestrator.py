import logging
from sqlalchemy.orm import Session
from app.db.models import ChatSession, ChatMessage, StudentProfile
from app.agents.collector import ProfileCollectorAgent
from app.agents.finder import ScholarshipFinderAgent
from app.agents.advisor import AdvisorAgent

logger = logging.getLogger(__name__)

class A2AOrchestrator:
    def __init__(self):
        # Instantiate agents
        self.agents = {
            "profile_collector": ProfileCollectorAgent(),
            "scholarship_finder": ScholarshipFinderAgent(),
            "advisor": AdvisorAgent()
        }

    def process_message(self, db: Session, session_id: str, user_id: int, user_message: str, force_agent: str = None) -> str:
        """
        Process user message in a session. Loads history, runs active agent, updates agent state.
        """
        # 1. Fetch or create chat session
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            session = ChatSession(id=session_id, user_id=user_id, active_agent="profile_collector")
            db.add(session)
            db.commit()
            db.refresh(session)

        # Apply manual agent override if requested by frontend
        if force_agent and force_agent in self.agents:
            if session.active_agent != force_agent:
                logger.info(f"Overriding active agent for session {session_id} to '{force_agent}'")
                session.active_agent = force_agent
                db.commit()

        # 2. Save user message to database
        user_msg_db = ChatMessage(session_id=session.id, sender="user", message=user_message)
        db.add(user_msg_db)
        db.commit()

        # 3. Retrieve sliding window of conversation history (last 12 messages to prevent context blowup)
        history_msgs = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.asc())
            .all()
        )
        
        # Format history for the agent
        formatted_history = []
        for msg in history_msgs[-12:]:  # Limit history size
            formatted_history.append({
                "sender": msg.sender,
                "message": msg.message
            })

        # 4. Get active agent and execute
        active_agent_name = session.active_agent
        agent = self.agents[active_agent_name]
        
        logger.info(f"Executing active agent '{active_agent_name}' for session {session_id}")
        response_text = agent.execute(user_id=user_id, messages=formatted_history)

        # 5. Save agent response to database
        agent_msg_db = ChatMessage(session_id=session.id, sender=active_agent_name, message=response_text)
        db.add(agent_msg_db)
        db.commit()

        # 6. Check for automatic Agent-to-Agent (A2A) transitions
        self._evaluate_state_transitions(db, session, user_id, user_message, response_text)

        return response_text

    def _evaluate_state_transitions(self, db: Session, session: ChatSession, user_id: int, user_message: str, agent_response: str):
        """
        Evaluate and trigger transitions between agents.
        """
        current_agent = session.active_agent
        profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
        
        if current_agent == "profile_collector":
            # Transition to Scholarship Finder if profile is complete (pct >= 100) or if user explicitly asks
            is_complete = profile and profile.profile_complete_pct >= 100
            user_wants_search = any(x in user_message.lower() for x in ["search", "find scholarship", "find scholarships", "show scholarships"])
            
            if is_complete or user_wants_search:
                logger.info(f"Transitioning from profile_collector to scholarship_finder for user {user_id}")
                session.active_agent = "scholarship_finder"
                db.commit()
                
        elif current_agent == "scholarship_finder":
            # Transition to Advisor if user wants document details, help, or advice
            user_wants_advice = any(x in user_message.lower() for x in ["advise", "advisor", "document", "papers", "transcript", "income certificate", "recommendation", "how to apply", "deadline"])
            agent_suggested_advisor = "advisor" in agent_response.lower()
            
            if user_wants_advice or agent_suggested_advisor:
                logger.info(f"Transitioning from scholarship_finder to advisor for user {user_id}")
                session.active_agent = "advisor"
                db.commit()
                
        elif current_agent == "advisor":
            # Transition back to collector if user is updating profile information
            user_updating_profile = any(x in user_message.lower() for x in ["change my gpa", "update income", "gpa is actually", "my major is now"])
            if user_updating_profile:
                logger.info(f"Transitioning from advisor back to profile_collector for user {user_id}")
                session.active_agent = "profile_collector"
                db.commit()

orchestrator = A2AOrchestrator()
