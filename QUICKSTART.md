# 🏈 Quick Start Guide

## Your NFL Prediction System is Ready!

### Current Status
✅ **32 NFL teams** collected
✅ **149 games** in database (136 completed, 13 upcoming)
✅ **Model trained** with 77.8% accuracy
✅ **13 predictions** generated for Week 10
✅ **Dashboard** ready to launch

---

## 🚀 View Your Predictions Now

```bash
# Launch the dashboard
./run_dashboard.sh

# Or manually:
source spvenv/bin/activate
streamlit run src/dashboard/app.py
```

The dashboard will open in your browser at **http://localhost:8501**

### Dashboard Navigation

1. **🎯 Predictions** - See upcoming game predictions with confidence scores
2. **📊 Historical Performance** - View model accuracy and trends
3. **🤖 Model Metrics** - Detailed performance statistics

---

## 🔄 Weekly Update Workflow

As the NFL season progresses, update your system weekly:

### Step 1: Update Game Scores
```bash
source spvenv/bin/activate
python scripts/collect_data.py --update 10
```

### Step 2: Retrain Model (when enough new data)
```bash
python scripts/train_model.py --version v1.1 --max-week 10
```

### Step 3: Generate New Predictions
```bash
python scripts/generate_predictions.py --version v1.1 --training-max-week 10
```

### Step 4: View Updated Dashboard
```bash
./run_dashboard.sh
```

---

## 📁 Project Structure

```
sports_predictor/
├── scripts/
│   ├── collect_data.py          # ESPN data collection
│   ├── train_model.py            # Model training
│   ├── generate_predictions.py  # Prediction generation
│   └── check_data.py             # Data verification
├── src/
│   ├── data_collection/          # ESPN API client
│   ├── database/                 # SQLite operations
│   ├── models/                   # ML models
│   ├── features/                 # Feature engineering
│   └── dashboard/                # Streamlit app
├── data/
│   ├── nfl_predictions.db        # SQLite database
│   └── models/                   # Saved ML models
├── config/
│   └── config.yaml               # Configuration
└── run_dashboard.sh              # Dashboard launcher
```

---

## 🎯 Key Features

### Smart Predictions
- 13 engineered features per game
- Confidence scores (50-100%)
- Color-coded reliability indicators

### Model Performance
- **77.8% accuracy** on test data
- **90.9% precision** (high confidence predictions)
- Trained on 135 real NFL games

### Interactive Dashboard
- Real-time prediction viewing
- Historical accuracy tracking
- Model performance metrics
- Visual charts and trends

---

## 💡 Tips

1. **High Confidence Predictions** (🟢 >70%): Most reliable
2. **Update Weekly**: Keep data fresh for better predictions
3. **Retrain Periodically**: More data = better accuracy
4. **Check Calibration**: Compare predicted vs actual confidence

---

## 🐛 Troubleshooting

**Database not found?**
```bash
# Re-collect data
python scripts/collect_data.py --teams
python scripts/collect_data.py --season 2025 --start-week 1 --end-week 10
```

**Model not found?**
```bash
# Re-train model
python scripts/train_model.py --version v1.0 --max-week 9
```

**No predictions?**
```bash
# Re-generate predictions
python scripts/generate_predictions.py --version v1.0
```

---

## 📚 Full Documentation

See `README.md` for complete documentation including:
- Detailed architecture
- API documentation
- Configuration options
- Testing instructions
- Future enhancement plans

---

**Ready to see your predictions? Launch the dashboard now:**

```bash
./run_dashboard.sh
```

Happy predicting! 🏈
