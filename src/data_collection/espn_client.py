"""
ESPN API Client for fetching NFL data.

This module provides a client for interacting with ESPN's unofficial NFL API
to fetch game schedules, scores, team data, and other NFL-related information.
"""

import logging
import time
from typing import Dict, List, Optional, Any
from datetime import datetime

import requests
import yaml


logger = logging.getLogger(__name__)


class ESPNClient:
    """
    Client for interacting with ESPN's unofficial NFL API.

    This client handles all HTTP requests to ESPN's API endpoints, including
    retry logic, error handling, and response parsing.
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the ESPN API client.

        Args:
            config_path: Path to the YAML configuration file
        """
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        self.base_url = self.config['espn_api']['base_url']
        self.core_url = self.config['espn_api']['core_url']
        self.timeout = self.config['espn_api']['timeout']
        self.retry_attempts = self.config['espn_api']['retry_attempts']
        self.retry_delay = self.config['espn_api']['retry_delay']

        logger.info(f"ESPN Client initialized with base URL: {self.base_url}")

    def _make_request(self, url: str, params: Optional[Dict] = None) -> Dict:
        """
        Make an HTTP GET request with retry logic.

        Args:
            url: The URL to request
            params: Optional query parameters

        Returns:
            The JSON response as a dictionary

        Raises:
            requests.RequestException: If the request fails after all retries
        """
        for attempt in range(self.retry_attempts):
            try:
                logger.debug(f"Making request to {url} (attempt {attempt + 1}/{self.retry_attempts})")
                response = requests.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()

                return response.json()

            except requests.RequestException as e:
                logger.warning(f"Request failed (attempt {attempt + 1}/{self.retry_attempts}): {e}")

                if attempt < self.retry_attempts - 1:
                    time.sleep(self.retry_delay)
                else:
                    logger.error(f"All retry attempts failed for URL: {url}")
                    raise

        return {}

    def get_scoreboard(self,
                      season_type: int = 2,
                      week: Optional[int] = None,
                      dates: Optional[str] = None) -> Dict:
        """
        Fetch NFL scoreboard data for a specific week or date range.

        Args:
            season_type: 1 for preseason, 2 for regular season, 3 for postseason
            week: Week number (optional, if not provided returns current week)
            dates: Date in YYYYMMDD format (optional)

        Returns:
            Dictionary containing scoreboard data
        """
        url = f"{self.base_url}/scoreboard"
        params = {}

        if dates:
            params['dates'] = dates
        if season_type:
            params['seasontype'] = season_type
        if week is not None:
            params['week'] = week

        logger.info(f"Fetching scoreboard for season_type={season_type}, week={week}")
        return self._make_request(url, params)

    def get_teams(self) -> Dict:
        """
        Fetch all NFL teams.

        Returns:
            Dictionary containing all team data
        """
        url = f"{self.base_url}/teams"
        logger.info("Fetching all NFL teams")
        return self._make_request(url)

    def get_team_details(self, team_id: int) -> Dict:
        """
        Fetch details for a specific team.

        Args:
            team_id: ESPN team ID

        Returns:
            Dictionary containing team details
        """
        url = f"{self.base_url}/teams/{team_id}"
        logger.info(f"Fetching details for team {team_id}")
        return self._make_request(url)

    def get_game_summary(self, event_id: str) -> Dict:
        """
        Fetch detailed summary for a specific game.

        Args:
            event_id: ESPN event/game ID

        Returns:
            Dictionary containing game summary data
        """
        url = f"{self.base_url}/summary"
        params = {'event': event_id}
        logger.info(f"Fetching game summary for event {event_id}")
        return self._make_request(url, params)

    def get_season_scoreboard(self,
                            season: int = 2024,
                            season_type: int = 2,
                            num_weeks: int = 18) -> List[Dict]:
        """
        Fetch scoreboard data for multiple weeks in a season.

        Args:
            season: Year of the season
            season_type: 1 for preseason, 2 for regular season, 3 for postseason
            num_weeks: Number of weeks to fetch

        Returns:
            List of scoreboard dictionaries for each week
        """
        logger.info(f"Fetching {num_weeks} weeks of data for {season} season")
        scoreboards = []

        for week in range(1, num_weeks + 1):
            try:
                scoreboard = self.get_scoreboard(season_type=season_type, week=week)
                scoreboards.append(scoreboard)

                # Small delay to avoid overwhelming the API
                time.sleep(0.5)

            except Exception as e:
                logger.error(f"Failed to fetch week {week}: {e}")
                continue

        return scoreboards

    def extract_games_from_scoreboard(self, scoreboard: Dict) -> List[Dict]:
        """
        Extract simplified game data from scoreboard response.

        Args:
            scoreboard: Raw scoreboard response from ESPN API

        Returns:
            List of simplified game dictionaries
        """
        games = []

        try:
            events = scoreboard.get('events', [])

            for event in events:
                game_data = self._parse_game_event(event)
                if game_data:
                    games.append(game_data)

        except Exception as e:
            logger.error(f"Error extracting games from scoreboard: {e}")

        return games

    def _parse_game_event(self, event: Dict) -> Optional[Dict]:
        """
        Parse a single game event from ESPN API response.

        Args:
            event: Raw event data from ESPN API

        Returns:
            Simplified game dictionary or None if parsing fails
        """
        try:
            competition = event['competitions'][0]
            competitors = competition['competitors']

            # Determine home and away teams
            home_team = next(c for c in competitors if c['homeAway'] == 'home')
            away_team = next(c for c in competitors if c['homeAway'] == 'away')

            # Extract scores (may be null for future games)
            home_score = int(home_team['score']) if home_team.get('score') else None
            away_score = int(away_team['score']) if away_team.get('score') else None

            # Determine game status
            status = competition['status']
            is_completed = status['type']['completed']

            game_data = {
                'event_id': event['id'],
                'date': event['date'],
                'name': event['name'],
                'short_name': event['shortName'],
                'season': event['season']['year'],
                'week': event.get('week', {}).get('number'),
                'season_type': event['season']['type'],
                'home_team_id': home_team['team']['id'],
                'home_team_name': home_team['team']['displayName'],
                'home_team_abbr': home_team['team']['abbreviation'],
                'home_score': home_score,
                'away_team_id': away_team['team']['id'],
                'away_team_name': away_team['team']['displayName'],
                'away_team_abbr': away_team['team']['abbreviation'],
                'away_score': away_score,
                'is_completed': is_completed,
                'status': status['type']['description'],
                'venue': competition.get('venue', {}).get('fullName'),
            }

            return game_data

        except Exception as e:
            logger.error(f"Error parsing game event: {e}")
            return None

    def extract_teams_from_response(self, teams_response: Dict) -> List[Dict]:
        """
        Extract simplified team data from teams response.

        Args:
            teams_response: Raw teams response from ESPN API

        Returns:
            List of simplified team dictionaries
        """
        teams = []

        try:
            sports = teams_response.get('sports', [])
            if not sports:
                return teams

            leagues = sports[0].get('leagues', [])
            if not leagues:
                return teams

            team_data = leagues[0].get('teams', [])

            for team_entry in team_data:
                team = team_entry.get('team', {})

                team_info = {
                    'team_id': team.get('id'),
                    'name': team.get('displayName'),
                    'abbreviation': team.get('abbreviation'),
                    'short_name': team.get('shortDisplayName'),
                    'location': team.get('location'),
                    'color': team.get('color'),
                    'alternate_color': team.get('alternateColor'),
                    'logo': team.get('logos', [{}])[0].get('href') if team.get('logos') else None,
                }

                teams.append(team_info)

        except Exception as e:
            logger.error(f"Error extracting teams from response: {e}")

        return teams
