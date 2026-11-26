from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone, timedelta
import random

from app.database import engine, Base, SessionLocal
from app.models.user import User
from app.models.location import Location
from app.models.sensor import Sensor
from app.models.sensor_reading import SensorReading
from app.models.prediction import Prediction
from app.models.alert import Alert
from app.services.auth_service import get_password_hash

# Import routers
from app.routes.auth import router as auth_router
from app.routes.locations import router as locations_router
from app.routes.sensors import router as sensors_router
from app.routes.weather import router as weather_router
from app.routes.predictions import router as predictions_router
from app.routes.alerts import router as alerts_router
from app.routes.analytics import router as analytics_router
from app.routes.health import router as health_router

app = FastAPI(
    title="FloodGuard AI API",
    description="AI-Powered Cloud-Based Flood Prediction & Early Warning System REST API",
    version="1.0.0",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes with /api prefix
app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(locations_router, prefix="/api")
app.include_router(sensors_router, prefix="/api")
app.include_router(weather_router, prefix="/api")
app.include_router(predictions_router, prefix="/api")
app.include_router(alerts_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")


@app.get("/")
def root():
    return {
        "message": "Welcome to FloodGuard AI API",
        "documentation": "/docs",
        "health": "/api/health",
        "notice": "Demonstration AI Flood Prediction System. Not an official emergency agency.",
    }


def seed_database():
    """Seed initial demo locations, sensors, readings, predictions, and default accounts."""
    db = SessionLocal()
    try:
        # 1. Users
        if db.query(User).count() == 0:
            admin_user = User(
                username="admin",
                email="admin@floodguard.local",
                hashed_password=get_password_hash("admin123"),
                full_name="System Administrator",
                role="admin",
                is_active=True,
            )
            officer_user = User(
                username="officer",
                email="officer@floodguard.local",
                hashed_password=get_password_hash("officer123"),
                full_name="Flood Monitoring Officer",
                role="officer",
                is_active=True,
            )
            public_user = User(
                username="user",
                email="user@floodguard.local",
                hashed_password=get_password_hash("user123"),
                full_name="Public Community Member",
                role="user",
                is_active=True,
            )
            db.add_all([admin_user, officer_user, public_user])
            db.commit()
            print("Seeded default users: admin/admin123, officer/officer123, user/user123")

        # 2. Locations
        if db.query(Location).count() == 0:
            sample_locations = [
                {
                    "name": "Yamuna Riverfront Sector",
                    "latitude": 28.6139,
                    "longitude": 77.2090,
                    "region": "National Capital Region",
                    "river_basin": "Yamuna River Basin",
                    "elevation": 216.0,
                    "population": 125000,
                    "risk_level": "High",
                },
                {
                    "name": "Mithi River Lowlands",
                    "latitude": 19.0760,
                    "longitude": 72.8777,
                    "region": "Western Coastal Strip",
                    "river_basin": "Mithi Basin",
                    "elevation": 14.0,
                    "population": 340000,
                    "risk_level": "Critical",
                },
                {
                    "name": "Adyar Estuary Catchment",
                    "latitude": 13.0827,
                    "longitude": 80.2707,
                    "region": "Eastern Coastline",
                    "river_basin": "Adyar Basin",
                    "elevation": 6.8,
                    "population": 180000,
                    "risk_level": "Moderate",
                },
                {
                    "name": "Hooghly Tidal Embankment",
                    "latitude": 22.5726,
                    "longitude": 88.3639,
                    "region": "Ganga Delta Basin",
                    "river_basin": "Hooghly Delta",
                    "elevation": 9.2,
                    "population": 420000,
                    "risk_level": "High",
                },
                {
                    "name": "Triveni Sangam Floodplain",
                    "latitude": 25.4358,
                    "longitude": 81.8463,
                    "region": "Central Plains",
                    "river_basin": "Ganga-Yamuna Confluence",
                    "elevation": 98.0,
                    "population": 95000,
                    "risk_level": "Moderate",
                },
                {
                    "name": "Ghats Monitoring Station",
                    "latitude": 25.3176,
                    "longitude": 82.9739,
                    "region": "Eastern Plains",
                    "river_basin": "Middle Ganga Basin",
                    "elevation": 80.5,
                    "population": 160000,
                    "risk_level": "Low",
                },
                {
                    "name": "Brahmaputra Riverside Reach",
                    "latitude": 26.1445,
                    "longitude": 91.7362,
                    "region": "Northeast River Corridor",
                    "river_basin": "Brahmaputra Valley",
                    "elevation": 55.0,
                    "population": 210000,
                    "risk_level": "Critical",
                },
                {
                    "name": "Godavari Barrage Upstream",
                    "latitude": 16.9891,
                    "longitude": 81.7840,
                    "region": "Southern Delta",
                    "river_basin": "Lower Godavari Basin",
                    "elevation": 24.0,
                    "population": 85000,
                    "risk_level": "Low",
                },
            ]

            loc_objs = []
            for loc_data in sample_locations:
                loc = Location(**loc_data, is_active=True)
                db.add(loc)
                loc_objs.append(loc)
            db.commit()

            # Refresh to get IDs
            for loc in loc_objs:
                db.refresh(loc)

            # 3. Sensors & Readings for each location
            now = datetime.now(timezone.utc)
            for loc in loc_objs:
                # 2 sensors per location
                s1 = Sensor(
                    name=f"{loc.name} - Acoustic Rain Gauge",
                    sensor_type="rain_gauge",
                    location_id=loc.id,
                    status="active",
                    battery_level=random.uniform(78.0, 99.0),
                    is_active=True,
                )
                s2 = Sensor(
                    name=f"{loc.name} - Ultrasonic Water Level Sensor",
                    sensor_type="water_level",
                    location_id=loc.id,
                    status="active",
                    battery_level=random.uniform(82.0, 100.0),
                    is_active=True,
                )
                db.add_all([s1, s2])
                db.commit()
                db.refresh(s1)
                db.refresh(s2)

                # Seed 10 readings over past 5 days
                base_water = 4.8 if loc.risk_level == "Critical" else (3.6 if loc.risk_level == "High" else (2.4 if loc.risk_level == "Moderate" else 1.5))
                base_rain = 85.0 if loc.risk_level == "Critical" else (55.0 if loc.risk_level == "High" else (28.0 if loc.risk_level == "Moderate" else 8.0))

                for i in range(10):
                    time_point = now - timedelta(hours=(10 - i) * 6)
                    reading = SensorReading(
                        sensor_id=s1.id,
                        location_id=loc.id,
                        rainfall=round(max(0.0, base_rain + random.uniform(-15.0, 20.0)), 1),
                        water_level=round(max(0.5, base_water + random.uniform(-0.6, 0.8)), 2),
                        humidity=round(random.uniform(65.0, 95.0), 1),
                        temperature=round(random.uniform(23.0, 32.0), 1),
                        wind_speed=round(random.uniform(8.0, 35.0), 1),
                        recorded_at=time_point,
                        source="sensor",
                    )
                    db.add(reading)

                # Seed a prediction
                prob_map = {"Critical": 0.88, "High": 0.64, "Moderate": 0.38, "Low": 0.14}
                prob = prob_map[loc.risk_level]
                pred = Prediction(
                    location_id=loc.id,
                    flood_probability=prob,
                    risk_level=loc.risk_level,
                    rainfall=base_rain,
                    water_level=base_water,
                    humidity=82.0,
                    temperature=26.5,
                    wind_speed=18.0,
                    contributing_factors=f"High catchment saturation; river discharge elevated near {loc.river_basin}.",
                    precautions="Deploy flood barriers, alert riverside settlements, prepare evacuation routes." if prob >= 0.5 else "Routine monitoring, clear stormwater channels.",
                    model_used="random_forest",
                    created_at=now - timedelta(hours=2),
                )
                db.add(pred)
                db.commit()
                db.refresh(pred)

                # Seed an alert for high or critical locations
                if loc.risk_level in ["High", "Critical"]:
                    alert = Alert(
                        location_id=loc.id,
                        prediction_id=pred.id,
                        alert_type="critical" if loc.risk_level == "Critical" else "warning",
                        risk_level=loc.risk_level,
                        title=f"{loc.risk_level.upper()} RISK: Rising water levels at {loc.name}",
                        description=f"Simulated flood probability reached {int(prob*100)}%. Immediate monitoring and emergency preparedness advised.",
                        recommended_action="Evacuate low-lying riverfront sectors and stage flood relief boats.",
                        status="active",
                        created_at=now - timedelta(hours=1),
                    )
                    db.add(alert)
                elif loc.risk_level == "Moderate":
                    alert = Alert(
                        location_id=loc.id,
                        prediction_id=pred.id,
                        alert_type="advisory",
                        risk_level="Moderate",
                        title=f"Advisory: Sustained rainfall at {loc.name}",
                        description="Water level trending upward. Monitoring teams on standby.",
                        recommended_action="Inspect drainage outfalls and maintain continuous telemetry.",
                        status="acknowledged",
                        created_at=now - timedelta(hours=4),
                    )
                    db.add(alert)

            db.commit()
            print("Successfully seeded locations, sensors, telemetry readings, predictions, and alerts.")

    except Exception as e:
        print(f"Error during seeding: {e}")
        db.rollback()
    finally:
        db.close()


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    seed_database()
