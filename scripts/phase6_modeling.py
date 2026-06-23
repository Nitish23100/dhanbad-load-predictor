import os
import json
import time
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.metrics import mean_squared_error, mean_absolute_error

print("Phase 6: Multi-Step Forecasting Strategy & Model Training")
start_time = time.time()

# 1. Configuration & Directories
DATA_PATH = 'data/processed/features.csv'
MODEL_DIR = 'models'
os.makedirs(MODEL_DIR, exist_ok=True)

FEEDERS = [
    'F1_132KV_PowerConsumption', 
    'F2_132KV_PowerConsumption', 
    'F3_132KV_PowerConsumption'
]

# The horizons for 24-hour forecast at 10-minute resolution
MAX_HORIZON = 144 

# 2. Load Data
print(f"Loading feature-engineered data from {DATA_PATH}...")
df = pd.read_csv(DATA_PATH)
df['Datetime'] = pd.to_datetime(df['Datetime'])
df.set_index('Datetime', inplace=True)
df = df.astype(float)
print(f"Data loaded. Shape: {df.shape}")

# 3. Train/Test Split Definitions
# Split date: Nov 20, 2017 (after Jharkhand Foundation Day on Nov 15)
test_start = pd.to_datetime('2017-11-20 00:00:00')
# Gap = 150 steps (144 max horizon + 6 buffer) = 25 hours
gap_steps = MAX_HORIZON + 6
train_end = test_start - pd.Timedelta(minutes=10 * gap_steps)

print(f"Train end date: {train_end}")
print(f"Test start date: {test_start}")
print(f"Gap: {gap_steps} steps ({gap_steps*10/60:.2f} hours)")

# 4. Feature Groups
# Base features known at origin time t (calendar, lags, rolling)
all_cols = df.columns.tolist()
exclude_cols = FEEDERS

base_feature_cols = [c for c in all_cols if c not in exclude_cols]

# Exogenous features that need to be shifted to t+h
weather_holiday_cols = [
    'Temperature', 'Humidity', 'WindSpeed', 'CloudCover', 
    'temp_squared', 'temp_humidity_interaction', 
    'is_holiday', 'hol_type_national', 'hol_type_national/religious', 
    'hol_type_none', 'hol_type_religious', 'hol_type_state', 
    'hol_type_state/regional', 'hol_type_state/religious', 'hol_type_state/tribal', 
    'days_since_last_holiday', 'days_to_next_holiday', 
    'is_day_before_holiday', 'is_day_after_holiday'
]

# Ensure they exist in base_feature_cols
weather_holiday_cols = [c for c in weather_holiday_cols if c in base_feature_cols]

# Base features that are NOT shifted (lags, rolling stats, calendar)
origin_feature_cols = [c for c in base_feature_cols if c not in weather_holiday_cols]

base_features_df = df[origin_feature_cols]

# 5. Model Training & Evaluation
results = []
metrics = {}

# XGBoost Hyperparameters
xgb_params = {
    'n_estimators': 500,
    'max_depth': 6,
    'learning_rate': 0.05,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
    'min_child_weight': 5,
    'early_stopping_rounds': 50,
    'eval_metric': 'rmse',
    'tree_method': 'hist', # Fast histogram optimized algorithm
    'n_jobs': 4 # Use multiple cores
}

for feeder in FEEDERS:
    print(f"\n--- Training Models for {feeder} ---")
    metrics[feeder] = {'rmse': [], 'mae': [], 'mape': []}
    
    for h in range(1, MAX_HORIZON + 1):
        if h % 24 == 0 or h == 1:
            print(f"  Training horizon h={h}...")
            
        # Target is shifted backwards by h
        target_h = df[feeder].shift(-h)
        
        # Weather and holiday features shifted backwards by h
        shifted_exog = df[weather_holiday_cols].shift(-h)
        
        # Combine features
        X_h = pd.concat([base_features_df, shifted_exog], axis=1)
        
        # Drop rows with NaNs caused by the shift at the end of the dataset
        valid_mask = target_h.notna() & X_h[weather_holiday_cols[0]].notna()
        X_valid = X_h[valid_mask]
        y_valid = target_h[valid_mask]
        
        # Train / Test split masks
        train_mask = X_valid.index <= train_end
        test_mask = X_valid.index >= test_start
        
        X_train, y_train = X_valid[train_mask], y_valid[train_mask]
        X_test, y_test = X_valid[test_mask], y_valid[test_mask]
        
        # Assertion T6.0: No forward-target leakage
        max_train_origin = X_train.index.max()
        target_time = max_train_origin + pd.Timedelta(minutes=10 * h)
        assert target_time < test_start, f"Leakage detected! Target {target_time} falls in test period {test_start}"
        
        # Initialize & fit model
        model = xgb.XGBRegressor(**xgb_params)
        model.fit(
            X_train, y_train, 
            eval_set=[(X_test, y_test)], 
            verbose=False
        )
        
        # Predict on test set
        y_pred = model.predict(X_test)
        
        # Evaluation metrics
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        mae = mean_absolute_error(y_test, y_pred)
        
        # MAPE (avoiding div by zero)
        mask_non_zero = y_test != 0
        mape = np.mean(np.abs((y_test[mask_non_zero] - y_pred[mask_non_zero]) / y_test[mask_non_zero])) * 100
        
        metrics[feeder]['rmse'].append(rmse)
        metrics[feeder]['mae'].append(mae)
        metrics[feeder]['mape'].append(mape)
        
        # Save model
        model_path = os.path.join(MODEL_DIR, f"{feeder}_h{h}.json")
        model.save_model(model_path)

# 6. Aggregate Results
print("\n--- Final Evaluation ---")
for feeder in FEEDERS:
    avg_rmse = np.mean(metrics[feeder]['rmse'])
    avg_mae = np.mean(metrics[feeder]['mae'])
    avg_mape = np.mean(metrics[feeder]['mape'])
    print(f"{feeder}:")
    print(f"  Avg RMSE (across 144 horizons): {avg_rmse:.4f} MW")
    print(f"  Avg MAE  (across 144 horizons): {avg_mae:.4f} MW")
    print(f"  Avg MAPE (across 144 horizons): {avg_mape:.2f}%")

# Save metrics for reporting
with open('data/processed/phase6_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=2)

end_time = time.time()
print(f"\nPhase 6 completed in {(end_time - start_time) / 60:.2f} minutes.")
print(f"All 432 models saved to {MODEL_DIR}/ directory.")
