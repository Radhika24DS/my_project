import pandas as pd
import numpy as np
import os

# Paths
# Adjusted to correct relative path based on workspace structure
BASE_DIR = r"e:\Heatwave_Model"
DATA_DIR = os.path.join(BASE_DIR, "heatwave_prediction_india", "data")
INPUT_FILE = os.path.join(DATA_DIR, "India's_Weather_data_for_HeatWave.csv")
WEATHER_OUTPUT = os.path.join(DATA_DIR, "weather_data.csv")

def generate_data():
    print(f"Loading data from {INPUT_FILE}...")
    if not os.path.exists(INPUT_FILE):
        print(f"Error: Input file needed at {INPUT_FILE}")
        # Try finding it if path is slightly off
        return

    df = pd.read_csv(INPUT_FILE)
    
    # Cleaning Weather Data
    print("Cleaning weather data...")
    # Standardize column names
    df.columns = [c.strip().lower() for c in df.columns]
    
    # Convert date
    if 'last_updated' in df.columns:
        df['last_updated'] = pd.to_datetime(df['last_updated'])
        df['date'] = df['last_updated'].dt.date
    
    # Drop duplicates
    df = df.drop_duplicates()
    
    # Ensure numeric columns are numeric
    numeric_cols = ['temperature_celsius', 'humidity', 'wind_kph', 'uv_index']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    df = df.dropna(subset=numeric_cols)

    # Save cleaned weather data
    print(f"Saving cleaned weather data to {WEATHER_OUTPUT}...")
    df.to_csv(WEATHER_OUTPUT, index=False)
    print("Done.")

if __name__ == "__main__":
    generate_data()
