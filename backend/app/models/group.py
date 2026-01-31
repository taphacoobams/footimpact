"""
Group model for the FootImpact application.
"""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Group(Base):
    """
    Group model representing a competition group (e.g., "Group A" in World Cup).
    """
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    competition = Column(String, nullable=False)
    season = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    teams = relationship("Team", back_populates="group", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Group {self.name} ({self.competition} {self.season})>"
