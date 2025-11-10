#!/usr/bin/env python3
"""
Model training script for NFL game predictions.

This script trains a prediction model on historical game data and saves
the trained model and performance metrics.
"""

import sys
import os
import argparse
import logging
from datetime import datetime

from sklearn.model_selection import train_test_split

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database.db_manager import DatabaseManager
from src.features.feature_engineer import FeatureEngineer
from src.models.logistic_regression_model import LogisticRegressionModel
from src.utils import load_config, setup_logging


logger = logging.getLogger(__name__)


def train_model(db_manager: DatabaseManager,
                config: dict,
                model_version: str,
                season: int = 2025,
                max_week: int = 9,
                test_size: float = 0.2) -> LogisticRegressionModel:
    """
    Train a prediction model on historical data.

    Args:
        db_manager: Database manager instance
        config: Configuration dictionary
        model_version: Version identifier for the model
        season: Season year to train on
        max_week: Maximum week to include in training (for time-based split)
        test_size: Fraction of data to use for testing

    Returns:
        Trained model instance
    """
    logger.info("=" * 60)
    logger.info("Starting model training")
    logger.info("=" * 60)

    # Load completed games
    logger.info(f"Loading completed games from season {season}, weeks 1-{max_week}")
    games_df = db_manager.get_completed_games_for_training(
        season=season,
        min_week=1,
        max_week=max_week
    )

    if len(games_df) < 20:
        raise ValueError(f"Insufficient training data: only {len(games_df)} games found. Need at least 20.")

    logger.info(f"Loaded {len(games_df)} completed games")

    # Prepare training data using feature engineering
    feature_engineer = FeatureEngineer()
    X, y = feature_engineer.prepare_training_data(games_df)

    logger.info(f"Prepared {len(X)} training samples with {len(X.columns)} features")

    # Split into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )

    logger.info(f"Train set: {len(X_train)} samples")
    logger.info(f"Test set: {len(X_test)} samples")

    # Initialize and train model
    model = LogisticRegressionModel(model_version=model_version, config=config)
    model.train(X_train, y_train)

    # Evaluate model
    logger.info("Evaluating model performance...")
    metrics = model.evaluate(X_test, y_test)

    logger.info("Model Performance Metrics:")
    logger.info(f"  Accuracy:  {metrics['accuracy']:.3f}")
    logger.info(f"  Precision: {metrics['precision']:.3f}")
    logger.info(f"  Recall:    {metrics['recall']:.3f}")
    logger.info(f"  F1 Score:  {metrics['f1_score']:.3f}")

    # Save model metrics to database
    metrics_data = {
        'model_version': model_version,
        'model_type': 'LogisticRegression',
        'accuracy': metrics['accuracy'],
        'precision': metrics['precision'],
        'recall': metrics['recall'],
        'f1_score': metrics['f1_score'],
        'train_size': len(X_train),
        'test_size': len(X_test),
        'notes': f"Trained on season {season}, weeks 1-{max_week}"
    }

    db_manager.insert_model_metrics(metrics_data)
    logger.info("Metrics saved to database")

    # Save trained model to disk
    model_save_path = config['model']['model_save_path']
    model.save_model(model_save_path)
    logger.info(f"Model saved to {model_save_path}")

    # Display feature importance
    logger.info("\nFeature Importance (Top 5):")
    importance_df = model.get_feature_importance()
    for _, row in importance_df.head(5).iterrows():
        logger.info(f"  {row['feature']:25s}: {row['importance']:.4f} (coef: {row['coefficient']:+.4f})")

    return model


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(description="Train NFL prediction model")
    parser.add_argument("--version", default="v1.0", help="Model version identifier")
    parser.add_argument("--season", type=int, default=2025, help="Season year to train on")
    parser.add_argument("--max-week", type=int, default=9,
                       help="Maximum week to include in training")
    parser.add_argument("--test-size", type=float, default=0.2,
                       help="Fraction of data to use for testing (default: 0.2)")
    parser.add_argument("--config", default="config/config.yaml", help="Path to config file")

    args = parser.parse_args()

    # Load configuration and setup logging
    config = load_config(args.config)
    setup_logging(config)

    logger.info("NFL Prediction Model Training")
    logger.info(f"Model Version: {args.version}")
    logger.info(f"Season: {args.season}")
    logger.info(f"Max Week: {args.max_week}")
    logger.info(f"Test Size: {args.test_size}")

    # Initialize database
    db_path = config['database']['path']
    db_manager = DatabaseManager(db_path)

    try:
        # Train the model
        model = train_model(
            db_manager=db_manager,
            config=config,
            model_version=args.version,
            season=args.season,
            max_week=args.max_week,
            test_size=args.test_size
        )

        logger.info("=" * 60)
        logger.info("Model training complete!")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Fatal error during model training: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
