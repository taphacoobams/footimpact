"""
Pydantic schemas for Group model.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime


class GroupBase(BaseModel):
    """Base schema for Group data."""
    name: str
    competition: str
    season: str


class GroupCreate(GroupBase):
    """Schema for creating a new Group."""
    pass


class GroupUpdate(BaseModel):
    """Schema for updating an existing Group."""
    name: Optional[str] = None
    competition: Optional[str] = None
    season: Optional[str] = None


class GroupInDB(GroupBase):
    """Schema for Group data as stored in the database."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Group(GroupInDB):
    """Schema for Group data returned to clients."""
    pass


class GroupWithTeams(Group):
    """Schema for Group data with related teams."""
    teams: List[Any] = []

    class Config:
        from_attributes = True
