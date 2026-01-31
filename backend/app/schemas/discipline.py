"""
Pydantic schemas for Discipline model.
"""
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class DisciplineBase(BaseModel):
    """Base schema for Discipline data."""
    team_id: int
    player_name: str
    yellow_cards: int = 0
    red_cards: int = 0
    suspended_next_match: bool = False
    suspension_served: bool = False
    matchday: int


class DisciplineCreate(DisciplineBase):
    """Schema for creating a new Discipline record."""
    pass


class DisciplineUpdate(BaseModel):
    """Schema for updating an existing Discipline record."""
    yellow_cards: Optional[int] = None
    red_cards: Optional[int] = None
    suspended_next_match: Optional[bool] = None
    suspension_served: Optional[bool] = None


class DisciplineInDB(DisciplineBase):
    """Schema for Discipline data as stored in the database."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Discipline(DisciplineInDB):
    """Schema for Discipline data returned to clients."""
    pass


class DisciplineWithTeam(Discipline):
    """Schema for Discipline data with related team."""
    team: Any

    class Config:
        from_attributes = True
