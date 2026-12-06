from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from app.database.database import Base

class Membership(Base):
    __tablename__ = "memberships"

    __table_args__ = (
        UniqueConstraint("user_id", "organization_id"),
    )

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    role = Column(String(20), nullable=False)
