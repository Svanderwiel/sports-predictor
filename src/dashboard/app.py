"""
Streamlit dashboard for NFL game predictions.

This dashboard displays predictions, historical performance, and model metrics.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.database.db_manager import DatabaseManager
from src.utils import load_config


# Page configuration
st.set_page_config(
    page_title="NFL Predictions",
    page_icon="🏈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load configuration
config = load_config()
db_path = config['database']['path']

# Initialize database manager
@st.cache_resource
def get_db_manager():
    """Get cached database manager instance."""
    return DatabaseManager(db_path)

db = get_db_manager()


def get_confidence_color(confidence: float) -> str:
    """
    Get color based on confidence level.

    Args:
        confidence: Confidence percentage (0-100)

    Returns:
        Color name for display
    """
    thresholds = config['dashboard']['confidence_thresholds']

    if confidence >= thresholds['high']:
        return '🟢'  # Green
    elif confidence >= thresholds['medium']:
        return '🟡'  # Yellow
    else:
        return '🟠'  # Orange


def predictions_view():
    """Display upcoming game predictions."""
    st.header("🏈 NFL Game Predictions")

    # Get latest model version
    latest_version = db.get_latest_model_version()

    if not latest_version:
        st.warning("No trained model found. Please train a model first.")
        return

    st.info(f"Using model: **{latest_version}**")

    # Get predictions
    predictions_df = db.get_predictions(model_version=latest_version)

    # Filter for upcoming games only
    upcoming_predictions = predictions_df[predictions_df['is_completed'] == 0].copy()

    if len(upcoming_predictions) == 0:
        st.warning("No predictions available for upcoming games.")
        return

    # Display summary stats
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Predictions", len(upcoming_predictions))

    with col2:
        avg_confidence = upcoming_predictions['confidence'].mean()
        st.metric("Avg Confidence", f"{avg_confidence:.1f}%")

    with col3:
        high_confidence = len(upcoming_predictions[
            upcoming_predictions['confidence'] >= config['dashboard']['confidence_thresholds']['high']
        ])
        st.metric("High Confidence", high_confidence)

    # Group by week
    st.subheader("Predictions by Week")

    for week in sorted(upcoming_predictions['week'].unique()):
        with st.expander(f"📅 Week {week}", expanded=(week == upcoming_predictions['week'].min())):
            week_predictions = upcoming_predictions[upcoming_predictions['week'] == week]

            for _, pred in week_predictions.iterrows():
                confidence_indicator = get_confidence_color(pred['confidence'])

                # Determine home/away display based on prediction
                if pred['predicted_winner_id'] == pred['home_team_id']:
                    winner_name = pred['predicted_winner_name']
                    loser_name = pred['predicted_loser_name']
                    winner_location = "🏠"
                    loser_location = "✈️"
                else:
                    winner_name = pred['predicted_winner_name']
                    loser_name = pred['predicted_loser_name']
                    winner_location = "✈️"
                    loser_location = "🏠"

                # Create columns for game display
                col1, col2, col3 = st.columns([4, 2, 1])

                with col1:
                    # Clear pick display
                    st.markdown(f"**PICK: {winner_location} {winner_name}** 🏈")
                    st.caption(f"      vs {loser_location} {loser_name}")

                with col2:
                    st.markdown(f"{confidence_indicator} **{pred['confidence']:.1f}%** confidence")

                with col3:
                    game_date = pd.to_datetime(pred['game_date']).strftime('%m/%d')
                    st.markdown(f"📅 {game_date}")

                st.divider()


def historical_performance_view():
    """Display historical prediction performance."""
    st.header("📊 Historical Performance")

    # Get latest model version
    latest_version = db.get_latest_model_version()

    if not latest_version:
        st.warning("No trained model found.")
        return

    # Get all predictions with completed games
    predictions_df = db.get_predictions(model_version=latest_version)
    completed_predictions = predictions_df[predictions_df['is_completed'] == 1].copy()

    if len(completed_predictions) == 0:
        st.info("No completed games with predictions yet. Predictions will be evaluated as games finish.")
        return

    # Calculate actual winners
    completed_predictions['actual_winner_id'] = completed_predictions.apply(
        lambda row: row['home_team_id'] if row['home_score'] > row['away_score'] else row['away_team_id'],
        axis=1
    )

    # Check if predictions were correct
    completed_predictions['correct'] = (
        completed_predictions['predicted_winner_id'] == completed_predictions['actual_winner_id']
    )

    # Overall accuracy
    accuracy = completed_predictions['correct'].mean()
    total_predictions = len(completed_predictions)
    correct_predictions = completed_predictions['correct'].sum()

    # Display metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Overall Accuracy", f"{accuracy:.1%}")

    with col2:
        st.metric("Correct Predictions", f"{correct_predictions}/{total_predictions}")

    with col3:
        st.metric("Incorrect Predictions", f"{total_predictions - correct_predictions}/{total_predictions}")

    with col4:
        # High confidence accuracy
        high_conf = completed_predictions[
            completed_predictions['confidence'] >= config['dashboard']['confidence_thresholds']['high']
        ]
        if len(high_conf) > 0:
            high_conf_acc = high_conf['correct'].mean()
            st.metric("High Conf. Accuracy", f"{high_conf_acc:.1%}")
        else:
            st.metric("High Conf. Accuracy", "N/A")

    # Accuracy by week
    st.subheader("Accuracy by Week")

    weekly_accuracy = completed_predictions.groupby('week').agg({
        'correct': ['mean', 'sum', 'count']
    }).reset_index()

    weekly_accuracy.columns = ['week', 'accuracy', 'correct', 'total']
    weekly_accuracy['accuracy_pct'] = weekly_accuracy['accuracy'] * 100

    fig = px.bar(
        weekly_accuracy,
        x='week',
        y='accuracy_pct',
        title='Prediction Accuracy by Week',
        labels={'week': 'Week', 'accuracy_pct': 'Accuracy (%)'},
        text='accuracy_pct'
    )

    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.update_layout(yaxis_range=[0, 100], showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

    # Confidence calibration
    st.subheader("Confidence Calibration")

    # Bin by confidence levels
    completed_predictions['confidence_bin'] = pd.cut(
        completed_predictions['confidence'],
        bins=[0, 60, 70, 80, 100],
        labels=['50-60%', '60-70%', '70-80%', '80-100%']
    )

    calibration = completed_predictions.groupby('confidence_bin', observed=True).agg({
        'correct': ['mean', 'count']
    }).reset_index()

    calibration.columns = ['confidence_range', 'actual_accuracy', 'count']
    calibration['actual_accuracy_pct'] = calibration['actual_accuracy'] * 100

    fig2 = px.bar(
        calibration,
        x='confidence_range',
        y='actual_accuracy_pct',
        title='Actual Accuracy by Confidence Range',
        labels={'confidence_range': 'Predicted Confidence', 'actual_accuracy_pct': 'Actual Accuracy (%)'},
        text='count'
    )

    fig2.update_traces(texttemplate='n=%{text}', textposition='outside')
    fig2.update_layout(yaxis_range=[0, 100])

    st.plotly_chart(fig2, use_container_width=True)

    # Recent predictions
    st.subheader("Recent Predictions")

    recent = completed_predictions.sort_values('game_date', ascending=False).head(10)

    for _, pred in recent.iterrows():
        result_icon = "✅" if pred['correct'] else "❌"
        confidence_indicator = get_confidence_color(pred['confidence'])

        col1, col2, col3, col4 = st.columns([1, 3, 2, 1])

        with col1:
            st.markdown(result_icon)

        with col2:
            st.markdown(f"**{pred['predicted_winner_name']}** vs {pred['predicted_loser_name']}")

        with col3:
            st.markdown(f"{confidence_indicator} {pred['confidence']:.1f}% confidence")

        with col4:
            st.markdown(f"Week {pred['week']}")


def model_metrics_view():
    """Display model performance metrics."""
    st.header("🤖 Model Metrics")

    # Get all model metrics
    metrics_df = db.get_model_metrics()

    if len(metrics_df) == 0:
        st.warning("No model metrics found.")
        return

    # Display latest model info
    latest_metrics = metrics_df.iloc[0]

    st.subheader(f"Latest Model: {latest_metrics['model_version']}")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Accuracy", f"{latest_metrics['accuracy']:.1%}")

    with col2:
        st.metric("Precision", f"{latest_metrics['precision']:.1%}")

    with col3:
        st.metric("Recall", f"{latest_metrics['recall']:.1%}")

    with col4:
        st.metric("F1 Score", f"{latest_metrics['f1_score']:.3f}")

    # Training info
    st.subheader("Training Information")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info(f"**Model Type:** {latest_metrics['model_type']}")

    with col2:
        st.info(f"**Train Size:** {latest_metrics['train_size']} games")

    with col3:
        st.info(f"**Test Size:** {latest_metrics['test_size']} games")

    # Training date and notes
    training_date = pd.to_datetime(latest_metrics['training_date']).strftime('%Y-%m-%d %H:%M')
    st.markdown(f"**Trained:** {training_date}")

    if latest_metrics['notes']:
        st.markdown(f"**Notes:** {latest_metrics['notes']}")

    # Model comparison (if multiple versions exist)
    if len(metrics_df) > 1:
        st.subheader("Model Version Comparison")

        comparison_df = metrics_df[['model_version', 'accuracy', 'precision', 'recall', 'f1_score', 'training_date']].copy()
        comparison_df['training_date'] = pd.to_datetime(comparison_df['training_date']).dt.strftime('%Y-%m-%d')

        st.dataframe(
            comparison_df,
            hide_index=True,
            use_container_width=True
        )


def main():
    """Main dashboard application."""
    st.title("🏈 NFL Game Prediction Dashboard")

    # Sidebar navigation
    st.sidebar.title("Navigation")

    page = st.sidebar.radio(
        "Select View",
        ["🎯 Predictions", "📊 Historical Performance", "🤖 Model Metrics"]
    )

    # Display selected page
    if page == "🎯 Predictions":
        predictions_view()
    elif page == "📊 Historical Performance":
        historical_performance_view()
    elif page == "🤖 Model Metrics":
        model_metrics_view()

    # Sidebar info
    st.sidebar.divider()
    st.sidebar.info(
        """
        **NFL Prediction System**

        This dashboard displays machine learning predictions
        for NFL games based on historical performance data.

        Navigate between views to see:
        - Upcoming game predictions
        - Historical accuracy
        - Model performance metrics
        """
    )


if __name__ == "__main__":
    main()
