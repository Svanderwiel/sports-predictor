#!/bin/bash
# Launch the NFL Prediction Dashboard

# Activate virtual environment
source spvenv/bin/activate

# Run Streamlit app
streamlit run src/dashboard/app.py
