
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
from pathlib import Path
import random
import pickle
import threading
import os
from dotenv import load_dotenv
from supabase import create_client, Client
from auth import router as auth_router
from db import (
    get_all_zones, save_zone, delete_zone,
    get_traffic_records, save_traffic_record,
    get_city_alerts, save_city_alert
)
from pydantic import BaseModel
from auth import get_current_user
from fastapi import Depends
# Load environment variables
load_dotenv()

# Supabase connection
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

supabase: Client | None = None

if SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY:
    supabase = create_client(
        SUPABASE_URL,
        SUPABASE_SERVICE_ROLE_KEY
    )
    print("Supabase connected successfully!")
else:
    print("Supabase credentials are missing!")

try:
    import joblib
except ImportError:
    joblib = None


# ============================================================
# APP CONFIGURATION
# ============================================================

app = FastAPI(
    title="TwinCity AI",
    description="Smart City Digital Twin Simulation Engine",
    version="5.1.0"
)
app.include_router(auth_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

simulation_lock = threading.RLock()


# ============================================================
# MACHINE LEARNING MODEL
# ============================================================

MODEL_PATH = Path(__file__).parent / "traffic_model.pkl"
traffic_model = None

try:
    if MODEL_PATH.exists():
        if joblib is not None:
            try:
                traffic_model = joblib.load(MODEL_PATH)
            except Exception:
                traffic_model = None

        if traffic_model is None:
            with open(MODEL_PATH, "rb") as file:
                traffic_model = pickle.load(file)

        print("Traffic ML model loaded successfully!")

    else:
        print("Traffic model not found. ML prediction unavailable.")

except Exception as error:
    traffic_model = None
    print(f"Traffic model loading failed: {error}")


class TrafficPredictionRequest(BaseModel):
    features: dict[str, float | str]

# ============================================================
# BASE CITY DATA
# ============================================================

BASE_CITY = {
    "city_health": 82,
    "traffic_level": "Smooth",
    "energy_usage": 74,
    "air_quality": 48,
    "vehicles": 48320,
    "population_flow": 72,
    "emergency_alerts": 0,
    "congestion": 32
}

city_data = BASE_CITY.copy()
active_scenario = "normal"


# ============================================================
# SCENARIOS
# ============================================================

SCENARIOS = {
    "normal": {
        "traffic_level": "Smooth",
        "energy_usage": 74,
        "air_quality": 48,
        "vehicles": 48320,
        "population_flow": 72,
        "emergency_alerts": 0,
        "congestion": 32
    },

    "rush": {
        "traffic_level": "Critical",
        "energy_usage": 88,
        "air_quality": 102,
        "vehicles": 67500,
        "population_flow": 86,
        "emergency_alerts": 2,
        "congestion": 85
    },

    "event": {
        "traffic_level": "Heavy",
        "energy_usage": 91,
        "air_quality": 108,
        "vehicles": 72000,
        "population_flow": 93,
        "emergency_alerts": 3,
        "congestion": 76
    },

    "emergency": {
        "traffic_level": "Critical",
        "energy_usage": 96,
        "air_quality": 125,
        "vehicles": 81000,
        "population_flow": 95,
        "emergency_alerts": 5,
        "congestion": 92
    }
}


# ============================================================
# CITY ZONES
# ============================================================

ZONE_CONFIG = {
    "downtown": {
        "name": "Downtown",
        "traffic": 82,
        "energy": 86,
        "population": 90,
        "air": 105,
        "congestion": 82
    },

    "business": {
        "name": "Business District",
        "traffic": 68,
        "energy": 92,
        "population": 78,
        "air": 88,
        "congestion": 65
    },

    "residential": {
        "name": "Residential Zone",
        "traffic": 38,
        "energy": 62,
        "population": 55,
        "air": 48,
        "congestion": 35
    },

    "industrial": {
        "name": "Industrial Zone",
        "traffic": 52,
        "energy": 95,
        "population": 35,
        "air": 125,
        "congestion": 48
    },

    "transport": {
        "name": "Transport Hub",
        "traffic": 88,
        "energy": 78,
        "population": 96,
        "air": 98,
        "congestion": 90
    }
}


def create_zones():
    result = {}

    for zone_id, config in ZONE_CONFIG.items():
        result[zone_id] = {
            **config,
            "health": 75,
            "vehicles": random.randint(3000, 12000),
            "emergency_alerts": 0
        }

    return result


zones = create_zones()


# ============================================================
# HEALTH CALCULATIONS
# ============================================================

def calculate_zone_health(zone):
    score = (
        100
        - zone["congestion"] * 0.35
        - zone["energy"] * 0.15
        - zone["air"] * 0.15
        + zone["population"] * 0.10
    )

    zone["health"] = round(max(0, min(100, score)))
    return zone["health"]


def calculate_city_health():
    congestion = city_data["congestion"]
    energy = city_data["energy_usage"]
    air = city_data["air_quality"]

    score = (
        100
        - congestion * 0.25
        - energy * 0.10
        + (100 - air) * 0.10
    )

    city_data["city_health"] = round(max(0, min(100, score)))
    return city_data["city_health"]


# ============================================================
# APPLY SCENARIO TO ZONES
# ============================================================

def apply_scenario_to_zones(scenario):
    for zone_id, zone in zones.items():

        if scenario == "normal":
            multiplier = 1.0

        elif scenario == "rush":
            multiplier = (
                1.35 if zone_id in
                ["downtown", "business", "transport"]
                else 1.12
            )

        elif scenario == "event":
            if zone_id in ["downtown", "transport"]:
                multiplier = 1.45
            elif zone_id == "business":
                multiplier = 1.20
            else:
                multiplier = 1.10

        elif scenario == "emergency":
            multiplier = (
                1.65 if zone_id in
                ["downtown", "transport"]
                else 1.35
            )

        else:
            multiplier = 1.0

        base = ZONE_CONFIG[zone_id]

        zone["traffic"] = min(
            100, round(base["traffic"] * multiplier)
        )

        zone["congestion"] = min(
            100, round(base["congestion"] * multiplier)
        )

        zone["energy"] = min(
            100, round(base["energy"] * (1 + (multiplier - 1) * 0.5))
        )

        zone["population"] = min(
            100, round(base["population"] * multiplier)
        )

        zone["air"] = min(
            200, round(base["air"] * (1 + (multiplier - 1) * 0.3))
        )

        if scenario == "emergency" and zone_id in ["downtown", "transport"]:
            zone["emergency_alerts"] = 2

        elif scenario == "event" and zone_id == "downtown":
            zone["emergency_alerts"] = 1

        elif scenario == "rush" and zone_id in ["downtown", "transport"]:
            zone["emergency_alerts"] = 1

        else:
            zone["emergency_alerts"] = 0

        calculate_zone_health(zone)


# ============================================================
# ZONE SIMULATION
# ============================================================

def update_zones():
    for zone in zones.values():

        zone["traffic"] += random.randint(-3, 3)
        zone["congestion"] += random.randint(-3, 4)
        zone["energy"] += random.randint(-2, 2)
        zone["population"] += random.randint(-3, 3)
        zone["air"] += random.randint(-2, 2)
        zone["vehicles"] += random.randint(-80, 120)

        zone["traffic"] = max(0, min(100, zone["traffic"]))
        zone["congestion"] = max(0, min(100, zone["congestion"]))
        zone["energy"] = max(0, min(100, zone["energy"]))
        zone["population"] = max(0, min(100, zone["population"]))
        zone["air"] = max(0, min(200, zone["air"]))
        zone["vehicles"] = max(0, zone["vehicles"])

        calculate_zone_health(zone)


# ============================================================
# CITY SIMULATION UPDATE
# ============================================================

def update_city_simulation():
    update_zones()

    city_data["vehicles"] += random.randint(-100, 200)
    city_data["vehicles"] = max(1000, city_data["vehicles"])

    city_data["energy_usage"] += random.randint(-2, 2)
    city_data["energy_usage"] = max(
        0, min(100, city_data["energy_usage"])
    )

    city_data["population_flow"] += random.randint(-2, 2)
    city_data["population_flow"] = max(
        0, min(100, city_data["population_flow"])
    )

    city_data["congestion"] += random.randint(-2, 3)
    city_data["congestion"] = max(
        0, min(100, city_data["congestion"])
    )

    city_data["air_quality"] += random.randint(-2, 2)
    city_data["air_quality"] = max(
        0, min(200, city_data["air_quality"])
    )

    if city_data["congestion"] >= 80:
        city_data["traffic_level"] = "Critical"

    elif city_data["congestion"] >= 60:
        city_data["traffic_level"] = "Heavy"

    elif city_data["congestion"] >= 35:
        city_data["traffic_level"] = "Moderate"

    else:
        city_data["traffic_level"] = "Smooth"

    calculate_city_health()


# ============================================================
# ALERT ENGINE
# ============================================================

def detect_city_alerts():
    alerts = []

    congestion = city_data["congestion"]
    pollution = city_data["air_quality"]
    health = city_data["city_health"]

    if congestion >= 85:
        alerts.append({
            "id": "traffic-critical",
            "type": "critical",
            "category": "Traffic",
            "title": "Severe Traffic Congestion",
            "message": "Traffic congestion has reached a critical level.",
            "value": congestion,
            "zone": "Citywide"
        })

    elif congestion >= 65:
        alerts.append({
            "id": "traffic-warning",
            "type": "warning",
            "category": "Traffic",
            "title": "Heavy Traffic Detected",
            "message": "Traffic levels are elevated in the city.",
            "value": congestion,
            "zone": "Citywide"
        })

    if pollution >= 120:
        alerts.append({
            "id": "pollution-critical",
            "type": "critical",
            "category": "Environment",
            "title": "High Air Quality Index",
            "message": "Air quality requires immediate monitoring.",
            "value": pollution,
            "zone": "Citywide"
        })

    elif pollution >= 100:
        alerts.append({
            "id": "pollution-warning",
            "type": "warning",
            "category": "Environment",
            "title": "Air Quality Warning",
            "message": "Air quality has exceeded normal levels.",
            "value": pollution,
            "zone": "Citywide"
        })

    if health <= 30:
        alerts.append({
            "id": "health-critical",
            "type": "critical",
            "category": "City Health",
            "title": "Critical City Health",
            "message": "Overall city health is critically low.",
            "value": health,
            "zone": "Citywide"
        })

    elif health <= 55:
        alerts.append({
            "id": "health-warning",
            "type": "warning",
            "category": "City Health",
            "title": "City Health Warning",
            "message": "City performance is below normal levels.",
            "value": health,
            "zone": "Citywide"
        })

    for zone_id, zone in zones.items():
        if zone["congestion"] >= 85:
            alerts.append({
                "id": f"{zone_id}-traffic",
                "type": "critical",
                "category": "Traffic",
                "title": f"{zone['name']} congestion alert",
                "message": f"Congestion is {zone['congestion']}%.",
                "value": zone["congestion"],
                "zone": zone["name"]
            })

    if not alerts:
        alerts.append({
            "id": "city-normal",
            "type": "info",
            "category": "System",
            "title": "City Operating Normally",
            "message": "No major city incidents detected.",
            "value": 100,
            "zone": "Citywide"
        })

    return alerts


# ============================================================
# PREDICTION ENGINE
# ============================================================

def calculate_prediction(value, metric_name, scenario):
    metric = metric_name.lower()

    if any(word in metric for word in ["traffic", "congestion"]):
        change = {
            "rush": 12,
            "event": 18,
            "emergency": 8,
            "normal": -3
        }.get(scenario, 0)

    elif any(word in metric for word in ["energy", "power"]):
        change = {
            "rush": 7,
            "event": 12,
            "emergency": 15,
            "normal": 2
        }.get(scenario, 0)

    elif any(word in metric for word in ["pollution", "air", "noise"]):
        change = {
            "rush": 8,
            "event": 10,
            "emergency": 5,
            "normal": -2
        }.get(scenario, 0)

    elif any(word in metric for word in ["health", "efficiency", "safety"]):
        change = {
            "rush": -5,
            "event": -8,
            "emergency": -12,
            "normal": 3
        }.get(scenario, 0)

    else:
        change = {
            "rush": 5,
            "event": 8,
            "emergency": 10,
            "normal": 1
        }.get(scenario, 0)

    predicted = value + (value * change / 100)
    return round(predicted, 2), change


def collect_numeric_metrics(data, prefix=""):
    metrics = {}

    if not isinstance(data, dict):
        return metrics

    for key, value in data.items():
        metric_name = f"{prefix}_{key}" if prefix else key

        if isinstance(value, (int, float)) and not isinstance(value, bool):
            metrics[metric_name] = float(value)

        elif isinstance(value, dict):
            metrics.update(
                collect_numeric_metrics(value, metric_name)
            )

    return metrics



def generate_ai_predictions():
    predictions = []

    for zone in zones.values():
        current_congestion = zone["congestion"]

        predicted_congestion = current_congestion

        if traffic_model is not None:
            now = datetime.now()

            current_traffic = float(zone.get("vehicles", 4000))

            features = {
                "hour": now.hour,
                "day_of_week": now.weekday(),
                "month": now.month,
                "temp_c": 28.0,
                "rain_1h": 0.0,
                "snow_1h": 0.0,
                "clouds_all": 20.0,
                "is_holiday": 0,
                "weather_main": "Clear",
                "traffic_volume_lag_1h": current_traffic,
                "traffic_volume_lag_3h": current_traffic * 0.95,
                "traffic_volume_lag_24h": current_traffic * 0.90,
                "rolling_3h_mean": current_traffic
            }

            try:
                import pandas as pd

                model_features = list(
                    traffic_model.feature_names_in_
                )

                input_df = pd.DataFrame(
                    [[features[name] for name in model_features]],
                    columns=model_features
                )

                predicted_traffic = float(
                    traffic_model.predict(input_df)[0]
                )

                predicted_congestion = max(
                    0,
                    min(
                        100,
                        (predicted_traffic / max(current_traffic, 1)) * 100
                    )
                )

            except Exception as error:
                print("ML prediction error:", error)

        risk_level = (
            "High" if predicted_congestion >= 75
            else "Medium" if predicted_congestion >= 50
            else "Low"
        )

        predictions.append({
            "zone": zone["name"],
            "current_congestion": current_congestion,
            "predicted_congestion": round(predicted_congestion, 2),
            "current_pollution": zone["air"],
            "predicted_pollution": max(
                0,
                zone["air"] + (
                    8 if active_scenario != "normal" else -2
                )
            ),
            "risk_level": risk_level,
            "prediction_time": (
                datetime.now() + timedelta(minutes=30)
            ).strftime("%H:%M"),
            "confidence": 90,
            "prediction_model": (
                "Random Forest Regressor"
                if traffic_model is not None
                else "Rule-Based Fallback"
            )
        })

    return predictions


# ============================================================
# API ROUTES
# ============================================================

@app.get("/")
def home():
    return {
        "project": "TwinCity AI",
        "status": "online",
        "version": "5.1.0",
        "message": "Smart City Simulation Engine is running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "TwinCity AI",
        "version": "5.1.0",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/city-status")
def city_status():
    with simulation_lock:
        update_city_simulation()

        return {
            **city_data,
            "active_scenario": active_scenario,
            "zones": zones,
            "last_updated": datetime.now().isoformat(),
            "data_type": "Live simulated city data"
        }


@app.get("/api/zones")
def get_zones():
    with simulation_lock:
        return {
            "zones": zones,
            "active_scenario": active_scenario,
            "last_updated": datetime.now().isoformat()
        }


@app.get("/api/zones/{zone_id}")
def get_zone(zone_id: str):
    with simulation_lock:
        if zone_id not in zones:
            raise HTTPException(status_code=404, detail="Zone not found")

        return zones[zone_id]


@app.post("/api/run-simulation/{scenario_name}")
def run_simulation(scenario_name: str):
    global active_scenario

    if scenario_name not in SCENARIOS:
        raise HTTPException(
            status_code=400,
            detail="Invalid scenario. Choose rush, normal, event or emergency."
        )

    with simulation_lock:
        active_scenario = scenario_name
        city_data.update(SCENARIOS[scenario_name])

        apply_scenario_to_zones(scenario_name)
        calculate_city_health()

        return {
            "success": True,
            "message": f"{scenario_name.title()} simulation started",
            "active_scenario": active_scenario,
            "city_data": city_data,
            "zones": zones
        }


@app.post("/api/stop-simulation")
def stop_simulation():
    global active_scenario

    with simulation_lock:
        active_scenario = "normal"
        city_data.clear()
        city_data.update(BASE_CITY)

        apply_scenario_to_zones("normal")
        calculate_city_health()

        return {
            "success": True,
            "message": "Simulation stopped. City reset to normal conditions.",
            "active_scenario": active_scenario,
            "city_data": city_data,
            "zones": zones
        }


@app.get("/api/analytics")
def get_city_analytics():
    with simulation_lock:
        health = calculate_city_health()

        analytics = {
            "city_health": health,
            "traffic": city_data["congestion"],
            "congestion": city_data["congestion"],
            "total_zones": len(zones),
            "active_zones": len(zones),
            "city_status": city_data["traffic_level"],
            "energy": city_data["energy_usage"],
            "energy_usage": city_data["energy_usage"],
            "air_quality": city_data["air_quality"],
            "vehicles": city_data["vehicles"],
            "population_flow": city_data["population_flow"],
            "scenario": active_scenario
        }

        return {
            "status": "success",
            "analytics": analytics,
            **analytics,
            "generated_at": datetime.now().isoformat()
        }


@app.get("/api/city-alerts")
def get_city_alerts():
    with simulation_lock:
        alerts = detect_city_alerts()

        return {
            "status": "success",
            "total": len(alerts),
            "alerts": alerts,
            "generated_at": datetime.now().isoformat()
        }


@app.get("/api/ai-predictions")
def get_ai_predictions():
    with simulation_lock:
        return {
            "status": "success",
            "generated_at": datetime.now().isoformat(),
            "forecast_minutes": 30,
            "predictions": generate_ai_predictions()
        }


@app.get("/api/predictions")
def get_city_predictions():
    with simulation_lock:
        metrics = collect_numeric_metrics(city_data)
        predictions = []

        for metric_name, current_value in metrics.items():
            predicted_value, change_percent = calculate_prediction(
                current_value,
                metric_name,
                active_scenario
            )

            predictions.append({
                "metric": metric_name,
                "current": round(current_value, 2),
                "predicted": predicted_value,
                "change_percent": change_percent,
                "trend": (
                    "increasing" if change_percent > 0
                    else "decreasing" if change_percent < 0
                    else "stable"
                )
            })

        return {
            "status": "success",
            "engine": "TwinCity AI Prediction Engine",
            "scenario": active_scenario,
            "generated_at": datetime.now().isoformat(),
            "forecast_minutes": 30,
            "predictions": predictions
        }


# ============================================================
# ML TRAFFIC PREDICTION ENDPOINT
# ============================================================

@app.post("/api/predict-traffic")
def predict_traffic(request: TrafficPredictionRequest):

    if traffic_model is None:
        raise HTTPException(
            status_code=503,
            detail="Traffic ML model is not loaded."
        )

    try:
        import pandas as pd

        model_features = list(traffic_model.feature_names_in_)

        missing_features = [
            feature for feature in model_features
            if feature not in request.features
        ]

        if missing_features:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Missing model features",
                    "missing_features": missing_features
                }
            )

        input_data = {
            feature: request.features[feature]
            for feature in model_features
        }

        input_df = pd.DataFrame([input_data])

        prediction = traffic_model.predict(input_df)[0]

        return {
            "success": True,
            "prediction": round(float(prediction), 2),
            "model": "Random Forest Regressor",
            "features_used": model_features
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Traffic prediction failed: {str(error)}"
        )
    
class ZoneRequest(BaseModel):
    zone_name: str
    vehicles: int = 0
    congestion: float = 0
    energy_usage: float = 0
    pollution: float = 0


class TrafficRequest(BaseModel):
    zone_name: str
    traffic_volume: int
    weather: str = "Clear"


class AlertRequest(BaseModel):
    zone_name: str
    alert_type: str
    message: str
    severity: str = "Low"


@app.get("/api/database/zones")
def database_zones():
    return get_all_zones()


@app.post("/api/database/zones")
def create_zone(data: ZoneRequest):
    return save_zone(data.model_dump())


@app.delete("/api/database/zones/{zone_name}")
def remove_zone(zone_name: str):
    return delete_zone(zone_name)


@app.get("/api/database/traffic")
def database_traffic():
    return get_traffic_records()


@app.post("/api/database/traffic")
def create_traffic(data: TrafficRequest):
    return save_traffic_record(data.model_dump())


@app.get("/api/database/alerts")
def database_alerts():
    return get_city_alerts()


@app.post("/api/database/alerts")
def create_alert(data: AlertRequest):
    return save_city_alert(data.model_dump())
