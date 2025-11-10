"""
Abstract base class for prediction models.

This module defines the interface that all prediction models must implement,
ensuring consistency and easy swapping of ML algorithms.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Any, Optional
import logging

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score


logger = logging.getLogger(__name__)


class PredictionModel(ABC):
    """
    Abstract base class for NFL game prediction models.

    All prediction models must implement the train(), predict(), and evaluate()
    methods. This ensures a consistent interface across different algorithms.
    """

    def __init__(self, model_version: str, config: Optional[Dict] = None):
        """
        Initialize the prediction model.

        Args:
            model_version: Version identifier for this model
            config: Optional configuration dictionary
        """
        self.model_version = model_version
        self.config = config or {}
        self.model = None
        self.is_trained = False
        self.feature_names = []

        logger.info(f"Initialized {self.__class__.__name__} version {model_version}")

    @abstractmethod
    def train(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:
        """
        Train the model on the provided data.

        Args:
            X_train: Training features
            y_train: Training labels (binary: 1 for home win, 0 for away win)
        """
        pass

    @abstractmethod
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Make predictions on the provided data.

        Args:
            X: Features to make predictions on

        Returns:
            Binary predictions (1 for home win, 0 for away win)
        """
        pass

    @abstractmethod
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predict class probabilities.

        Args:
            X: Features to make predictions on

        Returns:
            Array of shape (n_samples, 2) with probabilities for each class
        """
        pass

    def evaluate(self, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, float]:
        """
        Evaluate the model performance on test data.

        Args:
            X_test: Test features
            y_test: Test labels

        Returns:
            Dictionary containing performance metrics
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")

        y_pred = self.predict(X_test)

        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, zero_division=0),
            'recall': recall_score(y_test, y_pred, zero_division=0),
            'f1_score': f1_score(y_test, y_pred, zero_division=0),
            'model_version': self.model_version,
            'test_size': len(y_test)
        }

        logger.info(f"Model evaluation complete: accuracy={metrics['accuracy']:.3f}")
        return metrics

    def get_confidence_scores(self, X: pd.DataFrame) -> np.ndarray:
        """
        Get confidence scores (0-100%) for predictions.

        Args:
            X: Features to make predictions on

        Returns:
            Array of confidence scores as percentages
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")

        proba = self.predict_proba(X)
        # Confidence is the maximum probability across classes
        confidence = np.max(proba, axis=1) * 100
        return confidence

    def predict_with_confidence(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Make predictions with confidence scores.

        Args:
            X: Features to make predictions on

        Returns:
            Tuple of (predictions, confidence_scores)
        """
        predictions = self.predict(X)
        confidence = self.get_confidence_scores(X)
        return predictions, confidence

    def save_model(self, path: str) -> None:
        """
        Save the trained model to disk.

        Args:
            path: File path to save the model

        Raises:
            NotImplementedError: Must be implemented by subclass if saving is supported
        """
        raise NotImplementedError("save_model must be implemented by subclass")

    def load_model(self, path: str) -> None:
        """
        Load a trained model from disk.

        Args:
            path: File path to load the model from

        Raises:
            NotImplementedError: Must be implemented by subclass if loading is supported
        """
        raise NotImplementedError("load_model must be implemented by subclass")

    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the model.

        Returns:
            Dictionary containing model metadata
        """
        return {
            'model_type': self.__class__.__name__,
            'model_version': self.model_version,
            'is_trained': self.is_trained,
            'feature_names': self.feature_names,
            'config': self.config
        }

    def __repr__(self) -> str:
        """String representation of the model."""
        return f"{self.__class__.__name__}(version={self.model_version}, trained={self.is_trained})"
