import os
import time
import pandas as pd
import numpy as np
import xgboost as xgb
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Global variables for models and data
models = {'F1_132KV_PowerConsumption': {}, 'F2_132KV_PowerConsumption': {}, 'F3_132KV_PowerConsumption': {}}
df_features = None
df_holidays = None

FEEDERS = ['F1_132KV_PowerConsumption', 'F2_132KV_PowerConsumption', 'F3_132KV_PowerConsumption']
MAX_HORIZON = 144

weather_holiday_cols = [
    'Temperature', 'Humidity', 'WindSpeed', 'CloudCover', 
    'temp_squared', 'temp_humidity_interaction', 
    'is_holiday', 'hol_type_national', 'hol_type_national/religious', 
    'hol_type_none', 'hol_type_religious', 'hol_type_state', 
    'hol_type_state/regional', 'hol_type_state/religious', 'hol_type_state/tribal', 
    'days_since_last_holiday', 'days_to_next_holiday', 
    'is_day_before_holiday', 'is_day_after_holiday'
]

origin_feature_cols = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    global df_features, df_holidays, origin_feature_cols
    print("Initializing APU Forecasting API...")
    
    # 1. Load feature data (Simulating historical database / feature store)
    data_path = 'data/processed/features.csv'
    if not os.path.exists(data_path):
        data_path = '../data/processed/features.csv' # Handle running from different cwd
        
    print(f"Loading features from {data_path}...")
    df_features = pd.read_csv(data_path)
    df_features['Datetime'] = pd.to_datetime(df_features['Datetime'])
    df_features.set_index('Datetime', inplace=True)
    df_features = df_features.astype(float)
    
    # Identify base features exactly as training did
    all_cols = df_features.columns.tolist()
    base_feature_cols = [c for c in all_cols if c not in FEEDERS]
    origin_feature_cols = [c for c in base_feature_cols if c not in weather_holiday_cols]

    # 2. Load holiday data
    hol_path = 'data/holidays_dhanbad_2017.csv'
    if not os.path.exists(hol_path):
        hol_path = '../data/holidays_dhanbad_2017.csv'
    if os.path.exists(hol_path):
        df_holidays = pd.read_csv(hol_path)
    
    # 3. Load all 432 XGBoost models
    print("Loading 432 XGBoost models into memory. This takes a few seconds...")
    start = time.time()
    
    models_dir = 'models'
    if not os.path.exists(models_dir):
        models_dir = '../models'
        
    for feeder in FEEDERS:
        for h in range(1, MAX_HORIZON + 1):
            model_path = os.path.join(models_dir, f"{feeder}_h{h}.json")
            if os.path.exists(model_path):
                m = xgb.XGBRegressor()
                m.load_model(model_path)
                models[feeder][h] = m
            else:
                print(f"Warning: Model not found at {model_path}")
                
    print(f"Startup complete in {time.time() - start:.2f} seconds.")
    
    yield
    
    print("Shutting down APU Forecasting API...")

# Initialize FastAPI app
app = FastAPI(
    title="Apex Power Forecasting API",
    description="Intelligent Power Demand Forecasting for Apex Power & Utilities",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for the future frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
def read_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.get("/api/health")
def health_check():
    return {"status": "ok", "models_loaded": len(models[FEEDERS[0]]) == MAX_HORIZON}

@app.get("/api/holidays")
def get_holidays():
    if df_holidays is None:
        return []
    return df_holidays.to_dict(orient="records")

@app.get("/api/weather")
def get_weather(origin: str = "2017-12-01T00:00:00"):
    """
    Returns weather data for the next 24 hours (144 blocks) from the origin timestamp.
    """
    try:
        origin_dt = pd.to_datetime(origin)
    except:
        raise HTTPException(status_code=400, detail="Invalid origin timestamp. Use format YYYY-MM-DDTHH:MM:SS")
        
    timestamps = [origin_dt + pd.Timedelta(minutes=10*h) for h in range(1, MAX_HORIZON + 1)]
    
    if timestamps[-1] > df_features.index.max():
        raise HTTPException(status_code=400, detail="Requested forecast window exceeds available simulated data.")
    
    future_data = df_features.loc[timestamps, ['Temperature', 'Humidity', 'WindSpeed', 'CloudCover']]
    
    return {
        "timestamps": [t.isoformat() for t in timestamps],
        "temperature": future_data['Temperature'].tolist(),
        "humidity": future_data['Humidity'].tolist(),
        "cloud_cover": future_data['CloudCover'].tolist(),
        "wind_speed": future_data['WindSpeed'].tolist()
    }

@app.get("/api/forecast")
def get_forecast(origin: str = "2017-12-01T00:00:00"):
    """
    Generates a 24-hour demand forecast (144 steps) for all 3 feeders.
    """
    try:
        origin_dt = pd.to_datetime(origin)
    except:
        raise HTTPException(status_code=400, detail="Invalid origin timestamp. Use format YYYY-MM-DDTHH:MM:SS")
        
    if origin_dt not in df_features.index:
        raise HTTPException(status_code=404, detail="Origin timestamp not found in feature store.")
        
    max_future_time = origin_dt + pd.Timedelta(minutes=10*MAX_HORIZON)
    if max_future_time > df_features.index.max():
        raise HTTPException(status_code=400, detail="Forecast horizon exceeds available simulated data.")

    # Base features from origin time t
    base_features_row = df_features.loc[origin_dt, origin_feature_cols].to_frame().T
    base_features_row.reset_index(drop=True, inplace=True)
    
    results = {
        "timestamps": [],
        "F1": [],
        "F2": [],
        "F3": [],
        "total": []
    }
    
    X_rows = []
    
    for h in range(1, MAX_HORIZON + 1):
        future_time = origin_dt + pd.Timedelta(minutes=10*h)
        results["timestamps"].append(future_time.isoformat())
        
        exog_row = df_features.loc[future_time, weather_holiday_cols].to_frame().T
        exog_row.reset_index(drop=True, inplace=True)
        
        # Concatenate base features and future exogenous features
        X = pd.concat([base_features_row, exog_row], axis=1)
        X_rows.append(X)
        
    # Run the models
    for feeder in FEEDERS:
        feeder_preds = []
        for h in range(1, MAX_HORIZON + 1):
            X = X_rows[h-1]
            pred = models[feeder][h].predict(X)[0]
            feeder_preds.append(float(pred))
            
        short_name = feeder.split('_')[0]
        results[short_name] = feeder_preds
        
    results["total"] = [sum(x) for x in zip(results["F1"], results["F2"], results["F3"])]
    
    return results

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
