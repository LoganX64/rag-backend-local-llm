# app/db/models.py

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from .sessions import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    picture = Column(String, nullable=True)
    sub = Column(String, unique=True, nullable=False)  # Google subject ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
