
from sqlalchemy import (
    Column, Integer, String, ForeignKey
)
from app.database.database import Base


class Invitation(Base):
    __tablename__ = "invitations"

    id = Column(Integer, primary_key=True)

    organization_id = Column(
        Integer,
        ForeignKey("organizations.id"),
        nullable=False
    )

    invited_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    email = Column(String(255), nullable=False)

    role = Column(String(20), nullable=False)

    token_hash = Column(
        String(64),
        unique=True,
        nullable=False
    )

    expires_at = Column(Integer, nullable=False)

    accepted_at = Column(Integer, nullable=True)
