import json
import os

NOTEBOOKS_DIR = r"e:\Heatwave_Model\heatwave_prediction_india\notebooks"
os.makedirs(NOTEBOOKS_DIR, exist_ok=True)

def create_notebook(filename, cells):
    notebook_content = {
        "cells": cells,
        "metadata": {},
        "nbformat": 4,
        "nbformat_minor": 5
    }
    with open(os.path.join(NOTEBOOKS_DIR, filename), 'w') as f:
        json.dump(notebook_content, f, indent=2)

def new_markdown_cell(source):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": getattr(source, 'splitlines', lambda: [source])(keepends=True) if isinstance(source, str) else source
    }

def new_code_cell(source):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": getattr(source, 'splitlines', lambda: [source])(keepends=True) if isinstance(source, str) else source
    }

def create_eda_notebook():
    cells = [
        new_markdown_cell("# Exploratory Data Analysis (EDA)\n## Aerosol-Aware Heatwave Prediction"),
        new_code_cell("""import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import sys
import os

# Add backend to path
sys.path.append(os.path.abspath('../backend'))
from preprocess import load_data, feature_engineering

# Load Data
df = load_data()
df = feature_engineering(df)
df.head()"""),
        new_code_cell("""# Correlations
plt.figure(figsize=(10,8))
sns.heatmap(df[['temperature_celsius', 'humidity', 'pm2_5', 'pm10', 'aod', 'heat_index']].corr(), annot=True, cmap='coolwarm')
plt.title('Feature Correlations')
plt.show()"""),
        new_code_cell("""# Distributions
plt.figure(figsize=(12, 4))
plt.subplot(1, 2, 1)
sns.histplot(df['temperature_celsius'], kde=True, color='orange')
plt.title('Temperature Distribution')

plt.subplot(1, 2, 2)
sns.histplot(df['pm2_5'], kde=True, color='purple')
plt.title('PM2.5 Distribution')
plt.show()""")
    ]
    create_notebook('EDA.ipynb', cells)

def create_comparison_notebook():
    cells = [
        new_markdown_cell("# Model Comparison\n## XGBoost vs Random Forest vs Logistic Regression"),
        new_code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
import xgboost as xgb
import sys
import os

sys.path.append(os.path.abspath('../backend'))
from preprocess import get_processed_data

df = get_processed_data()
X = df[['temperature_celsius', 'humidity', 'wind_kph', 'uv_index', 'pm2_5', 'pm10', 'aod']]
y = df['risk_level']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)"""),
        new_code_cell("""# Train Models
models = {
    'Logistic Regression': LogisticRegression(max_iter=1000),
    'Random Forest': RandomForestClassifier(),
    'XGBoost': xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss')
}

results = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    results[name] = acc
    print(f"{name} Accuracy: {acc:.4f}")"""),
        new_code_cell("""# Compare
plt.bar(results.keys(), results.values(), color=['blue', 'green', 'orange'])
plt.ylim(0.5, 1.0)
plt.title('Model Accuracy Comparison')
plt.ylabel('Accuracy')
plt.show()""")
    ]
    create_notebook('Model_Comparison.ipynb', cells)

if __name__ == "__main__":
    create_eda_notebook()
    create_comparison_notebook()
    print("Notebooks created.")
