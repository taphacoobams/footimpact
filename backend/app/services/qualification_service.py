"""
Service for determining qualification status of teams.
"""
from typing import Dict, List, Any
from sqlalchemy.orm import Session
import pandas as pd

from app.models import Team, Standing, Rule, Match, MatchStatus


class QualificationService:
    """Service for determining qualification status of teams."""

    @staticmethod
    def get_qualification_status(db: Session, group_id: int) -> List[Dict[str, Any]]:
        """
        Determine the qualification status for all teams in a group.
        
        Args:
            db: Database session
            group_id: ID of the group to analyze
            
        Returns:
            List of dictionaries with team qualification status
        """
        # Get teams in the group
        teams = db.query(Team).filter(Team.group_id == group_id).all()
        team_ids = [team.id for team in teams]
        
        # Get standings
        standings = db.query(Standing).filter(Standing.team_id.in_(team_ids)).all()
        
        # Get competition rules
        rule = db.query(Rule).first()
        teams_to_advance = 2  # Default
        if rule:
            teams_to_advance = rule.teams_to_advance
        
        # Get remaining matches
        remaining_matches = db.query(Match).filter(
            (Match.home_team_id.in_(team_ids) | Match.away_team_id.in_(team_ids)) &
            (Match.status != MatchStatus.FINISHED)
        ).all()
        
        # Create a DataFrame for easier analysis
        standings_df = pd.DataFrame([
            {
                "team_id": s.team_id,
                "team_name": next(t.name for t in teams if t.id == s.team_id),
                "position": s.position,
                "points": s.points,
                "matches_played": s.matches_played,
                "remaining_matches": 0,  # Will be calculated
                "max_possible_points": s.points,  # Will be calculated
                "min_possible_points": s.points,  # Same as current points
                "status": "unknown"  # Will be determined
            }
            for s in standings
        ])
        
        # Calculate remaining matches and max possible points for each team
        for match in remaining_matches:
            for team_id in [match.home_team_id, match.away_team_id]:
                if team_id in team_ids:
                    idx = standings_df.index[standings_df["team_id"] == team_id].tolist()[0]
                    standings_df.at[idx, "remaining_matches"] += 1
                    # Add 3 points for a potential win
                    standings_df.at[idx, "max_possible_points"] += 3
        
        # Sort by current points and then max possible points
        standings_df = standings_df.sort_values(
            by=["points", "max_possible_points"], 
            ascending=[False, False]
        )
        
        # Determine qualification status
        QualificationService._determine_qualification_status(
            standings_df, teams_to_advance
        )
        
        # Convert to list of dictionaries
        return standings_df.to_dict(orient="records")
    
    @staticmethod
    def _determine_qualification_status(df: pd.DataFrame, teams_to_advance: int) -> None:
        """
        Determine qualification status for each team.
        
        Args:
            df: DataFrame with team standings and points
            teams_to_advance: Number of teams that qualify from the group
        """
        # Sort by points (descending)
        df_sorted = df.sort_values(by="points", ascending=False)
        
        # Calculate the minimum points needed to qualify
        if len(df_sorted) > teams_to_advance:
            min_points_to_qualify = df_sorted.iloc[teams_to_advance - 1]["points"]
        else:
            min_points_to_qualify = 0
        
        # Calculate the maximum points possible for non-qualifying teams
        if len(df_sorted) > teams_to_advance:
            max_points_non_qualifying = df_sorted.iloc[teams_to_advance:]["max_possible_points"].max()
        else:
            max_points_non_qualifying = 0
        
        # Determine status for each team
        for idx, row in df.iterrows():
            # Team is mathematically qualified if their current points are more than
            # the maximum possible points of the (teams_to_advance+1)th team
            if row["points"] > max_points_non_qualifying:
                df.at[idx, "status"] = "qualified"
            
            # Team is mathematically eliminated if their maximum possible points
            # are less than the current points of the (teams_to_advance)th team
            elif row["max_possible_points"] < min_points_to_qualify:
                df.at[idx, "status"] = "eliminated"
            
            # Otherwise, team is still in contention
            else:
                df.at[idx, "status"] = "in_contention"
    
    @staticmethod
    def get_qualification_scenarios(
        db: Session, 
        team_id: int
    ) -> Dict[str, Any]:
        """
        Determine qualification scenarios for a specific team.
        
        Args:
            db: Database session
            team_id: ID of the team to analyze
            
        Returns:
            Dictionary with qualification scenarios
        """
        # Get the team
        team = db.query(Team).filter(Team.id == team_id).first()
        if not team:
            raise ValueError(f"Team with ID {team_id} not found")
        
        # Get all teams in the same group
        teams = db.query(Team).filter(Team.group_id == team.group_id).all()
        team_ids = [t.id for t in teams]
        
        # Get standings
        standings = db.query(Standing).filter(Standing.team_id.in_(team_ids)).all()
        
        # Get competition rules
        rule = db.query(Rule).first()
        teams_to_advance = 2  # Default
        if rule:
            teams_to_advance = rule.teams_to_advance
        
        # Get remaining matches
        remaining_matches = db.query(Match).filter(
            (Match.home_team_id.in_(team_ids) | Match.away_team_id.in_(team_ids)) &
            (Match.status != MatchStatus.FINISHED)
        ).all()
        
        # Get the team's standing
        team_standing = next((s for s in standings if s.team_id == team_id), None)
        if not team_standing:
            raise ValueError(f"Standing for team ID {team_id} not found")
        
        # Get the team's remaining matches
        team_matches = [
            m for m in remaining_matches 
            if m.home_team_id == team_id or m.away_team_id == team_id
        ]
        
        # Calculate minimum points needed to qualify
        # This is a simplification; in reality, it depends on other results
        min_points_to_qualify = 0
        for s in sorted(standings, key=lambda x: x.points, reverse=True):
            if s.position == teams_to_advance:
                min_points_to_qualify = s.points
                break
        
        # Calculate points needed
        points_needed = max(0, min_points_to_qualify - team_standing.points + 1)
        
        # Calculate maximum possible points
        max_possible_points = team_standing.points + len(team_matches) * 3
        
        # Determine if qualification is still possible
        qualification_possible = max_possible_points >= min_points_to_qualify
        
        # Determine minimum results needed
        min_wins_needed = (points_needed + 2) // 3  # Ceiling division
        min_draws_needed = points_needed if points_needed <= len(team_matches) else len(team_matches)
        
        return {
            "team": {
                "id": team.id,
                "name": team.name,
                "code": team.code
            },
            "current_standing": {
                "position": team_standing.position,
                "points": team_standing.points,
                "matches_played": team_standing.matches_played
            },
            "qualification": {
                "teams_to_advance": teams_to_advance,
                "min_points_to_qualify": min_points_to_qualify,
                "points_needed": points_needed,
                "remaining_matches": len(team_matches),
                "max_possible_points": max_possible_points,
                "qualification_possible": qualification_possible,
                "min_wins_needed": min_wins_needed,
                "min_draws_needed": min_draws_needed
            },
            "remaining_matches": [
                {
                    "match_id": m.id,
                    "opponent": next(
                        t.name for t in teams 
                        if t.id == (m.away_team_id if m.home_team_id == team_id else m.home_team_id)
                    ),
                    "is_home": m.home_team_id == team_id,
                    "matchday": m.matchday
                }
                for m in team_matches
            ]
        }
