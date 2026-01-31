"""
Rule model for the FootImpact application.
"""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Rule(Base):
    """
    Rule model representing competition rules.
    """
    __tablename__ = "rules"

    id = Column(Integer, primary_key=True, index=True)
    competition = Column(String, nullable=False)
    season = Column(String, nullable=False)
    win_points = Column(Integer, default=3, nullable=False)
    draw_points = Column(Integer, default=1, nullable=False)
    loss_points = Column(Integer, default=0, nullable=False)
    yellow_card_threshold = Column(Integer, default=2, nullable=False)
    red_card_suspension = Column(Integer, default=1, nullable=False)
    teams_to_advance = Column(Integer, default=2, nullable=False)
    tiebreaker_rules = Column(String, nullable=False, default="points,goal_difference,goals_for,head_to_head")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Rule {self.competition} {self.season}: W:{self.win_points} D:{self.draw_points} L:{self.loss_points}>"
    
    @property
    def tiebreaker_list(self):
        """Get tiebreaker rules as a list."""
        return self.tiebreaker_rules.split(",")
