from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pickle
import numpy as np
import pandas as pd
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from preprocess import calculate_heat_index, get_processed_data

app = FastAPI(title="Weather-Only Heatwave Prediction API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../models/heatwave_model.pkl")

# Load Model
if os.path.exists(MODEL_PATH):
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
else:
    model = None
    print("Warning: Model not found. Train model first.")

class PredictionInput(BaseModel):
    temperature_celsius: float
    humidity: float
    wind_kph: float
    uv_index: float

@app.get("/")
def home():
    return {"message": "Weather-Only Heatwave Prediction API is running."}

@app.post("/predict")
def predict(input_data: PredictionInput):
    if not model:
        raise HTTPException(status_code=500, detail="Model not loaded.")
    
    try:
        # Calculate Heat Index
        hi = calculate_heat_index(input_data.temperature_celsius, input_data.humidity)
        
        # Features
        features = np.array([[
            input_data.temperature_celsius,
            input_data.humidity,
            input_data.wind_kph,
            input_data.uv_index,
            hi
        ]])
        
        # Predict
        prediction = model.predict(features)[0]
        probs = model.predict_proba(features)[0]
        
        risk_map = {0: "Low", 1: "Moderate", 2: "Extreme"}
        risk_label = risk_map.get(prediction, "Unknown")
        
        return {
            "risk_level": risk_label,
            "probability": {
                "Low": float(probs[0]),
                "Moderate": float(probs[1]),
                "Extreme": float(probs[2])
            },
            "heat_index": round(hi, 2)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics")
def get_analytics():
    try:
        df = get_processed_data()
        
        # 1. Risk Distribution
        risk_counts = df['risk_level'].value_counts().sort_index().to_dict()
        risk_map = {0: "Low", 1: "Moderate", 2: "Extreme"}
        risk_dist = {risk_map[k]: int(v) for k, v in risk_counts.items()}
        
        # 2. Historical Trend (Daily Average Temperature)
        df['date'] = df['last_updated'].dt.date
        daily_trend = df.groupby('date')['temperature_celsius'].mean().sort_index()
        
        # Convert to list for JSON serialization
        trend_data = {
            "labels": [str(d) for d in daily_trend.index],
            "values": [round(val, 1) for val in daily_trend.values]
        }
        
        return {
            "risk_distribution": risk_dist,
            "historical_trend": trend_data,
            "state_wise_stats": get_state_stats(df)
        }
    except Exception as e:
         raise HTTPException(status_code=500, detail=str(e))

def get_state_stats(df):
    # Group by region (State) and take mean of numeric columns
    # We want the latest view or average over time? 
    # Let's do average over the dataset for general hotspots, 
    # or better: Average of the last available month/week to be "current" 
    # But since this is specific data, let's do overall average for the "Historical Analysis" context.
    
    state_groups = df.groupby('region')[['temperature_celsius', 'heat_index']].mean().round(2)
    state_groups = state_groups.reset_index().rename(columns={'region': 'state'})
    
    # Sort by Temp for leaderboard
    top_states = state_groups.sort_values('temperature_celsius', ascending=False).head(5)
    
    return {
        "all_states": state_groups.to_dict(orient='records'),
        "top_hotspots": top_states.to_dict(orient='records')
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
