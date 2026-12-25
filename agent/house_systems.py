"""Whole-Sign default & Sripati / Equal Bhava / Placidus Chalit Overlay (M6)."""
from __future__ import annotations

from typing import Any

import swisseph as swe


def _cw_arc(start: float, end: float) -> float:
    """Positive forward zodiacal arc from start to end in [0, 360)."""
    return (end - start) % 360.0


def _midpoint(a: float, b: float) -> float:
    return (a + _cw_arc(a, b) / 2.0) % 360.0


def compute_sripati_cusps(asc_sid: float, mc_sid: float) -> dict[str, Any]:
    """Sripati Paddhati: madhyas (centres) trisecting Asc-IC-Desc-MC, sandhis at midpoints."""
    asc = asc_sid % 360.0
    mc = mc_sid % 360.0
    desc = (asc + 180.0) % 360.0
    ic = (mc + 180.0) % 360.0

    # 4 quadrant arcs: Asc->IC (houses 1..4), IC->Desc (4..7), Desc->MC (7..10), MC->Asc (10..1)
    q1 = _cw_arc(asc, ic) / 3.0
    q2 = _cw_arc(ic, desc) / 3.0
    q3 = _cw_arc(desc, mc) / 3.0
    q4 = _cw_arc(mc, asc) / 3.0

    madhyas = [
        asc,
        (asc + q1) % 360.0,
        (asc + 2.0 * q1) % 360.0,
        ic,
        (ic + q2) % 360.0,
        (ic + 2.0 * q2) % 360.0,
        desc,
        (desc + q3) % 360.0,
        (desc + 2.0 * q3) % 360.0,
        mc,
        (mc + q4) % 360.0,
        (mc + 2.0 * q4) % 360.0,
    ]
    # Sandhi (start boundary of house i) = midpoint between madhya[i-1] and madhya[i]
    sandhis = [_midpoint(madhyas[(i - 1) % 12], madhyas[i]) for i in range(12)]
    spans = [_cw_arc(sandhis[i], sandhis[(i + 1) % 12]) for i in range(12)]
    return {
        "system": "sripati",
        "madhyas": [round(x, 6) for x in madhyas],
        "sandhis": [round(x, 6) for x in sandhis],
        "spans": [round(x, 6) for x in spans],
        "total_span": round(sum(spans), 6),
    }


def compute_equal_bhava_cusps(asc_sid: float) -> dict[str, Any]:
    """Equal Bhava Chalit: Ascendant at centre of 1st house, 30° each."""
    asc = asc_sid % 360.0
    madhyas = [(asc + 30.0 * i) % 360.0 for i in range(12)]
    sandhis = [(m - 15.0) % 360.0 for m in madhyas]
    return {
        "system": "equal_bhava",
        "madhyas": [round(x, 6) for x in madhyas],
        "sandhis": [round(x, 6) for x in sandhis],
        "spans": [30.0] * 12,
        "total_span": 360.0,
        "source_note": "No classical source; modern/software convention",
    }


def _house_from_sandhis(lon: float, sandhis: list[float]) -> tuple[int, float]:
    """Return (1-based house number, min degree depth from nearer sandhi)."""
    x = lon % 360.0
    for i in range(12):
        s0 = sandhis[i]
        s1 = sandhis[(i + 1) % 12]
        span = _cw_arc(s0, s1)
        offset = _cw_arc(s0, x)
        if offset < span or (i == 11 and abs(offset - span) < 1e-6):
            depth = min(offset, max(0.0, span - offset))
            return i + 1, round(depth, 3)
    return 1, 0.0


def compute_bhava_chalit_overlay(
    jd: float,
    lat: float,
    lon: float,
    ayanamsa_val: float,
    positions: dict[str, float],
    lagna_rasi_idx: int,
    *,
    system: str = "sripati",
) -> dict[str, Any]:
    """Compute Sripati (or Equal Bhava) Chalit overlay alongside whole-sign houses."""
    _, ascmc = swe.houses(jd, lat, lon, b"P")
    asc_sid = (ascmc[0] - ayanamsa_val) % 360.0
    mc_sid = (ascmc[1] - ayanamsa_val) % 360.0

    if system == "equal_bhava":
        cusps = compute_equal_bhava_cusps(asc_sid)
    else:
        cusps = compute_sripati_cusps(asc_sid, mc_sid)

    sandhis = cusps["sandhis"]
    planets: dict[str, dict[str, Any]] = {}
    shifts: list[dict[str, Any]] = []
    for body, deg in positions.items():
        if body == "Lagna":
            continue
        sign_idx = int(deg / 30.0) % 12
        ws_house = ((sign_idx - lagna_rasi_idx) % 12) + 1
        ch_house, depth = _house_from_sandhis(deg, sandhis)
        shifted = ws_house != ch_house
        entry = {
            "planet": body,
            "sign_index": sign_idx,
            "house_whole_sign": ws_house,
            "house_chalit": ch_house,
            "shifted": shifted,
            "depth_from_sandhi_deg": depth,
        }
        planets[body] = entry
        if shifted:
            shifts.append(entry)

    return {
        "system": cusps["system"],
        "ascendant_sidereal": round(asc_sid, 6),
        "mc_sidereal": round(mc_sid, 6),
        **cusps,
        "planets": planets,
        "shifts": shifts,
        "note": "Lordships, yogas, and aspects follow whole-sign (Rasi); Chalit refines house placement.",
    }
