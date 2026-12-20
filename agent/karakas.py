"""Jaimini Chara Karakas (7-karaka & 8-karaka schemes), Karakamsa, and Naisargika Karakas (M9)."""
from __future__ import annotations

from typing import Any

from agent.arudha import RASI_NAMES
from agent.vargas import varga_sign

SEVEN_BODIES = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
EIGHT_BODIES = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu")

KARAKA_7_ORDER = (
    ("AK", "Atmakaraka", "Soul, the self"),
    ("AmK", "Amatyakaraka", "Career, advisor"),
    ("BK", "Bhratrukaraka", "Siblings"),
    ("MK", "Matrukaraka", "Mother"),
    ("PK", "Putrakaraka", "Children"),
    ("GK", "Gnatikaraka", "Relatives, rivals"),
    ("DK", "Darakaraka", "Spouse"),
)

KARAKA_8_ORDER = (
    ("AK", "Atmakaraka", "Soul, the self"),
    ("AmK", "Amatyakaraka", "Career, advisor"),
    ("BK", "Bhratrukaraka", "Siblings"),
    ("MK", "Matrukaraka", "Mother"),
    ("PiK", "Pitrukaraka", "Father"),
    ("PK", "Putrakaraka", "Children"),
    ("GK", "Gnatikaraka", "Relatives, rivals"),
    ("DK", "Darakaraka", "Spouse"),
)

# BPHS 32.34 classical house karakas
NAISARGIKA_HOUSE_KARAKAS: dict[int, str] = {
    1: "Sun", 2: "Jupiter", 3: "Mars", 4: "Moon",
    5: "Jupiter", 6: "Mars", 7: "Venus", 8: "Saturn",
    9: "Jupiter", 10: "Mercury", 11: "Jupiter", 12: "Saturn",
}


def compute_karakas(
    positions: dict[str, float],
    *,
    scheme: int = 7,
    d9_signs: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Compute 7- or 8-karaka Chara Karakas + Karakamsa (D9 sign of AK)."""
    use_8 = int(scheme) == 8
    bodies = EIGHT_BODIES if use_8 else SEVEN_BODIES
    order = KARAKA_8_ORDER if use_8 else KARAKA_7_ORDER

    scored: list[tuple[float, str, float]] = []
    for p in bodies:
        if p not in positions:
            continue
        raw_deg = positions[p] % 30.0
        # BPHS 32.5: in 8-karaka scheme, Rahu uses (30 - degree in sign)
        eff_deg = (30.0 - raw_deg) if (use_8 and p == "Rahu") else raw_deg
        scored.append((eff_deg, p, raw_deg))

    scored.sort(key=lambda t: t[0], reverse=True)

    by_planet: dict[str, str] = {}
    table: list[dict[str, Any]] = []
    ak_planet: str | None = None
    for idx, (eff_deg, planet, raw_deg) in enumerate(scored):
        if idx >= len(order):
            break
        code, name, signifies = order[idx]
        if code == "AK":
            ak_planet = planet
        by_planet[planet] = code
        d9_s = (d9_signs or {}).get(planet, varga_sign("D9", positions[planet]))
        table.append({
            "rank": idx + 1,
            "code": code,
            "name": name,
            "signifies": signifies,
            "planet": planet,
            "degree_in_sign": round(raw_deg, 4),
            "effective_degree": round(eff_deg, 4),
            "d1_sign_index": int(positions[planet] / 30.0) % 12,
            "d9_sign_index": d9_s,
            "d9_sign_name": RASI_NAMES[d9_s],
        })

    karakamsa = None
    if ak_planet and ak_planet in positions:
        km_sign = (d9_signs or {}).get(ak_planet, varga_sign("D9", positions[ak_planet]))
        tenth_from_km = (km_sign + 9) % 12
        karakamsa = {
            "atmakaraka": ak_planet,
            "sign_index": km_sign,
            "sign_name": RASI_NAMES[km_sign],
            "tenth_from_karakamsa_sign_index": tenth_from_km,
            "tenth_from_karakamsa_sign_name": RASI_NAMES[tenth_from_km],
            "citation": "BPHS ch. 33",
        }

    return {
        "scheme": 8 if use_8 else 7,
        "by_planet": by_planet,
        "table": table,
        "karakamsa": karakamsa,
        "naisargika_house_karakas": NAISARGIKA_HOUSE_KARAKAS,
        "citations": ["BPHS 32.1-17, 32.34", "BPHS ch. 33"],
    }
