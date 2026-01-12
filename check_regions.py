import pandas as pd
try:
    df = pd.read_csv("e:/Heatwave_Model/heatwave_prediction_india/data/India's_Weather_data_for_HeatWave.csv")
    print("Unique Regions (States):", df['region'].unique())
    print("Unique Location Names:", df['location_name'].unique()[:10])
except Exception as e:
    print(e)
