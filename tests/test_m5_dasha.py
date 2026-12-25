"""M5 Dasha: configurable year length, deeper levels (Sookshma/Prana), Python-vs-JS <=1 day parity."""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from agent.calculator import birth_to_jd, calculate_chart, get_vimshottari_dasha
from agent.dasha import VIM_YEARS, compute_vimshottari_tree
from tests.fixtures_synthetic import SYNTHETIC_CHARTS
from tests.test_m0_baseline_parity import run_js_engine


def test_vimshottari_120_years_and_balance():
    assert sum(VIM_YEARS.values()) == 120
    bdt = datetime(2000, 1, 1, 0, 0, 0)
    # 0° Aries -> full Ketu balance of 7 years
    t0 = compute_vimshottari_tree(0.0, bdt, year_length_days=365.25, depth=3)
    assert t0["natal_dasha_lord"] == "Ketu"
    assert t0["natal_balance_years"] == pytest.approx(7.0)

    # Antardasha sums == Mahadasha length; Pratyantar sums == Antar length
    maha = t0["periods"][1]  # Full Venus 20y
    assert sum(a["days"] for a in maha["children"]) == pytest.approx(maha["days"], rel=1e-6)
    antar = maha["children"][0]
    assert sum(p["days"] for p in antar["children"]) == pytest.approx(antar["days"], rel=1e-6)


def test_deeper_levels_and_year_length_setting():
    bdt = datetime(2000, 1, 1, 0, 0, 0)
    t_365 = compute_vimshottari_tree(45.0, bdt, year_length_days=365.25, depth=4)
    t_360 = compute_vimshottari_tree(45.0, bdt, year_length_days=360.0, depth=4)
    assert t_365["year_length_days"] == 365.25
    assert t_360["year_length_days"] == 360.0
    # 360-day year finishes earlier than 365.25-day year
    assert t_360["periods"][0]["end"] < t_365["periods"][0]["end"]
    # Depth 4 (sookshma) present
    first_antar = t_365["periods"][1]["children"][0]
    first_prat = first_antar["children"][0]
    assert len(first_prat["children"]) == 9
    assert first_prat["children"][0]["level_name"] == "sookshma"

    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"], year_length_days=360.0)
    assert chart["dasha"]["year_length_days"] == 360.0


def test_python_vs_js_dasha_dates_within_one_day():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    jd, birth_dt = birth_to_jd(fx["date"], fx["time"], fx["lat"], fx["lon"], fx["tz"])
    moon_deg = 157.0212
    target_offset_days = 3650.0  # +10 years
    target_jd = jd + target_offset_days
    target_dt = birth_dt + timedelta(days=target_offset_days)

    tree = compute_vimshottari_tree(moon_deg, birth_dt, year_length_days=365.25, depth=3)
    # Find active maha & antar in Python at target_dt
    py_maha = next(
        m for m in tree["periods"]
        if datetime.fromisoformat(m["start"]) <= target_dt <= datetime.fromisoformat(m["end"])
    )
    py_antar = next(
        a for a in py_maha["children"]
        if datetime.fromisoformat(a["start"]) <= target_dt <= datetime.fromisoformat(a["end"])
    )

    js = run_js_engine(
        f"""
        const d = JyotishEngine.computeVimshottariDasha({moon_deg}, {jd}, {target_jd});
        print(JSON.stringify({{
          mahaLord: d.maha.lord,
          mahaEndJD: d.maha.endJD,
          antarLord: d.antar.lord,
          antarEndJD: d.antar.endJD
        }}));
        """
    )

    assert py_maha["lord"] == js["mahaLord"]
    assert py_antar["lord"] == js["antarLord"]
    py_maha_end_jd = jd + (datetime.fromisoformat(py_maha["end"]) - birth_dt).total_seconds() / 86400.0
    py_antar_end_jd = jd + (datetime.fromisoformat(py_antar["end"]) - birth_dt).total_seconds() / 86400.0
    assert abs(py_maha_end_jd - js["mahaEndJD"]) <= 1.0
    assert abs(py_antar_end_jd - js["antarEndJD"]) <= 1.0
