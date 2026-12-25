"""BPHS ch. 29-30 Arudha Padas (A1-A12, AL & UL) with both classical exceptions (M7)."""
from __future__ import annotations

from typing import Any

from agent.shadbala import SIGN_LORD

RASI_NAMES = (
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
)

PADA_NAMES = {
    1: ("A1", "Arudha Lagna (AL)"),
    2: ("A2", "Dhana Pada"),
    3: ("A3", "Vikrama Pada"),
    4: ("A4", "Matri/Sukha Pada"),
    5: ("A5", "Mantra/Putra Pada"),
    6: ("A6", "Roga/Shatru Pada"),
    7: ("A7", "Dara Pada"),
    8: ("A8", "Mrityu Pada"),
    9: ("A9", "Bhagya/Pitri Pada"),
    10: ("A10", "Rajya/Karma Pada"),
    11: ("A11", "Labha Pada"),
    12: ("A12", "Upapada Lagna (UL)"),
}


def compute_arudha_padas(
    positions: dict[str, float],
    lagna_rasi_idx: int,
) -> dict[str, Any]:
    """Compute A1..A12 Arudha Padas with BPHS 29.4-5 exceptions."""
    p_signs = {
        p: int(deg / 30.0) % 12
        for p, deg in positions.items()
        if p != "Lagna"
    }
    p_houses = {
        p: ((s - lagna_rasi_idx) % 12) + 1
        for p, s in p_signs.items()
    }
    sign_occupants: dict[int, list[str]] = {i: [] for i in range(12)}
    for p, s in p_signs.items():
        sign_occupants[s].append(p)

    padas: dict[str, dict[str, Any]] = {}
    for h in range(1, 13):
        house_sign = (lagna_rasi_idx + h - 1) % 12
        lord = SIGN_LORD[house_sign]
        lord_house = p_houses.get(lord, h)

        distance = ((lord_house - h) % 12) + 1
        raw_arudha_house = ((lord_house - 1) + (distance - 1)) % 12 + 1

        seventh_from_h = ((h - 1 + 6) % 12) + 1
        exception = None
        if raw_arudha_house == h:
            arudha_house = ((h - 1 + 9) % 12) + 1  # 10th from H
            exception = "same_house_to_10th"
        elif raw_arudha_house == seventh_from_h:
            arudha_house = ((raw_arudha_house - 1 + 9) % 12) + 1  # 10th from arudha (= 4th from H)
            exception = "seventh_to_10th_from_arudha"
        else:
            arudha_house = raw_arudha_house

        arudha_sign = (lagna_rasi_idx + arudha_house - 1) % 12
        code, label = PADA_NAMES[h]
        padas[code] = {
            "code": code,
            "name": label,
            "house_number": h,
            "house_lord": lord,
            "lord_house": lord_house,
            "raw_arudha_house": raw_arudha_house,
            "arudha_house": arudha_house,
            "sign_index": arudha_sign,
            "sign_name": RASI_NAMES[arudha_sign],
            "exception": exception,
            "occupants": sign_occupants[arudha_sign],
        }

    return {
        "padas": padas,
        "AL": padas["A1"],
        "UL": padas["A12"],
        "citations": ["BPHS 29.2-5", "BPHS ch. 30"],
    }
