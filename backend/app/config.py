import os
from dotenv import load_dotenv

# Load local environment variables if available
load_dotenv()

class Config:
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./college_agent.db")
    JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-key-for-auth-change-in-production")
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRATION_MINUTES = 60 * 24  # 1 day

    # LLM API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

    # Selected Model Configuration
    # Fallback order: Gemini -> OpenAI
    @classmethod
    def get_llm_provider(cls):
        if cls.GEMINI_API_KEY:
            return "gemini"
        elif cls.OPENAI_API_KEY:
            return "openai"
        return "mock"  # for offline testing / development without keys

settings = Config()
