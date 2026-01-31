"""
Team model for the FootImpact application.
"""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Team(Base):
    """
    Team model representing a football team in a competition group.
    """
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String(3), nullable=False)  # 3-letter code (e.g., "FRA" for France)
    country_code = Column(String(2), nullable=True)  # ISO 3166-1 alpha-2 code (e.g., "fr" for France)
    flag = Column(String, nullable=True)  # URL or path to flag image
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    competition = Column(String, nullable=False, default="CAN 2025")
    season = Column(String, nullable=False, default="2025")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    group = relationship("Group", back_populates="teams")
    home_matches = relationship("Match", foreign_keys="Match.home_team_id", back_populates="home_team")
    away_matches = relationship("Match", foreign_keys="Match.away_team_id", back_populates="away_team")
    standing = relationship("Standing", back_populates="team", uselist=False, cascade="all, delete-orphan")
    discipline_records = relationship("Discipline", back_populates="team", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Team {self.name} ({self.code})>"
