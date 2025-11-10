# NFL Game Prediction Tool - Product Requirements Document

## 1. Executive Summary

### Project Overview
A machine learning-powered NFL game prediction system that collects weekly game data via ESPN's API, stores it locally in SQLite, builds predictive models using scikit-learn, and displays predictions through a lightweight web dashboard. This project serves as a portfolio piece demonstrating full-stack development, ML engineering, and system design capabilities for MAG-7 company applications.

### Goals
- **Primary**: Build a working end-to-end prediction system for NFL games within 1 week
- **Secondary**: Demonstrate software engineering best practices (modular design, clean architecture, separation of concerns)
- **Tertiary**: Create an impressive portfolio piece with documented results suitable for senior software engineer positions

### Success Metrics
- System successfully collects and stores NFL game data from ESPN API
- ML model makes predictions for upcoming games with tracked accuracy
- Clean, modular codebase that allows easy model swapping
- Working dashboard displaying predictions and historical performance
- Complete documentation and README for portfolio review

### Timeline
**1 week sprint** - aggressive timeline focused on shipping a polished MVP

---

## 2. Technical Architecture

### Core Components
1. **Data Collection Layer**: Python scripts to fetch data from ESPN's unofficial API
2. **Storage Layer**: SQLite database as single source of truth
3. **ML Layer**: Modular prediction models using scikit-learn
4. **Presentation Layer**: Streamlit dashboard for visualization
5. **Orchestration**: Simple Python scripts (no complex orchestration needed for MVP)

### Data Flow
ESPN API → Data Collection Script → SQLite DB → ML Training Script → Trained Model → Prediction Script → SQLite DB → Dashboard

### Technology Stack
- **Data Source**: ESPN unofficial/hidden API (free, no authentication required)
- **Language**: Python 3.10+
- **Storage**: SQLite (local file-based database)
- **ML Framework**: scikit-learn (logistic regression initially, easily swappable)
- **Web Framework**: Streamlit (fastest path to functional dashboard)
- **Development Environment**: MacBook (local development only)
- **Version Control**: Git/GitHub

---

## 3. Scope Definition

### In Scope - Week 1 MVP

#### Data Collection
- Fetch NFL game schedules and scores from ESPN API
- Collect basic team statistics (win/loss records, points scored/allowed)
- Store historical data for last 4-6 weeks of current season (for backtesting)
- Automated data refresh capability (manual trigger acceptable for MVP)

#### Data Storage
- SQLite database with normalized schema
- Tables: games, teams, predictions, model_metrics
- Estimated storage: under 10MB for full season
- Local storage only (no cloud hosting)

#### Machine Learning
- Single prediction model (logistic regression or random forest)
- Features: home/away, team records, point differentials
- Binary classification: win/loss prediction (no point spreads)
- Confidence scores for predictions
- Model evaluation metrics (accuracy, precision, recall)
- Modular model interface allowing easy algorithm swaps

#### Dashboard
- View upcoming games with predictions
- Display prediction confidence scores
- Show historical prediction accuracy
- Basic team statistics
- Model performance metrics over time
- Lightweight, functional design (polish comes later)

#### Documentation
- README with project overview
- Setup instructions
- Architecture diagram
- Model performance documentation
- Known limitations and future improvements

### Explicitly Out of Scope
- Real-time data updates (weekly batch updates sufficient)
- Point spread predictions (binary win/loss only)
- Player-level data and injury reports (team-level only)
- Live betting integration or odds
- Mobile responsiveness (desktop-first)
- Cloud deployment (local only for MVP)
- Authentication or multi-user support
- Advanced ML techniques (ensemble models, deep learning, etc.)
- NBA basketball predictions (future extension)
- Automated scheduling/cron jobs (manual execution acceptable)

---

## 4. Functional Requirements

### Data Collection Requirements
- **FR-1**: System shall fetch NFL game schedules from ESPN API
- **FR-2**: System shall fetch completed game scores from ESPN API
- **FR-3**: System shall collect basic team statistics (wins, losses, points for/against)
- **FR-4**: System shall store all fetched data in SQLite database
- **FR-5**: System shall handle API failures gracefully with appropriate error messages
- **FR-6**: System shall support fetching historical data (last 4-6 weeks minimum)

### Storage Requirements
- **FR-7**: SQLite database shall store games with: game_id, date, home_team, away_team, home_score, away_score
- **FR-8**: Database shall store teams with: team_id, name, conference, division
- **FR-9**: Database shall store predictions with: prediction_id, game_id, predicted_winner, confidence, model_version, timestamp
- **FR-10**: Database shall store model metrics with: model_id, accuracy, precision, recall, training_date
- **FR-11**: Database schema shall be normalized to avoid data redundancy

### Machine Learning Requirements
- **FR-12**: System shall implement a PredictionModel interface/abstract class
- **FR-13**: System shall train model using historical game data
- **FR-14**: System shall generate predictions for upcoming games
- **FR-15**: System shall output confidence scores (0-100%) for predictions
- **FR-16**: System shall evaluate model performance on test data
- **FR-17**: System shall allow swapping ML algorithms without changing interface
- **FR-18**: System shall track model versions and performance over time

### Dashboard Requirements
- **FR-19**: Dashboard shall display upcoming games with predictions
- **FR-20**: Dashboard shall show confidence scores for each prediction
- **FR-21**: Dashboard shall display historical prediction accuracy
- **FR-22**: Dashboard shall show model performance metrics (accuracy, precision, recall)
- **FR-23**: Dashboard shall allow filtering by week or date range
- **FR-24**: Dashboard shall be accessible via web browser at localhost

---

## 5. Non-Functional Requirements

### Performance
- **NFR-1**: Data collection from ESPN API shall complete within 30 seconds
- **NFR-2**: Model training shall complete within 2 minutes on MacBook
- **NFR-3**: Prediction generation shall complete within 5 seconds
- **NFR-4**: Dashboard page load time shall be under 3 seconds

### Reliability
- **NFR-5**: System shall handle ESPN API downtime gracefully
- **NFR-6**: SQLite operations shall use transactions to prevent data corruption
- **NFR-7**: System shall validate all data before storage

### Maintainability
- **NFR-8**: Code shall follow modular design with clear separation of concerns
- **NFR-9**: Functions shall have single responsibility
- **NFR-10**: All modules shall have clear interfaces
- **NFR-11**: Configuration shall be externalized (not hardcoded)

### Usability
- **NFR-12**: Dashboard shall be intuitive without requiring documentation
- **NFR-13**: Error messages shall be clear and actionable
- **NFR-14**: README shall enable setup in under 15 minutes

### Portability
- **NFR-15**: System shall run on MacBook (M-series or Intel)
- **NFR-16**: All dependencies shall be managed via requirements.txt
- **NFR-17**: Python version requirement: 3.10+

---

## 6. Database Schema

### Tables Overview

**games**
- Primary key: game_id
- Stores all NFL games with dates, teams, and scores
- Tracks season, week, game type (regular/playoff)

**teams**
- Primary key: team_id
- Stores team information and basic statistics
- Updated after each data collection run

**predictions**
- Primary key: prediction_id
- Links to games table via game_id
- Stores model predictions with confidence and version
- Includes timestamp for tracking when prediction was made

**model_metrics**
- Primary key: metric_id
- Stores model performance evaluations
- Tracks accuracy, precision, recall, F1 score
- Links to model_version for comparison over time

### Key Relationships
- predictions.game_id → games.game_id (many-to-one)
- games.home_team_id → teams.team_id (many-to-one)
- games.away_team_id → teams.team_id (many-to-one)

---

## 7. Machine Learning Approach

### Model Architecture
- **Interface-based design**: All models implement PredictionModel interface
- **Methods required**: train(), predict(), evaluate()
- **Initial algorithm**: Logistic Regression or Random Forest (to be determined)
- **Future algorithms**: Easily swappable via interface implementation

### Features (MVP)
- Home team indicator (binary)
- Team win percentage
- Team points per game average
- Team points allowed per game average
- Head-to-head historical performance (if available)

### Training Approach
- **Training set**: Historical games from current season (weeks 1-N minus 2)
- **Test set**: Most recent 2 weeks for validation
- **Evaluation metrics**: Accuracy, Precision, Recall, F1 Score
- **Retraining**: Manual trigger after each week's data collection

### Prediction Output
- Predicted winner (team_id)
- Confidence score (0-100%)
- Model version used
- Timestamp of prediction

---

## 8. Dashboard Specifications

### Pages/Views

**Home/Predictions View**
- Display upcoming games for current week
- Show predicted winner with confidence percentage
- Visual indicator (color coding) for confidence levels
- Game date, time, teams displayed clearly

**Historical Performance View**
- Overall model accuracy percentage
- Accuracy trend over time (line chart)
- Confusion matrix or breakdown of correct/incorrect predictions
- Filter by week/date range

**Model Metrics View**
- Current model performance statistics
- Comparison table if multiple model versions exist
- Training date and dataset size information

### UI/UX Principles
- Minimal, functional design (not fancy)
- Clear data hierarchy and readability
- Responsive tables and charts
- No authentication required (single user, local)

---

## 9. Development Phases

### Phase 1: Data Collection & Storage (Days 1-2)
- Set up project structure and Git repo
- Implement ESPN API data fetching scripts
- Create SQLite database schema
- Test data collection for current week and historical data
- Verify data integrity and completeness

### Phase 2: Machine Learning (Days 3-4)
- Implement PredictionModel interface
- Create initial model implementation (Logistic Regression or Random Forest)
- Feature engineering and data preparation
- Train model on historical data
- Evaluate model performance
- Generate predictions for upcoming games

### Phase 3: Dashboard (Days 5-6)
- Set up Streamlit application structure
- Implement predictions view
- Implement historical performance view
- Implement model metrics view
- Add basic styling and layout
- Test end-to-end flow

### Phase 4: Documentation & Polish (Day 7)
- Write comprehensive README
- Create architecture diagram
- Document model performance
- Add code comments
- Test fresh setup from README instructions
- Create demo screenshots or video
- Push to GitHub with proper .gitignore

---

## 10. Risk Assessment & Mitigation

### Technical Risks

**Risk: ESPN API changes or becomes unavailable**
- Likelihood: Medium
- Impact: High
- Mitigation: Use multiple API endpoints, document API structure, design data layer to easily swap sources

**Risk: Insufficient historical data for model training**
- Likelihood: Low
- Impact: Medium
- Mitigation: Start with current season data (9+ weeks available), can extend to previous seasons if needed

**Risk: Model accuracy too low to be impressive**
- Likelihood: Medium
- Impact: Medium
- Mitigation: Focus on engineering quality over prediction accuracy, document challenges in sports prediction, compare to baseline (50% random)

**Risk: 1-week timeline too aggressive**
- Likelihood: Medium
- Impact: High
- Mitigation: Ruthlessly prioritize MVP features, cut scope aggressively if needed, focus on one polished feature over many half-done features

### Non-Technical Risks

**Risk: Project doesn't differentiate from other portfolios**
- Likelihood: Low
- Impact: Medium
- Mitigation: Emphasize clean architecture, modular design, proper software engineering practices over ML sophistication

---

## 11. Success Criteria

### Must Have (MVP Requirements)
- ✅ Data collection from ESPN API working
- ✅ SQLite database with proper schema
- ✅ At least one trained ML model
- ✅ Predictions generated for upcoming games
- ✅ Functional Streamlit dashboard
- ✅ README with setup instructions
- ✅ Code pushed to GitHub

### Should Have (Important but not blocking)
- ✅ Model accuracy above 55% (better than random)
- ✅ Clean, modular code structure
- ✅ Historical performance tracking over multiple weeks
- ✅ Architecture documentation

### Nice to Have (Future enhancements)
- Multiple model comparison
- More sophisticated features (weather, injuries, etc.)
- Automated data refresh scheduling
- Deploy to cloud (Railway, Render, etc.)
- NBA basketball extension
- More polished UI design

---

## 12. Future Enhancements (Post-MVP)

### Phase 2 Enhancements (Week 2+)
- Add additional ML models (Gradient Boosting, XGBoost)
- Model comparison and ensemble approaches
- More sophisticated features (rest days, injuries, weather)
- Automated data collection scheduling
- Historical data from previous seasons

### Phase 3 Enhancements (Month 2+)
- NBA basketball predictions
- Point spread predictions (not just win/loss)
- React frontend (replace Streamlit)
- Cloud deployment with CI/CD pipeline
- API endpoint for predictions
- User authentication for tracking personal predictions

### Production Considerations (If Scaling)
- PostgreSQL instead of SQLite
- Redis caching layer
- Monitoring and alerting
- Rate limiting for ESPN API
- Horizontal scaling considerations

---

## 13. Assumptions & Dependencies

### Assumptions
- ESPN's unofficial API will remain accessible and stable during development
- MacBook has sufficient compute for model training (scikit-learn is lightweight)
- 1 week timeline assumes 30-35 hours of focused development time
- Current NFL season has enough games (9+ weeks) for meaningful training data
- User (developer) has Python and basic development tools already installed

### Dependencies
- Python 3.10 or higher
- Internet connection for API access
- ESPN API availability
- Standard Python data science libraries (pandas, numpy, scikit-learn)
- Streamlit for dashboard
- SQLite (built into Python)

### External Factors
- NFL season must be active (not offseason)
- ESPN API reliability
- No blocking personal/work commitments during 1-week sprint

---

## 14. Appendix

### Glossary
- **MAG-7**: Magnificent 7 tech companies (Google, Apple, Microsoft, Amazon, Meta, Tesla, Nvidia)
- **MCP Server**: Model Context Protocol server (initially considered, removed from scope)
- **Backtesting**: Testing model on historical data to evaluate performance
- **Binary Classification**: Predicting one of two outcomes (win or loss)
- **Confidence Score**: Model's certainty in prediction (0-100%)

### Reference Links
- ESPN API Documentation (unofficial): GitHub gists and Stack Overflow discussions
- scikit-learn Documentation: https://scikit-learn.org
- Streamlit Documentation: https://docs.streamlit.io
- SQLite Documentation: https://www.sqlite.org/docs.html

### Contact & Support
- This is a solo portfolio project
- GitHub issues for tracking development progress
- No external stakeholders or support requirements