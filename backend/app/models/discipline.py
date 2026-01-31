"""
Discipline model for the FootImpact application.
"""
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Discipline(Base):
    """
    Discipline model representing a team's disciplinary record.
    """
    __tablename__ = "discipline"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    player_name = Column(Integer, nullable=False)
    yellow_cards = Column(Integer, default=0, nullable=False)
    red_cards = Column(Integer, default=0, nullable=False)
    suspended_next_match = Column(Boolean, default=False, nullable=False)
    suspension_served = Column(Boolean, default=False, nullable=False)
    matchday = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    team = relationship("Team", back_populates="discipline_records")
    
    def __repr__(self):
        suspension_status = "SUSPENDED" if self.suspended_next_match else ""
        return f"<Discipline {self.player_name} ({self.team.code}): Y:{self.yellow_cards} R:{self.red_cards} {suspension_status}>"
