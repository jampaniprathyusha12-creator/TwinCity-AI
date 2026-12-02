
import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client

load_dotenv(Path(__file__).resolve().parent / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
    raise RuntimeError("Supabase credentials are missing.")

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)


def get_all_zones():
    return supabase.table("city_zones").select("*").execute().data


def save_zone(zone_data):
    return supabase.table("city_zones").upsert(
        zone_data,
        on_conflict="zone_name"
    ).execute().data


def delete_zone(zone_name):
    return supabase.table("city_zones").delete().eq(
        "zone_name", zone_name
    ).execute().data


def get_traffic_records():
    return supabase.table("traffic_records").select("*").execute().data


def save_traffic_record(record_data):
    return supabase.table("traffic_records").insert(
        record_data
    ).execute().data


def get_city_alerts():
    return supabase.table("city_alerts").select("*").execute().data


def save_city_alert(alert_data):
    return supabase.table("city_alerts").insert(
        alert_data
    ).execute().data
