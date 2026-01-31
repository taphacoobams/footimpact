"""
Service for analyzing the impact of match results on standings and qualification.
"""
from typing import Dict, List, Tuple, Any
from sqlalchemy.orm import Session
import pandas as pd
from copy import deepcopy

from app.models import Match, Team, Standing, Rule, MatchStatus
from app.schemas import MatchSimulation
from app.services.standing_service import StandingService


class ImpactService:
    """Service for analyzing the impact of match results on standings and qualification."""

    @staticmethod
    def analyze_match_impact(
        db: Session, 
        match_id: int, 
        home_score: int, 
        away_score: int
    ) -> Dict[str, Any]:
        """
        Analyze the impact of a match result on standings and qualification.
        
        Args:
            db: Database session
            match_id: ID of the match to analyze
            home_score: Simulated home team score
            away_score: Simulated away team score
            
        Returns:
            Dictionary with before/after standings and impact analysis
        """
        # Get the match
        match = db.query(Match).filter(Match.id == match_id).first()
        if not match:
            raise ValueError(f"Match with ID {match_id} not found")
        
        # Get teams and group
        home_team = db.query(Team).filter(Team.id == match.home_team_id).first()
        away_team = db.query(Team).filter(Team.id == match.away_team_id).first()
        
        if not home_team or not away_team:
            raise ValueError("Home or away team not found")
        
        # Get current standings (before simulation)
        current_standings = db.query(Standing).join(
            Team, Team.id == Standing.team_id
        ).filter(
            Team.group_id == home_team.group_id
        ).all()
        
        # Make a deep copy of current standings for comparison
        before_standings = deepcopy(current_standings)
        
        # Store original match data
        original_home_score = match.home_score
        original_away_score = match.away_score
        original_status = match.status
        
        # Temporarily update match with simulation data
        match.home_score = home_score
        match.away_score = away_score
        match.status = MatchStatus.FINISHED
        db.flush()
        
        # Calculate new standings based on simulated result
        StandingService.calculate_standings(db, home_team.group_id)
        
        # Get updated standings
        after_standings = db.query(Standing).join(
            Team, Team.id == Standing.team_id
        ).filter(
            Team.group_id == home_team.group_id
        ).all()
        
        # Restore original match data
        match.home_score = original_home_score
        match.away_score = original_away_score
        match.status = original_status
        
        # Restore original standings
        for standing in before_standings:
            db_standing = db.query(Standing).filter(Standing.id == standing.id).first()
            if db_standing:
                db_standing.matches_played = standing.matches_played
                db_standing.wins = standing.wins
                db_standing.draws = standing.draws
                db_standing.losses = standing.losses
                db_standing.goals_for = standing.goals_for
                db_standing.goals_against = standing.goals_against
                db_standing.points = standing.points
                db_standing.position = standing.position
        
        db.commit()
        
        # Analyze the impact
        impact = ImpactService._calculate_impact(before_standings, after_standings)
        
        # Get rule for qualification analysis
        rule = db.query(Rule).first()
        teams_to_advance = 2  # Default
        if rule:
            teams_to_advance = rule.teams_to_advance
        
        # Analyze qualification impact
        qualification_impact = ImpactService._analyze_qualification_impact(
            before_standings, 
            after_standings, 
            teams_to_advance
        )
        
        return {
            "match": {
                "id": match.id,
                "home_team": home_team.name,
                "away_team": away_team.name,
                "simulated_score": f"{home_score}-{away_score}"
            },
            "before_standings": [ImpactService._standing_to_dict(s) for s in before_standings],
            "after_standings": [ImpactService._standing_to_dict(s) for s in after_standings],
            "position_changes": impact["position_changes"],
            "point_changes": impact["point_changes"],
            "qualification_impact": qualification_impact
        }
    
    @staticmethod
    def _standing_to_dict(standing: Standing) -> Dict[str, Any]:
        """Convert a Standing object to a dictionary."""
        return {
            "team_id": standing.team_id,
            "position": standing.position,
            "points": standing.points,
            "matches_played": standing.matches_played,
            "wins": standing.wins,
            "draws": standing.draws,
            "losses": standing.losses,
            "goals_for": standing.goals_for,
            "goals_against": standing.goals_against,
            "goal_difference": standing.goal_difference
        }
    
    @staticmethod
    def _calculate_impact(
        before_standings: List[Standing], 
        after_standings: List[Standing]
    ) -> Dict[str, Dict[int, Any]]:
        """
        Calculate the impact of a result change on standings.
        
        Args:
            before_standings: Standings before the change
            after_standings: Standings after the change
            
        Returns:
            Dictionary with position and point changes
        """
        position_changes = {}
        point_changes = {}
        
        # Create lookup dictionaries
        before_dict = {s.team_id: s for s in before_standings}
        after_dict = {s.team_id: s for s in after_standings}
        
        # Calculate changes
        for team_id, before in before_dict.items():
            after = after_dict.get(team_id)
            if after:
                # Position change
                pos_change = before.position - after.position
                if pos_change != 0:
                    position_changes[team_id] = {
                        "before": before.position,
                        "after": after.position,
                        "change": pos_change
                    }
                
                # Points change
                points_change = after.points - before.points
                if points_change != 0:
                    point_changes[team_id] = {
                        "before": before.points,
                        "after": after.points,
                        "change": points_change
                    }
        
        return {
            "position_changes": position_changes,
            "point_changes": point_changes
        }
    
    @staticmethod
    def _analyze_qualification_impact(
        before_standings: List[Standing],
        after_standings: List[Standing],
        teams_to_advance: int
    ) -> Dict[int, Dict[str, Any]]:
        """
        Analyze the impact on qualification status.
        
        Args:
            before_standings: Standings before the change
            after_standings: Standings after the change
            teams_to_advance: Number of teams that qualify from the group
            
        Returns:
            Dictionary with qualification status changes
        """
        qualification_impact = {}
        
        # Create lookup dictionaries
        before_dict = {s.team_id: s for s in before_standings}
        after_dict = {s.team_id: s for s in after_standings}
        
        for team_id, before in before_dict.items():
            after = after_dict.get(team_id)
            if after:
                # Determine qualification status
                before_status = "qualified" if before.position <= teams_to_advance else "not_qualified"
                after_status = "qualified" if after.position <= teams_to_advance else "not_qualified"
                
                if before_status != after_status:
                    qualification_impact[team_id] = {
                        "before": before_status,
                        "after": after_status,
                        "change": f"{before_status} -> {after_status}"
                    }
        
        return qualification_impact
