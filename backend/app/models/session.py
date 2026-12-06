from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.database import Base

class UserSession(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_hash = Column(String(64), unique=True, nullable=False)
    expires_at = Column(Integer, nullable=False)
