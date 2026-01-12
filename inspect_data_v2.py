import pandas as pd
import os

try:
    df = pd.read_csv("e:/Heatwave_Model/heatwave_prediction_india/data/India's_Weather_data_for_HeatWave.csv")
    print("Columns:", df.columns.tolist())
    print("First 2 rows:")
    print(df.head(2))
    print("\nInfo:")
    print(df.info())
except Exception as e:
    print(e)
