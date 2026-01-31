"""
Standing model for the FootImpact application.
"""
from sqlalchemy import Column, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Standing(Base):
    """
    Standing model representing a team's position in a group.
    """
    __tablename__ = "standings"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), unique=True, nullable=False)
    matches_played = Column(Integer, default=0, nullable=False)
    wins = Column(Integer, default=0, nullable=False)
    draws = Column(Integer, default=0, nullable=False)
    losses = Column(Integer, default=0, nullable=False)
    goals_for = Column(Integer, default=0, nullable=False)
    goals_against = Column(Integer, default=0, nullable=False)
    points = Column(Integer, default=0, nullable=False)
    position = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    team = relationship("Team", back_populates="standing")
    
    def __repr__(self):
        return f"<Standing {self.team.name}: P{self.points} ({self.wins}-{self.draws}-{self.losses})>"
    
    @property
    def goal_difference(self):
        """Calculate goal difference."""
        return self.goals_for - self.goals_against
    
    @property
    def matches_total(self):
        """Calculate total matches (played + remaining)."""
        # This is a simplification; in a real app, you'd calculate based on group size
        return self.matches_played
