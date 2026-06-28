import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import engine, Base
from app.routers import auth, profile, chat

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database tables
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database schemas initialized.")
    # Auto-seed scholarships on startup
    from app.db.seed import seed_database
    seed_database()
    logger.info("Database seeded successfully on startup.")
except Exception as e:
    logger.error(f"Error initializing database schemas during startup: {e}")

app = FastAPI(
    title="College Fee and Scholarship Discovery Agent API",
    description="A multi-agent AI system (Profile Collector, Scholarship Finder, Advisor) with A2A and MCP protocol components.",
    version="1.0.0"
)

# Enable CORS for frontend clients
# Usually local react dev runs on http://localhost:5173
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all. Change in production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(chat.router)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "College Fee & Scholarship Discovery Agent Backend API is active.",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
