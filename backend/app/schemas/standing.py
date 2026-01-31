"""
Pydantic schemas for Standing model.
"""
from pydantic import BaseModel, Field, computed_field
from typing import Optional, Any
from datetime import datetime

from app.schemas.team import Team as TeamSchema


class StandingBase(BaseModel):
    """Base schema for Standing data."""
    team_id: int
    matches_played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0
    points: int = 0
    position: Optional[int] = None


class StandingCreate(StandingBase):
    """Schema for creating a new Standing."""
    pass


class StandingUpdate(BaseModel):
    """Schema for updating an existing Standing."""
    matches_played: Optional[int] = None
    wins: Optional[int] = None
    draws: Optional[int] = None
    losses: Optional[int] = None
    goals_for: Optional[int] = None
    goals_against: Optional[int] = None
    points: Optional[int] = None
    position: Optional[int] = None


class StandingInDB(StandingBase):
    """Schema for Standing data as stored in the database."""
    id: int
    created_at: datetime
    updated_at: datetime

    @computed_field
    def goal_difference(self) -> int:
        """Calculate goal difference."""
        return self.goals_for - self.goals_against

    class Config:
        from_attributes = True


class Standing(StandingInDB):
    """Schema for Standing data returned to clients."""
    pass


class StandingWithTeam(Standing):
    """Schema for Standing data with related team."""
    team: TeamSchema

    class Config:
        from_attributes = True
