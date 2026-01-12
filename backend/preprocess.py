import pandas as pd
import numpy as np
import os

# Define paths
# Using relative path from backend/preprocess.py to ../data/weather_data.csv
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")
WEATHER_PATH = os.path.join(DATA_DIR, "India's_Weather_data_for_HeatWave.csv")

def load_data():
    """Loads cleaned weather data."""
    if not os.path.exists(WEATHER_PATH):
        raise FileNotFoundError(f"Weather data file not found at {WEATHER_PATH}. Run generation script first.")
    
    df = pd.read_csv(WEATHER_PATH)
    return df

def calculate_heat_index(T, RH):
    """
    Calculates Heat Index based on NOAA equation.
    T: Temperature in Celsius
    RH: Relative Humidity in %
    """
    # Convert T to Fahrenheit
    T_F = (T * 9/5) + 32
    
    # Simple formula first
    HI = 0.5 * (T_F + 61.0 + ((T_F-68.0)*1.2) + (RH*0.094))
    
    # Full regression equation
    if HI >= 80:
        HI = -42.379 + 2.04901523*T_F + 10.14333127*RH - .22475541*T_F*RH \
             - .00683783*T_F*T_F - .05481717*RH*RH + .00122874*T_F*T_F*RH \
             + .00085282*T_F*RH*RH - .00000199*T_F*T_F*RH*RH
             
    # Convert back to Celsius
    HI_C = (HI - 32) * 5/9
    return HI_C

def feature_engineering(df):
    """Creates features for the model."""
    df['last_updated'] = pd.to_datetime(df['last_updated'])
    df = df.sort_values(by=['location_name', 'last_updated'])
    
    # Heat Index
    df['heat_index'] = df.apply(lambda row: calculate_heat_index(row['temperature_celsius'], row['humidity']), axis=1)
    
    # Target: Heatwave Risk Level
    # 0: Low (<33)
    # 1: Moderate (33-42)
    # 2: Extreme (>=42) or Temp > 43
    
    conditions = [
        (df['heat_index'] < 33),
        (df['heat_index'] >= 33) & (df['heat_index'] < 42),
        (df['heat_index'] >= 42)
    ]
    
    base_risk = np.select(conditions, [0, 1, 2], default=0)
    
    # Override based on absolute temperature
    df['risk_level'] = base_risk
    
    # If Temp > 40 and currently Low, bump to Moderate
    df.loc[(df['temperature_celsius'] > 40) & (df['risk_level'] == 0), 'risk_level'] = 1
    
    # If Temp > 43, force Extreme
    df.loc[df['temperature_celsius'] > 43, 'risk_level'] = 2
    
    return df

def get_processed_data():
    df = load_data()
    df = feature_engineering(df)
    return df

if __name__ == "__main__":
    df = get_processed_data()
    print("Data processed successfully.")
    print(df[['temperature_celsius', 'humidity', 'heat_index', 'risk_level']].head())
