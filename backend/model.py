import pandas as pd
import numpy as np
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import xgboost as xgb
from preprocess import get_processed_data

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "../models/heatwave_model.pkl")

os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

def train_model():
    print("Loading and processing data...")
    df = get_processed_data()
    
    # Features: Weather Only
    features = ['temperature_celsius', 'humidity', 'wind_kph', 'uv_index', 'heat_index']
    target = 'risk_level'
    
    X = df[features]
    y = df[target]
    
    print(f"Training with {len(X)} samples...")
    print(f"Class distribution:\n{y.value_counts()}")
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train XGBoost
    print("Training XGBoost...")
    model = xgb.XGBClassifier(
        objective='multi:softmax', 
        num_class=3, 
        eval_metric='mlogloss',
        use_label_encoder=False
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"Model Accuracy: {acc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, preds))
    
    # Save
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)
        
    print(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train_model()
