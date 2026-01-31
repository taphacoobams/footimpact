"""
Match model for the FootImpact application.
"""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class MatchStatus(str, enum.Enum):
    """Enum for match status"""
    SCHEDULED = "scheduled"
    LIVE = "live"
    FINISHED = "finished"
    CANCELLED = "cancelled"
    POSTPONED = "postponed"


class Match(Base):
    """
    Match model representing a football match between two teams.
    """
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    home_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    away_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    home_score = Column(Integer, nullable=True)
    away_score = Column(Integer, nullable=True)
    matchday = Column(Integer, nullable=False)
    status = Column(Enum(MatchStatus), default=MatchStatus.SCHEDULED, nullable=False)
    match_date = Column(DateTime, nullable=False)
    is_knockout = Column(Boolean, default=False, nullable=False)
    venue = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    home_team = relationship("Team", foreign_keys=[home_team_id], back_populates="home_matches")
    away_team = relationship("Team", foreign_keys=[away_team_id], back_populates="away_matches")
    
    def __repr__(self):
        score_str = f"{self.home_score}-{self.away_score}" if self.home_score is not None else "vs"
        return f"<Match {self.home_team.code} {score_str} {self.away_team.code} ({self.status.value})>"
    
    @property
    def is_draw(self):
        """Check if the match is a draw."""
        return (self.home_score is not None and 
                self.away_score is not None and 
                self.home_score == self.away_score)
    
    @property
    def winner_id(self):
        """Get the ID of the winning team, or None if draw or not played."""
        if self.status != MatchStatus.FINISHED:
            return None
        if self.is_draw:
            return None
        return self.home_team_id if self.home_score > self.away_score else self.away_team_id
    
    @property
    def loser_id(self):
        """Get the ID of the losing team, or None if draw or not played."""
        if self.status != MatchStatus.FINISHED:
            return None
        if self.is_draw:
            return None
        return self.away_team_id if self.home_score > self.away_score else self.home_team_id
