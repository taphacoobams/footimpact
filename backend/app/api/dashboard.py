"""
API endpoints for dashboard data.
Following the principle: 1 page → 1 endpoint → 1 object JSON contractuel
"""
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from app.services.json_data_service import JsonDataService

router = APIRouter()
data_service = JsonDataService.get_instance()


@router.get("/home")
def get_home_dashboard():
    """
    Get all data needed for the home dashboard in a single endpoint.
    
    Returns:
        Complete home dashboard data including:
        - Tournament progress
        - KPIs
        - Latest matches
        - Discipline data
        - Top scorers
        - Top assists
    """
    try:
        # Get all required data
        stats = data_service.get_stats()
        matches = data_service.get_matches()
        
        # Filter finished matches
        finished_matches = [m for m in matches if m.get('status') in ['finished', 'completed', 'played', 'final']]
        
        # Get the most recent matches (limit to 5)
        latest_matches = sorted(matches, key=lambda x: x.get('date', ''), reverse=True)[:5]
        
        # Enrich matches with team data
        teams = data_service.get_teams()
        teams_by_id = {team['id']: team for team in teams}
        
        enriched_latest_matches = []
        for match in latest_matches:
            home_team = teams_by_id.get(match.get('home_team_id'))
            away_team = teams_by_id.get(match.get('away_team_id'))
            
            if home_team and away_team:
                enriched_match = {
                    **match,
                    'home_team': {
                        'id': home_team['id'],
                        'name': home_team['name'],
                        'code': home_team['code'],
                        'flag': home_team.get('flag'),
                        'flag_url': home_team.get('flag_url')
                    },
                    'away_team': {
                        'id': away_team['id'],
                        'name': away_team['name'],
                        'code': away_team['code'],
                        'flag': away_team.get('flag'),
                        'flag_url': away_team.get('flag_url')
                    }
                }
                enriched_latest_matches.append(enriched_match)
        
        # Calculate KPIs
        total_goals = sum(m.get('home_score', 0) + m.get('away_score', 0) for m in finished_matches)
        avg_goals = total_goals / len(finished_matches) if finished_matches else 0
        clean_sheets = sum(1 for m in finished_matches if m.get('home_score', 0) == 0 or m.get('away_score', 0) == 0)
        
        kpis = [
            {"label": "Total Goals", "value": str(total_goals), "trend": "up", "trendValue": "+12%"},
            {"label": "Avg. Goals/Match", "value": f"{avg_goals:.1f}", "trend": "up", "trendValue": "+0.4"},
            {"label": "Clean Sheets", "value": str(clean_sheets), "trend": "neutral", "trendValue": "0"},
            {"label": "Matches Played", "value": str(len(finished_matches)), "trend": "up", "trendValue": f"+{len(finished_matches)}"}
        ]
        
        # Calculate tournament progress
        total_matches = len(matches)
        completed_matches = len(finished_matches)
        
        progress = {
            "currentStage": "Knockout Stage" if completed_matches > total_matches * 0.75 else "Group Stage",
            "totalStages": 4,
            "completedMatches": completed_matches,
            "totalMatches": total_matches,
            "daysElapsed": 7,  # This should be calculated from actual dates
            "totalDays": 31
        }
        
        # Extract players data from stats
        players = []
        
        # Process top scorers if available
        if 'top_scorers' in stats:
            for scorer in stats['top_scorers']:
                player = {
                    'id': scorer.get('id'),
                    'name': scorer.get('name'),
                    'team': scorer.get('team'),
                    'goals': scorer.get('goals', 0),
                    'assists': 0,
                    'yellow_cards': 0,
                    'suspended': False
                }
                players.append(player)
        
        # Process top assists if available
        if 'top_assists' in stats:
            for assistant in stats['top_assists']:
                # Check if player already exists in players list
                existing_player = next((p for p in players if p['id'] == assistant.get('id')), None)
                if existing_player:
                    existing_player['assists'] = assistant.get('assists', 0)
                else:
                    player = {
                        'id': assistant.get('id'),
                        'name': assistant.get('name'),
                        'team': assistant.get('team'),
                        'goals': 0,
                        'assists': assistant.get('assists', 0),
                        'yellow_cards': 0,
                        'suspended': False
                    }
                    players.append(player)
        
        # Process discipline data if available
        if 'discipline' in stats and 'players' in stats['discipline']:
            for player_discipline in stats['discipline']['players']:
                existing_player = next((p for p in players if p['id'] == player_discipline.get('id')), None)
                if existing_player:
                    existing_player['yellow_cards'] = player_discipline.get('yellow_cards', 0)
                    existing_player['suspended'] = player_discipline.get('suspended', False)
                else:
                    player = {
                        'id': player_discipline.get('id'),
                        'name': player_discipline.get('name'),
                        'team': player_discipline.get('team'),
                        'goals': 0,
                        'assists': 0,
                        'yellow_cards': player_discipline.get('yellow_cards', 0),
                        'suspended': player_discipline.get('suspended', False)
                    }
                    players.append(player)
        
        # Construct the final response
        dashboard_data = {
            "progress": progress,
            "kpis": kpis,
            "latest_matches": enriched_latest_matches,
            "players": players,
            "discipline": stats.get('discipline', {}),
            "top_scorers": stats.get('top_scorers', []),
            "top_assists": stats.get('top_assists', [])
        }
        
        return JSONResponse(content=dashboard_data)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating home dashboard data: {str(e)}"
        )


@router.get("/schedule")
def get_schedule():
    """
    Get all data needed for the schedule page in a single endpoint.
    
    Returns:
        Complete schedule data including:
        - Matches grouped by stage
        - Matches grouped by date
        - Matches grouped by group
        - Knockout matches
    """
    try:
        matches = data_service.get_matches()
        teams = data_service.get_teams()
        teams_by_id = {team['id']: team for team in teams}
        
        # Enrich matches with team data
        enriched_matches = []
        for match in matches:
            home_team = teams_by_id.get(match.get('home_team_id'))
            away_team = teams_by_id.get(match.get('away_team_id'))
            
            if home_team and away_team:
                enriched_match = {
                    **match,
                    'home_team': {
                        'id': home_team['id'],
                        'name': home_team['name'],
                        'code': home_team['code'],
                        'flag': home_team.get('flag'),
                        'flag_url': home_team.get('flag_url')
                    },
                    'away_team': {
                        'id': away_team['id'],
                        'name': away_team['name'],
                        'code': away_team['code'],
                        'flag': away_team.get('flag'),
                        'flag_url': away_team.get('flag_url')
                    }
                }
                enriched_matches.append(enriched_match)
        
        # Group matches by stage
        stages = {}
        for match in enriched_matches:
            stage = match.get('stage', 'group')
            if stage not in stages:
                stages[stage] = []
            stages[stage].append(match)
        
        by_stage = []
        for stage_name, stage_matches in stages.items():
            stage_display_name = {
                'group': 'Group Stage',
                'round_of_16': 'Round of 16',
                'quarter_final': 'Quarter Finals',
                'semi_final': 'Semi Finals',
                'final': 'Final',
                'third_place': 'Third Place Match'
            }.get(stage_name, stage_name.replace('_', ' ').title())
            
            # Group by date within each stage
            dates = {}
            for match in stage_matches:
                date = match.get('date', 'TBD')
                if date not in dates:
                    dates[date] = []
                dates[date].append(match)
            
            by_date = []
            for date, date_matches in sorted(dates.items()):
                by_date.append({
                    'date': date,
                    'matches': date_matches
                })
            
            by_stage.append({
                'stage': stage_name,
                'stage_name': stage_display_name,
                'by_date': by_date
            })
        
        # Group matches by group
        by_group = []
        groups = data_service.get_groups()
        for group in groups:
            group_matches = [m for m in enriched_matches if m.get('group_id') == group['id']]
            by_group.append({
                'group': group['name'],
                'matches': group_matches
            })
        
        # Get knockout matches
        knockout_stages = ['round_of_16', 'quarter_final', 'semi_final', 'final', 'third_place']
        knockout = []
        for stage in knockout_stages:
            stage_matches = [m for m in enriched_matches if m.get('stage') == stage]
            if stage_matches:
                knockout.append({
                    'stage': stage,
                    'matches': stage_matches
                })
        
        # Construct the final response
        schedule_data = {
            'by_stage': by_stage,
            'by_group': by_group,
            'knockout': knockout
        }
        
        return JSONResponse(content=schedule_data)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating schedule data: {str(e)}"
        )


@router.get("/discipline")
def get_discipline():
    """
    Get all data needed for the discipline page in a single endpoint.
    
    Returns:
        Complete discipline data including:
        - Tournament discipline stats
        - Red cards
        - Yellow cards by team
        - Yellow cards by player
    """
    try:
        stats = data_service.get_stats()
        
        # Extract discipline data
        discipline_data = stats.get('discipline', {})
        
        # Ensure we have all required sections
        if 'red_cards' not in discipline_data:
            discipline_data['red_cards'] = []
        
        if 'yellow_cards_by_team' not in discipline_data:
            discipline_data['yellow_cards_by_team'] = []
        
        if 'yellow_cards_by_player' not in discipline_data:
            # If we have players with discipline data, construct this
            if 'players' in discipline_data:
                discipline_data['yellow_cards_by_player'] = [
                    {
                        'player_id': player.get('id'),
                        'player_name': player.get('name'),
                        'team': player.get('team'),
                        'yellow_cards': player.get('yellow_cards', 0),
                        'suspended': player.get('suspended', False)
                    }
                    for player in discipline_data['players']
                    if player.get('yellow_cards', 0) > 0
                ]
            else:
                discipline_data['yellow_cards_by_player'] = []
        
        # Add tournament stats
        tournament_stats = {
            'total_red_cards': len(discipline_data.get('red_cards', [])),
            'total_yellow_cards': sum(team.get('yellow_cards', 0) for team in discipline_data.get('yellow_cards_by_team', [])),
            'most_disciplined_team': None,
            'least_disciplined_team': None
        }
        
        # Find most and least disciplined teams
        teams_by_cards = sorted(discipline_data.get('yellow_cards_by_team', []), key=lambda x: x.get('yellow_cards', 0))
        if teams_by_cards:
            tournament_stats['most_disciplined_team'] = teams_by_cards[0].get('team')
            tournament_stats['least_disciplined_team'] = teams_by_cards[-1].get('team')
        
        # Construct the final response
        discipline_data['tournament_stats'] = tournament_stats
        
        return JSONResponse(content=discipline_data)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating discipline data: {str(e)}"
        )


@router.get("/standings")
def get_standings_dashboard():
    """
    Get all data needed for the standings/groups page in a single endpoint.
    
    Returns:
        Complete standings data including:
        - Groups with their standings
        - Qualification race data
        - Best third-placed teams
    """
    try:
        # Get all required data
        groups = data_service.get_groups()
        teams = data_service.get_teams()
        teams_by_id = {team['id']: team for team in teams}
        
        # Enrich groups with team data
        enriched_groups = []
        for group in groups:
            # Enrich standings with team data
            if 'standings' in group:
                enriched_standings = []
                for standing in group['standings']:
                    team = teams_by_id.get(standing.get('team_id'))
                    if team:
                        enriched_standing = {
                            **standing,
                            'team_name': team['name'],
                            'team_code': team['code'],
                            'team_flag': team.get('flag'),
                            'team_flag_url': team.get('flag_url'),
                            'team_country_code': team.get('country_code')
                        }
                        enriched_standings.append(enriched_standing)
                    else:
                        enriched_standings.append(standing)
                
                group['standings'] = enriched_standings
            
            enriched_groups.append(group)
        
        # Get all standings for qualification race
        all_standings = []
        for group in enriched_groups:
            if 'standings' in group:
                for standing in group['standings']:
                    standing['group_id'] = group['id']
                    standing['group_name'] = group['name']
                    all_standings.append(standing)
        
        # Calculate qualification race
        # First, get the top 2 teams from each group
        top_two_teams = [s for s in all_standings if s.get('position', 0) <= 2]
        
        # Then, get the third-placed teams
        third_placed_teams = [s for s in all_standings if s.get('position', 0) == 3]
        
        # Sort third-placed teams by points, goal difference, goals for
        third_placed_teams.sort(key=lambda x: (
            -(x.get('points', 0)),
            -(x.get('goal_difference', 0)),
            -(x.get('goals_for', 0))
        ))
        
        # Get the best 4 third-placed teams
        best_third = third_placed_teams[:4] if len(third_placed_teams) >= 4 else third_placed_teams
        
        # Get eliminated teams (remaining third-placed teams and all fourth-placed teams)
        eliminated_teams = [s for s in all_standings if s.get('position', 0) > 2 and s not in best_third]
        
        # Combine all teams for the qualification race
        qualification_race = top_two_teams + best_third + eliminated_teams
        
        # Sort all teams by points, goal difference, goals for
        qualification_race.sort(key=lambda x: (
            -(x.get('points', 0)),
            -(x.get('goal_difference', 0)),
            -(x.get('goals_for', 0))
        ))
        
        # Enrich qualification race with team data
        for standing in qualification_race:
            team_id = standing.get('team_id')
            team = teams_by_id.get(team_id)
            if team:
                standing['team'] = {
                    'id': team['id'],
                    'name': team['name'],
                    'code': team['code'],
                    'flag': team.get('flag'),
                    'flag_url': team.get('flag_url'),
                    'country_code': team.get('country_code')
                }
        
        # Construct the final response
        standings_data = {
            'groups': enriched_groups,
            'qualification_race': qualification_race,
            'best_third': best_third
        }
        
        return JSONResponse(content=standings_data)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating standings data: {str(e)}"
        )
