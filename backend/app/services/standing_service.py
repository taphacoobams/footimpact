"""
Service for calculating and managing team standings.
"""
from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session
import pandas as pd

from app.models import Team, Match, Standing, Rule, MatchStatus
from app.schemas import StandingUpdate


class StandingService:
    """Service for calculating and managing team standings."""

    @staticmethod
    def calculate_standings(db: Session, group_id: int) -> List[Standing]:
        """
        Calculate standings for all teams in a group based on match results.
        
        Args:
            db: Database session
            group_id: ID of the group to calculate standings for
            
        Returns:
            List of updated Standing objects
        """
        # Get teams in the group
        teams = db.query(Team).filter(Team.group_id == group_id).all()
        team_ids = [team.id for team in teams]
        
        # Get competition rules
        rule = db.query(Rule).first()
        if not rule:
            # Use default values if no rule is defined
            win_points = 3
            draw_points = 1
            loss_points = 0
        else:
            win_points = rule.win_points
            draw_points = rule.draw_points
            loss_points = rule.loss_points
        
        # Get all finished matches involving these teams
        matches = db.query(Match).filter(
            (Match.home_team_id.in_(team_ids) | Match.away_team_id.in_(team_ids)) &
            (Match.status == MatchStatus.FINISHED)
        ).all()
        
        # Initialize standings dictionary
        standings_dict = {team_id: {
            'team_id': int(team_id),  # Ensure team_id is an integer
            'matches_played': 0,
            'wins': 0,
            'draws': 0,
            'losses': 0,
            'goals_for': 0,
            'goals_against': 0,
            'points': 0
        } for team_id in team_ids}
        
        # Calculate standings from matches
        for match in matches:
            if match.home_team_id in team_ids:
                # Update home team stats
                standings_dict[match.home_team_id]['matches_played'] += 1
                standings_dict[match.home_team_id]['goals_for'] += match.home_score
                standings_dict[match.home_team_id]['goals_against'] += match.away_score
                
                if match.home_score > match.away_score:
                    # Home team win
                    standings_dict[match.home_team_id]['wins'] += 1
                    standings_dict[match.home_team_id]['points'] += win_points
                elif match.home_score < match.away_score:
                    # Home team loss
                    standings_dict[match.home_team_id]['losses'] += 1
                    standings_dict[match.home_team_id]['points'] += loss_points
                else:
                    # Draw
                    standings_dict[match.home_team_id]['draws'] += 1
                    standings_dict[match.home_team_id]['points'] += draw_points
            
            if match.away_team_id in team_ids:
                # Update away team stats
                standings_dict[match.away_team_id]['matches_played'] += 1
                standings_dict[match.away_team_id]['goals_for'] += match.away_score
                standings_dict[match.away_team_id]['goals_against'] += match.home_score
                
                if match.away_score > match.home_score:
                    # Away team win
                    standings_dict[match.away_team_id]['wins'] += 1
                    standings_dict[match.away_team_id]['points'] += win_points
                elif match.away_score < match.home_score:
                    # Away team loss
                    standings_dict[match.away_team_id]['losses'] += 1
                    standings_dict[match.away_team_id]['points'] += loss_points
                else:
                    # Draw
                    standings_dict[match.away_team_id]['draws'] += 1
                    standings_dict[match.away_team_id]['points'] += draw_points
        
        # Convert to DataFrame for easier sorting
        df = pd.DataFrame.from_dict(standings_dict, orient='index')
        
        # Calculate goal difference
        df['goal_difference'] = df['goals_for'] - df['goals_against']
        
        # Sort by points, goal difference, goals for
        df = df.sort_values(
            by=['points', 'goal_difference', 'goals_for'], 
            ascending=[False, False, False]
        )
        
        # Add position
        df['position'] = range(1, len(df) + 1)
        
        # Update standings in database
        updated_standings = []
        for _, row in df.iterrows():
            team_id = row['team_id']
            
            # Check if standing exists
            standing = db.query(Standing).filter(Standing.team_id == team_id).first()
            
            if standing:
                # Update existing standing
                update_data = StandingUpdate(
                    matches_played=row['matches_played'],
                    wins=row['wins'],
                    draws=row['draws'],
                    losses=row['losses'],
                    goals_for=row['goals_for'],
                    goals_against=row['goals_against'],
                    points=row['points'],
                    position=row['position']
                )
                
                for key, value in update_data.dict(exclude_unset=True).items():
                    setattr(standing, key, value)
            else:
                # Create new standing
                standing = Standing(
                    team_id=int(team_id),  # Ensure team_id is an integer
                    matches_played=int(row['matches_played']),
                    wins=int(row['wins']),
                    draws=int(row['draws']),
                    losses=int(row['losses']),
                    goals_for=int(row['goals_for']),
                    goals_against=int(row['goals_against']),
                    points=int(row['points']),
                    position=int(row['position'])
                )
                db.add(standing)
            
            updated_standings.append(standing)
        
        db.commit()
        return updated_standings
    
    @staticmethod
    def apply_tiebreakers(db: Session, standings: List[Standing], rule: Rule) -> List[Standing]:
        """
        Apply tiebreakers to resolve equal points in standings.
        
        Args:
            db: Database session
            standings: List of standings to apply tiebreakers to
            rule: Competition rules with tiebreaker settings
            
        Returns:
            List of standings with tiebreakers applied
        """
        # Group standings by points
        points_groups = {}
        for standing in standings:
            if standing.points not in points_groups:
                points_groups[standing.points] = []
            points_groups[standing.points].append(standing)
        
        # Apply tiebreakers for each group with equal points
        for points, group in points_groups.items():
            if len(group) <= 1:
                continue
            
            # Apply tiebreakers in order
            for tiebreaker in rule.tiebreaker_list:
                if tiebreaker == 'goal_difference':
                    group.sort(key=lambda s: s.goal_difference, reverse=True)
                elif tiebreaker == 'goals_for':
                    group.sort(key=lambda s: s.goals_for, reverse=True)
                elif tiebreaker == 'head_to_head':
                    # Apply head-to-head tiebreaker
                    team_ids = [s.team_id for s in group]
                    
                    # Get matches between these teams
                    h2h_matches = db.query(Match).filter(
                        Match.status == MatchStatus.FINISHED,
                        Match.home_team_id.in_(team_ids),
                        Match.away_team_id.in_(team_ids)
                    ).all()
                    
                    # Calculate head-to-head points
                    h2h_points = {team_id: 0 for team_id in team_ids}
                    for match in h2h_matches:
                        if match.home_score > match.away_score:
                            h2h_points[match.home_team_id] += rule.win_points
                        elif match.home_score < match.away_score:
                            h2h_points[match.away_team_id] += rule.win_points
                        else:
                            h2h_points[match.home_team_id] += rule.draw_points
                            h2h_points[match.away_team_id] += rule.draw_points
                    
                    # Sort by head-to-head points
                    group.sort(key=lambda s: h2h_points[s.team_id], reverse=True)
        
        # Update positions based on tiebreakers
        all_standings = []
        for points, group in sorted(points_groups.items(), key=lambda x: x[0], reverse=True):
            all_standings.extend(group)
        
        for i, standing in enumerate(all_standings):
            standing.position = i + 1
        
        return standings
