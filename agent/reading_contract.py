"""Appendix A Reading Output Contract builder & validator (M13)."""
from __future__ import annotations

from datetime import date, datetime
from typing import Any

from agent.toolkit_settings import STANDARD_DISCLAIMER


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, set):
        return sorted(_json_safe(v) for v in obj)
    return obj


def build_reading_contract(chart: dict[str, Any]) -> dict[str, Any]:
    """Build an Appendix A-compliant Reading envelope with citations, conventions, verify_flags & disclaimer."""
    results: dict[str, Any] = {
        "ashtakavarga": {
            **(chart.get("ashtakavarga") or {}),
            "citations": (chart.get("ashtakavarga") or {}).get("citations", ["BPHS ch. 66-69, 72", "Phaladeepika 24.38"]),
        },
        "shadbala": {
            "planets": chart.get("shadbala") or {},
            "citations": ["BPHS ch. 27-28", "Phaladeepika ch. 4"],
        },
        "vargas": {
            "charts": chart.get("vargas") or {},
            "vimshopaka": chart.get("vimshopaka") or {},
            "vargottama": chart.get("vargottama") or [],
            "citations": ["BPHS ch. 6-7"],
        },
        "dasha": {
            **(chart.get("dasha") or {}),
            "citations": ["BPHS ch. 46, 51"],
        },
        "bhava_chalit": {
            **(chart.get("bhava_chalit") or {}),
            "citations": ["BPHS ch. 7, 11", "Sripati Paddhati"],
        },
        "arudha_padas": {
            **(chart.get("arudha_padas") or {}),
            "citations": (chart.get("arudha_padas") or {}).get("citations", ["BPHS ch. 29-30"]),
        },
        "conditions": {
            **(chart.get("conditions") or {}),
            "citations": (chart.get("conditions") or {}).get("citations", ["Surya Siddhanta 7.21, 9.6-9.8", "BPHS 3.60"]),
        },
        "karakas": {
            **(chart.get("karakas") or {}),
            "citations": (chart.get("karakas") or {}).get("citations", ["BPHS ch. 32-33"]),
        },
        "panchang": {
            **(chart.get("panchang") or {}),
            "citations": (chart.get("panchang") or {}).get("citations", ["Surya Siddhanta ch. 8, 11", "Muhurta Chintamani ch. 1-2"]),
        },
        "gochar_vedha": {
            **(chart.get("gochar_vedha") or {}),
            "citations": (chart.get("gochar_vedha") or {}).get("citations", ["Phaladeepika ch. 26", "BPHS 72.30-31"]),
        },
        "yogas": {
            "items": chart.get("structured_yogas") or [],
            "citations": ["BPHS ch. 34-41, 75", "Phaladeepika ch. 6-7"],
        },
    }
    if chart.get("remedies") is not None:
        results["remedies"] = chart["remedies"]

    return _json_safe({
        "conventions": chart.get("conventions") or {},
        "settings": chart.get("settings") or {},
        "results": results,
        "disclaimer": chart.get("disclaimer") or STANDARD_DISCLAIMER,
        "verify_flags": chart.get("verify_flags") or [],
    })
