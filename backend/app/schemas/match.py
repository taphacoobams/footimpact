"""
Pydantic schemas for Match model.
"""
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime
from enum import Enum

from app.schemas.team import Team as TeamSchema


class MatchStatus(str, Enum):
    """Enum for match status"""
    SCHEDULED = "scheduled"
    LIVE = "live"
    FINISHED = "finished"
    CANCELLED = "cancelled"
    POSTPONED = "postponed"


class MatchBase(BaseModel):
    """Base schema for Match data."""
    home_team_id: int
    away_team_id: int
    matchday: int
    match_date: datetime
    is_knockout: bool = False
    venue: Optional[str] = None


class MatchCreate(MatchBase):
    """Schema for creating a new Match."""
    status: MatchStatus = MatchStatus.SCHEDULED
    home_score: Optional[int] = None
    away_score: Optional[int] = None


class MatchUpdate(BaseModel):
    """Schema for updating an existing Match."""
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: Optional[MatchStatus] = None
    match_date: Optional[datetime] = None
    venue: Optional[str] = None


class MatchInDB(MatchBase):
    """Schema for Match data as stored in the database."""
    id: int
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: MatchStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Match(MatchInDB):
    """Schema for Match data returned to clients."""
    pass


class MatchWithTeams(Match):
    """Schema for Match data with related teams."""
    home_team: TeamSchema
    away_team: TeamSchema

    class Config:
        from_attributes = True


class MatchSimulation(BaseModel):
    """Schema for simulating a match result."""
    match_id: int
    home_score: int
    away_score: int


# Pas besoin d'importer TeamInDB avec typing.Any
