#!/usr/bin/env python3
"""
Quick script to check collected data statistics.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database.db_manager import DatabaseManager
from src.utils import load_config

def main():
    config = load_config()
    db_path = config['database']['path']
    db = DatabaseManager(db_path)

    # Check teams
    teams = db.get_all_teams()
    print(f"\n{'='*60}")
    print(f"Total teams: {len(teams)}")
    print(f"{'='*60}\n")

    # Check games (2024 NFL season is stored as 2025 in ESPN's API)
    season_year = 2025  # NFL 2024 season
    all_games = db.get_games(season=season_year)
    completed_games = db.get_games(season=season_year, completed_only=True)
    upcoming_games = db.get_upcoming_games(season=season_year)

    print(f"Total games collected: {len(all_games)}")
    print(f"Completed games: {len(completed_games)}")
    print(f"Upcoming games: {len(upcoming_games)}\n")

    # Games by week
    print("Games by week:")
    for week in range(1, 11):
        week_games = db.get_games(season=season_year, week=week)
        week_completed = db.get_games(season=season_year, week=week, completed_only=True)
        print(f"  Week {week:2d}: {len(week_games):2d} total, {len(week_completed):2d} completed")

    print(f"\n{'='*60}\n")

    # Show sample of upcoming games
    if len(upcoming_games) > 0:
        print("Sample upcoming games:")
        for _, game in upcoming_games.head(5).iterrows():
            print(f"  Week {game['week']}: {game['game_id']}")

if __name__ == "__main__":
    main()
