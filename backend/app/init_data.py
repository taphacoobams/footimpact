"""
Script to initialize the database with sample data from CSV files.
"""
import os
import pandas as pd
from datetime import datetime
from sqlalchemy.orm import Session

from app.database import engine, SessionLocal, Base
from app.models import Group, Team, Match, Standing, Rule, MatchStatus


def init_database():
    """
    Initialize the database by creating all tables and loading sample data.
    """
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Group).count() > 0:
            print("Database already contains data. Skipping initialization.")
            return
        
        # Load data from CSV files
        load_groups(db)
        load_teams(db)
        load_matches(db)
        create_rule(db)
        
        # Calculate initial standings
        calculate_standings(db)
        
        print("Database initialized successfully.")
    finally:
        db.close()


def load_groups(db: Session):
    """
    Load groups from CSV file.
    """
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'groups.csv')
    
    if not os.path.exists(csv_path):
        print(f"Warning: {csv_path} not found. Skipping groups import.")
        return
    
    groups_df = pd.read_csv(csv_path)
    
    for _, row in groups_df.iterrows():
        group = Group(
            id=row['id'],
            name=row['name'],
            competition=row['competition'],
            season=row['season']
        )
        db.add(group)
    
    db.commit()
    print(f"Loaded {len(groups_df)} groups.")


def load_teams(db: Session):
    """
    Load teams from CSV file.
    """
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'teams.csv')
    
    if not os.path.exists(csv_path):
        print(f"Warning: {csv_path} not found. Skipping teams import.")
        return
    
    teams_df = pd.read_csv(csv_path)
    
    for _, row in teams_df.iterrows():
        team = Team(
            id=row['id'],
            name=row['name'],
            code=row['code'],
            flag=row['flag'],
            group_id=row['group_id']
        )
        db.add(team)
    
    db.commit()
    print(f"Loaded {len(teams_df)} teams.")


def load_matches(db: Session):
    """
    Load matches from CSV file.
    """
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'matches.csv')
    
    if not os.path.exists(csv_path):
        print(f"Warning: {csv_path} not found. Skipping matches import.")
        return
    
    matches_df = pd.read_csv(csv_path)
    
    for _, row in matches_df.iterrows():
        # Convert string status to enum
        status = MatchStatus.SCHEDULED
        if row['status'].lower() == 'finished':
            status = MatchStatus.FINISHED
        elif row['status'].lower() == 'live':
            status = MatchStatus.LIVE
        elif row['status'].lower() == 'cancelled':
            status = MatchStatus.CANCELLED
        elif row['status'].lower() == 'postponed':
            status = MatchStatus.POSTPONED
        
        # Convert date string to datetime
        match_date = datetime.strptime(row['match_date'], '%Y-%m-%dT%H:%M:%S')
        
        match = Match(
            id=row['id'],
            home_team_id=row['home_team_id'],
            away_team_id=row['away_team_id'],
            home_score=row['home_score'],
            away_score=row['away_score'],
            matchday=row['matchday'],
            status=status,
            match_date=match_date,
            is_knockout=bool(row['is_knockout']),
            venue=row['venue']
        )
        db.add(match)
    
    db.commit()
    print(f"Loaded {len(matches_df)} matches.")


def create_rule(db: Session):
    """
    Create default competition rules.
    """
    rule = Rule(
        competition="World Cup",
        season="2022",
        win_points=3,
        draw_points=1,
        loss_points=0,
        yellow_card_threshold=2,
        red_card_suspension=1,
        teams_to_advance=2,
        tiebreaker_rules="points,goal_difference,goals_for,head_to_head"
    )
    db.add(rule)
    db.commit()
    print("Created default competition rules.")


def calculate_standings(db: Session):
    """
    Calculate initial standings for all groups.
    """
    from app.services.standing_service import StandingService
    
    groups = db.query(Group).all()
    for group in groups:
        StandingService.calculate_standings(db, group.id)
    
    print("Calculated standings for all groups.")


if __name__ == "__main__":
    init_database()
