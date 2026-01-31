"""
API endpoints for qualification analysis.
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Team, Group
from app.services.qualification_service import QualificationService

router = APIRouter()


@router.get("/group/{group_id}", response_model=List[Dict[str, Any]])
def get_group_qualification_status(group_id: int, db: Session = Depends(get_db)):
    """
    Get qualification status for all teams in a group.
    
    Args:
        group_id: ID of the group
        db: Database session
        
    Returns:
        List of qualification statuses for teams in the group
        
    Raises:
        HTTPException: If group not found
    """
    # Check if group exists
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group with ID {group_id} not found"
        )
    
    # Get qualification status
    qualification_status = QualificationService.get_qualification_status(db, group_id)
    return qualification_status


@router.get("/team/{team_id}", response_model=Dict[str, Any])
def get_team_qualification_scenarios(team_id: int, db: Session = Depends(get_db)):
    """
    Get qualification scenarios for a specific team.
    
    Args:
        team_id: ID of the team
        db: Database session
        
    Returns:
        Qualification scenarios for the team
        
    Raises:
        HTTPException: If team not found
    """
    # Check if team exists
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found"
        )
    
    # Get qualification scenarios
    try:
        qualification_scenarios = QualificationService.get_qualification_scenarios(db, team_id)
        return qualification_scenarios
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
