"""
Service for loading and providing data from JSON files.
"""
import json
import os
from typing import Dict, List, Any, Optional

class JsonDataService:
    """Service for managing data from JSON files."""
    
    _instance = None
    _data_cache = {}
    
    @classmethod
    def get_instance(cls):
        """Get singleton instance of the service."""
        if cls._instance is None:
            cls._instance = JsonDataService()
        return cls._instance
    
    def __init__(self):
        """Initialize the service."""
        self._data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
    
    def _load_json_file(self, filename: str) -> Dict[str, Any]:
        """
        Load a JSON file from the data directory.
        
        Args:
            filename: Name of the JSON file
            
        Returns:
            Parsed JSON data
        """
        file_path = os.path.join(self._data_dir, filename)
        if not os.path.exists(file_path):
            return {}
        
        if filename not in self._data_cache:
            with open(file_path, 'r', encoding='utf-8') as file:
                self._data_cache[filename] = json.load(file)
        
        return self._data_cache[filename]
    
    def get_groups(self) -> List[Dict[str, Any]]:
        """
        Get all groups data.
        
        Returns:
            List of groups
        """
        data = self._load_json_file("groups.json")
        return data.get("groups", [])
    
    def get_group(self, group_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a specific group by ID.
        
        Args:
            group_id: ID of the group to retrieve
            
        Returns:
            Group data or None if not found
        """
        groups = self.get_groups()
        return next((g for g in groups if g["id"] == group_id), None)
    
    def get_teams(self) -> List[Dict[str, Any]]:
        """
        Get all teams data.
        
        Returns:
            List of teams with flag_url property
        """
        data = self._load_json_file("teams.json")
        teams = data.get("teams", [])
        
        # Add flag_url property to each team
        for team in teams:
            if "country_code" in team and team["country_code"]:
                team["flag_url"] = f"https://flagcdn.com/w80/{team['country_code'].lower()}.png"
            else:
                team["flag_url"] = "https://flagcdn.com/w80/xx.png"  # Fallback flag
        
        return teams
    
    def get_team(self, team_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a specific team by ID.
        
        Args:
            team_id: ID of the team to retrieve
            
        Returns:
            Team data or None if not found
        """
        teams = self.get_teams()  # This already adds flag_url
        return next((t for t in teams if t["id"] == team_id), None)
    
    def get_matches(self, group_id: Optional[int] = None, stage: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get matches data, optionally filtered by group or stage.
        
        Args:
            group_id: Optional filter by group ID
            stage: Optional filter by stage (group, round_of_16, quarter_final, semi_final, final, third_place)
            
        Returns:
            List of matches
        """
        all_matches = []
        
        # Load group matches if needed
        if group_id is not None or stage == "group" or stage is None:
            for group_letter in ["A", "B", "C", "D", "E", "F"]:
                filename = f"matches_group_{group_letter}.json"
                data = self._load_json_file(filename)
                matches = data.get("matches", [])
                
                # Filter by group if specified
                if group_id is not None:
                    matches = [m for m in matches if m.get("group_id") == group_id]
                
                all_matches.extend(matches)
        
        # Load knockout matches if needed
        if stage != "group" or stage is None:
            # Round of 16
            if stage is None or stage == "round_of_16":
                data = self._load_json_file("matches_knockout_round16.json")
                all_matches.extend(data.get("matches", []))
            
            # Quarter finals
            if stage is None or stage == "quarter_final":
                data = self._load_json_file("matches_knockout_quarterfinals.json")
                all_matches.extend(data.get("matches", []))
            
            # Semi finals
            if stage is None or stage == "semi_final":
                data = self._load_json_file("matches_knockout_semifinals.json")
                all_matches.extend(data.get("matches", []))
            
            # Finals
            if stage is None or stage == "final" or stage == "third_place":
                data = self._load_json_file("matches_knockout_finals.json")
                matches = data.get("matches", [])
                
                # Filter by specific final stage if needed
                if stage == "final":
                    matches = [m for m in matches if m.get("stage") == "final"]
                elif stage == "third_place":
                    matches = [m for m in matches if m.get("stage") == "third_place"]
                
                all_matches.extend(matches)
        
        return all_matches
    
    def get_match(self, match_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a specific match by ID.
        
        Args:
            match_id: ID of the match to retrieve
            
        Returns:
            Match data or None if not found
        """
        all_matches = self.get_matches()
        return next((m for m in all_matches if m["id"] == match_id), None)
    
    def get_standings(self, group_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get standings data, optionally filtered by group.
        
        Args:
            group_id: Optional filter by group ID
            
        Returns:
            List of standings
        """
        groups = self.get_groups()
        
        if group_id is not None:
            group = next((g for g in groups if g["id"] == group_id), None)
            if group:
                return group.get("standings", [])
            return []
        
        # Collect all standings from all groups
        all_standings = []
        for group in groups:
            standings = group.get("standings", [])
            # Add group_id to each standing for reference
            for standing in standings:
                standing["group_id"] = group["id"]
            all_standings.extend(standings)
        
        return all_standings
    
    def get_best_third(self) -> List[Dict[str, Any]]:
        """
        Get best third-placed teams data.
        
        Returns:
            List of best third-placed teams
        """
        data = self._load_json_file("groups.json")
        return data.get("best_third", [])
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get tournament statistics.
        
        Returns:
            Tournament statistics
        """
        return self._load_json_file("stats.json")
