import pandas as pd
import sys

file_path = "e:/Heatwave_Model/data/India's_Weather_data_for_HeatWave.csv"
output_path = "e:/Heatwave_Model/heatwave_prediction_india/inspection_result.txt"

with open(output_path, 'w') as f:
    try:
        df = pd.read_csv(file_path)
        f.write(f"Columns: {list(df.columns)}\n")
        f.write(f"Shape: {df.shape}\n")
        f.write("First 2 rows:\n")
        f.write(df.head(2).to_string())
        f.write("\n")
        f.write("Dtypes:\n")
        f.write(df.dtypes.to_string())
    except Exception as e:
        f.write(f"Error: {e}")
