# NFL Game Prediction System

A machine learning-powered NFL game prediction system that collects weekly game data via ESPN's API, stores it in SQLite, builds predictive models using scikit-learn, and displays predictions through a Streamlit dashboard.

## Project Overview

This portfolio project demonstrates full-stack ML engineering, including:
- **Data Collection**: ESPN API integration for real-time NFL data
- **Data Storage**: SQLite database with normalized schema
- **Machine Learning**: Modular prediction models with clean interfaces
- **Visualization**: Interactive Streamlit dashboard

### Current Performance

- **Model Accuracy**: 77.8% on test data (vs 50% baseline)
- **Precision**: 90.9% (high confidence in positive predictions)
- **Training Data**: 135 completed games from 2024 NFL season
- **Features**: 13 engineered features based on team statistics

## Architecture

```
sports_predictor/
├── src/
│   ├── data_collection/    # ESPN API client
│   ├── database/            # SQLite schema & operations
│   ├── models/              # ML models (base class + implementations)
│   ├── features/            # Feature engineering
│   ├── dashboard/           # Streamlit application
│   └── utils.py             # Shared utilities
├── scripts/                 # Execution scripts
│   ├── collect_data.py      # Data collection from ESPN
│   ├── train_model.py       # Model training
│   └── generate_predictions.py  # Prediction generation
├── tests/                   # Unit tests
├── config/                  # Configuration files
├── data/                    # SQLite database & models
│   ├── nfl_predictions.db   # Main database
│   └── models/              # Saved ML models
└── logs/                    # Application logs
```

## Quick Start

### 1. Setup Environment

```bash
# Clone or navigate to the repository
cd sports_predictor

# Virtual environment is already created (spvenv)
source spvenv/bin/activate

# All dependencies are already installed
```

### 2. Collect NFL Data

```bash
# Collect all NFL teams
python scripts/collect_data.py --teams

# Collect games for the current season (weeks 1-10)
python scripts/collect_data.py --season 2025 --start-week 1 --end-week 10

# Update scores for a specific week
python scripts/collect_data.py --update 10
```

### 3. Train the Model

```bash
# Train model on completed games
python scripts/train_model.py --version v1.0 --season 2025 --max-week 9

# The model will automatically:
# - Load completed games from the database
# - Engineer features for each game
# - Train a Logistic Regression model
# - Evaluate performance on test data
# - Save metrics to database
# - Save trained model to disk
```

### 4. Generate Predictions

```bash
# Generate predictions for upcoming games
python scripts/generate_predictions.py --version v1.0 --season 2025 --training-max-week 9

# Predictions are saved to the database with confidence scores
```

### 5. Launch Dashboard

```bash
# Option 1: Use the launcher script
./run_dashboard.sh

# Option 2: Run directly
streamlit run src/dashboard/app.py
```

The dashboard will open in your browser at `http://localhost:8501`

## Dashboard Features

### Predictions View
- Displays upcoming games with predicted winners
- Confidence scores for each prediction (0-100%)
- Color-coded confidence indicators:
  - Green: High (>70%) - Very confident
  - Yellow: Medium (60-70%) - Moderately confident
  - Orange: Low (<60%) - Less confident
- Organized by week for easy navigation

### Historical Performance
- Overall prediction accuracy
- Accuracy breakdown by week
- Confidence calibration analysis
- Recent predictions with results
- Visual charts and trends

### Model Metrics
- Detailed performance metrics (accuracy, precision, recall, F1)
- Training information (dataset size, dates)
- Model version comparison
- Feature importance insights

## Configuration

Edit `config/config.yaml` to customize:

```yaml
# ESPN API settings
espn_api:
  timeout: 30
  retry_attempts: 3

# Model hyperparameters
model:
  logistic_regression:
    max_iter: 1000
    solver: "lbfgs"
    C: 1.0

# Dashboard appearance
dashboard:
  confidence_thresholds:
    high: 70
    medium: 60
    low: 50
```

## Testing

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_database.py

# Run with coverage
pytest --cov=src tests/
```

## Model Details

### Features

The model uses 13 engineered features:

**Team Statistics:**
- Win percentage
- Points per game (PPG)
- Points allowed per game (PAPG)
- Point differential

**Matchup Features:**
- Home advantage indicator
- Win percentage differential
- PPG differential
- PAPG differential
- Point differential comparison

### Model Architecture

- **Algorithm**: Logistic Regression with L2 regularization
- **Scaling**: StandardScaler for feature normalization
- **Target**: Binary classification (home win = 1, away win = 0)
- **Train/Test Split**: 80/20 with stratification
- **Random State**: 42 for reproducibility

### Most Important Features

1. **Win Percentage Differential** (0.79): Strongest predictor
2. **Away Team Win %** (0.77): Strong negative correlation
3. **Home Team Win %** (0.46): Positive correlation
4. **Points Per Game** features: Moderate importance

## Weekly Workflow

To keep predictions current throughout the season:

```bash
# 1. Update scores for completed games
python scripts/collect_data.py --update <week_number>

# 2. Retrain model with latest data
python scripts/train_model.py --version v1.1 --max-week <latest_completed_week>

# 3. Generate new predictions
python scripts/generate_predictions.py --version v1.1 --training-max-week <latest_completed_week>

# 4. View in dashboard
./run_dashboard.sh
```

## Database Schema

### Tables

**teams**: NFL team information
- team_id, name, abbreviation, colors, logo

**games**: Game results and schedule
- game_id, date, teams, scores, completion status

**predictions**: Model predictions
- game_id, predicted_winner, confidence, model_version

**model_metrics**: Training performance
- model_version, accuracy, precision, recall, F1 score

## Design Patterns

### Modular Architecture
- **Abstract Base Class**: `PredictionModel` defines interface for all models
- **Easy Model Swapping**: Implement new models by inheriting from base class
- **Dependency Injection**: Configuration passed to components
- **Separation of Concerns**: Clear boundaries between data, models, and presentation

### Software Engineering Best Practices
- Type hints throughout codebase
- Comprehensive docstrings
- Logging at all levels
- Transaction-safe database operations
- Error handling and validation
- Unit tests for core functionality

## Known Limitations

- **ESPN API**: Unofficial API may change without notice
- **Sample Size**: Model performance improves with more games
- **Feature Set**: Basic features only (no weather, injuries, etc.)
- **Single Model**: Only Logistic Regression implemented (extensible to others)
- **Home Field**: Home advantage is binary (doesn't account for crowd impact variations)

## Future Enhancements

### Phase 2 (Week 2+)
- [ ] Additional ML models (Random Forest, XGBoost)
- [ ] Model ensemble approaches
- [ ] More sophisticated features (rest days, historical matchups)
- [ ] Automated scheduling for data collection

### Phase 3 (Month 2+)
- [ ] NBA basketball predictions
- [ ] Point spread predictions
- [ ] React frontend (replace Streamlit)
- [ ] Cloud deployment (Railway/Render)
- [ ] API endpoints for predictions

## License

This is a portfolio project for educational and demonstration purposes.

## Acknowledgments

- **ESPN**: For providing accessible game data
- **scikit-learn**: Machine learning framework
- **Streamlit**: Dashboard framework
- **SQLite**: Embedded database

---

**Note**: This system is for educational purposes. Predictions should not be used for gambling or wagering.
