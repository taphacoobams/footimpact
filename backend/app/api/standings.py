"""
API endpoints for managing standings.
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse

from app.database import get_db
from app.models import Standing, Team, Group
from app.schemas import Standing as StandingSchema, StandingWithTeam
from app.services.standing_service import StandingService
from app.utils.serialization import serialize_standings, serialize_standing

router = APIRouter()


@router.get("/")
def get_standings(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """
    Get all standings.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
        
    Returns:
        List of standings with team information
    """
    standings = db.query(Standing).offset(skip).limit(limit).all()
    
    # Serialize standings to avoid validation errors
    serialized_standings = serialize_standings(standings, db)
    
    # Create response with manual CORS headers
    response = JSONResponse(content=serialized_standings)
    response.headers["Access-Control-Allow-Origin"] = "http://localhost:3000"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept"
    
    return response


@router.get("/group/{group_id}")
def get_group_standings(group_id: int, db: Session = Depends(get_db)):
    """
    Get standings for a specific group.
    
    Args:
        group_id: ID of the group
        db: Database session
        
    Returns:
        List of standings for the group
        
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
    
    # Get team IDs in this group
    team_ids = [team.id for team in db.query(Team).filter(Team.group_id == group_id).all()]
    
    # Get standings for these teams
    standings = db.query(Standing).filter(Standing.team_id.in_(team_ids)).all()
    
    # If no standings exist yet, calculate them
    if not standings:
        standings = StandingService.calculate_standings(db, group_id)
    
    # Manually load the teams to avoid serialization issues
    for standing in standings:
        # Load the team object using the original team_id
        team = db.query(Team).filter(Team.id == standing.team_id).first()
        if team:
            standing.team = team
    
    # Serialize standings to avoid validation errors
    serialized_standings = serialize_standings(standings, db)
    
    # Create response with manual CORS headers
    response = JSONResponse(content=serialized_standings)
    response.headers["Access-Control-Allow-Origin"] = "http://localhost:3000"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept"
    
    return response


@router.get("/team/{team_id}")
def get_team_standing(team_id: int, db: Session = Depends(get_db)):
    """
    Get standing for a specific team.
    
    Args:
        team_id: ID of the team
        db: Database session
        
    Returns:
        Standing for the team
        
    Raises:
        HTTPException: If team or standing not found
    """
    # Check if team exists
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found"
        )
    
    # Get standing for this team
    standing = db.query(Standing).filter(Standing.team_id == team_id).first()
    if not standing:
        # Calculate standings for this team's group
        standings = StandingService.calculate_standings(db, team.group_id)
        standing = next((s for s in standings if s.team_id == team_id), None)
        
        if not standing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Standing for team with ID {team_id} not found"
            )
    
    # Serialize standing to avoid validation errors
    serialized_standing = serialize_standing(standing, db)
    
    # Create response with manual CORS headers
    response = JSONResponse(content=serialized_standing)
    response.headers["Access-Control-Allow-Origin"] = "http://localhost:3000"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept"
    
    return response


@router.post("/calculate/group/{group_id}")
def calculate_group_standings(group_id: int, db: Session = Depends(get_db)):
    """
    Calculate or recalculate standings for a specific group.
    
    Args:
        group_id: ID of the group
        db: Database session
        
    Returns:
        List of updated standings
        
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
    
    # Calculate standings
    standings = StandingService.calculate_standings(db, group_id)
    
    # Serialize standings to avoid validation errors
    serialized_standings = serialize_standings(standings, db)
    
    # Create response with manual CORS headers
    response = JSONResponse(content=serialized_standings)
    response.headers["Access-Control-Allow-Origin"] = "http://localhost:3000"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept"
    
    return response
