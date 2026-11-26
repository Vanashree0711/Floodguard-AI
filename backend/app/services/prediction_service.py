import os
import numpy as np
from typing import Optional
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.models.prediction import Prediction
from app.models.alert import Alert

# Paths to trained model artifacts
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(BASE_DIR, "trained_models", "flood_model.joblib")
SCALER_PATH = os.path.join(BASE_DIR, "trained_models", "scaler.joblib")


def _load_model():
    """Try to load the trained ML model and scaler."""
    try:
        import joblib
        if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
            model = joblib.load(MODEL_PATH)
            scaler = joblib.load(SCALER_PATH)
            return model, scaler
    except Exception:
        pass
    return None, None


def _get_risk_level(probability: float) -> str:
    """Classify flood probability into risk level."""
    if probability >= 0.75:
        return "Critical"
    elif probability >= 0.50:
        return "High"
    elif probability >= 0.25:
        return "Moderate"
    else:
        return "Low"


def _generate_contributing_factors(
    rainfall: float,
    water_level: float,
    humidity: float,
    temperature: float,
    wind_speed: float,
) -> str:
    factors = []
    if rainfall > 50:
        factors.append(f"Heavy rainfall ({rainfall:.1f}mm)")
    elif rainfall > 20:
        factors.append(f"Moderate rainfall ({rainfall:.1f}mm)")
    if water_level > 7:
        factors.append(f"Dangerously high water level ({water_level:.1f}m)")
    elif water_level > 5:
        factors.append(f"Elevated water level ({water_level:.1f}m)")
    if humidity > 80:
        factors.append(f"High humidity ({humidity:.1f}%)")
    if wind_speed > 20:
        factors.append(f"Strong winds ({wind_speed:.1f} km/h)")
    if temperature > 35:
        factors.append(f"High temperature ({temperature:.1f}°C) increasing evaporation")
    if not factors:
        factors.append("No significant contributing factors detected")
    return "; ".join(factors)


def _generate_precautions(risk_level: str) -> str:
    precautions_map = {
        "Critical": (
            "EVACUATE IMMEDIATELY to higher ground. Avoid all waterways and flood-prone areas. "
            "Follow emergency services instructions. Secure important documents. "
            "Do not attempt to walk or drive through floodwaters. Contact emergency helpline."
        ),
        "High": (
            "Prepare for possible evacuation. Move valuables to upper floors. "
            "Stock emergency supplies (water, food, flashlight, first-aid). "
            "Stay away from rivers and drainage channels. Monitor official alerts continuously."
        ),
        "Moderate": (
            "Stay alert and monitor weather updates. Avoid low-lying areas. "
            "Clear drains and gutters around your property. "
            "Prepare an emergency kit. Know your evacuation route."
        ),
        "Low": (
            "Continue monitoring weather forecasts. No immediate action required. "
            "Ensure drainage systems are clear. Stay informed through official channels."
        ),
    }
    return precautions_map.get(risk_level, precautions_map["Low"])


def _demo_rule_based_probability(
    rainfall: float,
    water_level: float,
    humidity: float,
    temperature: float,
    wind_speed: float,
) -> float:
    """
    DEMO: Rule-based flood probability when no trained model is available.
    """
    score = 0.0
    # Rainfall contribution (0-35%)
    if rainfall > 80:
        score += 0.35
    elif rainfall > 50:
        score += 0.25
    elif rainfall > 20:
        score += 0.15
    else:
        score += rainfall / 200.0

    # Water level contribution (0-30%)
    if water_level > 8:
        score += 0.30
    elif water_level > 5:
        score += 0.20
    elif water_level > 3:
        score += 0.10
    else:
        score += water_level / 30.0

    # Humidity contribution (0-15%)
    if humidity > 85:
        score += 0.15
    elif humidity > 70:
        score += 0.10
    else:
        score += humidity / 700.0

    # Wind speed contribution (0-10%)
    if wind_speed > 25:
        score += 0.10
    elif wind_speed > 15:
        score += 0.06
    else:
        score += wind_speed / 300.0

    # Temperature contribution (0-10%)
    if temperature > 35:
        score += 0.05
    elif temperature < 10:
        score += 0.08

    return min(max(score, 0.0), 1.0)


def make_prediction(
    db: Session,
    location_id: int,
    rainfall: float = 0.0,
    water_level: float = 0.0,
    humidity: float = 50.0,
    temperature: float = 28.0,
    wind_speed: float = 10.0,
) -> Prediction:
    """
    Run flood prediction using ML model (if available) or demo rule-based logic.
    Auto-creates an Alert for Moderate+ risk.
    """
    model, scaler = _load_model()

    if model is not None and scaler is not None:
        # ML model prediction
        features = np.array([[rainfall, water_level, humidity, temperature, wind_speed, 0]])
        features_scaled = scaler.transform(features)
        probability = float(model.predict_proba(features_scaled)[0][1])
        model_used = "random_forest_v1"
    else:
        # DEMO: Rule-based fallback
        probability = _demo_rule_based_probability(rainfall, water_level, humidity, temperature, wind_speed)
        model_used = "demo_rule_based"

    probability = round(probability, 4)
    risk_level = _get_risk_level(probability)
    contributing_factors = _generate_contributing_factors(rainfall, water_level, humidity, temperature, wind_speed)
    precautions = _generate_precautions(risk_level)

    # Save prediction to DB
    prediction = Prediction(
        location_id=location_id,
        flood_probability=probability,
        risk_level=risk_level,
        rainfall=rainfall,
        water_level=water_level,
        humidity=humidity,
        temperature=temperature,
        wind_speed=wind_speed,
        contributing_factors=contributing_factors,
        precautions=precautions,
        model_used=model_used,
    )
    db.add(prediction)
    db.flush()  # get prediction.id

    # Auto-create Alert for Moderate+ risk
    if risk_level in ("Moderate", "High", "Critical"):
        alert_type_map = {
            "Moderate": "advisory",
            "High": "flood_watch",
            "Critical": "flood_warning",
        }
        alert = Alert(
            location_id=location_id,
            prediction_id=prediction.id,
            alert_type=alert_type_map[risk_level],
            risk_level=risk_level,
            title=f"{risk_level} Flood Risk - Location #{location_id}",
            description=contributing_factors,
            recommended_action=precautions,
            status="active",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
        db.add(alert)

    db.commit()
    db.refresh(prediction)
    return prediction
