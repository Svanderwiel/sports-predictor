#!/usr/bin/env python3
"""
Data collection script for NFL games and teams.

This script fetches data from ESPN API and stores it in the SQLite database.
It can collect teams, current week games, or historical data for training.
"""

import sys
import os
import argparse
import logging
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.data_collection.espn_client import ESPNClient
from src.database.db_manager import DatabaseManager
from src.utils import load_config, setup_logging


logger = logging.getLogger(__name__)


def collect_teams(espn_client: ESPNClient, db_manager: DatabaseManager) -> int:
    """
    Fetch and store all NFL teams.

    Args:
        espn_client: ESPN API client
        db_manager: Database manager

    Returns:
        Number of teams collected
    """
    logger.info("Collecting NFL teams...")

    try:
        teams_response = espn_client.get_teams()
        teams = espn_client.extract_teams_from_response(teams_response)

        if not teams:
            logger.warning("No teams found in response")
            return 0

        count = db_manager.insert_teams_bulk(teams)
        logger.info(f"Successfully collected {count} teams")
        return count

    except Exception as e:
        logger.error(f"Error collecting teams: {e}")
        raise


def collect_games_for_week(espn_client: ESPNClient,
                          db_manager: DatabaseManager,
                          season: int,
                          week: int,
                          season_type: int = 2) -> int:
    """
    Fetch and store games for a specific week.

    Args:
        espn_client: ESPN API client
        db_manager: Database manager
        season: Season year
        week: Week number
        season_type: 1=preseason, 2=regular, 3=postseason

    Returns:
        Number of games collected
    """
    logger.info(f"Collecting games for {season} season, week {week}")

    try:
        scoreboard = espn_client.get_scoreboard(season_type=season_type, week=week)
        games = espn_client.extract_games_from_scoreboard(scoreboard)

        if not games:
            logger.warning(f"No games found for week {week}")
            return 0

        count = db_manager.insert_games_bulk(games)
        logger.info(f"Successfully collected {count} games for week {week}")
        return count

    except Exception as e:
        logger.error(f"Error collecting games for week {week}: {e}")
        raise


def collect_season_data(espn_client: ESPNClient,
                       db_manager: DatabaseManager,
                       season: int,
                       start_week: int,
                       end_week: int,
                       season_type: int = 2) -> int:
    """
    Fetch and store games for multiple weeks.

    Args:
        espn_client: ESPN API client
        db_manager: Database manager
        season: Season year
        start_week: First week to collect
        end_week: Last week to collect (inclusive)
        season_type: 1=preseason, 2=regular, 3=postseason

    Returns:
        Total number of games collected
    """
    logger.info(f"Collecting games for weeks {start_week}-{end_week} of {season} season")

    total_games = 0

    for week in range(start_week, end_week + 1):
        try:
            count = collect_games_for_week(espn_client, db_manager, season, week, season_type)
            total_games += count

        except Exception as e:
            logger.error(f"Failed to collect week {week}, continuing... Error: {e}")
            continue

    logger.info(f"Total games collected: {total_games}")
    return total_games


def update_game_scores(espn_client: ESPNClient,
                      db_manager: DatabaseManager,
                      season: int,
                      week: int) -> int:
    """
    Update scores for games that may have completed since last collection.

    Args:
        espn_client: ESPN API client
        db_manager: Database manager
        season: Season year
        week: Week number to update

    Returns:
        Number of games updated
    """
    logger.info(f"Updating scores for week {week}")

    try:
        scoreboard = espn_client.get_scoreboard(season_type=2, week=week)
        games = espn_client.extract_games_from_scoreboard(scoreboard)

        if not games:
            logger.warning(f"No games found for week {week}")
            return 0

        # insert_games_bulk will update existing games
        count = db_manager.insert_games_bulk(games)
        logger.info(f"Updated {count} games for week {week}")
        return count

    except Exception as e:
        logger.error(f"Error updating scores: {e}")
        raise


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(description="Collect NFL data from ESPN API")
    parser.add_argument("--teams", action="store_true", help="Collect all NFL teams")
    parser.add_argument("--week", type=int, help="Collect games for specific week")
    parser.add_argument("--season", type=int, default=2024, help="Season year (default: 2024)")
    parser.add_argument("--start-week", type=int, help="Start week for bulk collection")
    parser.add_argument("--end-week", type=int, help="End week for bulk collection")
    parser.add_argument("--update", type=int, help="Update scores for specific week")
    parser.add_argument("--season-type", type=int, default=2,
                       help="Season type: 1=preseason, 2=regular (default), 3=postseason")
    parser.add_argument("--config", default="config/config.yaml", help="Path to config file")

    args = parser.parse_args()

    # Load configuration and setup logging
    config = load_config(args.config)
    setup_logging(config)

    logger.info("=" * 60)
    logger.info("Starting NFL Data Collection")
    logger.info("=" * 60)

    # Initialize clients
    db_path = config['database']['path']
    espn_client = ESPNClient(args.config)
    db_manager = DatabaseManager(db_path)

    try:
        # Collect teams
        if args.teams:
            collect_teams(espn_client, db_manager)

        # Collect specific week
        elif args.week:
            collect_games_for_week(espn_client, db_manager, args.season, args.week, args.season_type)

        # Collect range of weeks
        elif args.start_week and args.end_week:
            collect_season_data(espn_client, db_manager, args.season,
                              args.start_week, args.end_week, args.season_type)

        # Update scores
        elif args.update:
            update_game_scores(espn_client, db_manager, args.season, args.update)

        # Default: collect teams and current week
        else:
            logger.info("No specific action specified. Collecting teams and current week...")
            collect_teams(espn_client, db_manager)

            # Try to collect current week (will get whatever is available)
            current_week = 1  # You may want to make this dynamic
            collect_games_for_week(espn_client, db_manager, args.season, current_week, args.season_type)

        logger.info("=" * 60)
        logger.info("Data collection complete")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Fatal error during data collection: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
