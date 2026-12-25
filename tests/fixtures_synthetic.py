"""Strictly synthetic benchmark charts for automated tests (zero personal data)."""
from __future__ import annotations

SYNTHETIC_CHARTS = {
    "j2000_delhi": {
        "label": "Synthetic J2000 Vernal Equinox (New Delhi)",
        "date": "2000-03-20",
        "time": "12:00",
        "place": "New Delhi, India",
        "lat": 28.6139,
        "lon": 77.2090,
        "tz": "Asia/Kolkata",
    },
    "solstice_london": {
        "label": "Synthetic Winter Solstice 2020 (London)",
        "date": "2020-12-21",
        "time": "18:00",
        "place": "London, UK",
        "lat": 51.5074,
        "lon": -0.1278,
        "tz": "Europe/London",
    },
    "midsummer_nyc": {
        "label": "Synthetic Summer Solstice 2015 (New York)",
        "date": "2015-06-21",
        "time": "09:30",
        "place": "New York, USA",
        "lat": 40.7128,
        "lon": -74.0060,
        "tz": "America/New_York",
    },
    "equator_singapore": {
        "label": "Synthetic Autumn Equinox 2024 (Singapore)",
        "date": "2024-09-22",
        "time": "06:15",
        "place": "Singapore",
        "lat": 1.3521,
        "lon": 103.8198,
        "tz": "Asia/Singapore",
    },
}
