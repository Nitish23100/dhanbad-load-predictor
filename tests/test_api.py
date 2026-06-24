import pytest
from fastapi.testclient import TestClient
from app.main import app, FEEDERS, MAX_HORIZON

def test_health():
    """T7.4: Health endpoint returns 200"""
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        assert response.json()["models_loaded"] == True

def test_holidays():
    """T7.3: Holidays endpoint returns 200 and data"""
    with TestClient(app) as client:
        response = client.get("/api/holidays")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert "name" in data[0]

def test_weather():
    """T7.2: Weather endpoint returns 200 and 144 steps of data"""
    with TestClient(app) as client:
        origin = "2017-12-01T00:00:00"
        response = client.get(f"/api/weather?origin={origin}")
        assert response.status_code == 200
        data = response.json()
        assert "temperature" in data
        assert "humidity" in data
        assert "cloud_cover" in data
        assert "wind_speed" in data
        assert len(data["temperature"]) == MAX_HORIZON
        assert len(data["timestamps"]) == MAX_HORIZON

def test_forecast():
    """T7.1 & T7.5: Forecast endpoint returns 200, 144 steps, reasonable values"""
    with TestClient(app) as client:
        origin = "2017-12-01T00:00:00"
        response = client.get(f"/api/forecast?origin={origin}")
        assert response.status_code == 200
        data = response.json()
        
        assert "timestamps" in data
        assert len(data["timestamps"]) == MAX_HORIZON
        
        for feeder in ["F1", "F2", "F3", "total"]:
            assert feeder in data
            assert len(data[feeder]) == MAX_HORIZON
            
            for val in data[feeder]:
                assert val >= 0
                assert val < 150000  
