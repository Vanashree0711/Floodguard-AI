import httpx
import random
from typing import Optional
from app.config import get_settings

settings = get_settings()


async def fetch_current_weather(latitude: float, longitude: float) -> dict:
    """
    Fetch current weather from Open-Meteo API.
    Falls back to demo data if the API call fails.
    """
    try:
        url = f"{settings.OPEN_METEO_BASE_URL}/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": "true",
            "hourly": "relativehumidity_2m,rain,surface_pressure,cloudcover",
            "forecast_days": 1,
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            current = data.get("current_weather", {})
            hourly = data.get("hourly", {})

            # Get first available hourly values as supplements
            humidity = hourly.get("relativehumidity_2m", [65.0])[0] if hourly.get("relativehumidity_2m") else 65.0
            rain = hourly.get("rain", [0.0])[0] if hourly.get("rain") else 0.0
            pressure = hourly.get("surface_pressure", [1013.0])[0] if hourly.get("surface_pressure") else 1013.0
            cloud_cover = hourly.get("cloudcover", [50.0])[0] if hourly.get("cloudcover") else 50.0

            return {
                "temperature": current.get("temperature", 28.0),
                "wind_speed": current.get("windspeed", 10.0),
                "rainfall": rain,
                "humidity": humidity,
                "pressure": pressure,
                "cloud_cover": cloud_cover,
                "source": "open-meteo",
            }
    except Exception:
        # Fallback to demo data
        return generate_demo_weather()


def generate_demo_weather() -> dict:
    """Generate demo weather data (clearly labeled as DEMO)."""
    return {
        "temperature": round(random.uniform(20.0, 38.0), 1),
        "wind_speed": round(random.uniform(2.0, 25.0), 1),
        "rainfall": round(random.uniform(0.0, 80.0), 1),
        "humidity": round(random.uniform(40.0, 95.0), 1),
        "pressure": round(random.uniform(990.0, 1025.0), 1),
        "cloud_cover": round(random.uniform(10.0, 100.0), 1),
        "source": "demo",
    }
