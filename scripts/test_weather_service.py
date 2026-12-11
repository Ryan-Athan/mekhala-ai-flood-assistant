from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.weather_service import clear_weather_cache, get_realtime_weather

TESTS = [
    ("London", 51.5074, -0.1278),
    ("Yangon", 16.8409, 96.1735),
]

clear_weather_cache()

for name, lat, lon in TESTS:
    print("\n" + "=" * 70)
    print(name, lat, lon)
    result = get_realtime_weather(lat, lon, name, 14)
    print("ok:", result.get("ok"))
    print("source:", result.get("source"))
    print("status:", result.get("status"))
    print("days:", len(result.get("days", [])))
    if result.get("days"):
        print("first day:", result["days"][0])
    if not result.get("ok"):
        print("error:", result.get("error"))

if not get_realtime_weather(51.5074, -0.1278, "London", 14).get("ok"):
    raise SystemExit(1)

print("\nWEATHER SERVICE TEST: PASS")
