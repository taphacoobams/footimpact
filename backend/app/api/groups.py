"""
API endpoints for managing groups.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Group, Team
from app.schemas import Group as GroupSchema, GroupCreate, GroupUpdate, GroupWithTeams, Team as TeamSchema

router = APIRouter()


@router.get("/", response_model=List[GroupSchema])
def get_groups(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """
    Get all groups.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
        
    Returns:
        List of groups
    """
    groups = db.query(Group).offset(skip).limit(limit).all()
    return groups


@router.get("/{group_id}", response_model=GroupWithTeams)
def get_group(group_id: int, db: Session = Depends(get_db)):
    """
    Get a specific group by ID, including its teams.
    
    Args:
        group_id: ID of the group to retrieve
        db: Database session
        
    Returns:
        Group with teams
        
    Raises:
        HTTPException: If group not found
    """
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group with ID {group_id} not found"
        )
    return group


@router.post("/", response_model=GroupSchema, status_code=status.HTTP_201_CREATED)
def create_group(group: GroupCreate, db: Session = Depends(get_db)):
    """
    Create a new group.
    
    Args:
        group: Group data
        db: Database session
        
    Returns:
        Created group
    """
    db_group = Group(**group.dict())
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group


@router.put("/{group_id}", response_model=GroupSchema)
def update_group(
    group_id: int, 
    group_update: GroupUpdate, 
    db: Session = Depends(get_db)
):
    """
    Update a group.
    
    Args:
        group_id: ID of the group to update
        group_update: Updated group data
        db: Database session
        
    Returns:
        Updated group
        
    Raises:
        HTTPException: If group not found
    """
    db_group = db.query(Group).filter(Group.id == group_id).first()
    if not db_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group with ID {group_id} not found"
        )
    
    update_data = group_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_group, key, value)
    
    db.commit()
    db.refresh(db_group)
    return db_group


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(group_id: int, db: Session = Depends(get_db)):
    """
    Delete a group.
    
    Args:
        group_id: ID of the group to delete
        db: Database session
        
    Raises:
        HTTPException: If group not found
    """
    db_group = db.query(Group).filter(Group.id == group_id).first()
    if not db_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group with ID {group_id} not found"
        )
    
    db.delete(db_group)
    db.commit()
    return None


@router.get("/{group_id}/teams", response_model=List[TeamSchema])
def get_group_teams(group_id: int, db: Session = Depends(get_db)):
    """
    Get all teams in a specific group.
    
    Args:
        group_id: ID of the group
        db: Database session
        
    Returns:
        List of teams in the group
        
    Raises:
        HTTPException: If group not found
    """
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group with ID {group_id} not found"
        )
    
    teams = db.query(Team).filter(Team.group_id == group_id).all()
    return teams
