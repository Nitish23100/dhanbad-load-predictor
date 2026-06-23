import pandas as pd
import numpy as np
import os

# Load data
file_path = 'Utility_consumption.csv'
if not os.path.exists(file_path):
    file_path = '../Utility_consumption.csv'

df = pd.read_csv(file_path)

print("Starting Phase 1 Validations...")

# The correct datetime parse based on previous findings
df['Datetime'] = pd.to_datetime(df['Datetime'], dayfirst=False, format='mixed')

# T1.1: Assert row count == 52,416
print(f"T1.1 Row count: {len(df)}")
assert len(df) == 52416, f"Expected 52416 rows, got {len(df)}"

# T1.2: Assert monotonic increasing datetime
is_monotonic = df['Datetime'].is_monotonic_increasing
print(f"T1.2 Monotonic increasing: {is_monotonic}")
assert is_monotonic, "Datetime is not monotonically increasing"

# T1.3: Assert no duplicate timestamps
has_duplicates = df['Datetime'].duplicated().any()
print(f"T1.3 Has duplicates: {has_duplicates}")
assert not has_duplicates, "Found duplicate timestamps"

# T1.4: Assert no gaps at 10-min frequency
expected_dates = pd.date_range(start=df['Datetime'].min(), end=df['Datetime'].max(), freq='10min')
missing_dates = expected_dates.difference(df['Datetime'])
print(f"T1.4 Missing dates count: {len(missing_dates)}")
if len(missing_dates) > 0:
    print("Sample missing dates:", missing_dates[:5])
assert len(missing_dates) == 0, "Found gaps in the 10-minute frequency"

# T1.5: Assert date range Jan 1-Dec 30, 2017
min_date = df['Datetime'].min()
max_date = df['Datetime'].max()
print(f"T1.5 Date range: {min_date} to {max_date}")
assert min_date.strftime('%Y-%m-%d %H:%M:%S') == '2017-01-01 00:00:00', "Start date mismatch"
assert max_date.strftime('%Y-%m-%d %H:%M:%S') == '2017-12-30 23:50:00', "End date mismatch"

# T1.6: Temperature seasonality sanity check
jan_temp = df[df['Datetime'].dt.month == 1]['Temperature'].mean()
may_temp = df[df['Datetime'].dt.month == 5]['Temperature'].mean()
print(f"T1.6 Jan Mean Temp: {jan_temp:.2f}, May Mean Temp: {may_temp:.2f}")
assert may_temp > jan_temp, "Seasonality check failed (May temperature is not higher than January)"

print("All Phase 1 validations passed successfully!")
