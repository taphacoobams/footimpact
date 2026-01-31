"""
Pydantic schemas for Rule model.
"""
from pydantic import BaseModel, Field, computed_field
from typing import Optional, List
from datetime import datetime


class RuleBase(BaseModel):
    """Base schema for Rule data."""
    competition: str
    season: str
    win_points: int = 3
    draw_points: int = 1
    loss_points: int = 0
    yellow_card_threshold: int = 2
    red_card_suspension: int = 1
    teams_to_advance: int = 2
    tiebreaker_rules: str = "points,goal_difference,goals_for,head_to_head"


class RuleCreate(RuleBase):
    """Schema for creating a new Rule."""
    pass


class RuleUpdate(BaseModel):
    """Schema for updating an existing Rule."""
    competition: Optional[str] = None
    season: Optional[str] = None
    win_points: Optional[int] = None
    draw_points: Optional[int] = None
    loss_points: Optional[int] = None
    yellow_card_threshold: Optional[int] = None
    red_card_suspension: Optional[int] = None
    teams_to_advance: Optional[int] = None
    tiebreaker_rules: Optional[str] = None


class RuleInDB(RuleBase):
    """Schema for Rule data as stored in the database."""
    id: int
    created_at: datetime
    updated_at: datetime

    @computed_field
    def tiebreaker_list(self) -> List[str]:
        """Get tiebreaker rules as a list."""
        return self.tiebreaker_rules.split(",")

    class Config:
        from_attributes = True


class Rule(RuleInDB):
    """Schema for Rule data returned to clients."""
    pass
