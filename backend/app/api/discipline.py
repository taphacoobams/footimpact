"""
API endpoints for discipline management.
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Team, Discipline
from app.services.discipline_service import DisciplineService

router = APIRouter()


@router.get("/team/{team_id}", response_model=List[Dict[str, Any]])
def get_team_discipline(team_id: int, db: Session = Depends(get_db)):
    """
    Get discipline records for a team.
    
    Args:
        team_id: ID of the team
        db: Database session
        
    Returns:
        List of discipline records
        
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
    
    # Get discipline records
    discipline_records = DisciplineService.get_team_discipline(db, team_id)
    return discipline_records


@router.post("/card", response_model=Dict[str, Any])
def add_card(
    team_id: int,
    player_name: str,
    match_id: int,
    yellow_cards: int = 0,
    red_cards: int = 0,
    db: Session = Depends(get_db)
):
    """
    Add a card to a player's discipline record.
    
    Args:
        team_id: ID of the player's team
        player_name: Name of the player
        match_id: ID of the match where the card was given
        yellow_cards: Number of yellow cards to add (0 or 1)
        red_cards: Number of red cards to add (0 or 1)
        db: Database session
        
    Returns:
        Updated discipline record
        
    Raises:
        HTTPException: If team not found or invalid card values
    """
    # Check if team exists
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found"
        )
    
    # Validate card values
    if yellow_cards not in [0, 1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Yellow cards must be 0 or 1"
        )
    
    if red_cards not in [0, 1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Red cards must be 0 or 1"
        )
    
    if yellow_cards == 0 and red_cards == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one card must be given"
        )
    
    # Add card
    try:
        discipline = DisciplineService.add_card(
            db, team_id, player_name, match_id, yellow_cards, red_cards
        )
        
        return {
            "id": discipline.id,
            "player_name": discipline.player_name,
            "yellow_cards": discipline.yellow_cards,
            "red_cards": discipline.red_cards,
            "suspended_next_match": discipline.suspended_next_match,
            "suspension_served": discipline.suspension_served
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/serve-suspension/{discipline_id}", response_model=Dict[str, Any])
def serve_suspension(discipline_id: int, db: Session = Depends(get_db)):
    """
    Mark a suspension as served.
    
    Args:
        discipline_id: ID of the discipline record
        db: Database session
        
    Returns:
        Updated discipline record
        
    Raises:
        HTTPException: If discipline record not found
    """
    try:
        discipline = DisciplineService.serve_suspension(db, discipline_id)
        
        return {
            "id": discipline.id,
            "player_name": discipline.player_name,
            "yellow_cards": discipline.yellow_cards,
            "red_cards": discipline.red_cards,
            "suspended_next_match": discipline.suspended_next_match,
            "suspension_served": discipline.suspension_served
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/risk/team/{team_id}", response_model=List[Dict[str, Any]])
def get_suspension_risk(team_id: int, db: Session = Depends(get_db)):
    """
    Get players at risk of suspension.
    
    Args:
        team_id: ID of the team
        db: Database session
        
    Returns:
        List of players at risk with their card counts
        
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
    
    # Get suspension risk
    risk_list = DisciplineService.get_suspension_risk(db, team_id)
    return risk_list


@router.post("/analyze-impact", response_model=Dict[str, Any])
def analyze_discipline_impact(
    team_id: int,
    player_name: str,
    match_id: int,
    yellow_cards: int = 0,
    red_cards: int = 0,
    db: Session = Depends(get_db)
):
    """
    Analyze the impact of cards on a player's eligibility.
    
    Args:
        team_id: ID of the player's team
        player_name: Name of the player
        match_id: ID of the match
        yellow_cards: Number of yellow cards (0 or 1)
        red_cards: Number of red cards (0 or 1)
        db: Database session
        
    Returns:
        Impact analysis
        
    Raises:
        HTTPException: If team not found or invalid card values
    """
    # Check if team exists
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found"
        )
    
    # Validate card values
    if yellow_cards not in [0, 1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Yellow cards must be 0 or 1"
        )
    
    if red_cards not in [0, 1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Red cards must be 0 or 1"
        )
    
    if yellow_cards == 0 and red_cards == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one card must be given"
        )
    
    # Analyze impact
    try:
        impact = DisciplineService.analyze_discipline_impact(
            db, match_id, team_id, player_name, yellow_cards, red_cards
        )
        return impact
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
