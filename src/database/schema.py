"""
Database schema definition for the NFL prediction system.

This module defines the SQLite database schema including tables for games,
teams, predictions, and model metrics.
"""

import sqlite3
import logging
from typing import Optional
import os

logger = logging.getLogger(__name__)


class DatabaseSchema:
    """
    Manages the database schema creation and initialization.
    """

    # SQL statements for table creation
    TEAMS_TABLE = """
    CREATE TABLE IF NOT EXISTS teams (
        team_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        abbreviation TEXT NOT NULL,
        short_name TEXT,
        location TEXT,
        color TEXT,
        alternate_color TEXT,
        logo TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    GAMES_TABLE = """
    CREATE TABLE IF NOT EXISTS games (
        game_id TEXT PRIMARY KEY,
        event_id TEXT UNIQUE NOT NULL,
        season INTEGER NOT NULL,
        week INTEGER,
        season_type INTEGER NOT NULL,
        game_date TIMESTAMP NOT NULL,
        home_team_id INTEGER NOT NULL,
        away_team_id INTEGER NOT NULL,
        home_score INTEGER,
        away_score INTEGER,
        is_completed BOOLEAN NOT NULL DEFAULT 0,
        status TEXT,
        venue TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (home_team_id) REFERENCES teams(team_id),
        FOREIGN KEY (away_team_id) REFERENCES teams(team_id)
    );
    """

    PREDICTIONS_TABLE = """
    CREATE TABLE IF NOT EXISTS predictions (
        prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_id TEXT NOT NULL,
        predicted_winner_id INTEGER NOT NULL,
        predicted_loser_id INTEGER NOT NULL,
        confidence REAL NOT NULL,
        model_version TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (game_id) REFERENCES games(game_id),
        FOREIGN KEY (predicted_winner_id) REFERENCES teams(team_id),
        FOREIGN KEY (predicted_loser_id) REFERENCES teams(team_id),
        UNIQUE(game_id, model_version)
    );
    """

    MODEL_METRICS_TABLE = """
    CREATE TABLE IF NOT EXISTS model_metrics (
        metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_version TEXT NOT NULL,
        model_type TEXT NOT NULL,
        accuracy REAL,
        precision REAL,
        recall REAL,
        f1_score REAL,
        train_size INTEGER,
        test_size INTEGER,
        training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        notes TEXT
    );
    """

    # Indexes for better query performance
    INDEXES = [
        "CREATE INDEX IF NOT EXISTS idx_games_season_week ON games(season, week);",
        "CREATE INDEX IF NOT EXISTS idx_games_date ON games(game_date);",
        "CREATE INDEX IF NOT EXISTS idx_games_teams ON games(home_team_id, away_team_id);",
        "CREATE INDEX IF NOT EXISTS idx_predictions_game ON predictions(game_id);",
        "CREATE INDEX IF NOT EXISTS idx_predictions_model ON predictions(model_version);",
    ]

    def __init__(self, db_path: str):
        """
        Initialize the database schema manager.

        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path

        # Ensure the directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        logger.info(f"Database schema initialized for: {db_path}")

    def create_tables(self, conn: Optional[sqlite3.Connection] = None) -> None:
        """
        Create all tables in the database.

        Args:
            conn: Optional existing database connection. If not provided,
                  a new connection will be created and closed after execution.
        """
        should_close = False
        if conn is None:
            conn = sqlite3.connect(self.db_path)
            should_close = True

        try:
            cursor = conn.cursor()

            logger.info("Creating tables...")

            # Create tables
            cursor.execute(self.TEAMS_TABLE)
            logger.debug("Created teams table")

            cursor.execute(self.GAMES_TABLE)
            logger.debug("Created games table")

            cursor.execute(self.PREDICTIONS_TABLE)
            logger.debug("Created predictions table")

            cursor.execute(self.MODEL_METRICS_TABLE)
            logger.debug("Created model_metrics table")

            # Create indexes
            for index_sql in self.INDEXES:
                cursor.execute(index_sql)

            logger.debug("Created indexes")

            conn.commit()
            logger.info("All tables and indexes created successfully")

        except sqlite3.Error as e:
            logger.error(f"Error creating tables: {e}")
            conn.rollback()
            raise

        finally:
            if should_close:
                conn.close()

    def drop_all_tables(self, conn: Optional[sqlite3.Connection] = None) -> None:
        """
        Drop all tables from the database. Use with caution!

        Args:
            conn: Optional existing database connection
        """
        should_close = False
        if conn is None:
            conn = sqlite3.connect(self.db_path)
            should_close = True

        try:
            cursor = conn.cursor()

            logger.warning("Dropping all tables...")

            cursor.execute("DROP TABLE IF EXISTS predictions;")
            cursor.execute("DROP TABLE IF EXISTS model_metrics;")
            cursor.execute("DROP TABLE IF EXISTS games;")
            cursor.execute("DROP TABLE IF EXISTS teams;")

            conn.commit()
            logger.info("All tables dropped successfully")

        except sqlite3.Error as e:
            logger.error(f"Error dropping tables: {e}")
            conn.rollback()
            raise

        finally:
            if should_close:
                conn.close()

    def reset_database(self) -> None:
        """
        Drop and recreate all tables (fresh start).
        """
        logger.warning("Resetting database...")
        conn = sqlite3.connect(self.db_path)

        try:
            self.drop_all_tables(conn)
            self.create_tables(conn)
            logger.info("Database reset complete")

        finally:
            conn.close()

    def verify_schema(self) -> bool:
        """
        Verify that all required tables exist.

        Returns:
            True if all tables exist, False otherwise
        """
        required_tables = ['teams', 'games', 'predictions', 'model_metrics']
        conn = sqlite3.connect(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            existing_tables = set(row[0] for row in cursor.fetchall())

            missing_tables = set(required_tables) - existing_tables

            if missing_tables:
                logger.warning(f"Missing tables: {missing_tables}")
                return False

            logger.info("All required tables exist")
            return True

        except sqlite3.Error as e:
            logger.error(f"Error verifying schema: {e}")
            return False

        finally:
            conn.close()
