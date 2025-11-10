"""
Database manager for CRUD operations on NFL prediction data.

This module provides a high-level interface for interacting with the database,
including methods for inserting, updating, querying, and deleting data.
"""

import sqlite3
import logging
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
from contextlib import contextmanager

import pandas as pd

from src.database.schema import DatabaseSchema


logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Manages all database operations for the NFL prediction system.

    This class provides CRUD operations for teams, games, predictions,
    and model metrics with proper transaction handling.
    """

    def __init__(self, db_path: str):
        """
        Initialize the database manager.

        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self.schema = DatabaseSchema(db_path)

        # Create tables if they don't exist
        self.schema.create_tables()

        logger.info(f"Database manager initialized: {db_path}")

    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections.

        Yields:
            sqlite3.Connection object

        Example:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM teams")
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()

    # ========== Team Operations ==========

    def insert_team(self, team_data: Dict[str, Any]) -> None:
        """
        Insert or update a team in the database.

        Args:
            team_data: Dictionary containing team information
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO teams
                (team_id, name, abbreviation, short_name, location, color, alternate_color, logo, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (
                team_data['team_id'],
                team_data['name'],
                team_data['abbreviation'],
                team_data.get('short_name'),
                team_data.get('location'),
                team_data.get('color'),
                team_data.get('alternate_color'),
                team_data.get('logo'),
            ))

            logger.debug(f"Inserted/updated team: {team_data['name']}")

    def insert_teams_bulk(self, teams: List[Dict[str, Any]]) -> int:
        """
        Insert multiple teams in a single transaction.

        Args:
            teams: List of team dictionaries

        Returns:
            Number of teams inserted
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            count = 0

            for team in teams:
                cursor.execute("""
                    INSERT OR REPLACE INTO teams
                    (team_id, name, abbreviation, short_name, location, color, alternate_color, logo, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (
                    team['team_id'],
                    team['name'],
                    team['abbreviation'],
                    team.get('short_name'),
                    team.get('location'),
                    team.get('color'),
                    team.get('alternate_color'),
                    team.get('logo'),
                ))
                count += 1

            logger.info(f"Inserted {count} teams")
            return count

    def get_all_teams(self) -> pd.DataFrame:
        """
        Retrieve all teams from the database.

        Returns:
            DataFrame containing all teams
        """
        with self.get_connection() as conn:
            df = pd.read_sql_query("SELECT * FROM teams ORDER BY name", conn)
            logger.debug(f"Retrieved {len(df)} teams")
            return df

    def get_team_by_id(self, team_id: int) -> Optional[Dict]:
        """
        Retrieve a specific team by ID.

        Args:
            team_id: Team ID to retrieve

        Returns:
            Team dictionary or None if not found
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM teams WHERE team_id = ?", (team_id,))
            row = cursor.fetchone()

            if row:
                return dict(row)
            return None

    # ========== Game Operations ==========

    def insert_game(self, game_data: Dict[str, Any]) -> None:
        """
        Insert or update a game in the database.

        Args:
            game_data: Dictionary containing game information
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO games
                (game_id, event_id, season, week, season_type, game_date,
                 home_team_id, away_team_id, home_score, away_score,
                 is_completed, status, venue, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (
                game_data['event_id'],  # Using event_id as game_id
                game_data['event_id'],
                game_data['season'],
                game_data.get('week'),
                game_data['season_type'],
                game_data['date'],
                game_data['home_team_id'],
                game_data['away_team_id'],
                game_data.get('home_score'),
                game_data.get('away_score'),
                game_data['is_completed'],
                game_data.get('status'),
                game_data.get('venue'),
            ))

            logger.debug(f"Inserted/updated game: {game_data['name']}")

    def insert_games_bulk(self, games: List[Dict[str, Any]]) -> int:
        """
        Insert multiple games in a single transaction.

        Args:
            games: List of game dictionaries

        Returns:
            Number of games inserted
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            count = 0

            for game in games:
                cursor.execute("""
                    INSERT OR REPLACE INTO games
                    (game_id, event_id, season, week, season_type, game_date,
                     home_team_id, away_team_id, home_score, away_score,
                     is_completed, status, venue, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (
                    game['event_id'],
                    game['event_id'],
                    game['season'],
                    game.get('week'),
                    game['season_type'],
                    game['date'],
                    game['home_team_id'],
                    game['away_team_id'],
                    game.get('home_score'),
                    game.get('away_score'),
                    game['is_completed'],
                    game.get('status'),
                    game.get('venue'),
                ))
                count += 1

            logger.info(f"Inserted {count} games")
            return count

    def get_games(self,
                 season: Optional[int] = None,
                 week: Optional[int] = None,
                 completed_only: bool = False) -> pd.DataFrame:
        """
        Retrieve games from the database with optional filters.

        Args:
            season: Filter by season year
            week: Filter by week number
            completed_only: Only return completed games

        Returns:
            DataFrame containing filtered games
        """
        query = "SELECT * FROM games WHERE 1=1"
        params = []

        if season:
            query += " AND season = ?"
            params.append(season)

        if week is not None:
            query += " AND week = ?"
            params.append(week)

        if completed_only:
            query += " AND is_completed = 1"

        query += " ORDER BY game_date"

        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=params)
            logger.debug(f"Retrieved {len(df)} games")
            return df

    def get_completed_games_for_training(self,
                                        season: int = 2024,
                                        min_week: int = 1,
                                        max_week: Optional[int] = None) -> pd.DataFrame:
        """
        Retrieve completed games suitable for model training.

        Args:
            season: Season year
            min_week: Minimum week number
            max_week: Maximum week number (inclusive)

        Returns:
            DataFrame containing completed games with scores
        """
        query = """
            SELECT * FROM games
            WHERE season = ?
              AND week >= ?
              AND is_completed = 1
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
        """
        params = [season, min_week]

        if max_week is not None:
            query += " AND week <= ?"
            params.append(max_week)

        query += " ORDER BY week, game_date"

        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=params)
            logger.info(f"Retrieved {len(df)} completed games for training")
            return df

    def get_upcoming_games(self, season: int = 2024) -> pd.DataFrame:
        """
        Retrieve upcoming (not completed) games.

        Args:
            season: Season year

        Returns:
            DataFrame containing upcoming games
        """
        query = """
            SELECT * FROM games
            WHERE season = ?
              AND is_completed = 0
            ORDER BY game_date
        """

        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=[season])
            logger.debug(f"Retrieved {len(df)} upcoming games")
            return df

    # ========== Prediction Operations ==========

    def insert_prediction(self, prediction_data: Dict[str, Any]) -> int:
        """
        Insert a prediction into the database.

        Args:
            prediction_data: Dictionary containing prediction information

        Returns:
            prediction_id of the inserted prediction
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO predictions
                (game_id, predicted_winner_id, predicted_loser_id, confidence, model_version)
                VALUES (?, ?, ?, ?, ?)
            """, (
                prediction_data['game_id'],
                prediction_data['predicted_winner_id'],
                prediction_data['predicted_loser_id'],
                prediction_data['confidence'],
                prediction_data['model_version'],
            ))

            prediction_id = cursor.lastrowid
            logger.debug(f"Inserted prediction for game {prediction_data['game_id']}")
            return prediction_id

    def insert_predictions_bulk(self, predictions: List[Dict[str, Any]]) -> int:
        """
        Insert multiple predictions in a single transaction.

        Args:
            predictions: List of prediction dictionaries

        Returns:
            Number of predictions inserted
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            count = 0

            for pred in predictions:
                cursor.execute("""
                    INSERT OR REPLACE INTO predictions
                    (game_id, predicted_winner_id, predicted_loser_id, confidence, model_version)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    pred['game_id'],
                    pred['predicted_winner_id'],
                    pred['predicted_loser_id'],
                    pred['confidence'],
                    pred['model_version'],
                ))
                count += 1

            logger.info(f"Inserted {count} predictions")
            return count

    def get_predictions(self,
                       model_version: Optional[str] = None,
                       game_id: Optional[str] = None) -> pd.DataFrame:
        """
        Retrieve predictions from the database.

        Args:
            model_version: Filter by model version
            game_id: Filter by specific game

        Returns:
            DataFrame containing predictions
        """
        query = """
            SELECT p.*, g.season, g.week, g.game_date, g.home_team_id, g.away_team_id,
                   g.home_score, g.away_score, g.is_completed,
                   t_winner.name as predicted_winner_name,
                   t_loser.name as predicted_loser_name
            FROM predictions p
            JOIN games g ON p.game_id = g.game_id
            JOIN teams t_winner ON p.predicted_winner_id = t_winner.team_id
            JOIN teams t_loser ON p.predicted_loser_id = t_loser.team_id
            WHERE 1=1
        """
        params = []

        if model_version:
            query += " AND p.model_version = ?"
            params.append(model_version)

        if game_id:
            query += " AND p.game_id = ?"
            params.append(game_id)

        query += " ORDER BY g.game_date"

        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=params)
            logger.debug(f"Retrieved {len(df)} predictions")
            return df

    def get_prediction_accuracy(self, model_version: str) -> Tuple[float, int, int]:
        """
        Calculate prediction accuracy for a specific model version.

        Args:
            model_version: Model version to evaluate

        Returns:
            Tuple of (accuracy, correct_count, total_count)
        """
        query = """
            SELECT p.*, g.home_score, g.away_score, g.is_completed
            FROM predictions p
            JOIN games g ON p.game_id = g.game_id
            WHERE p.model_version = ?
              AND g.is_completed = 1
              AND g.home_score IS NOT NULL
              AND g.away_score IS NOT NULL
        """

        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=[model_version])

        if len(df) == 0:
            return 0.0, 0, 0

        # Determine actual winners
        df['actual_winner_id'] = df.apply(
            lambda row: row['home_team_id'] if row['home_score'] > row['away_score'] else row['away_team_id'],
            axis=1
        )

        # Check if prediction was correct
        df['correct'] = df['predicted_winner_id'] == df['actual_winner_id']

        correct_count = df['correct'].sum()
        total_count = len(df)
        accuracy = correct_count / total_count if total_count > 0 else 0.0

        logger.info(f"Model {model_version} accuracy: {accuracy:.2%} ({correct_count}/{total_count})")
        return accuracy, correct_count, total_count

    # ========== Model Metrics Operations ==========

    def insert_model_metrics(self, metrics_data: Dict[str, Any]) -> int:
        """
        Insert model performance metrics into the database.

        Args:
            metrics_data: Dictionary containing model metrics

        Returns:
            metric_id of the inserted record
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO model_metrics
                (model_version, model_type, accuracy, precision, recall, f1_score,
                 train_size, test_size, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                metrics_data['model_version'],
                metrics_data['model_type'],
                metrics_data.get('accuracy'),
                metrics_data.get('precision'),
                metrics_data.get('recall'),
                metrics_data.get('f1_score'),
                metrics_data.get('train_size'),
                metrics_data.get('test_size'),
                metrics_data.get('notes'),
            ))

            metric_id = cursor.lastrowid
            logger.info(f"Inserted metrics for model {metrics_data['model_version']}")
            return metric_id

    def get_model_metrics(self, model_version: Optional[str] = None) -> pd.DataFrame:
        """
        Retrieve model metrics from the database.

        Args:
            model_version: Filter by specific model version

        Returns:
            DataFrame containing model metrics
        """
        query = "SELECT * FROM model_metrics"
        params = []

        if model_version:
            query += " WHERE model_version = ?"
            params.append(model_version)

        query += " ORDER BY training_date DESC"

        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=params)
            logger.debug(f"Retrieved {len(df)} model metrics")
            return df

    def get_latest_model_version(self) -> Optional[str]:
        """
        Get the most recent model version.

        Returns:
            Model version string or None if no models exist
        """
        query = """
            SELECT model_version FROM model_metrics
            ORDER BY training_date DESC
            LIMIT 1
        """

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            row = cursor.fetchone()

            if row:
                return row[0]
            return None
