
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    UniqueConstraint
)

from app.database.database import Base


class GmailAccount(Base):
    __tablename__ = "gmail_accounts"

    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "email",
            name="uq_org_gmail_email"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    organization_id = Column(
        Integer,
        nullable=False,
        index=True
    )

    connected_by = Column(
        Integer,
        nullable=False
    )

    email = Column(
        String(255),
        nullable=False
    )

    encrypted_credentials = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        Integer,
        nullable=False
    )
