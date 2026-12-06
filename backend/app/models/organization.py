from sqlalchemy import Column, Integer, String
from app.database.database import Base

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    created_at = Column(Integer, nullable=False)
