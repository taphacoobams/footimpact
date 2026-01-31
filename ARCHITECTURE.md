# Architecture FootImpact

## Principe fondamental

L'architecture de FootImpact suit le principe :

> **1 page → 1 endpoint backend → 1 objet JSON contractuel → 0 calcul métier côté frontend**

Cette approche garantit une application robuste, maintenable et prévisible.

## Structure API

```
/api
 ├── /dashboard
 │    ├── /home           🆕 Données complètes pour la page d'accueil
 │    ├── /schedule       🆕 Données complètes pour le calendrier
 │    ├── /discipline     🆕 Données complètes pour la discipline
 │    └── /standings      🆕 Données complètes pour les groupes et classements
 ├── /matches/{id}        ✅ Détails d'un match spécifique
```

## Contrats API

### 1. `/dashboard/home`

Fournit toutes les données nécessaires pour la page d'accueil en un seul appel.

```json
{
  "progress": {
    "currentStage": "Group Stage",
    "totalStages": 4,
    "completedMatches": 24,
    "totalMatches": 52,
    "daysElapsed": 7,
    "totalDays": 31
  },
  "kpis": [
    {
      "label": "Total Goals",
      "value": "64",
      "trend": "up",
      "trendValue": "+12%"
    },
    ...
  ],
  "latest_matches": [
    {
      "id": 1,
      "date": "2025-01-14",
      "venue": "Stade de Marrakech",
      "status": "finished",
      "home_score": 2,
      "away_score": 1,
      "home_team": {
        "id": 1,
        "name": "Maroc",
        "code": "MAR",
        "flag": "/flags/mar.png",
        "flag_url": "https://flagcdn.com/w80/ma.png"
      },
      "away_team": {
        "id": 2,
        "name": "Mali",
        "code": "MLI",
        "flag": "/flags/mli.png",
        "flag_url": "https://flagcdn.com/w80/ml.png"
      }
    },
    ...
  ],
  "players": [
    {
      "id": 1,
      "name": "Player Name",
      "team": "Team Name",
      "goals": 3,
      "assists": 2,
      "yellow_cards": 1,
      "suspended": false
    },
    ...
  ],
  "discipline": {
    "red_cards": [...],
    "yellow_cards_by_team": [...],
    "yellow_cards_by_player": [...]
  },
  "top_scorers": [...],
  "top_assists": [...]
}
```

### 2. `/dashboard/schedule`

Fournit toutes les données nécessaires pour la page de calendrier en un seul appel.

```json
{
  "by_stage": [
    {
      "stage": "group",
      "stage_name": "Group Stage",
      "by_date": [
        {
          "date": "2025-01-14",
          "matches": [...]
        },
        ...
      ]
    },
    ...
  ],
  "by_group": [
    {
      "group": "A",
      "matches": [...]
    },
    ...
  ],
  "knockout": [
    {
      "stage": "quarter_final",
      "matches": [...]
    },
    ...
  ]
}
```

### 3. `/dashboard/discipline`

Fournit toutes les données nécessaires pour la page de discipline en un seul appel.

```json
{
  "tournament_stats": {
    "total_red_cards": 5,
    "total_yellow_cards": 48,
    "most_disciplined_team": "Sénégal",
    "least_disciplined_team": "Maroc"
  },
  "red_cards": [
    {
      "player_name": "Player Name",
      "team": "Team Name",
      "match": "Team A vs Team B",
      "minute": 67,
      "reason": "Tackle violent"
    },
    ...
  ],
  "yellow_cards_by_team": [
    {
      "team": "Team Name",
      "yellow_cards": 8,
      "suspended_players": 1
    },
    ...
  ],
  "yellow_cards_by_player": [
    {
      "player_id": 1,
      "player_name": "Player Name",
      "team": "Team Name",
      "yellow_cards": 2,
      "suspended": false
    },
    ...
  ]
}
```

### 4. `/dashboard/standings`

Fournit toutes les données nécessaires pour la page des groupes et classements en un seul appel.

```json
{
  "groups": [
    {
      "id": 1,
      "name": "A",
      "standings": [
        {
          "team_id": 1,
          "position": 1,
          "played": 3,
          "won": 2,
          "drawn": 1,
          "lost": 0,
          "goals_for": 5,
          "goals_against": 2,
          "goal_difference": 3,
          "points": 7,
          "team_name": "Maroc",
          "team_code": "MAR",
          "team_flag": "/flags/mar.png",
          "team_flag_url": "https://flagcdn.com/w80/ma.png",
          "team_country_code": "ma"
        },
        ...
      ]
    },
    ...
  ],
  "qualification_race": [
    {
      "team_id": 1,
      "position": 1,
      "played": 3,
      "won": 2,
      "drawn": 1,
      "lost": 0,
      "goals_for": 5,
      "goals_against": 2,
      "goal_difference": 3,
      "points": 7,
      "group_id": 1,
      "group_name": "A",
      "team": {
        "id": 1,
        "name": "Maroc",
        "code": "MAR",
        "flag": "/flags/mar.png",
        "flag_url": "https://flagcdn.com/w80/ma.png",
        "country_code": "ma"
      }
    },
    ...
  ],
  "best_third": [
    {
      "team_id": 3,
      "position": 3,
      "played": 3,
      "won": 1,
      "drawn": 1,
      "lost": 1,
      "goals_for": 3,
      "goals_against": 3,
      "goal_difference": 0,
      "points": 4,
      "group_id": 1,
      "group_name": "A"
    },
    ...
  ]
}
```

## Architecture Frontend

### Avant

```
Frontend                                Backend
┌─────────────────┐                   ┌─────────────────┐
│                 │                   │                 │
│  HomePage       │◄──── /stats ──────┤                 │
│                 │◄─── /matches ─────┤                 │
│                 │◄─── /progress ────┤                 │
│                 │◄─── /standings ───┤                 │
│                 │                   │                 │
└─────────────────┘                   │                 │
┌─────────────────┐                   │                 │
│                 │                   │                 │
│  SchedulePage   │◄─── /matches ─────┤     API        │
│                 │                   │                 │
└─────────────────┘                   │                 │
┌─────────────────┐                   │                 │
│                 │                   │                 │
│  DisciplinePage │◄─── /stats ───────┤                 │
│                 │                   │                 │
└─────────────────┘                   │                 │
┌─────────────────┐                   │                 │
│                 │                   │                 │
│  GroupsPage     │◄─── /groups ──────┤                 │
│                 │◄─── /standings ───┤                 │
│                 │                   │                 │
└─────────────────┘                   └─────────────────┘
```

### Après

```
Frontend                                Backend
┌─────────────────┐                   ┌─────────────────┐
│                 │                   │                 │
│  HomePage       │◄─ /dashboard/home ┤                 │
│                 │                   │                 │
└─────────────────┘                   │                 │
┌─────────────────┐                   │                 │
│                 │                   │                 │
│  SchedulePage   │◄ /dashboard/sched.┤                 │
│                 │                   │                 │
└─────────────────┘                   │     API        │
┌─────────────────┐                   │                 │
│                 │                   │                 │
│  DisciplinePage │◄ /dashboard/disci.┤                 │
│                 │                   │                 │
└─────────────────┘                   │                 │
┌─────────────────┐                   │                 │
│                 │                   │                 │
│  GroupsPage     │◄ /dashboard/stand.┤                 │
│                 │                   │                 │
└─────────────────┘                   └─────────────────┘
```

## Avantages de cette architecture

1. **Simplicité** : Le frontend est réduit à un simple affichage des données
2. **Robustesse** : Moins de points de défaillance
3. **Maintenabilité** : Séparation claire des responsabilités
4. **Performance** : Moins de requêtes HTTP
5. **Débogage facilité** : Un seul contrat JSON à vérifier par page
6. **Évolutivité** : Les modifications backend n'impactent pas le frontend tant que le contrat est respecté

## Comment étendre cette architecture

Pour ajouter une nouvelle page :

1. Créer un nouvel endpoint `/dashboard/[page-name]` dans le backend
2. Définir un contrat JSON clair pour cet endpoint
3. Créer un composant React qui consomme cet endpoint
4. Ajouter la route dans `App.js`

## Règles à respecter

1. **Aucun calcul métier dans le frontend** : Toute la logique métier doit être dans le backend
2. **Un seul endpoint par page** : Éviter les appels multiples
3. **Contrats JSON stables** : Ne pas modifier la structure sans mise à jour du frontend
4. **Données prêtes à l'affichage** : Le frontend ne doit pas avoir à transformer les données
