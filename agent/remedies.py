"""Optional Traditional Remedies (Upayas) with strict ethics guardrails — OFF by default (M14)."""
from __future__ import annotations

from typing import Any

from agent.shadbala import SIGN_LORD
from agent.toolkit_settings import STANDARD_DISCLAIMER

REMEDIES_ETHICS_NOTE = (
    "Upayas (mantras, charity, fasting, gemstones) are optional cultural and devotional practices, "
    "not medical, mental-health, legal, or financial treatments. Outcomes are never guaranteed, "
    "gemstones are optional and costly (consult an independent practitioner; no seller is endorsed), "
    "and personal health always overrides fasting traditions."
)

REMEDY_CATALOG: dict[str, dict[str, Any]] = {
    "Sun":     {"day": "Sunday",    "gem": "Ruby",            "sub": ["Garnet", "Red spinel"],       "charity": ["Wheat", "Jaggery", "Copper", "Red cloth"],       "beeja": "Om Hraam Hreem Hraum Sah Suryaya Namah"},
    "Moon":    {"day": "Monday",    "gem": "Pearl",           "sub": ["Moonstone"],                  "charity": ["Rice", "Milk", "White cloth", "Silver"],         "beeja": "Om Shraam Shreem Shraum Sah Chandraya Namah"},
    "Mars":    {"day": "Tuesday",   "gem": "Red coral",       "sub": ["Carnelian"],                  "charity": ["Red lentils", "Red cloth", "Sweet items"],       "beeja": "Om Kraam Kreem Kraum Sah Bhaumaya Namah"},
    "Mercury": {"day": "Wednesday", "gem": "Emerald",         "sub": ["Green tourmaline", "Peridot"],"charity": ["Green gram", "Green cloth"],                     "beeja": "Om Braam Breem Braum Sah Budhaya Namah"},
    "Jupiter": {"day": "Thursday",  "gem": "Yellow sapphire", "sub": ["Yellow topaz", "Citrine"],    "charity": ["Chickpea lentils", "Turmeric", "Books"],         "beeja": "Om Graam Greem Graum Sah Gurave Namah"},
    "Venus":   {"day": "Friday",    "gem": "Diamond",         "sub": ["White sapphire", "Zircon"],   "charity": ["Rice", "Sugar", "White cloth", "Ghee"],          "beeja": "Om Draam Dreem Draum Sah Shukraya Namah"},
    "Saturn":  {"day": "Saturday",  "gem": "Blue sapphire",   "sub": ["Amethyst", "Iolite"],         "charity": ["Black sesame", "Mustard oil", "Black cloth"],    "beeja": "Om Praam Preem Praum Sah Shanaischaraya Namah"},
    "Rahu":    {"day": "Saturday",  "gem": "Hessonite",       "sub": [],                             "charity": ["Black gram", "Blankets"],                        "beeja": "Om Bhraam Bhreem Bhraum Sah Rahave Namah"},
    "Ketu":    {"day": "Tuesday",   "gem": "Cat's eye",       "sub": [],                             "charity": ["Blankets", "Sesame", "Food for animals"],        "beeja": "Om Sraam Sreem Sraum Sah Ketave Namah"},
}


def compute_optional_remedies(
    positions: dict[str, float],
    lagna_rasi_idx: int,
    *,
    shadbala: dict[str, dict[str, Any]] | None = None,
    combust: dict[str, bool] | None = None,
    dignity: dict[str, str | None] | None = None,
    allow_node_gems: bool = False,
) -> dict[str, Any]:
    """Generate neutral, ethics-compliant remedy cards (only called when explicitly opted in)."""
    dusthana_lords = {SIGN_LORD[(lagna_rasi_idx + h - 1) % 12] for h in (6, 8, 12)}
    cards: list[dict[str, Any]] = []

    for planet in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        if planet not in positions:
            continue
        reasons: list[str] = []
        if shadbala and planet in shadbala and shadbala[planet].get("ratio", 1.0) < 1.0:
            reasons.append(f"Shadbala ratio below minimum ({shadbala[planet]['ratio']})")
        if combust and combust.get(planet):
            reasons.append("Combust (close to Sun)")
        if dignity and dignity.get(planet) == "debilitated":
            reasons.append("Debilitated in Rasi")
        if not reasons:
            continue

        cat = REMEDY_CATALOG[planet]
        is_dusthana_lord = planet in dusthana_lords
        is_node = planet in ("Rahu", "Ketu")

        gem_guidance: dict[str, Any]
        if is_node and not allow_node_gems:
            gem_guidance = {
                "recommended": False,
                "caution": "Node gemstones are omitted by default (no classical Phaladeepika source; opt-in only).",
            }
        elif is_dusthana_lord:
            gem_guidance = {
                "recommended": False,
                "caution": (
                    f"{planet} rules a dusthana (6th/8th/12th) for this Ascendant; "
                    "traditional guidance warns against amplifying dusthana lords with a gemstone. "
                    "Pacification via charity or mantra is preferred."
                ),
            }
        else:
            extra = " Extra caution traditionally advised for Blue sapphire." if planet == "Saturn" else ""
            gem_guidance = {
                "recommended": True,
                "traditional_gem": cat["gem"],
                "substitutes": cat["sub"],
                "caution": (
                    "Optional and costly; consult a qualified, independent practitioner before wearing."
                    + extra
                ),
            }

        cards.append({
            "planet": planet,
            "reasons": reasons,
            "weekday": cat["day"],
            "mantra_beeja": cat["beeja"],
            "mantra_note": "Common modern/traditional beeja form ([VERIFY]); BPHS ch. 84 prescribes Vedic Graha Shanti mantras.",
            "charity_traditional": cat["charity"],
            "charity_secular_alternative": "Practical community charity (food, education, or support for those in need).",
            "gemstone": gem_guidance,
            "disclaimer": STANDARD_DISCLAIMER,
        })

    return {
        "enabled": True,
        "ethics_note": REMEDIES_ETHICS_NOTE,
        "disclaimer": STANDARD_DISCLAIMER,
        "cards": cards,
        "citations": ["BPHS ch. 84 (Graha Shanti)", "Phaladeepika 2.29", "Brihat Samhita ch. 80-83"],
    }
