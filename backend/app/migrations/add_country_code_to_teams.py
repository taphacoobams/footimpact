"""
Migration script to add country_code column to teams table.
"""
import os
import sys
from sqlalchemy import Column, String

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.database import engine, SessionLocal, Base
from app.models.team import Team

# Mapping of team names to ISO 3166-1 alpha-2 country codes
COUNTRY_CODE_MAPPING = {
    "Maroc": "ma",
    "RD Congo": "cd",
    "Zambie": "zm",
    "Tanzanie": "tz",
    "Algérie": "dz",
    "Angola": "ao",
    "Burkina Faso": "bf",
    "Mauritanie": "mr",
    "Tunisie": "tn",
    "Namibie": "na",
    "Mali": "ml",
    "Guinée Équatoriale": "gq",
    "Égypte": "eg",
    "Ghana": "gh",
    "Cap-Vert": "cv",
    "Mozambique": "mz",
    "Sénégal": "sn",
    "Cameroun": "cm",
    "Guinée": "gn",
    "Gambie": "gm",
    "Nigeria": "ng",
    "Afrique du Sud": "za",
    "Ouganda": "ug",
    "Zimbabwe": "zw"
}

def run_migration():
    """Add country_code column to teams table and populate it."""
    # Create a session
    db = SessionLocal()
    
    try:
        # Check if column already exists
        inspector = engine.dialect.inspector
        columns = [col["name"] for col in inspector.get_columns("teams")]
        
        if "country_code" not in columns:
            # Add the column
            engine.execute("ALTER TABLE teams ADD COLUMN country_code VARCHAR(2)")
            print("Added country_code column to teams table")
        
        # Update existing teams with country codes
        teams = db.query(Team).all()
        updated_count = 0
        
        for team in teams:
            if team.name in COUNTRY_CODE_MAPPING:
                team.country_code = COUNTRY_CODE_MAPPING[team.name]
                updated_count += 1
        
        db.commit()
        print(f"Updated {updated_count} teams with country codes")
        
    except Exception as e:
        db.rollback()
        print(f"Error during migration: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run_migration()
