"""
Logistic Regression implementation for NFL game predictions.
"""

import logging
import os
import joblib
from typing import Optional, Dict

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from src.models.base_model import PredictionModel


logger = logging.getLogger(__name__)


class LogisticRegressionModel(PredictionModel):
    """
    Logistic Regression model for NFL game predictions.

    Uses scikit-learn's LogisticRegression with feature scaling.
    Predicts whether the home team will win (1) or lose (0).
    """

    def __init__(self, model_version: str, config: Optional[Dict] = None):
        """
        Initialize the Logistic Regression model.

        Args:
            model_version: Version identifier for this model
            config: Optional configuration dictionary
        """
        super().__init__(model_version, config)

        # Get hyperparameters from config or use defaults
        lr_config = self.config.get('logistic_regression', {})
        max_iter = lr_config.get('max_iter', 1000)
        solver = lr_config.get('solver', 'lbfgs')
        C = lr_config.get('C', 1.0)

        # Initialize the model
        self.model = LogisticRegression(
            max_iter=max_iter,
            solver=solver,
            C=C,
            random_state=42
        )

        # Initialize the scaler for feature normalization
        self.scaler = StandardScaler()

        logger.info(f"Logistic Regression model initialized with max_iter={max_iter}, solver={solver}, C={C}")

    def train(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:
        """
        Train the Logistic Regression model.

        Args:
            X_train: Training features
            y_train: Training labels (1 for home win, 0 for away win)
        """
        logger.info(f"Training Logistic Regression model on {len(X_train)} samples...")

        # Store feature names
        self.feature_names = X_train.columns.tolist()

        # Scale features
        X_scaled = self.scaler.fit_transform(X_train)

        # Train the model
        self.model.fit(X_scaled, y_train)

        self.is_trained = True

        # Log training completion with some details
        train_accuracy = self.model.score(X_scaled, y_train)
        logger.info(f"Training complete. Training accuracy: {train_accuracy:.3f}")

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Make binary predictions.

        Args:
            X: Features to make predictions on

        Returns:
            Binary predictions (1 for home win, 0 for away win)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")

        # Scale features
        X_scaled = self.scaler.transform(X)

        # Make predictions
        predictions = self.model.predict(X_scaled)
        return predictions

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predict class probabilities.

        Args:
            X: Features to make predictions on

        Returns:
            Array of shape (n_samples, 2) with probabilities for [away win, home win]
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")

        # Scale features
        X_scaled = self.scaler.transform(X)

        # Get probabilities
        probabilities = self.model.predict_proba(X_scaled)
        return probabilities

    def get_feature_importance(self) -> pd.DataFrame:
        """
        Get feature importance (coefficients) from the model.

        Returns:
            DataFrame with features and their coefficients
        """
        if not self.is_trained:
            raise ValueError("Model must be trained to get feature importance")

        # Get coefficients (absolute values for importance)
        coefficients = np.abs(self.model.coef_[0])

        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'coefficient': self.model.coef_[0],
            'importance': coefficients
        })

        importance_df = importance_df.sort_values('importance', ascending=False)
        return importance_df

    def save_model(self, path: str) -> None:
        """
        Save the trained model and scaler to disk.

        Args:
            path: Directory path to save the model files
        """
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")

        os.makedirs(path, exist_ok=True)

        model_file = os.path.join(path, f"{self.model_version}_model.joblib")
        scaler_file = os.path.join(path, f"{self.model_version}_scaler.joblib")
        metadata_file = os.path.join(path, f"{self.model_version}_metadata.joblib")

        # Save model and scaler
        joblib.dump(self.model, model_file)
        joblib.dump(self.scaler, scaler_file)

        # Save metadata
        metadata = {
            'model_version': self.model_version,
            'feature_names': self.feature_names,
            'config': self.config
        }
        joblib.dump(metadata, metadata_file)

        logger.info(f"Model saved to {path}")

    def load_model(self, path: str) -> None:
        """
        Load a trained model and scaler from disk.

        Args:
            path: Directory path where model files are saved
        """
        model_file = os.path.join(path, f"{self.model_version}_model.joblib")
        scaler_file = os.path.join(path, f"{self.model_version}_scaler.joblib")
        metadata_file = os.path.join(path, f"{self.model_version}_metadata.joblib")

        # Check if files exist
        if not all(os.path.exists(f) for f in [model_file, scaler_file, metadata_file]):
            raise FileNotFoundError(f"Model files not found in {path}")

        # Load model and scaler
        self.model = joblib.load(model_file)
        self.scaler = joblib.load(scaler_file)

        # Load metadata
        metadata = joblib.load(metadata_file)
        self.feature_names = metadata['feature_names']
        self.config = metadata['config']

        self.is_trained = True

        logger.info(f"Model loaded from {path}")

    def get_model_info(self) -> Dict:
        """
        Get detailed information about the model.

        Returns:
            Dictionary containing model metadata and parameters
        """
        info = super().get_model_info()

        if self.is_trained:
            info.update({
                'intercept': float(self.model.intercept_[0]),
                'n_features': len(self.feature_names),
                'solver': self.model.solver,
                'C': self.model.C,
                'max_iter': self.model.max_iter
            })

        return info
