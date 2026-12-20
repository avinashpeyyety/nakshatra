"""M14 Optional Remedies (Upayas): OFF by default, dusthana gem warning, no node gems, ethics note."""
from __future__ import annotations

from agent.calculator import calculate_chart
from agent.remedies import REMEDIES_ETHICS_NOTE, compute_optional_remedies
from agent.toolkit_settings import STANDARD_DISCLAIMER
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_remedies_off_by_default():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"])
    assert chart["settings"]["include_remedies"] is False
    assert chart["remedies"] is None


def test_remedies_ethics_dusthana_warning_and_no_node_gems():
    # Aries Lagna (0): 6th lord = Mercury (Virgo), 8th lord = Mars (Scorpio), 12th lord = Jupiter (Pisces)
    pos = {
        "Sun": 195.0,      # debilitated (5th lord -> NOT dusthana)
        "Mercury": 345.0,  # debilitated (6th lord -> DUSTHANA!)
        "Rahu": 10.0,
    }
    res = compute_optional_remedies(
        pos,
        lagna_rasi_idx=0,
        dignity={"Sun": "debilitated", "Mercury": "debilitated", "Rahu": "debilitated"},
        shadbala={"Sun": {"ratio": 0.8}, "Mercury": {"ratio": 0.7}},
    )
    assert res["ethics_note"] == REMEDIES_ETHICS_NOTE
    assert res["disclaimer"] == STANDARD_DISCLAIMER

    by_p = {c["planet"]: c for c in res["cards"]}
    # Dusthana lord Mercury -> warn instead of recommending a gem!
    assert by_p["Mercury"]["gemstone"]["recommended"] is False
    assert "dusthana" in by_p["Mercury"]["gemstone"]["caution"].lower()
    # Non-dusthana 5th lord Sun -> optional gem with caution
    assert by_p["Sun"]["gemstone"]["recommended"] is True
    assert "independent practitioner" in by_p["Sun"]["gemstone"]["caution"].lower()
    # Rahu -> no gem unless opt-in
    assert by_p["Rahu"]["gemstone"]["recommended"] is False

    # No fear-based words anywhere in remedy cards
    blob = str(res["cards"]).lower()
    for banned in ("curse", "guaranteed", "buy now", "urgent"):
        assert banned not in blob
