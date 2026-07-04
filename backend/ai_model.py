import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

MODEL_FILE = "overflow_predictor.joblib"

class WastePredictionAI:
    def __init__(self):
        self.model = None
        self._load_or_train_model()

    def _generate_synthetic_data(self):
        np.random.seed(42)
        n_samples = 1500

        # Features: fill_level (%), hours_cleared, occupancy (%), is_weekend (0/1)
        fill_level = np.random.uniform(5, 98, n_samples)
        hours_cleared = np.random.uniform(1, 72, n_samples)
        occupancy = np.random.uniform(10, 100, n_samples)
        is_weekend = np.random.choice([0, 1], size=n_samples, p=[0.7, 0.3])

        # Target: hours until overflow (0 to 48 hours)
        # Synthetic mathematical relationship representing physical waste accumulation
        remaining_capacity = 100 - fill_level
        fill_rate = (occupancy / 50.0) * (0.5 if is_weekend else 1.2) + (hours_cleared / 20.0)
        fill_rate = np.maximum(fill_rate, 0.1) # avoid divide by zero
        
        hours_to_overflow = np.maximum(0.0, remaining_capacity / fill_rate)

        X = pd.DataFrame({
            "fill_level": fill_level,
            "hours_cleared": hours_cleared,
            "occupancy": occupancy,
            "is_weekend": is_weekend
        })
        y = hours_to_overflow
        return X, y

    def _load_or_train_model(self):
        if os.path.exists(MODEL_FILE):
            self.model = joblib.load(MODEL_FILE)
        else:
            X, y = self._generate_synthetic_data()
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.model.fit(X, y)
            joblib.dump(self.model, MODEL_FILE)

    def predict(self, fill_level: float, hours_cleared: float, occupancy: float, is_weekend: bool = False):
        input_df = pd.DataFrame([{
            "fill_level": fill_level,
            "hours_cleared": hours_cleared,
            "occupancy": occupancy,
            "is_weekend": 1 if is_weekend else 0
        }])
        
        predicted_hours = round(float(self.model.predict(input_df)[0]), 2)

        # Categorize Risk
        if predicted_hours <= 3.0 or fill_level >= 90:
            risk = "CRITICAL"
            recommendation = "Dispatch immediate cleanup team to prevent campus overflow."
        elif predicted_hours <= 8.0 or fill_level >= 75:
            risk = "HIGH"
            recommendation = "Schedule bin clearance within the next 2 to 4 hours."
        elif predicted_hours <= 18.0 or fill_level >= 50:
            risk = "MEDIUM"
            recommendation = "Monitor during regular campus facility rounds."
        else:
            risk = "LOW"
            recommendation = "Normal state. No immediate action required."

        return {
            "predicted_hours_to_overflow": predicted_hours,
            "risk_level": risk,
            "recommendation": recommendation
        }

ai_engine = WastePredictionAI()