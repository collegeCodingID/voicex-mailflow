
from pathlib import Path
from dotenv import load_dotenv

from app.models.organization import Organization
from app.models.membership import Membership

from app.routes.organization import router as organization_router
from app.routes.invitation import router as invitation_router

# Load backend/.env
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.database import Base, engine
from app.models.user import User
from app.routes.auth import router as auth_router

# Create missing database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="VoiceX MailFlow API",
    description="Enterprise AI Email Automation Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth_router)
app.include_router(organization_router)
app.include_router(invitation_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to VoiceX MailFlow API",
        "status": "running"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "VoiceX MailFlow",
        "database": "SQLite3",
        "ai": "Qwen integration pending"
    }
