"""Combustion (with retro Mercury/Venus orbs), Graha Yuddha (<=1°), and motion conditions (M8)."""
from __future__ import annotations

from itertools import combinations
from typing import Any

import swisseph as swe

from agent.toolkit_settings import DEFAULT_COMBUSTION_ORBS

WAR_ELIGIBLE = ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")
SWE_IDS = {
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
}


def _min_arc(a: float, b: float) -> float:
    d = abs((a - b) % 360.0)
    return 360.0 - d if d > 180.0 else d


def check_combustion(
    planet: str,
    planet_deg: float,
    sun_deg: float,
    *,
    is_retrograde: bool = False,
    orbs: dict[str, dict[str, float]] | None = None,
) -> dict[str, Any]:
    """Surya Siddhanta 9.6-9.8 combustion with direct/retrograde orbs."""
    table = orbs or DEFAULT_COMBUSTION_ORBS
    if planet not in table:
        return {"combust": False, "separation_deg": None, "orb_deg": None, "depth": 0.0}
    orb = float(table[planet]["retro"] if is_retrograde else table[planet]["direct"])
    sep = _min_arc(planet_deg, sun_deg)
    combust = sep < orb
    depth = round(max(0.0, (orb - sep) / orb), 3) if combust and orb > 0 else 0.0
    return {
        "combust": combust,
        "separation_deg": round(sep, 4),
        "orb_deg": orb,
        "depth": depth,
    }


def detect_graha_yuddha(
    positions: dict[str, float],
    *,
    jd: float | None = None,
    latitudes: dict[str, float] | None = None,
    winner_rule: str = "latitude",
    orb_deg: float = 1.0,
) -> list[dict[str, Any]]:
    """Detect Graha Yuddha (<= 1°) among Mars, Mercury, Jupiter, Venus, Saturn only."""
    lats: dict[str, float] = dict(latitudes or {})
    if jd is not None:
        for p, pid in SWE_IDS.items():
            if p not in lats:
                res, _ = swe.calc_ut(jd, pid, swe.FLG_SPEED)
                lats[p] = float(res[1])  # ecliptic latitude

    wars: list[dict[str, Any]] = []
    present = [p for p in WAR_ELIGIBLE if p in positions]
    for a, b in combinations(present, 2):
        sep = _min_arc(positions[a], positions[b])
        if sep <= orb_deg:
            if winner_rule == "longitude":
                winner = a if (positions[a] % 30.0) <= (positions[b] % 30.0) else b
                rule_note = "longitude (modern/software convention)"
            else:
                la = lats.get(a, 0.0)
                lb = lats.get(b, 0.0)
                winner = a if la >= lb else b
                rule_note = "latitude/north wins (Surya Siddhanta 7.21; Brihat Samhita 17.9-10)"
            loser = b if winner == a else a
            wars.append({
                "planets": [a, b],
                "separation_deg": round(sep, 4),
                "winner": winner,
                "loser": loser,
                "rule": winner_rule,
                "source_note": rule_note,
            })
    return wars


def evaluate_planetary_conditions(
    positions: dict[str, float],
    retrograde: dict[str, bool],
    speeds: dict[str, float],
    *,
    jd: float | None = None,
    orbs: dict[str, dict[str, float]] | None = None,
    winner_rule: str = "latitude",
) -> dict[str, Any]:
    """Full condition report per planet: combustion, graha yuddha, retrograde/stationary."""
    sun_deg = positions.get("Sun", 0.0)
    wars = detect_graha_yuddha(positions, jd=jd, winner_rule=winner_rule)
    war_map: dict[str, dict[str, Any]] = {}
    for w in wars:
        a, b = w["planets"]
        war_map[a] = {"with": b, "won": w["winner"] == a, "separation_deg": w["separation_deg"]}
        war_map[b] = {"with": a, "won": w["winner"] == b, "separation_deg": w["separation_deg"]}

    per_planet: dict[str, dict[str, Any]] = {}
    for body, deg in positions.items():
        if body == "Lagna":
            continue
        is_ret = bool(retrograde.get(body, False))
        sp = float(speeds.get(body, 0.0))
        comb = check_combustion(body, deg, sun_deg, is_retrograde=is_ret, orbs=orbs)
        stationary = (body in WAR_ELIGIBLE) and abs(sp) <= 0.02
        per_planet[body] = {
            "combust": comb["combust"],
            "combustion": comb,
            "retrograde": is_ret,
            "motion_note": "nodal motion" if body in ("Rahu", "Ketu") else (
                "stationary" if stationary else ("vakri" if is_ret else "direct")
            ),
            "stationary": stationary,
            "in_war": body in war_map,
            "war": war_map.get(body),
        }
    return {
        "planets": per_planet,
        "graha_yuddha": wars,
        "citations": ["Surya Siddhanta 7.21, 9.6-9.8", "Brihat Samhita 17.9-10", "BPHS 3.60, 27.20-23"],
    }
