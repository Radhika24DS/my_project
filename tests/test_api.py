from fastapi.testclient import TestClient
import sys
import os

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app import app

client = TestClient(app)

def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Heatwave Prediction API is running."}

def test_predict_endpoint():
    payload = {
        "temperature_celsius": 42.0,
        "humidity": 60.0,
        "wind_kph": 5.0,
        "uv_index": 8.0,
        "pm2_5": 150.0,
        "pm10": 200.0,
        "aod": 1.2
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "risk_level" in data
    assert "probability" in data
    assert "heat_index" in data
    assert data["heat_index"] > 40  # Should be high for these inputs
    assert data["risk_level"] in ["Moderate", "Extreme"]

def test_predict_low_risk():
    payload = {
        "temperature_celsius": 25.0,
        "humidity": 40.0,
        "wind_kph": 15.0,
        "uv_index": 3.0,
        "pm2_5": 20.0,
        "pm10": 40.0,
        "aod": 0.2
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["risk_level"] == "Low"
