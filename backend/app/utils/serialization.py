"""
Utility functions for serializing objects.
"""
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.models import Standing, Team


def serialize_datetime(dt):
    """Convert datetime to ISO format string."""
    if isinstance(dt, datetime):
        return dt.isoformat()
    return dt


def serialize_bytes(b):
    """Convert bytes to integer."""
    if isinstance(b, bytes):
        return int.from_bytes(b, byteorder='little')
    return b


def serialize_standing(standing: Standing, db: Session) -> Dict[str, Any]:
    """
    Serialize a Standing object to a dictionary.
    
    Args:
        standing: Standing object to serialize
        db: Database session
        
    Returns:
        Dictionary representation of the Standing object
    """
    # Get the team
    team = db.query(Team).filter(Team.id == standing.team_id).first()
    
    # Ensure all fields are properly serialized
    standing_id = serialize_bytes(standing.id) if isinstance(standing.id, bytes) else standing.id
    team_id = serialize_bytes(standing.team_id) if isinstance(standing.team_id, bytes) else standing.team_id
    matches_played = serialize_bytes(standing.matches_played) if isinstance(standing.matches_played, bytes) else standing.matches_played
    wins = serialize_bytes(standing.wins) if isinstance(standing.wins, bytes) else standing.wins
    draws = serialize_bytes(standing.draws) if isinstance(standing.draws, bytes) else standing.draws
    losses = serialize_bytes(standing.losses) if isinstance(standing.losses, bytes) else standing.losses
    goals_for = serialize_bytes(standing.goals_for) if isinstance(standing.goals_for, bytes) else standing.goals_for
    goals_against = serialize_bytes(standing.goals_against) if isinstance(standing.goals_against, bytes) else standing.goals_against
    points = serialize_bytes(standing.points) if isinstance(standing.points, bytes) else standing.points
    position = serialize_bytes(standing.position) if isinstance(standing.position, bytes) else standing.position
    
    # Calculate goal difference manually
    goal_difference = goals_for - goals_against
    
    # Get group_id from team
    group_id = None
    if team and hasattr(team, 'group_id'):
        group_id = serialize_bytes(team.group_id) if isinstance(team.group_id, bytes) else team.group_id
        # Si group_id est toujours None, essayons de le récupérer directement de la base de données
        if group_id is None:
            team_db = db.query(Team).filter(Team.id == team.id).first()
            if team_db and hasattr(team_db, 'group_id'):
                group_id = serialize_bytes(team_db.group_id) if isinstance(team_db.group_id, bytes) else team_db.group_id
    
    # Create a dictionary representation of the Standing object
    return {
        "id": standing_id,
        "team_id": team_id,
        "group_id": group_id,  # Ajout du group_id au niveau racine pour le frontend
        "matches_played": matches_played,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "goals_for": goals_for,
        "goals_against": goals_against,
        "points": points,
        "position": position,
        "goal_difference": goal_difference,
        "created_at": serialize_datetime(standing.created_at),
        "updated_at": serialize_datetime(standing.updated_at),
        "team": {
            "id": serialize_bytes(team.id) if team else None,
            "name": team.name if team else None,
            "code": team.code if team else None,
            "flag": team.flag if team else None,
            "group_id": serialize_bytes(team.group_id) if team else None,
            "competition": team.competition if team else None,
            "season": team.season if team else None,
            "created_at": serialize_datetime(team.created_at) if team else None,
            "updated_at": serialize_datetime(team.updated_at) if team else None
        } if team else {"id": team_id, "name": f"Team {team_id}"}
    }


def serialize_standings(standings: List[Standing], db: Session) -> List[Dict[str, Any]]:
    """
    Serialize a list of Standing objects to a list of dictionaries.
    
    Args:
        standings: List of Standing objects to serialize
        db: Database session
        
    Returns:
        List of dictionary representations of the Standing objects
    """
    return [serialize_standing(standing, db) for standing in standings]
