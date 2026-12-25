"""M1 Settings: ayanamsa, node_type, house_system, year_length_days recorded on every output."""
from __future__ import annotations

import swisseph as swe

from agent.calculator import birth_to_jd, calculate_chart, get_sidereal_positions
from agent.toolkit_settings import STANDARD_DISCLAIMER, ToolkitSettings
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def _ang_diff(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def test_within_0_01_deg_of_swiss_ephemeris():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    jd, _ = birth_to_jd(fx["date"], fx["time"], fx["lat"], fx["lon"], fx["tz"])
    pos, _, _, _ = get_sidereal_positions(jd, fx["lat"], fx["lon"], ayanamsa_mode=swe.SIDM_LAHIRI)

    swe.set_sid_mode(swe.SIDM_LAHIRI)
    for name, pid in [
        ("Sun", swe.SUN), ("Moon", swe.MOON), ("Mars", swe.MARS),
        ("Mercury", swe.MERCURY), ("Jupiter", swe.JUPITER),
        ("Venus", swe.VENUS), ("Saturn", swe.SATURN), ("Rahu", swe.MEAN_NODE),
    ]:
        ref, _ = swe.calc_ut(jd, pid, swe.FLG_SIDEREAL | swe.FLG_SPEED)
        assert _ang_diff(pos[name], ref[0] % 360.0) < 0.01


def test_raman_approx_lahiri_plus_1_45_deg():
    fx = SYNTHETIC_CHARTS["solstice_london"]
    jd, _ = birth_to_jd(fx["date"], fx["time"], fx["lat"], fx["lon"], fx["tz"])
    lah, _, _, ay_l = get_sidereal_positions(jd, fx["lat"], fx["lon"], ayanamsa_mode=swe.SIDM_LAHIRI)
    ram, _, _, ay_r = get_sidereal_positions(jd, fx["lat"], fx["lon"], ayanamsa_mode=swe.SIDM_RAMAN)

    # Raman ayanamsa is ~1.45 deg smaller => Raman sidereal longitudes are ~1.45 deg higher
    assert 1.35 <= (ay_l - ay_r) <= 1.55
    for body in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Lagna"):
        delta = (ram[body] - lah[body] + 360.0) % 360.0
        assert 1.35 <= delta <= 1.55, f"{body}: delta={delta}"


def test_mean_and_true_nodes():
    fx = SYNTHETIC_CHARTS["midsummer_nyc"]
    jd, _ = birth_to_jd(fx["date"], fx["time"], fx["lat"], fx["lon"], fx["tz"])
    mean_pos, mean_retro, _, _ = get_sidereal_positions(jd, fx["lat"], fx["lon"], swe.SIDM_LAHIRI, node_type="mean")
    true_pos, _, _, _ = get_sidereal_positions(jd, fx["lat"], fx["lon"], swe.SIDM_LAHIRI, node_type="true")

    assert abs(_ang_diff(mean_pos["Rahu"], mean_pos["Ketu"]) - 180.0) < 1e-6
    assert abs(_ang_diff(true_pos["Rahu"], true_pos["Ketu"]) - 180.0) < 1e-6
    assert mean_retro["Rahu"] is True and mean_retro["Ketu"] is True
    assert _ang_diff(mean_pos["Rahu"], true_pos["Rahu"]) > 1e-4


def test_settings_recorded_on_chart_output():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(
        fx["date"], fx["time"], fx["place"],
        ayanamsa="raman",
        node_type="true",
        house_system="sripati",
        year_length_days=360.0,
    )
    assert chart["settings"]["ayanamsa"] == "raman"
    assert chart["settings"]["node_type"] == "true"
    assert chart["settings"]["house_system"] == "sripati"
    assert chart["settings"]["year_length_days"] == 360.0
    assert chart["conventions"]["ayanamsa"] == "raman"
    assert chart["conventions"]["node_type"] == "true"
    assert chart["disclaimer"] == STANDARD_DISCLAIMER
    assert isinstance(chart["verify_flags"], list) and len(chart["verify_flags"]) > 0
