"""Configurable Jyotisha toolkit settings & conventions (Appendix A of toolkit spec)."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

STANDARD_DISCLAIMER = (
    "This is an interpretive tradition. Nothing produced by this toolkit is medical, "
    "legal, psychological or financial advice, and no output should be presented as a "
    "certain prediction."
)

DEFAULT_COMBUSTION_ORBS: dict[str, dict[str, float]] = {
    "Moon": {"direct": 12.0, "retro": 12.0},
    "Mars": {"direct": 17.0, "retro": 17.0},
    "Mercury": {"direct": 14.0, "retro": 12.0},
    "Jupiter": {"direct": 11.0, "retro": 11.0},
    "Venus": {"direct": 10.0, "retro": 8.0},
    "Saturn": {"direct": 15.0, "retro": 15.0},
}

# Classical BPHS 27.32-33 minima in rupas (390, 360, 300, 420, 390, 330, 300 virupas)
DEFAULT_SHADBALA_MINIMA_RUPAS: dict[str, float] = {
    "Sun": 6.5,
    "Moon": 6.0,
    "Mars": 5.0,
    "Mercury": 7.0,
    "Jupiter": 6.5,
    "Venus": 5.5,
    "Saturn": 5.0,
}

DEFAULT_ASHTAKAVARGA_THRESHOLDS: dict[str, int] = {
    "sarva_good": 28,
    "eleventh_min": 30,
    "vittya_min": 164,   # non-classical/software convention; neutral avg 140
    "teertha_max": 76,   # non-classical/software convention; neutral avg 84
}


@dataclass
class ToolkitSettings:
    """Authoritative settings stamped on every chart & reading output."""

    ayanamsa: str = "lahiri"               # "lahiri" (default) | "raman" | "krishnamurti" | "tropical"
    node_type: str = "mean"                # "mean" (default) | "true"
    house_system: str = "whole_sign"       # "whole_sign" (default) | "sripati" | "equal_bhava" | "placidus"
    year_length_days: float = 365.25       # 365.25 | 365.2425 | 360.0
    karaka_scheme: int = 7                 # 7 (default) | 8
    combustion_orbs: dict[str, dict[str, float]] = field(
        default_factory=lambda: {k: dict(v) for k, v in DEFAULT_COMBUSTION_ORBS.items()}
    )
    war_winner_rule: str = "latitude"      # "latitude" (Surya Siddhanta 7.21) | "longitude"
    ashtakavarga_thresholds: dict[str, int] = field(
        default_factory=lambda: dict(DEFAULT_ASHTAKAVARGA_THRESHOLDS)
    )
    shadbala_minima_rupas: dict[str, float] = field(
        default_factory=lambda: dict(DEFAULT_SHADBALA_MINIMA_RUPAS)
    )
    saptavargaja_scheme: str = "bphs"      # "bphs" (45/30/20/15/10/4/2) | "halving"
    dasha_depth: int = 3                   # 3 (Maha/Antar/Pratyantar) | 4 (Sookshma) | 5 (Prana)
    include_remedies: bool = False         # Optional, OFF by default
    ephemeris: str = "Swiss Ephemeris (pyswisseph)"

    def __post_init__(self) -> None:
        self.ayanamsa = (self.ayanamsa or "lahiri").lower().strip()
        self.node_type = "true" if str(self.node_type).lower().strip() == "true" else "mean"
        hs = (self.house_system or "whole_sign").lower().strip()
        if hs not in ("whole_sign", "sripati", "equal_bhava", "placidus"):
            hs = "whole_sign"
        self.house_system = hs
        self.year_length_days = float(self.year_length_days or 365.25)
        self.karaka_scheme = 8 if int(self.karaka_scheme) == 8 else 7
        self.war_winner_rule = (
            "longitude" if str(self.war_winner_rule).lower().strip() == "longitude" else "latitude"
        )
        self.saptavargaja_scheme = (
            "halving" if str(self.saptavargaja_scheme).lower().strip() == "halving" else "bphs"
        )
        self.dasha_depth = max(1, min(5, int(self.dasha_depth)))
        self.include_remedies = bool(self.include_remedies)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def conventions_dict(self) -> dict[str, Any]:
        return {
            "zodiac": "tropical" if self.ayanamsa in ("tropical", "none", "sayana") else "sidereal",
            "ayanamsa": self.ayanamsa,
            "house_system": self.house_system,
            "node_type": self.node_type,
            "year_length_days": self.year_length_days,
            "karaka_scheme": self.karaka_scheme,
            "aspects": "Parashari graha drishti",
            "ephemeris": self.ephemeris,
        }

    def verify_flags(self) -> list[str]:
        """Visible list of [VERIFY] and configurable conventions active for this run."""
        flags = [
            f"ayanamsa={self.ayanamsa}",
            f"node_type={self.node_type}",
            f"house_system={self.house_system}",
            f"dasha_year_length_days={self.year_length_days}",
            f"karaka_scheme={self.karaka_scheme}",
            f"saptavargaja_scheme={self.saptavargaja_scheme}",
            f"war_winner_rule={self.war_winner_rule}",
            "ashtakavarga_vittya_teertha_thresholds=modern_configurable",
            "bav_tables=BPHS_ch66_[VERIFY_recension]",
            "moon_combustion_12deg_and_war_1deg=[VERIFY_chapter]",
            "drik_bala_piecewise_and_abda_masa_lords=[VERIFY]",
        ]
        if self.include_remedies:
            flags.append("remedies=optional_enabled_non_medical_ethics")
        return flags

    @classmethod
    def from_kwargs(cls, settings: ToolkitSettings | dict[str, Any] | None = None, **overrides: Any) -> ToolkitSettings:
        if isinstance(settings, cls):
            data = settings.to_dict()
        elif isinstance(settings, dict):
            data = dict(settings)
        else:
            data = {}
        for k, v in overrides.items():
            if v is not None and k in cls.__dataclass_fields__:
                data[k] = v
        return cls(**data)
