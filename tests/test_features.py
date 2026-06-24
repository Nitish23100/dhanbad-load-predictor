import pandas as pd
import pytest
import os

def test_features_structure():
    """T5.3, T5.4: Feature matrix validation"""
    data_path = "data/processed/features.csv"
    if not os.path.exists(data_path):
        data_path = "../data/processed/features.csv"
        
    df = pd.read_csv(data_path)
    assert len(df) > 0, "Feature dataset is empty"
    
    # Check that critical lag columns exist
    assert "F1_132KV_PowerConsumption_lag_10min" in df.columns
    assert "F1_132KV_PowerConsumption_lag_1day" in df.columns
    
    # Check that weather columns exist
    assert "Temperature" in df.columns
    
    # Ensure there are no NaNs in the core dataset
    # (Because the max_lag was dropped during feature engineering)
    assert df["Temperature"].isna().sum() == 0

def test_holiday_data():
    """T4.1, T4.3: Holiday validation"""
    hol_path = "data/holidays_dhanbad_2017.csv"
    if not os.path.exists(hol_path):
        hol_path = "../data/holidays_dhanbad_2017.csv"
        
    df = pd.read_csv(hol_path)
    # T4.1: At least 20 holidays
    assert len(df) >= 20 
    
    # T4.3: Check for regional specific holiday (Chhath Puja)
    names = df['name'].str.lower().tolist()
    has_chhath = any("chhath" in name for name in names)
    assert has_chhath, "Chhath Puja is missing from the calendar"

def test_models_saved():
    """T6.5: Verify all 432 models were successfully saved"""
    models_dir = "models"
    if not os.path.exists(models_dir):
        models_dir = "../models"
        
    feeders = ['F1_132KV_PowerConsumption', 'F2_132KV_PowerConsumption', 'F3_132KV_PowerConsumption']
    for feeder in feeders:
        for h in range(1, 145):
            path = os.path.join(models_dir, f"{feeder}_h{h}.json")
            assert os.path.exists(path), f"Missing model: {path}"
