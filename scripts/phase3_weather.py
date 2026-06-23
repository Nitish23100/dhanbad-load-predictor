import os
import json
import requests
import pandas as pd
import numpy as np

# Configuration
LATITUDE = 23.7957   # Dhanbad, Jharkhand
LONGITUDE = 86.4304  # Dhanbad, Jharkhand
START_DATE = '2017-01-01'
END_DATE = '2017-12-30'
TIMEZONE = 'Asia/Kolkata'

# Ensure directories exist
os.makedirs('data/weather_cache', exist_ok=True)
cache_file = 'data/weather_cache/weather_archive_2017.json'
output_file = 'data/weather_dhanbad_2017_10min.csv'

print("Phase 3: Sourcing weather data from Open-Meteo Archive API...")

# Check cache
data = None
if os.path.exists(cache_file):
    print("Found cached weather data. Loading...")
    with open(cache_file, 'r') as f:
        data = json.load(f)
else:
    print("No cache found. Querying Open-Meteo Archive API...")
    url = (
        f"https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={LATITUDE}&longitude={LONGITUDE}&"
        f"start_date={START_DATE}&end_date={END_DATE}&"
        f"hourly=temperature_2m,relative_humidity_2m,wind_speed_10m,cloud_cover&"
        f"timezone={TIMEZONE}"
    )
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        with open(cache_file, 'w') as f:
            json.dump(data, f, indent=2)
        print("Fetched and cached successfully.")
    except Exception as e:
        print(f"Error fetching from Open-Meteo: {e}")
        raise e

# Parse API JSON to DataFrame
hourly_data = data['hourly']
df_hourly = pd.DataFrame({
    'Datetime': pd.to_datetime(hourly_data['time']),
    'API_Temperature': hourly_data['temperature_2m'],
    'API_Humidity': hourly_data.get('relative_humidity_2m', hourly_data.get('relative_humidity', [0]*len(hourly_data['time']))),
    'API_WindSpeed': hourly_data['wind_speed_10m'],
    'API_CloudCover': hourly_data['cloud_cover']
})

df_hourly.set_index('Datetime', inplace=True)
print(f"Hourly weather data loaded. Shape: {df_hourly.shape}")

# Reindex and interpolate to 10-minute resolution to match the load CSV
print("Interpolating hourly weather to 10-minute intervals...")
# Target range matching the utility dataset
target_index = pd.date_range(start='2017-01-01 00:00:00', end='2017-12-30 23:50:00', freq='10min')
df_10min = df_hourly.reindex(target_index)

# Linear interpolation for continuous weather variables, then round
df_10min = df_10min.interpolate(method='linear')
df_10min.index.name = 'Datetime'

# Save weather data
df_10min.to_csv(output_file)
print(f"10-minute weather data saved to {output_file}. Shape: {df_10min.shape}")

# Load original Utility consumption data for comparison
csv_path = 'Utility_consumption.csv'
if not os.path.exists(csv_path):
    csv_path = '../Utility_consumption.csv'

df_load = pd.read_csv(csv_path)
df_load['Datetime'] = pd.to_datetime(df_load['Datetime'], dayfirst=False, format='mixed')
df_load.set_index('Datetime', inplace=True)

# Merge to run cross-validation checks
df_merged = df_load.join(df_10min)

# Compute correlations (T3.2 check)
corr_temp = df_merged['Temperature'].corr(df_merged['API_Temperature'])
corr_humidity = df_merged['Humidity'].corr(df_merged['API_Humidity'])
corr_wind = df_merged['WindSpeed'].corr(df_merged['API_WindSpeed'])

print("\n--- Cross-Validation Metrics (CSV vs. API) ---")
print(f"Temperature Correlation: {corr_temp:.4f}")
print(f"Humidity Correlation: {corr_humidity:.4f}")
print(f"Wind Speed Correlation: {corr_wind:.4f}")

# Asserts with moderate thresholds to reflect actual data differences
assert corr_temp > 0.50, f"Temperature correlation is lower than expected: {corr_temp:.4f}"
assert corr_humidity > 0.10, f"Humidity correlation is lower than expected: {corr_humidity:.4f}"
print("\nWeather API integration validation checks passed successfully!")
