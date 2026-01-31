"""
API endpoints for accessing JSON data.
"""
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, status, Query
from fastapi.responses import JSONResponse

from app.services.json_data_service import JsonDataService

router = APIRouter()
data_service = JsonDataService.get_instance()


@router.get("/groups")
def get_groups():
    """
    Get all groups data.
    
    Returns:
        List of groups
    """
    groups = data_service.get_groups()
    return JSONResponse(content={"groups": groups})


@router.get("/groups/{group_id}")
def get_group(group_id: int):
    """
    Get a specific group by ID.
    
    Args:
        group_id: ID of the group to retrieve
        
    Returns:
        Group data
        
    Raises:
        HTTPException: If group not found
    """
    group = data_service.get_group(group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group with ID {group_id} not found"
        )
    return JSONResponse(content=group)


@router.get("/teams")
def get_teams():
    """
    Get all teams data.
    
    Returns:
        List of teams
    """
    teams = data_service.get_teams()
    return JSONResponse(content={"teams": teams})


@router.get("/teams/{team_id}")
def get_team(team_id: int):
    """
    Get a specific team by ID.
    
    Args:
        team_id: ID of the team to retrieve
        
    Returns:
        Team data
        
    Raises:
        HTTPException: If team not found
    """
    team = data_service.get_team(team_id)
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found"
        )
    return JSONResponse(content=team)


@router.get("/matches")
def get_matches(
    group_id: Optional[int] = None,
    stage: Optional[str] = Query(None, enum=["group", "round_of_16", "quarter_final", "semi_final", "final", "third_place"])
):
    """
    Get matches data, optionally filtered by group or stage.
    
    Args:
        group_id: Optional filter by group ID
        stage: Optional filter by stage
        
    Returns:
        List of matches
    """
    matches = data_service.get_matches(group_id, stage)
    return JSONResponse(content={"matches": matches})


@router.get("/matches/{match_id}")
def get_match(match_id: int):
    """
    Get a specific match by ID.
    
    Args:
        match_id: ID of the match to retrieve
        
    Returns:
        Match data
        
    Raises:
        HTTPException: If match not found
    """
    match = data_service.get_match(match_id)
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with ID {match_id} not found"
        )
    return JSONResponse(content=match)


@router.get("/matches/group/{group_id}")
def get_group_matches(group_id: int):
    """
    Get all matches for a specific group.
    
    Args:
        group_id: ID of the group
        
    Returns:
        List of matches for the group
        
    Raises:
        HTTPException: If group not found
    """
    group = data_service.get_group(group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group with ID {group_id} not found"
        )
    
    matches = data_service.get_matches(group_id=group_id)
    return JSONResponse(content={"matches": matches})


@router.get("/standings")
def get_standings(group_id: Optional[int] = None):
    """
    Get standings data, optionally filtered by group.
    
    Args:
        group_id: Optional filter by group ID
        
    Returns:
        List of standings
    """
    standings = data_service.get_standings(group_id)
    return JSONResponse(content={"standings": standings})


@router.get("/standings/group/{group_id}")
def get_group_standings(group_id: int):
    """
    Get standings for a specific group.
    
    Args:
        group_id: ID of the group
        
    Returns:
        List of standings for the group
        
    Raises:
        HTTPException: If group not found
    """
    group = data_service.get_group(group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group with ID {group_id} not found"
        )
    
    standings = data_service.get_standings(group_id=group_id)
    return JSONResponse(content={"standings": standings})


@router.get("/best-third")
def get_best_third():
    """
    Get best third-placed teams data.
    
    Returns:
        List of best third-placed teams
    """
    best_third = data_service.get_best_third()
    return JSONResponse(content={"best_third": best_third})


@router.get("/stats")
def get_stats():
    """
    Get tournament statistics.
    
    Returns:
        Tournament statistics
    """
    stats = data_service.get_stats()
    return JSONResponse(content=stats)
