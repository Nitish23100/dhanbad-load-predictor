# Intelligent Power Demand Forecasting

## Project Overview
This project is an Intelligent Power Demand Forecasting proof-of-concept developed for **Apex Power & Utilities (APU)**. The primary objective is to predict electricity demand for every 10-minute block of the day (144 blocks total / 24 hours) across three 132 KV feeders located in Dhanbad, Jharkhand, India.

## Current Progress & Phases

We are following a structured phase-by-phase development approach:

- **Phase 1: Data Loading & Datetime Validation** ✅ 
  - Validated chronological order, checked for gaps, and asserted data integrity.
- **Phase 2: Exploratory Data Analysis (EDA) & Outlier Handling** ✅ 
  - Investigated temperature seasonality, day/night cycles, and treated negative/zero power anomalies.
- **Phase 3: Weather API Integration** ✅
  - Integrated the **Open-Meteo Archive API** to retrieve historical weather parameters (Temperature, Humidity, Wind Speed, and Cloud Cover) without needing an API key.
- **Phase 4: Holiday Calendar Sourcing** ✅
  - Sourced localized holidays specific to Dhanbad and the state of Jharkhand.
- **Phase 5: Feature Engineering** ✅
  - Generated time/calendar features, rolling window statistics, lag variables, and weather interaction features (67 features total).
- **Phase 6: Multi-Step Forecasting Strategy & Model Training** ✅
  - Utilized a **Direct Multi-Output Strategy** to train 144 independent XGBoost models per feeder (432 models total) to prevent recursive error compounding over the 24-hour horizon. Achieved MAPE scores of 3.16% and 4.12% for Feeders 1 and 2 respectively.
- **Phase 7: Backend API (FastAPI)** ✅
  - Implemented `/api/forecast`, `/api/weather`, and `/api/holidays` endpoints that load the 432 trained models at startup and serve 24-hour forecast data securely over REST.
- **Phase 8: Frontend Dashboard & Docker Deployment** ✅
  - Built an interactive, single-page UI dashboard using Vanilla CSS (glassmorphism design) and Chart.js to visualize the 24-hour forecasts. Packaged the entire application stack into a `Dockerfile`.

## Running the Application

### Option 1: Native Python
1. Ensure Python 3.11+ is installed.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the server: `python app/main.py`
4. Visit `http://localhost:8000` in your browser.

### Option 2: Docker
1. Build the image: `docker build -t apex-power-forecast .`
2. Run the container: `docker run -p 8000:8000 apex-power-forecast`
3. Visit `http://localhost:8000` in your browser.

```
├── data/                    # Raw CSVs and processed feature datasets
├── models/                  # (Git ignored) Trained XGBoost model JSON artifacts
├── notebooks/               # Jupyter notebooks for EDA and testing
├── scripts/
│   ├── phase1_validation.py # Data structural and physical validation
│   ├── phase3_weather.py    # Open-Meteo API fetching and caching
│   ├── phase5_features.py   # Feature engineering pipeline
│   └── phase6_modeling.py   # XGBoost multi-model training script
├── README.md                # Project documentation
└── .gitignore               # Ignored files and model artifacts
```

## Repository Structure & Submission Files

- **`notebooks/01_EDA_and_Data_Prep.ipynb`**: Jupyter Notebook documenting the EDA, data cleaning, feature engineering, and model justification.
- **`app/main.py`**: Backend FastAPI code serving the forecasting endpoints.
- **`app/static/`**: Frontend code for the interactive visualization dashboard.
- **`Dockerfile`**: Docker configuration for seamless containerization and deployment.
- **`README.md`**: This comprehensive document explaining the project and run instructions.
- **`Utility_consumption.csv`**: The provided mock data file ensuring full reproducibility.

## Reproducibility Pipeline
To reproduce the machine learning models from scratch before running the dashboard:
1. Ensure the raw `Utility_consumption.csv` is present in the project directory.
2. Execute the Python scripts in the `scripts/` directory in sequential order (`phase1` through `phase6`) to generate features and train the XGBoost models.
3. Start the application using either Docker or Native Python as described above.
