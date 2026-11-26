import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app.main import app, seed_database
from app.database import Base, engine

print("Initializing test database & tables...")
Base.metadata.create_all(bind=engine)
seed_database()

client = TestClient(app)

print("\n--- Running Comprehensive API Validation Tests ---")

# 1. Health check
res = client.get("/api/health")
assert res.status_code == 200, f"Health check failed: {res.text}"
print("✓ /api/health returned 200:", res.json())

# 2. Authentication: Login as admin
res = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
assert res.status_code == 200, f"Admin login failed: {res.text}"
admin_token = res.json()["access_token"]
admin_headers = {"Authorization": f"Bearer {admin_token}"}
print("✓ Admin login successful, JWT token acquired")

# 3. Auth: /me
res = client.get("/api/auth/me", headers=admin_headers)
assert res.status_code == 200
assert res.json()["username"] == "admin"
print("✓ /api/auth/me returned user profile:", res.json()["username"], f"(Role: {res.json()['role']})")

# 4. Locations: List locations
res = client.get("/api/locations")
assert res.status_code == 200
locations = res.json()
assert len(locations) > 0, "No locations returned!"
print(f"✓ /api/locations returned {len(locations)} active locations")
loc_id = locations[0]["id"]

# 5. Sensors: List sensors
res = client.get("/api/sensors")
assert res.status_code == 200
sensors = res.json()
print(f"✓ /api/sensors returned {len(sensors)} sensor devices")

# 6. Sensors: Ingest telemetry reading (IoT / ESP32 endpoint)
payload = {
    "location_id": loc_id,
    "rainfall": 48.5,
    "water_level": 3.8,
    "humidity": 82.0,
    "temperature": 27.0,
    "wind_speed": 18.0,
    "source": "esp32_iot_test"
}
res = client.post("/api/sensors/readings", json=payload)
assert res.status_code == 201
print("✓ /api/sensors/readings successfully ingested IoT telemetry")

# 7. Predictions: Run AI Inference
pred_payload = {
    "location_id": loc_id,
    "rainfall": 75.0,
    "water_level": 4.5,
    "humidity": 88.0,
    "temperature": 25.0,
    "wind_speed": 22.0
}
res = client.post("/api/predictions/predict", json=pred_payload)
assert res.status_code == 200
pred_data = res.json()
print(f"✓ /api/predictions/predict generated inference:")
print(f"    - Probability: {pred_data['flood_probability']*100:.1f}%")
print(f"    - Risk Level:  {pred_data['risk_level']}")
print(f"    - Model Used:  {pred_data['model_used']}")
print(f"    - Precautions: {pred_data['precautions'][:60]}...")

# 8. Alerts: List alerts
res = client.get("/api/alerts")
assert res.status_code == 200
alerts = res.json()
print(f"✓ /api/alerts returned {len(alerts)} alerts")

# 9. Alerts Stats
res = client.get("/api/alerts/stats")
assert res.status_code == 200
print("✓ /api/alerts/stats returned:", res.json())

# 10. Analytics: Dashboard stats
res = client.get("/api/analytics/dashboard")
assert res.status_code == 200
print("✓ /api/analytics/dashboard returned:", res.json())

# 11. Analytics: Environmental metrics
res = client.get("/api/analytics/environmental")
assert res.status_code == 200
print("✓ /api/analytics/environmental returned:", res.json())

# 12. Analytics: CSV Export
res = client.get("/api/analytics/reports/export?type=rainfall")
assert res.status_code == 200
assert "text/csv" in res.headers.get("content-type", "")
print("✓ /api/analytics/reports/export returned valid CSV attachment")

# 13. Weather: Open-Meteo or fallback
res = client.get(f"/api/weather/current/{loc_id}")
assert res.status_code == 200
print(f"✓ /api/weather/current/{loc_id} returned weather:", res.json()["data_notice"])

print("\n==================================================")
print("ALL 13 SYSTEM INTEGRATION TESTS PASSED CLEANLY!")
print("==================================================")
