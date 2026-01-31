"""
Migration script to add competition and season fields to the teams table.
"""
from sqlalchemy import create_engine, Column, String, MetaData, Table
from alembic import op
import sqlalchemy as sa

from app.config import DATABASE_URL

def upgrade():
    """
    Add competition and season columns to the teams table.
    """
    # Create engine and connect to the database
    engine = create_engine(DATABASE_URL)
    meta = MetaData()
    meta.reflect(bind=engine)
    
    # Get the teams table
    teams = Table('teams', meta)
    
    # Add new columns
    with engine.connect() as conn:
        conn.execute(sa.text(
            "ALTER TABLE teams ADD COLUMN competition VARCHAR DEFAULT 'CAN 2025' NOT NULL"
        ))
        conn.execute(sa.text(
            "ALTER TABLE teams ADD COLUMN season VARCHAR DEFAULT '2025' NOT NULL"
        ))
        conn.commit()
    
    print("Migration completed: Added competition and season columns to teams table")

def downgrade():
    """
    Remove competition and season columns from the teams table.
    """
    # Create engine and connect to the database
    engine = create_engine(DATABASE_URL)
    
    # Remove columns
    with engine.connect() as conn:
        conn.execute(sa.text("ALTER TABLE teams DROP COLUMN competition"))
        conn.execute(sa.text("ALTER TABLE teams DROP COLUMN season"))
        conn.commit()
    
    print("Downgrade completed: Removed competition and season columns from teams table")

if __name__ == "__main__":
    upgrade()
