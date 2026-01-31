"""
Service for managing player discipline (cards, suspensions).
"""
from typing import Dict, List, Any
from sqlalchemy.orm import Session

from app.models import Team, Discipline, Rule, Match, MatchStatus


class DisciplineService:
    """Service for managing player discipline (cards, suspensions)."""

    @staticmethod
    def get_team_discipline(db: Session, team_id: int) -> List[Dict[str, Any]]:
        """
        Get discipline records for a team.
        
        Args:
            db: Database session
            team_id: ID of the team to get discipline for
            
        Returns:
            List of discipline records
        """
        discipline_records = db.query(Discipline).filter(
            Discipline.team_id == team_id
        ).all()
        
        return [
            {
                "id": record.id,
                "player_name": record.player_name,
                "yellow_cards": record.yellow_cards,
                "red_cards": record.red_cards,
                "suspended_next_match": record.suspended_next_match,
                "suspension_served": record.suspension_served,
                "matchday": record.matchday
            }
            for record in discipline_records
        ]
    
    @staticmethod
    def add_card(
        db: Session, 
        team_id: int, 
        player_name: str, 
        match_id: int, 
        yellow_cards: int = 0, 
        red_cards: int = 0
    ) -> Discipline:
        """
        Add a card to a player's discipline record.
        
        Args:
            db: Database session
            team_id: ID of the player's team
            player_name: Name of the player
            match_id: ID of the match where the card was given
            yellow_cards: Number of yellow cards to add (0 or 1)
            red_cards: Number of red cards to add (0 or 1)
            
        Returns:
            Updated or created Discipline record
        """
        # Get the match to determine matchday
        match = db.query(Match).filter(Match.id == match_id).first()
        if not match:
            raise ValueError(f"Match with ID {match_id} not found")
        
        # Get competition rules
        rule = db.query(Rule).first()
        yellow_card_threshold = 2  # Default
        red_card_suspension = 1  # Default
        if rule:
            yellow_card_threshold = rule.yellow_card_threshold
            red_card_suspension = rule.red_card_suspension
        
        # Find existing discipline record for this player
        discipline = db.query(Discipline).filter(
            Discipline.team_id == team_id,
            Discipline.player_name == player_name
        ).first()
        
        if discipline:
            # Update existing record
            discipline.yellow_cards += yellow_cards
            discipline.red_cards += red_cards
            discipline.matchday = match.matchday
        else:
            # Create new record
            discipline = Discipline(
                team_id=team_id,
                player_name=player_name,
                yellow_cards=yellow_cards,
                red_cards=red_cards,
                suspended_next_match=False,
                suspension_served=False,
                matchday=match.matchday
            )
            db.add(discipline)
        
        # Check for suspension
        if discipline.red_cards > 0 and not discipline.suspension_served:
            discipline.suspended_next_match = True
        
        if discipline.yellow_cards >= yellow_card_threshold and not discipline.suspension_served:
            discipline.suspended_next_match = True
            # Reset yellow cards after suspension
            discipline.yellow_cards = 0
        
        db.commit()
        return discipline
    
    @staticmethod
    def serve_suspension(db: Session, discipline_id: int) -> Discipline:
        """
        Mark a suspension as served.
        
        Args:
            db: Database session
            discipline_id: ID of the discipline record
            
        Returns:
            Updated Discipline record
        """
        discipline = db.query(Discipline).filter(Discipline.id == discipline_id).first()
        if not discipline:
            raise ValueError(f"Discipline record with ID {discipline_id} not found")
        
        discipline.suspended_next_match = False
        discipline.suspension_served = True
        
        db.commit()
        return discipline
    
    @staticmethod
    def get_suspension_risk(db: Session, team_id: int) -> List[Dict[str, Any]]:
        """
        Get players at risk of suspension.
        
        Args:
            db: Database session
            team_id: ID of the team
            
        Returns:
            List of players at risk with their card counts
        """
        # Get competition rules
        rule = db.query(Rule).first()
        yellow_card_threshold = 2  # Default
        if rule:
            yellow_card_threshold = rule.yellow_card_threshold
        
        # Get discipline records for the team
        discipline_records = db.query(Discipline).filter(
            Discipline.team_id == team_id,
            Discipline.suspended_next_match == False,  # Not already suspended
            Discipline.suspension_served == False  # Haven't served a suspension yet
        ).all()
        
        at_risk = []
        for record in discipline_records:
            # Calculate cards needed for suspension
            yellow_cards_to_suspension = yellow_card_threshold - record.yellow_cards
            
            if yellow_cards_to_suspension == 1:
                risk_level = "high"
            elif yellow_cards_to_suspension == 2:
                risk_level = "medium"
            else:
                risk_level = "low"
            
            at_risk.append({
                "player_name": record.player_name,
                "yellow_cards": record.yellow_cards,
                "red_cards": record.red_cards,
                "cards_to_suspension": yellow_cards_to_suspension,
                "risk_level": risk_level
            })
        
        # Sort by risk level (high to low)
        return sorted(at_risk, key=lambda x: (
            0 if x["risk_level"] == "high" else 
            1 if x["risk_level"] == "medium" else 2
        ))
    
    @staticmethod
    def analyze_discipline_impact(
        db: Session, 
        match_id: int, 
        team_id: int, 
        player_name: str, 
        yellow_cards: int = 0, 
        red_cards: int = 0
    ) -> Dict[str, Any]:
        """
        Analyze the impact of cards on a player's eligibility.
        
        Args:
            db: Database session
            match_id: ID of the match
            team_id: ID of the player's team
            player_name: Name of the player
            yellow_cards: Number of yellow cards (0 or 1)
            red_cards: Number of red cards (0 or 1)
            
        Returns:
            Dictionary with impact analysis
        """
        # Get the match
        match = db.query(Match).filter(Match.id == match_id).first()
        if not match:
            raise ValueError(f"Match with ID {match_id} not found")
        
        # Get competition rules
        rule = db.query(Rule).first()
        yellow_card_threshold = 2  # Default
        red_card_suspension = 1  # Default
        if rule:
            yellow_card_threshold = rule.yellow_card_threshold
            red_card_suspension = rule.red_card_suspension
        
        # Get current discipline record
        discipline = db.query(Discipline).filter(
            Discipline.team_id == team_id,
            Discipline.player_name == player_name
        ).first()
        
        # Current status
        current_yellow = 0
        current_red = 0
        current_suspended = False
        
        if discipline:
            current_yellow = discipline.yellow_cards
            current_red = discipline.red_cards
            current_suspended = discipline.suspended_next_match
        
        # Calculate new status
        new_yellow = current_yellow + yellow_cards
        new_red = current_red + red_cards
        
        # Determine suspension impact
        will_be_suspended = False
        suspension_reason = None
        
        if new_red > current_red:
            will_be_suspended = True
            suspension_reason = "red_card"
        elif new_yellow >= yellow_card_threshold and current_yellow < yellow_card_threshold:
            will_be_suspended = True
            suspension_reason = "yellow_accumulation"
        
        # Get team's upcoming matches
        upcoming_matches = db.query(Match).filter(
            (Match.home_team_id == team_id) | (Match.away_team_id == team_id),
            Match.status == MatchStatus.SCHEDULED,
            Match.matchday > match.matchday
        ).order_by(Match.matchday).all()
        
        # Determine affected match
        affected_match = None
        if will_be_suspended and upcoming_matches:
            affected_match = upcoming_matches[0]
        
        return {
            "player": player_name,
            "team_id": team_id,
            "current_status": {
                "yellow_cards": current_yellow,
                "red_cards": current_red,
                "is_suspended": current_suspended
            },
            "new_status": {
                "yellow_cards": new_yellow,
                "red_cards": new_red,
                "will_be_suspended": will_be_suspended
            },
            "impact": {
                "suspension_triggered": will_be_suspended,
                "suspension_reason": suspension_reason,
                "cards_to_suspension": yellow_card_threshold - new_yellow if new_yellow < yellow_card_threshold else 0,
                "affected_match": {
                    "id": affected_match.id,
                    "matchday": affected_match.matchday,
                    "opponent": affected_match.home_team_id if affected_match.away_team_id == team_id else affected_match.away_team_id
                } if affected_match else None
            }
        }
