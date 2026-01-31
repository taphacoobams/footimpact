"""
Pydantic schemas for Team model.
"""
from pydantic import BaseModel, Field, computed_field
from typing import Optional
from datetime import datetime


class TeamBase(BaseModel):
    """Base schema for Team data."""
    name: str
    code: str = Field(..., min_length=2, max_length=3)
    country_code: Optional[str] = Field(None, min_length=2, max_length=2, description="ISO 3166-1 alpha-2 code")
    flag: Optional[str] = None
    group_id: int
    competition: str = "CAN 2025"
    season: str = "2025"
    
    @computed_field
    def flag_url(self) -> str:
        """Generate flag URL using FlagCDN based on country_code"""
        if self.country_code:
            return f"https://flagcdn.com/w80/{self.country_code.lower()}.png"
        return "https://flagcdn.com/w80/xx.png"  # Fallback flag


class TeamCreate(TeamBase):
    """Schema for creating a new Team."""
    pass


class TeamUpdate(BaseModel):
    """Schema for updating an existing Team."""
    name: Optional[str] = None
    code: Optional[str] = Field(None, min_length=2, max_length=3)
    country_code: Optional[str] = Field(None, min_length=2, max_length=2)
    flag: Optional[str] = None
    group_id: Optional[int] = None
    competition: Optional[str] = None
    season: Optional[str] = None


class TeamInDB(TeamBase):
    """Schema for Team data as stored in the database."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True


class Team(TeamInDB):
    """Schema for Team data returned to clients."""
    pass


# Pas d'importation circulaire ici
