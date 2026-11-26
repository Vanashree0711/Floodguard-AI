import os
import joblib
import numpy as np
from typing import Dict, Any, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(BASE_DIR, "trained_models", "flood_model.joblib")
SCALER_PATH = os.path.join(BASE_DIR, "trained_models", "scaler.joblib")


class FloodPredictor:
    """Predictor class that loads the trained Random Forest model and scaler."""

    def __init__(self):
        self.model = None
        self.scaler = None
        self.is_loaded = False
        self.load()

    def load(self):
        try:
            if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
                self.model = joblib.load(MODEL_PATH)
                self.scaler = joblib.load(SCALER_PATH)
                self.is_loaded = True
        except Exception as e:
            print(f"Warning: Could not load ML model: {e}")
            self.is_loaded = False

    def predict(
        self,
        rainfall: float,
        water_level: float,
        humidity: float,
        temperature: float,
        wind_speed: float,
        previous_flood: int = 0
    ) -> Tuple[float, str, str]:
        """
        Returns:
            probability: float (0.0 to 1.0)
            risk_level: str ("Low", "Moderate", "High", "Critical")
            model_used: str ("random_forest" or "demo_rules")
        """
        if not self.is_loaded:
            self.load()

        if self.is_loaded and self.model is not None and self.scaler is not None:
            features = np.array([[
                rainfall,
                water_level,
                humidity,
                temperature,
                wind_speed,
                previous_flood
            ]])
            scaled = self.scaler.transform(features)
            # Probability of flood class (index 1)
            prob = float(self.model.predict_proba(scaled)[0][1])
            model_used = "random_forest"
        else:
            # Deterministic demo fallback
            score = (
                (min(rainfall, 150.0) / 150.0) * 0.40
                + (min(water_level, 8.0) / 8.0) * 0.35
                + (humidity / 100.0) * 0.15
                + (min(wind_speed, 60.0) / 60.0) * 0.10
            )
            prob = float(np.clip(score, 0.05, 0.98))
            model_used = "demo_rules"

        # Determine risk level
        if prob >= 0.75:
            risk = "Critical"
        elif prob >= 0.50:
            risk = "High"
        elif prob >= 0.25:
            risk = "Moderate"
        else:
            risk = "Low"

        return prob, risk, model_used


predictor = FloodPredictor()
