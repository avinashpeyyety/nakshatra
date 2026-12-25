"""Configurable Vimshottari Dasha tree (depths 1..5: Maha..Prana) & year-length support (M5)."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

VIM_ORDER: tuple[str, ...] = (
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"
)
VIM_YEARS: dict[str, int] = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
    "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17,
}
LEVEL_NAMES = {1: "maha", 2: "antar", 3: "pratyantar", 4: "sookshma", 5: "prana"}


def _sub_periods(
    parent_lord: str,
    parent_start: datetime,
    parent_days: float,
    level: int,
    max_depth: int,
    birth_dt: datetime,
) -> list[dict[str, Any]]:
    idx0 = VIM_ORDER.index(parent_lord)
    out: list[dict[str, Any]] = []
    cursor = parent_start
    for offset in range(9):
        lord = VIM_ORDER[(idx0 + offset) % 9]
        sub_days = parent_days * (VIM_YEARS[lord] / 120.0)
        end = cursor + timedelta(days=sub_days)
        if end > birth_dt:
            node: dict[str, Any] = {
                "level": level,
                "level_name": LEVEL_NAMES.get(level, f"L{level}"),
                "lord": lord,
                "start": max(cursor, birth_dt).isoformat(),
                "end": end.isoformat(),
                "full_start": cursor.isoformat(),
                "days": round(sub_days, 6),
            }
            if level < max_depth:
                node["children"] = _sub_periods(
                    lord, cursor, sub_days, level + 1, max_depth, birth_dt
                )
            out.append(node)
        cursor = end
    return out


def compute_vimshottari_tree(
    moon_deg: float,
    birth_dt: datetime,
    *,
    year_length_days: float = 365.25,
    depth: int = 3,
    cycles: int = 1,
) -> dict[str, Any]:
    """Compute Vimshottari Dasha tree up to depth 1..5 with configurable year length."""
    depth = max(1, min(5, int(depth)))
    nak_span = 360.0 / 27.0
    norm_moon = moon_deg % 360.0
    nak_idx = int(norm_moon / nak_span) % 27
    elapsed_frac = (norm_moon - nak_idx * nak_span) / nak_span
    start_idx = nak_idx % 9
    first_lord = VIM_ORDER[start_idx]
    balance_years = (1.0 - elapsed_frac) * VIM_YEARS[first_lord]

    # Full start of first mahadasha lies before birth
    first_full_days = VIM_YEARS[first_lord] * year_length_days
    cursor = birth_dt - timedelta(days=elapsed_frac * first_full_days)

    periods: list[dict[str, Any]] = []
    total_mahas = 9 * max(1, cycles)
    for k in range(total_mahas):
        lord = VIM_ORDER[(start_idx + k) % 9]
        maha_days = VIM_YEARS[lord] * year_length_days
        end = cursor + timedelta(days=maha_days)
        entry: dict[str, Any] = {
            "level": 1,
            "level_name": "maha",
            "lord": lord,
            "years": VIM_YEARS[lord],
            "start": max(cursor, birth_dt).isoformat(),
            "end": end.isoformat(),
            "full_start": cursor.isoformat(),
            "days": round(maha_days, 6),
        }
        if depth >= 2:
            entry["children"] = _sub_periods(
                lord, cursor, maha_days, 2, depth, birth_dt
            )
        periods.append(entry)
        cursor = end

    return {
        "year_length_days": year_length_days,
        "depth": depth,
        "natal_dasha_lord": first_lord,
        "natal_balance_years": round(balance_years, 6),
        "periods": periods,
    }
