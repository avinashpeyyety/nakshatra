"""M13 Appendix A Reading Output Contract, Settings UI & API, and Standard Disclaimer."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from agent.calculator import calculate_chart
from agent.reading_contract import build_reading_contract
from agent.server import app
from agent.toolkit_settings import STANDARD_DISCLAIMER
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_reading_contract_has_conventions_citations_verify_flags_and_disclaimer():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"], ayanamsa="raman", node_type="true")
    reading = build_reading_contract(chart)

    assert reading["disclaimer"] == STANDARD_DISCLAIMER
    assert reading["conventions"]["ayanamsa"] == "raman"
    assert reading["conventions"]["node_type"] == "true"
    assert len(reading["verify_flags"]) > 0
    for mod in (
        "ashtakavarga", "shadbala", "vargas", "dasha", "bhava_chalit",
        "arudha_padas", "conditions", "karakas", "panchang", "gochar_vedha", "yogas",
    ):
        assert mod in reading["results"]
        assert len(reading["results"][mod]["citations"]) >= 1


def test_calculate_api_and_ui_settings():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    client = TestClient(app)
    resp = client.post("/calculate", json={
        "date": fx["date"],
        "time": fx["time"],
        "place": fx["place"],
        "ayanamsa": "lahiri",
        "node_type": "true",
        "house_system": "sripati",
        "year_length_days": 360.0,
        "karaka_scheme": 8,
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["disclaimer"] == STANDARD_DISCLAIMER
    assert body["reading"]["settings"]["node_type"] == "true"
    assert body["reading"]["settings"]["karaka_scheme"] == 8
    assert body["reading"]["settings"]["year_length_days"] == 360.0

    html = Path("agent/static/index.html").read_text(encoding="utf-8")
    for elem_id in ("nodeType", "houseSystem", "dashaYearLen", "karakaScheme", "includeRemedies", "readingDisclaimer"):
        assert elem_id in html
