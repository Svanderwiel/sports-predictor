"""
Feature engineering for NFL game predictions.

This module calculates team statistics and prepares features for model training.
"""

import logging
from typing import Dict, List, Tuple

import pandas as pd
import numpy as np


logger = logging.getLogger(__name__)


class FeatureEngineer:
    """
    Handles feature engineering for NFL prediction models.

    Calculates team statistics such as win percentage, points per game,
    points allowed per game, and other relevant features.
    """

    def __init__(self):
        """Initialize the feature engineer."""
        self.team_stats = {}
        logger.info("Feature engineer initialized")

    def calculate_team_stats(self, games_df: pd.DataFrame) -> Dict[int, Dict[str, float]]:
        """
        Calculate cumulative team statistics from completed games.

        Args:
            games_df: DataFrame of completed games with scores

        Returns:
            Dictionary mapping team_id to their statistics
        """
        stats = {}

        # Initialize stats for all teams
        all_teams = set(games_df['home_team_id'].unique()) | set(games_df['away_team_id'].unique())

        for team_id in all_teams:
            stats[team_id] = {
                'wins': 0,
                'losses': 0,
                'points_scored': 0,
                'points_allowed': 0,
                'games_played': 0
            }

        # Process each game
        for _, game in games_df.iterrows():
            home_id = game['home_team_id']
            away_id = game['away_team_id']
            home_score = game['home_score']
            away_score = game['away_score']

            # Skip games without scores
            if pd.isna(home_score) or pd.isna(away_score):
                continue

            # Update stats for home team
            stats[home_id]['games_played'] += 1
            stats[home_id]['points_scored'] += home_score
            stats[home_id]['points_allowed'] += away_score

            # Update stats for away team
            stats[away_id]['games_played'] += 1
            stats[away_id]['points_scored'] += away_score
            stats[away_id]['points_allowed'] += home_score

            # Determine winner
            if home_score > away_score:
                stats[home_id]['wins'] += 1
                stats[away_id]['losses'] += 1
            else:
                stats[away_id]['wins'] += 1
                stats[home_id]['losses'] += 1

        # Calculate derived metrics
        for team_id, team_stats in stats.items():
            games = team_stats['games_played']

            if games > 0:
                team_stats['win_percentage'] = team_stats['wins'] / games
                team_stats['points_per_game'] = team_stats['points_scored'] / games
                team_stats['points_allowed_per_game'] = team_stats['points_allowed'] / games
                team_stats['point_differential'] = team_stats['points_per_game'] - team_stats['points_allowed_per_game']
            else:
                # Default values for teams with no games
                team_stats['win_percentage'] = 0.5
                team_stats['points_per_game'] = 20.0  # League average estimate
                team_stats['points_allowed_per_game'] = 20.0
                team_stats['point_differential'] = 0.0

        self.team_stats = stats
        logger.info(f"Calculated stats for {len(stats)} teams")
        return stats

    def create_game_features(self, game: pd.Series, team_stats: Dict[int, Dict]) -> pd.Series:
        """
        Create feature vector for a single game.

        Args:
            game: Game data as pandas Series
            team_stats: Dictionary of team statistics

        Returns:
            Series containing engineered features
        """
        home_id = game['home_team_id']
        away_id = game['away_team_id']

        home_stats = team_stats.get(home_id, {})
        away_stats = team_stats.get(away_id, {})

        features = {
            # Home advantage (binary feature)
            'home_advantage': 1,  # Always 1 for home team perspective

            # Home team stats
            'home_win_pct': home_stats.get('win_percentage', 0.5),
            'home_ppg': home_stats.get('points_per_game', 20.0),
            'home_papg': home_stats.get('points_allowed_per_game', 20.0),
            'home_point_diff': home_stats.get('point_differential', 0.0),

            # Away team stats
            'away_win_pct': away_stats.get('win_percentage', 0.5),
            'away_ppg': away_stats.get('points_per_game', 20.0),
            'away_papg': away_stats.get('points_allowed_per_game', 20.0),
            'away_point_diff': away_stats.get('point_differential', 0.0),

            # Differential features (home team advantage)
            'win_pct_diff': home_stats.get('win_percentage', 0.5) - away_stats.get('win_percentage', 0.5),
            'ppg_diff': home_stats.get('points_per_game', 20.0) - away_stats.get('points_per_game', 20.0),
            'papg_diff': away_stats.get('points_allowed_per_game', 20.0) - home_stats.get('points_allowed_per_game', 20.0),
            'point_diff_diff': home_stats.get('point_differential', 0.0) - away_stats.get('point_differential', 0.0),
        }

        return pd.Series(features)

    def prepare_training_data(self, games_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare training data with features and labels.

        Args:
            games_df: DataFrame of completed games

        Returns:
            Tuple of (features_df, labels_series)
            Labels are binary: 1 if home team won, 0 if away team won
        """
        logger.info(f"Preparing training data from {len(games_df)} games")

        # Calculate team stats
        team_stats = self.calculate_team_stats(games_df)

        # Create features for each game
        features_list = []
        labels_list = []

        for idx, game in games_df.iterrows():
            # Skip games without scores
            if pd.isna(game['home_score']) or pd.isna(game['away_score']):
                continue

            # Create features
            game_features = self.create_game_features(game, team_stats)
            features_list.append(game_features)

            # Create label (1 if home team won, 0 otherwise)
            home_won = 1 if game['home_score'] > game['away_score'] else 0
            labels_list.append(home_won)

        X = pd.DataFrame(features_list)
        y = pd.Series(labels_list, name='home_win')

        logger.info(f"Created {len(X)} training samples with {len(X.columns)} features")
        logger.info(f"Class distribution: {y.value_counts().to_dict()}")

        return X, y

    def prepare_prediction_data(self, games_df: pd.DataFrame,
                               training_games_df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for upcoming games (no labels).

        Args:
            games_df: DataFrame of upcoming games to predict
            training_games_df: DataFrame of completed games to calculate stats from

        Returns:
            DataFrame of features for prediction
        """
        logger.info(f"Preparing prediction data for {len(games_df)} games")

        # Calculate team stats from training games
        team_stats = self.calculate_team_stats(training_games_df)

        # Create features for each upcoming game
        features_list = []

        for idx, game in games_df.iterrows():
            game_features = self.create_game_features(game, team_stats)
            features_list.append(game_features)

        X = pd.DataFrame(features_list)
        logger.info(f"Created features for {len(X)} predictions")

        return X

    def get_feature_names(self) -> List[str]:
        """
        Get the names of all features.

        Returns:
            List of feature names
        """
        return [
            'home_advantage',
            'home_win_pct', 'home_ppg', 'home_papg', 'home_point_diff',
            'away_win_pct', 'away_ppg', 'away_papg', 'away_point_diff',
            'win_pct_diff', 'ppg_diff', 'papg_diff', 'point_diff_diff'
        ]

    def get_feature_importance(self, feature_importance: np.ndarray) -> pd.DataFrame:
        """
        Create a DataFrame of feature importance scores.

        Args:
            feature_importance: Array of importance scores

        Returns:
            DataFrame with features sorted by importance
        """
        importance_df = pd.DataFrame({
            'feature': self.get_feature_names(),
            'importance': feature_importance
        })

        importance_df = importance_df.sort_values('importance', ascending=False)
        return importance_df
