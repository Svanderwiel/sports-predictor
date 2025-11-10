#!/usr/bin/env python3
"""
Prediction generation script for NFL games.

This script loads a trained model and generates predictions for upcoming games,
storing the results in the database.
"""

import sys
import os
import argparse
import logging

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database.db_manager import DatabaseManager
from src.features.feature_engineer import FeatureEngineer
from src.models.logistic_regression_model import LogisticRegressionModel
from src.utils import load_config, setup_logging


logger = logging.getLogger(__name__)


def generate_predictions(db_manager: DatabaseManager,
                        config: dict,
                        model_version: str,
                        season: int = 2025,
                        training_max_week: int = 9) -> int:
    """
    Generate predictions for upcoming games.

    Args:
        db_manager: Database manager instance
        config: Configuration dictionary
        model_version: Version identifier of the model to use
        season: Season year
        training_max_week: Maximum week used in training (for feature engineering)

    Returns:
        Number of predictions generated
    """
    logger.info("=" * 60)
    logger.info("Generating NFL Game Predictions")
    logger.info("=" * 60)

    # Load the trained model
    logger.info(f"Loading model version: {model_version}")
    model = LogisticRegressionModel(model_version=model_version, config=config)

    try:
        model_save_path = config['model']['model_save_path']
        model.load_model(model_save_path)
        logger.info("Model loaded successfully")
    except FileNotFoundError:
        logger.error(f"Model {model_version} not found. Please train the model first.")
        raise

    # Get upcoming games
    logger.info(f"Fetching upcoming games for season {season}")
    upcoming_games = db_manager.get_upcoming_games(season=season)

    if len(upcoming_games) == 0:
        logger.warning("No upcoming games found")
        return 0

    logger.info(f"Found {len(upcoming_games)} upcoming games")

    # Get completed games for feature engineering
    logger.info("Loading completed games for feature calculation")
    completed_games = db_manager.get_completed_games_for_training(
        season=season,
        min_week=1,
        max_week=training_max_week
    )

    logger.info(f"Using {len(completed_games)} completed games for team statistics")

    # Prepare features for upcoming games
    feature_engineer = FeatureEngineer()
    X_upcoming = feature_engineer.prepare_prediction_data(
        upcoming_games,
        completed_games
    )

    # Generate predictions
    logger.info("Generating predictions...")
    predictions, confidence_scores = model.predict_with_confidence(X_upcoming)

    # Prepare prediction data for database
    predictions_list = []

    for idx, (_, game) in enumerate(upcoming_games.iterrows()):
        home_wins = predictions[idx] == 1
        confidence = confidence_scores[idx]

        prediction_data = {
            'game_id': game['game_id'],
            'predicted_winner_id': game['home_team_id'] if home_wins else game['away_team_id'],
            'predicted_loser_id': game['away_team_id'] if home_wins else game['home_team_id'],
            'confidence': float(confidence),
            'model_version': model_version
        }

        predictions_list.append(prediction_data)

        # Log prediction
        winner = "HOME" if home_wins else "AWAY"
        logger.info(f"  Week {game['week']}: {game['game_id']} -> {winner} ({confidence:.1f}% confidence)")

    # Save predictions to database
    count = db_manager.insert_predictions_bulk(predictions_list)
    logger.info(f"Saved {count} predictions to database")

    return count


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(description="Generate NFL game predictions")
    parser.add_argument("--version", default="v1.0", help="Model version to use")
    parser.add_argument("--season", type=int, default=2025, help="Season year")
    parser.add_argument("--training-max-week", type=int, default=9,
                       help="Maximum week used in training (for feature engineering)")
    parser.add_argument("--config", default="config/config.yaml", help="Path to config file")

    args = parser.parse_args()

    # Load configuration and setup logging
    config = load_config(args.config)
    setup_logging(config)

    logger.info("NFL Game Prediction Generator")
    logger.info(f"Model Version: {args.version}")
    logger.info(f"Season: {args.season}")

    # Initialize database
    db_path = config['database']['path']
    db_manager = DatabaseManager(db_path)

    try:
        # Generate predictions
        count = generate_predictions(
            db_manager=db_manager,
            config=config,
            model_version=args.version,
            season=args.season,
            training_max_week=args.training_max_week
        )

        logger.info("=" * 60)
        logger.info(f"Prediction generation complete! Generated {count} predictions.")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Fatal error during prediction generation: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
