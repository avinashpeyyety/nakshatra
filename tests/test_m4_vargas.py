"""M4 Vargas: 16 BPHS Shodashavarga labels, Vimshopaka weights=20, Vargottama, boundary tests."""
from __future__ import annotations

import pytest

from agent.calculator import calculate_chart
from agent.vargas import (
    SHODASHAVARGA_META,
    SHODASHAVARGA_ORDER,
    VIMSHOPAKA_WEIGHTS,
    varga_sign,
)
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_shodashavarga_exact_16_and_excludes_non_bphs():
    assert len(SHODASHAVARGA_ORDER) == 16
    assert set(SHODASHAVARGA_ORDER) == set(SHODASHAVARGA_META.keys())
    for excluded in ("D5", "D6", "D8", "D11"):
        assert excluded not in SHODASHAVARGA_META
    assert SHODASHAVARGA_META["D60"]["time_sensitive"] is True
    assert SHODASHAVARGA_META["D9"]["name"] == "Navamsa"


def test_varga_boundary_precision():
    # D9: 0°00' Aries -> Aries(0), 3°20' Aries -> Taurus(1), 359.9° -> Pisces(11)
    assert varga_sign("D9", 0.0) == 0
    assert varga_sign("D9", 3.3333334) == 1
    assert varga_sign("D9", 359.9) == 11

    # D10: 3° divisions, odd starts same sign, even starts 9th from sign
    assert varga_sign("D10", 0.0) == 0
    assert varga_sign("D10", 3.0) == 1
    assert varga_sign("D10", 30.0) == 9  # Taurus(1) even -> 9th from Taurus = Capricorn(9)

    # D12: 2.5° divisions from same sign
    assert varga_sign("D12", 0.0) == 0
    assert varga_sign("D12", 2.5) == 1
    assert varga_sign("D12", 29.9) == 11

    # D30: odd (5,5,8,7,5) -> Aries(0), Aqu(10), Sag(8), Gem(2), Lib(6)
    assert varga_sign("D30", 4.9) == 0
    assert varga_sign("D30", 5.0) == 10
    assert varga_sign("D30", 10.0) == 8
    assert varga_sign("D30", 18.0) == 2
    assert varga_sign("D30", 25.0) == 6
    # D30: even (5,7,8,5,5) -> Tau(1), Vir(5), Pis(11), Cap(9), Sco(7)
    assert varga_sign("D30", 34.9) == 1
    assert varga_sign("D30", 35.0) == 5
    assert varga_sign("D30", 42.0) == 11
    assert varga_sign("D30", 50.0) == 9
    assert varga_sign("D30", 55.0) == 7

    # D60: 0.5° divisions from same sign
    assert varga_sign("D60", 0.0) == 0
    assert varga_sign("D60", 0.5) == 1
    assert varga_sign("D60", 30.0) == 1


def test_vimshopaka_weights_sum_to_20_and_chart_integration():
    for scheme, weights in VIMSHOPAKA_WEIGHTS.items():
        assert sum(weights.values()) == pytest.approx(20.0), f"{scheme} sum != 20"

    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"])
    assert len(chart["vargas"]) == 16
    assert isinstance(chart["vargottama"], list)
    for planet in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        for scheme in ("shadvarga", "saptavarga", "dashavarga", "shodashavarga"):
            sc = chart["vimshopaka"][planet][scheme]["score"]
            assert 0.0 <= sc <= 20.0
