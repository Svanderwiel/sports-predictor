"""
Unit tests for database operations.
"""

import pytest
import os
import tempfile
from datetime import datetime

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database.schema import DatabaseSchema
from src.database.db_manager import DatabaseManager


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def db_manager(temp_db):
    """Create a database manager with temporary database."""
    return DatabaseManager(temp_db)


class TestDatabaseSchema:
    """Test database schema operations."""

    def test_create_tables(self, temp_db):
        """Test that all tables are created successfully."""
        schema = DatabaseSchema(temp_db)
        schema.create_tables()

        assert schema.verify_schema()

    def test_reset_database(self, temp_db):
        """Test database reset functionality."""
        schema = DatabaseSchema(temp_db)
        schema.create_tables()
        schema.reset_database()

        assert schema.verify_schema()


class TestTeamOperations:
    """Test team-related database operations."""

    def test_insert_team(self, db_manager):
        """Test inserting a single team."""
        team_data = {
            'team_id': 1,
            'name': 'Test Team',
            'abbreviation': 'TST',
            'short_name': 'Test',
            'location': 'Test City',
            'color': '000000',
            'alternate_color': 'FFFFFF',
            'logo': 'http://example.com/logo.png'
        }

        db_manager.insert_team(team_data)
        teams_df = db_manager.get_all_teams()

        assert len(teams_df) == 1
        assert teams_df.iloc[0]['name'] == 'Test Team'

    def test_insert_teams_bulk(self, db_manager):
        """Test bulk team insertion."""
        teams = [
            {
                'team_id': 1,
                'name': 'Team 1',
                'abbreviation': 'TM1',
            },
            {
                'team_id': 2,
                'name': 'Team 2',
                'abbreviation': 'TM2',
            }
        ]

        count = db_manager.insert_teams_bulk(teams)
        assert count == 2

        teams_df = db_manager.get_all_teams()
        assert len(teams_df) == 2

    def test_get_team_by_id(self, db_manager):
        """Test retrieving a specific team."""
        team_data = {
            'team_id': 5,
            'name': 'Specific Team',
            'abbreviation': 'SPT',
        }

        db_manager.insert_team(team_data)
        team = db_manager.get_team_by_id(5)

        assert team is not None
        assert team['name'] == 'Specific Team'


class TestGameOperations:
    """Test game-related database operations."""

    @pytest.fixture
    def setup_teams(self, db_manager):
        """Setup some teams for game testing."""
        teams = [
            {'team_id': 1, 'name': 'Home Team', 'abbreviation': 'HOM'},
            {'team_id': 2, 'name': 'Away Team', 'abbreviation': 'AWY'}
        ]
        db_manager.insert_teams_bulk(teams)

    def test_insert_game(self, db_manager, setup_teams):
        """Test inserting a single game."""
        game_data = {
            'event_id': 'game123',
            'season': 2024,
            'week': 1,
            'season_type': 2,
            'date': '2024-09-08T17:00:00Z',
            'home_team_id': 1,
            'away_team_id': 2,
            'home_score': 24,
            'away_score': 17,
            'is_completed': True,
            'status': 'Final',
            'venue': 'Test Stadium',
            'name': 'Home Team vs Away Team'
        }

        db_manager.insert_game(game_data)
        games_df = db_manager.get_games()

        assert len(games_df) == 1
        assert games_df.iloc[0]['home_score'] == 24

    def test_get_completed_games(self, db_manager, setup_teams):
        """Test filtering completed games."""
        games = [
            {
                'event_id': 'game1',
                'season': 2024,
                'week': 1,
                'season_type': 2,
                'date': '2024-09-08T17:00:00Z',
                'home_team_id': 1,
                'away_team_id': 2,
                'home_score': 24,
                'away_score': 17,
                'is_completed': True,
                'status': 'Final',
                'name': 'Game 1'
            },
            {
                'event_id': 'game2',
                'season': 2024,
                'week': 2,
                'season_type': 2,
                'date': '2024-09-15T17:00:00Z',
                'home_team_id': 1,
                'away_team_id': 2,
                'is_completed': False,
                'status': 'Scheduled',
                'name': 'Game 2'
            }
        ]

        db_manager.insert_games_bulk(games)
        completed_games = db_manager.get_games(completed_only=True)

        assert len(completed_games) == 1
        assert completed_games.iloc[0]['is_completed'] == 1


class TestPredictionOperations:
    """Test prediction-related database operations."""

    @pytest.fixture
    def setup_data(self, db_manager):
        """Setup teams and games for prediction testing."""
        teams = [
            {'team_id': 1, 'name': 'Team 1', 'abbreviation': 'TM1'},
            {'team_id': 2, 'name': 'Team 2', 'abbreviation': 'TM2'}
        ]
        db_manager.insert_teams_bulk(teams)

        game_data = {
            'event_id': 'game123',
            'season': 2024,
            'week': 1,
            'season_type': 2,
            'date': '2024-09-08T17:00:00Z',
            'home_team_id': 1,
            'away_team_id': 2,
            'is_completed': False,
            'status': 'Scheduled',
            'name': 'Game'
        }
        db_manager.insert_game(game_data)

    def test_insert_prediction(self, db_manager, setup_data):
        """Test inserting a prediction."""
        prediction_data = {
            'game_id': 'game123',
            'predicted_winner_id': 1,
            'predicted_loser_id': 2,
            'confidence': 0.75,
            'model_version': 'v1.0'
        }

        prediction_id = db_manager.insert_prediction(prediction_data)
        assert prediction_id > 0

        predictions_df = db_manager.get_predictions()
        assert len(predictions_df) == 1
        assert predictions_df.iloc[0]['confidence'] == 0.75


class TestModelMetrics:
    """Test model metrics operations."""

    def test_insert_model_metrics(self, db_manager):
        """Test inserting model performance metrics."""
        metrics_data = {
            'model_version': 'v1.0',
            'model_type': 'logistic_regression',
            'accuracy': 0.65,
            'precision': 0.70,
            'recall': 0.60,
            'f1_score': 0.65,
            'train_size': 100,
            'test_size': 30,
            'notes': 'Initial model'
        }

        metric_id = db_manager.insert_model_metrics(metrics_data)
        assert metric_id > 0

        metrics_df = db_manager.get_model_metrics()
        assert len(metrics_df) == 1
        assert metrics_df.iloc[0]['accuracy'] == 0.65

    def test_get_latest_model_version(self, db_manager):
        """Test retrieving the latest model version."""
        # Insert multiple model versions
        for i in range(3):
            metrics = {
                'model_version': f'v{i}.0',
                'model_type': 'logistic_regression',
                'accuracy': 0.5 + (i * 0.05)
            }
            db_manager.insert_model_metrics(metrics)

        latest_version = db_manager.get_latest_model_version()
        assert latest_version == 'v2.0'
