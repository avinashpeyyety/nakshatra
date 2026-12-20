"""M8 Combustion (retrograde Mercury 12°, Venus 8°) & Graha Yuddha (<= 1°, 5 true planets only)."""
from __future__ import annotations

from agent.calculator import calculate_chart, is_combust
from agent.conditions import check_combustion, detect_graha_yuddha
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_retrograde_mercury_and_venus_combustion_orbs():
    # Mercury at 13° from Sun: combust when direct (orb 14°), NOT combust when retrograde (orb 12°)
    assert is_combust("Mercury", 113.0, 100.0, is_retrograde=False) is True
    assert is_combust("Mercury", 113.0, 100.0, is_retrograde=True) is False
    assert is_combust("Mercury", 111.5, 100.0, is_retrograde=True) is True

    # Venus at 9° from Sun: combust when direct (orb 10°), NOT combust when retrograde (orb 8°)
    assert is_combust("Venus", 109.0, 100.0, is_retrograde=False) is True
    assert is_combust("Venus", 109.0, 100.0, is_retrograde=True) is False
    assert is_combust("Venus", 107.5, 100.0, is_retrograde=True) is True

    # Rahu/Ketu/Sun never combust
    assert check_combustion("Rahu", 100.5, 100.0)["combust"] is False
    assert check_combustion("Ketu", 100.5, 100.0)["combust"] is False


def test_graha_yuddha_within_1_deg_and_exclusions():
    # Mars and Jupiter 0.4° apart -> war! Sun & Moon 0.2° from Mars -> excluded from war!
    pos = {
        "Sun": 100.2,
        "Moon": 100.1,
        "Mars": 100.0,
        "Jupiter": 100.4,
        "Mercury": 200.0,
        "Venus": 250.0,
        "Saturn": 300.0,
        "Rahu": 100.3,
        "Ketu": 280.3,
    }
    wars_lat = detect_graha_yuddha(pos, latitudes={"Mars": 1.2, "Jupiter": 0.3}, winner_rule="latitude")
    assert len(wars_lat) == 1
    assert wars_lat[0]["planets"] == ["Mars", "Jupiter"]
    assert wars_lat[0]["winner"] == "Mars"
    assert wars_lat[0]["loser"] == "Jupiter"

    # Longitude rule: lower longitude in sign wins
    wars_lon = detect_graha_yuddha(pos, winner_rule="longitude")
    assert wars_lon[0]["winner"] == "Mars"

    # > 1.0° apart -> no war
    pos_far = dict(pos, Jupiter=101.2)
    assert detect_graha_yuddha(pos_far) == []


def test_conditions_present_on_synthetic_chart():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"])
    assert "conditions" in chart and "graha_yuddha" in chart
    assert chart["conditions"]["planets"]["Rahu"]["motion_note"] == "nodal motion"
