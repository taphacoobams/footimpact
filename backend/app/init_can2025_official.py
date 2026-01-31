"""
Script pour initialiser la base de données avec les données officielles de la CAN 2025.
Source des données : Communiqués officiels CAF, Wikipédia, Flashscore
"""
import csv
import os
import sys
from datetime import datetime
from sqlalchemy.orm import Session

# Ajouter le répertoire parent au path pour pouvoir importer les modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, SessionLocal, Base
from app.models import Group, Team, Match, Standing, Rule
from app.services.standing_service import StandingService


def init_db():
    """Initialise la base de données."""
    Base.metadata.create_all(bind=engine)


def load_groups(db: Session, csv_file: str):
    """Charge les groupes depuis un fichier CSV."""
    print(f"Chargement des groupes depuis {csv_file}...")
    
    # Trouver l'ID maximum existant pour les groupes
    from sqlalchemy import func
    max_id = db.query(func.max(Group.id)).scalar() or 0
    id_offset = max_id + 1
    print(f"ID de départ pour les nouveaux groupes: {id_offset}")
    
    # Dictionnaire pour mapper les anciens IDs aux nouveaux
    id_mapping = {}
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            old_id = int(row['id'])
            new_id = id_offset + old_id - 1  # -1 car les IDs commencent à 1 dans le CSV
            id_mapping[old_id] = new_id
            
            group = Group(
                id=new_id,
                name=row['name'],
                competition=row['competition'],
                season=row['season']
            )
            db.add(group)
    
    db.commit()
    print(f"Chargement des groupes terminé.")
    return id_mapping


def load_teams(db: Session, csv_file: str, group_id_mapping):
    """Charge les équipes depuis un fichier CSV."""
    print(f"Chargement des équipes depuis {csv_file}...")
    
    # Trouver l'ID maximum existant pour les équipes
    from sqlalchemy import func
    max_id = db.query(func.max(Team.id)).scalar() or 0
    id_offset = max_id + 1
    print(f"ID de départ pour les nouvelles équipes: {id_offset}")
    
    # Dictionnaire pour mapper les anciens IDs aux nouveaux
    id_mapping = {}
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            old_id = int(row['id'])
            new_id = id_offset + old_id - 1
            id_mapping[old_id] = new_id
            
            # Utiliser le nouveau group_id basé sur le mapping
            new_group_id = group_id_mapping[int(row['group_id'])]
            
            team = Team(
                id=new_id,
                name=row['name'],
                code=row['code'],
                flag=row['flag'],
                group_id=new_group_id,
                competition=row['competition'],
                season=row['season']
            )
            db.add(team)
    
    db.commit()
    print(f"Chargement des équipes terminé.")
    return id_mapping


def load_matches(db: Session, csv_file: str, team_id_mapping):
    """Charge les matches depuis un fichier CSV."""
    print(f"Chargement des matches depuis {csv_file}...")
    
    # Trouver l'ID maximum existant pour les matches
    from sqlalchemy import func
    max_id = db.query(func.max(Match.id)).scalar() or 0
    id_offset = max_id + 1
    print(f"ID de départ pour les nouveaux matches: {id_offset}")
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            old_id = int(row['id'])
            new_id = id_offset + old_id - 1
            
            # Utiliser les nouveaux team_ids basés sur le mapping
            new_home_team_id = team_id_mapping[int(row['home_team_id'])]
            new_away_team_id = team_id_mapping[int(row['away_team_id'])]
            
            match = Match(
                id=new_id,
                home_team_id=new_home_team_id,
                away_team_id=new_away_team_id,
                home_score=int(row['home_score']) if row['home_score'] else None,
                away_score=int(row['away_score']) if row['away_score'] else None,
                status=row['status'],
                matchday=int(row['matchday']),
                match_date=datetime.fromisoformat(row['match_date']),
                venue=row['venue'],
                is_knockout=row['is_knockout'].lower() == 'true'
            )
            db.add(match)
    
    db.commit()
    print(f"Chargement des matches terminé.")


def create_default_rules(db: Session):
    """Crée les règles par défaut pour la compétition."""
    print("Création des règles par défaut...")
    rule = Rule(
        competition="Coupe d'Afrique des Nations 2025",
        season="2025",
        win_points=3,
        draw_points=1,
        loss_points=0,
        yellow_card_threshold=2,
        red_card_suspension=1,
        teams_to_advance=2,
        tiebreaker_rules="points,head_to_head,goal_difference,goals_for"
    )
    db.add(rule)
    db.commit()
    print("Création des règles par défaut terminée.")


def calculate_standings(db: Session):
    """Calcule les classements pour tous les groupes."""
    print("Calcul des classements...")
    
    # Récupérer tous les groupes
    groups = db.query(Group).all()
    
    for group in groups:
        print(f"Calcul du classement pour le groupe {group.name}...")
        StandingService.calculate_standings(db, group.id)
    
    print("Calcul des classements terminé.")


def main():
    """Fonction principale."""
    # Chemin vers les fichiers CSV
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    data_dir = os.path.join(base_dir, 'data')
    
    groups_csv = os.path.join(data_dir, 'can2025_groups_official.csv')
    teams_csv = os.path.join(data_dir, 'can2025_teams_official.csv')
    matches_csv = os.path.join(data_dir, 'can2025_matches_fixed.csv')
    
    # Vérifier que les fichiers existent
    for csv_file in [groups_csv, teams_csv, matches_csv]:
        if not os.path.exists(csv_file):
            print(f"Erreur: Le fichier {csv_file} n'existe pas.")
            return
    
    # Initialiser la base de données
    init_db()
    
    # Créer une session
    db = SessionLocal()
    
    try:
        # Supprimer TOUTES les données existantes (Coupe du Monde et autres)
        print("Suppression de toutes les données existantes...")
        db.query(Standing).delete(synchronize_session=False)
        db.query(Match).delete(synchronize_session=False)
        db.query(Team).delete(synchronize_session=False)
        db.query(Group).delete(synchronize_session=False)
        db.query(Rule).delete(synchronize_session=False)
        db.commit()
        print("Toutes les données existantes ont été supprimées.")
        
        # Charger les données avec des IDs simples (pas besoin de mapping car la base est vide)
        print("Chargement des données officielles de la CAN 2025...")
        # Charger directement les données sans mapping d'IDs
        with open(groups_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                group = Group(
                    id=int(row['id']),
                    name=row['name'],
                    competition=row['competition'],
                    season=row['season']
                )
                db.add(group)
        db.commit()
        print("Chargement des groupes terminé.")
        
        with open(teams_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                team = Team(
                    id=int(row['id']),
                    name=row['name'],
                    code=row['code'],
                    flag=row['flag'],
                    group_id=int(row['group_id']),
                    competition=row['competition'],
                    season=row['season']
                )
                db.add(team)
        db.commit()
        print("Chargement des équipes terminé.")
        
        with open(matches_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                match = Match(
                    id=int(row['id']),
                    home_team_id=int(row['home_team_id']),
                    away_team_id=int(row['away_team_id']),
                    home_score=int(row['home_score']) if row['home_score'] else None,
                    away_score=int(row['away_score']) if row['away_score'] else None,
                    status=row['status'],
                    matchday=int(row['matchday']),
                    match_date=datetime.fromisoformat(row['match_date']),
                    venue=row['venue'],
                    is_knockout=row['is_knockout'].lower() == 'true'
                )
                db.add(match)
        db.commit()
        print("Chargement des matches terminé.")
        create_default_rules(db)
        
        # Calculer les classements
        calculate_standings(db)
        
        print("Initialisation de la base de données avec les données officielles de la CAN 2025 terminée avec succès.")
        print("Source des données : Communiqués officiels CAF, Wikipédia, Flashscore")
    
    except Exception as e:
        print(f"Erreur lors de l'initialisation de la base de données: {e}")
        db.rollback()
    
    finally:
        db.close()


if __name__ == "__main__":
    main()
