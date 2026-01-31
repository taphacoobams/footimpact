"""
API endpoints for managing matches.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Match, Team, Group, MatchStatus
from app.schemas import Match as MatchSchema, MatchCreate, MatchUpdate, MatchWithTeams, MatchSimulation
from app.services.standing_service import StandingService
from app.services.impact_service import ImpactService

router = APIRouter()


@router.get("/", response_model=List[MatchWithTeams])
def get_matches(
    skip: int = 0, 
    limit: int = 100, 
    status: MatchStatus = None,
    db: Session = Depends(get_db)
):
    """
    Get all matches, optionally filtered by status.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        status: Optional filter by match status
        db: Database session
        
    Returns:
        List of matches
    """
    query = db.query(Match)
    if status:
        query = query.filter(Match.status == status)
    
    matches = query.offset(skip).limit(limit).all()
    return matches


@router.get("/{match_id}", response_model=MatchWithTeams)
def get_match(match_id: int, db: Session = Depends(get_db)):
    """
    Get a specific match by ID.
    
    Args:
        match_id: ID of the match to retrieve
        db: Database session
        
    Returns:
        Match details
        
    Raises:
        HTTPException: If match not found
    """
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with ID {match_id} not found"
        )
    return match


@router.get("/group/{group_id}", response_model=List[MatchWithTeams])
def get_group_matches(
    group_id: int, 
    status: MatchStatus = None,
    db: Session = Depends(get_db)
):
    """
    Get all matches for a specific group.
    
    Args:
        group_id: ID of the group
        status: Optional filter by match status
        db: Database session
        
    Returns:
        List of matches for the group
        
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
    
    # Get matches involving these teams
    query = db.query(Match).filter(
        (Match.home_team_id.in_(team_ids)) & 
        (Match.away_team_id.in_(team_ids))
    )
    
    if status:
        query = query.filter(Match.status == status)
    
    matches = query.all()
    return matches


@router.get("/team/{team_id}", response_model=List[MatchWithTeams])
def get_team_matches(
    team_id: int, 
    status: MatchStatus = None,
    db: Session = Depends(get_db)
):
    """
    Get all matches for a specific team.
    
    Args:
        team_id: ID of the team
        status: Optional filter by match status
        db: Database session
        
    Returns:
        List of matches for the team
        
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
    
    # Get matches involving this team
    query = db.query(Match).filter(
        (Match.home_team_id == team_id) | 
        (Match.away_team_id == team_id)
    )
    
    if status:
        query = query.filter(Match.status == status)
    
    matches = query.all()
    return matches


@router.post("/", response_model=MatchSchema, status_code=status.HTTP_201_CREATED)
def create_match(match: MatchCreate, db: Session = Depends(get_db)):
    """
    Create a new match.
    
    Args:
        match: Match data
        db: Database session
        
    Returns:
        Created match
        
    Raises:
        HTTPException: If teams not found or not in the same group
    """
    # Check if teams exist and are in the same group
    home_team = db.query(Team).filter(Team.id == match.home_team_id).first()
    away_team = db.query(Team).filter(Team.id == match.away_team_id).first()
    
    if not home_team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Home team with ID {match.home_team_id} not found"
        )
    
    if not away_team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Away team with ID {match.away_team_id} not found"
        )
    
    if home_team.group_id != away_team.group_id and not match.is_knockout:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Teams must be in the same group for non-knockout matches"
        )
    
    db_match = Match(**match.dict())
    db.add(db_match)
    db.commit()
    db.refresh(db_match)
    return db_match


@router.put("/{match_id}", response_model=MatchSchema)
def update_match(
    match_id: int, 
    match_update: MatchUpdate, 
    db: Session = Depends(get_db)
):
    """
    Update a match.
    
    Args:
        match_id: ID of the match to update
        match_update: Updated match data
        db: Database session
        
    Returns:
        Updated match
        
    Raises:
        HTTPException: If match not found
    """
    db_match = db.query(Match).filter(Match.id == match_id).first()
    if not db_match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with ID {match_id} not found"
        )
    
    # Get the original status to check if we need to update standings
    original_status = db_match.status
    
    # Update match data
    update_data = match_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_match, key, value)
    
    db.commit()
    db.refresh(db_match)
    
    # If match was marked as finished, update standings
    if db_match.status == MatchStatus.FINISHED and original_status != MatchStatus.FINISHED:
        # Get the group ID
        home_team = db.query(Team).filter(Team.id == db_match.home_team_id).first()
        if home_team:
            StandingService.calculate_standings(db, home_team.group_id)
    
    return db_match


@router.post("/simulate", response_model=dict)
def simulate_match_result(simulation: MatchSimulation, db: Session = Depends(get_db)):
    """
    Simulate a match result and analyze its impact.
    
    Args:
        simulation: Match simulation data
        db: Database session
        
    Returns:
        Impact analysis
        
    Raises:
        HTTPException: If match not found
    """
    # Check if match exists
    match = db.query(Match).filter(Match.id == simulation.match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with ID {simulation.match_id} not found"
        )
    
    # Analyze impact
    impact = ImpactService.analyze_match_impact(
        db, 
        simulation.match_id, 
        simulation.home_score, 
        simulation.away_score
    )
    
    return impact
