organization.py
from sqlalchemy import Column, Integer, String
from app.database.database import Base

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    created_at = Column(Integer, nullable=False)


membership.py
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
