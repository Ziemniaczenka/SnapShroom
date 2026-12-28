"""Release 1.0's geometry, frozen: M and L medium print as they did on plates 12 and 13.

The test compares the volume, area and bounding box of the pin, the negative and the socket of M and L, at every 5°
and with some overrides, with the values stored in frozen_1_0.json. A clean-up of the code must give the same.
A change that is meant to change what prints is a new version: store a new file, never overwrite this one.

    python tests/test_frozen.py       writes frozen_1_0.json if it isn't there yet

About 1 minute.
"""

import json
from dataclasses import asdict
from pathlib import Path

import pytest
from build123d import Part

from snapshroom import SIZES, SnapPin, SnapSocket, SnapSocketNegative

FROZEN = Path(__file__).with_name("frozen_1_0.json")
SIZES_1_0 = ("M", "L")
BETAS = range(-90, 91, 5)
# values a user might change, and the experimental options, at a few angles: the clean-up mustn't change these either
OVERRIDES = [
    ("M", 0, dict(neck_d=3.2)),
    ("M", 45, dict(arm_t=1.0, preload=0.2)),
    ("M", -90, dict(gap_side=0.5, gap_top=0.5)),
    ("M", 90, dict(post=0.8)),
    ("M", 0, dict(post=0.4)),
    ("L", 30, dict(release_angle=45, groove_r=0.7)),
    ("L", -45, dict(shaft_l=6.0)),
    ("L", 90, dict(shaft_l=6.0, shaft_gap=0.1)),
    ("L", 0, dict(arm_h=3.8, arm_t=1.0)),
    ("L", -60, dict(overhang=40, lead_in=1.0)),
]


def _measure(shape: Part) -> dict:
    box = shape.bounding_box()
    return dict(volume=shape.volume, area=shape.area, min=tuple(box.min), max=tuple(box.max))


def _cases() -> dict[str, tuple]:
    """name -> (size, beta, overrides). The pin doesn't depend on beta: once per size and override set."""
    cases = {f"{size} {beta}": (size, beta, {}) for size in SIZES_1_0 for beta in BETAS}
    cases |= {f"{size} {beta} {overrides}": (size, beta, overrides) for size, beta, overrides in OVERRIDES}
    return cases


def measure(size: str, beta: float, overrides: dict) -> dict:
    return dict(
        pin=_measure(SnapPin(size, **overrides)),
        negative=_measure(SnapSocketNegative(size, beta, **overrides)),
        socket=_measure(SnapSocket(size, beta, **overrides)),
    )


def _stored() -> dict:
    if not FROZEN.exists():
        pytest.fail(f"{FROZEN.name} is missing: python tests/test_frozen.py writes it")
    return json.loads(FROZEN.read_text(encoding="utf-8"))


ADDED = ("bridge_l", "stand")  # parameters newer than 1.0: 0 = as in 1.0


@pytest.mark.parametrize("size", SIZES_1_0)
def test_the_table_is_frozen(size):
    """M's and L's rows, every value. Options added after 1.0 are off."""
    stored, now = _stored()["table"][size], asdict(SIZES[size])
    assert {name: now[name] for name in stored} == pytest.approx(stored, rel=1e-12)
    assert {name for name in now if name not in stored} == set(ADDED) and all(now[name] == 0 for name in ADDED)


@pytest.mark.parametrize("name", list(_cases()))
def test_the_geometry_is_frozen(name):
    stored = _stored()["bodies"][name]
    got = measure(*_cases()[name])
    for body in ("pin", "negative", "socket"):
        for key in ("volume", "area"):
            assert got[body][key] == pytest.approx(stored[body][key], rel=1e-7), f"{name}: {body} {key}"
        for key in ("min", "max"):
            assert got[body][key] == pytest.approx(stored[body][key], abs=1e-6), f"{name}: {body} {key}"


# %% Write the frozen values: only once, for release 1.0
if __name__ == "__main__":
    if FROZEN.exists():
        print(f"{FROZEN} exists: not overwritten")
    else:
        data = dict(
            note="SnapShroom 1.0 (named snapfit until Dec 16, 2026): M and L medium as printed on plates 12 and 13 (Dec 15, 2026). Never overwrite.",
            table={size: asdict(SIZES[size]) for size in SIZES_1_0},
            bodies={name: measure(*case) for name, case in _cases().items()},
        )
        FROZEN.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {FROZEN}: {len(data['bodies'])} cases")

# %%
