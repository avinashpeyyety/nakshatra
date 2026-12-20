"""M0 Baseline: synthetic fixtures & Python (pyswisseph) vs JS (docs/jyotish-engine.js) parity."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
import swisseph as swe

from agent.calculator import birth_to_jd, get_navamsa_sign, get_sidereal_positions
from tests.fixtures_synthetic import SYNTHETIC_CHARTS

ROOT = Path(__file__).resolve().parents[1]
JS_ENGINE = ROOT / "docs" / "jyotish-engine.js"
MAC_JSC = Path("/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc")


def run_js_engine(snippet: str) -> dict:
    """Execute a JS snippet against docs/jyotish-engine.js using jsc, deno, or node."""
    if MAC_JSC.exists():
        cmd = [str(MAC_JSC), "-e", f'load("{JS_ENGINE}");\n{snippet}']
    elif shutil.which("deno"):
        code = f'eval(Deno.readTextFileSync("{JS_ENGINE}"));\nconst print = console.log;\n{snippet}'
        cmd = ["deno", "eval", code]
    elif shutil.which("node"):
        code = (
            f'const fs = require("fs"); eval(fs.readFileSync("{JS_ENGINE}", "utf8"));\n'
            f'const print = console.log;\n{snippet}'
        )
        cmd = ["node", "-e", code]
    else:
        pytest.skip("No JS runtime (jsc/deno/node) available for Python-vs-JS parity test")
    out = subprocess.check_output(cmd, text=True, cwd=str(ROOT))
    return json.loads(out.strip())


def _ang_diff(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


@pytest.mark.parametrize("key", ["j2000_delhi", "solstice_london", "equator_singapore"])
def test_python_vs_js_sidereal_parity(key: str):
    fx = SYNTHETIC_CHARTS[key]
    jd, _ = birth_to_jd(fx["date"], fx["time"], fx["lat"], fx["lon"], fx["tz"])
    py_pos, _, _, py_ay = get_sidereal_positions(
        jd, fx["lat"], fx["lon"], ayanamsa_mode=swe.SIDM_LAHIRI
    )

    js = run_js_engine(
        f"""
        const snap = JyotishEngine.computeSiderealSnapshot({jd}, "lahiri", {fx['lat']}, {fx['lon']});
        const d9 = {{}};
        for (const k of Object.keys(snap.positions)) {{
          d9[k] = JyotishEngine.computeVargaSign(snap.positions[k], 9);
        }}
        print(JSON.stringify({{ ayanamsa: snap.ayanamsa, positions: snap.positions, d9 }}));
        """
    )

    # Ayanamsa parity (< 0.05 deg)
    assert abs(py_ay - js["ayanamsa"]) < 0.05

    # Mean nodes & Lagna parity (< 0.05 deg)
    assert _ang_diff(py_pos["Rahu"], js["positions"]["Rahu"]) < 0.05
    assert _ang_diff(py_pos["Ketu"], js["positions"]["Ketu"]) < 0.05
    assert _ang_diff(py_pos["Lagna"], js["positions"]["Lagna"]) < 0.05
    assert abs(_ang_diff(py_pos["Rahu"], py_pos["Ketu"]) - 180.0) < 1e-6

    # Classical 7 planets parity: JS analytic ephemeris vs Swiss Ephemeris (< 0.5 deg)
    for body in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        diff = _ang_diff(py_pos[body], js["positions"][body])
        assert diff < 0.5, f"{key} {body}: Py={py_pos[body]:.4f}, JS={js['positions'][body]:.4f}, diff={diff:.4f}"

    # D9 varga formula parity on identical input degree
    for body in ("Sun", "Moon", "Lagna"):
        assert get_navamsa_sign(js["positions"][body]) == js["d9"][body]
