# FootImpact

FootImpact est une plateforme d'intelligence football qui analyse l'impact des buts et résultats de matchs sur les classements, les scénarios de qualification et les risques disciplinaires.

## Objectif du projet

L'application répond à la question fondamentale : **"Qu'est-ce que ce but change concrètement ?"**

Elle permet de :
- Visualiser les classements de groupes en temps réel
- Comprendre l'impact des résultats sur les positions des équipes
- Analyser les scénarios de qualification
- Suivre les risques disciplinaires (cartons, suspensions)

## Architecture

Le projet suit une architecture moderne avec séparation claire entre backend et frontend :

```
footimpact/
├── backend/           # API FastAPI
│   ├── app/
│   │   ├── api/       # Endpoints REST
│   │   ├── models/    # Modèles SQLAlchemy
│   │   ├── schemas/   # Schémas Pydantic
│   │   ├── services/  # Services métier
│   │   ├── main.py    # Point d'entrée de l'application
│   │   ├── config.py  # Configuration
│   │   └── database.py # Connexion à la base de données
│   └── requirements.txt
├── frontend/          # Application React
├── data/              # Fichiers CSV d'exemple
├── docker/            # Configuration Docker (optionnel)
└── README.md
```

## Stack technique

### Backend
- **Python** : Langage principal
- **FastAPI** : Framework API REST
- **SQLAlchemy** : ORM pour la base de données
- **Pydantic** : Validation des données
- **Pandas & NumPy** : Analyse de données
- **SQLite** : Base de données

### Frontend
- **React** : Bibliothèque UI
- **React Router** : Gestion des routes
- **Bootstrap** : Framework CSS
- **Axios** : Client HTTP

## Installation et lancement

### Prérequis
- Python 3.8+
- Node.js 14+
- npm ou yarn

### Backend

1. Installer les dépendances Python :
```bash
cd backend
pip install -r requirements.txt
```

2. Initialiser la base de données avec les données officielles de la CAN 2025 :
```bash
cd backend
python -m app.init_can2025_official
```

Ou utiliser les données d'exemple de la Coupe du Monde :
```bash
cd backend
python -m app.init_data
```

3. Lancer le serveur FastAPI :
```bash
cd backend
uvicorn app.main:app --reload
```

Le serveur backend sera accessible à l'adresse : http://localhost:8000

La documentation Swagger de l'API est disponible à : http://localhost:8000/docs

### Frontend

1. Installer les dépendances JavaScript :
```bash
cd frontend
npm install
```

2. Lancer l'application React :
```bash
cd frontend
npm start
```

L'application frontend sera accessible à l'adresse : http://localhost:3000

## Fonctionnalités principales

### 1. Classements de groupes
- Visualisation des classements par groupe
- Calcul automatique des points, différence de buts, etc.
- Application des règles de tie-breakers

### 2. Analyse des matchs
- Liste des matchs par groupe ou par équipe
- Détail des matchs avec impact sur le classement
- Historique des résultats

### 3. Simulateur de résultats
- Simulation de scores alternatifs
- Analyse de l'impact sur les classements
- Visualisation des changements de position

### 4. Scénarios de qualification
- Détermination du statut de qualification des équipes
- Calcul des points nécessaires pour se qualifier
- Analyse des matchs restants

### 5. Gestion de la discipline
- Suivi des cartons jaunes et rouges
- Calcul des suspensions automatiques
- Analyse des risques de suspension

## API REST

L'API expose les endpoints suivants :

- `GET /api/v1/groups` : Liste des groupes
- `GET /api/v1/standings` : Classements
- `GET /api/v1/matches` : Liste des matchs
- `GET /api/v1/match/{id}` : Détail d'un match
- `POST /api/v1/simulate` : Simulation de résultat
- `GET /api/v1/qualification` : Statuts de qualification
- `GET /api/v1/discipline` : Données disciplinaires

## Structure des données

### Modèles principaux
- **Group** : Groupe de compétition
- **Team** : Équipe de football
- **Match** : Rencontre entre deux équipes
- **Standing** : Position au classement
- **Discipline** : Suivi disciplinaire
- **Rule** : Règles de compétition

### Données officielles de la CAN 2025
Le projet inclut des données officielles de la Coupe d'Afrique des Nations 2025 :
- 6 groupes (A à F)
- 24 équipes
- 45 matchs avec résultats

#### Sources des données
- **Données de base** (équipes, groupes, format de compétition) : Communiqués officiels de la CAF, Wikipédia
- **Résultats des matchs** : Sources publiques (Flashscore)
- **Classements et analyses** : Calculés par FootImpact à partir du règlement officiel de la CAF

#### Distinction entre données officielles et calculées
- **Données officielles** : Équipes, groupes, résultats des matchs, règlement de la compétition
- **Données calculées** : Classements, scénarios de qualification, analyses d'impact

## Limites et hypothèses

- L'application se concentre sur la phase de groupes des compétitions
- Les règles de qualification sont simplifiées (2 équipes qualifiées par groupe)
- Les règles disciplinaires suivent un modèle standard (2 jaunes = suspension)
- Les données sont statiques et chargées depuis des fichiers CSV

## Développement futur

Axes d'amélioration possibles :
- Ajout de phases à élimination directe
- Intégration d'API externes pour données en temps réel
- Fonctionnalités de prédiction basées sur des modèles statistiques
- Support pour différents formats de compétition

## Licence

Ce projet est distribué sous licence MIT.

## Contact

Pour toute question ou suggestion concernant ce projet, veuillez ouvrir une issue sur GitHub.