"""The releases' geometry, frozen: M and L medium print as they did on their test plates.

    frozen_1_0.json   M and L, both with the bridge to the wall (plates 12 and 13). M's is now post=0
    frozen_1_1.json   M on the post (plate 19). L is 1.0's, so only its row is stored again

The test compares the volume, area and bounding box of the pin, the negative and the socket, at every 5° and with some
overrides, with the stored values. A clean-up of the code must give the same. A change that is meant to change what
prints is a new version: store a new file, never overwrite an old one.

    python tests/test_frozen.py       writes the files that aren't there yet

About 1 minute.
"""

import json
from dataclasses import asdict, replace
from pathlib import Path

import pytest
from build123d import Part

from snapshroom import SIZES, SnapPin, SnapSocket, SnapSocketNegative

RELEASED = ("M", "L")
FROZEN = {release: Path(__file__).with_name(f"frozen_{release.replace('.', '_')}.json") for release in ("1.0", "1.1")}
NOTES = {
    "1.0": "SnapShroom 1.0 (named snapfit until Dec 16, 2026): M and L medium as printed on plates 12 and 13 (Dec 15, 2026). Never overwrite.",
    "1.1": "SnapShroom 1.1: M medium with post 0.4, as printed on plate 19 (Dec 29, 2026). L is 1.0's: only its row. Never overwrite.",
}
BACK = {"1.0": {"M": dict(post=0.0)}, "1.1": {}}  # today's rows with these values are that release's
ADDED = {"1.0": {"bridge_l", "stand"}, "1.1": set()}  # parameters newer than the release: 0 = as in it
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


def _cases(release: str) -> dict[str, tuple]:
    """name -> (size, beta, overrides). 1.1: only M, and not the overrides with a post, which are 1.0's too."""
    sizes, overrides = RELEASED, OVERRIDES
    if release == "1.1":
        sizes, overrides = ("M",), [one for one in OVERRIDES if one[0] == "M" and "post" not in one[2]]
    cases = {f"{size} {beta}": (size, beta, {}) for size in sizes for beta in BETAS}
    cases |= {f"{size} {beta} {values}": (size, beta, values) for size, beta, values in overrides}
    return {name: (size, beta, BACK[release].get(size, {}) | values) for name, (size, beta, values) in cases.items()}


def measure(size: str, beta: float, overrides: dict) -> dict:
    return dict(
        pin=_measure(SnapPin(size, **overrides)),
        negative=_measure(SnapSocketNegative(size, beta, **overrides)),
        socket=_measure(SnapSocket(size, beta, **overrides)),
    )


def _table(release: str) -> dict:
    return {size: asdict(replace(SIZES[size], **BACK[release].get(size, {}))) for size in RELEASED}


def _stored(release: str) -> dict:
    if not FROZEN[release].exists():
        pytest.fail(f"{FROZEN[release].name} is missing: python tests/test_frozen.py writes it")
    return json.loads(FROZEN[release].read_text(encoding="utf-8"))


@pytest.mark.parametrize("size", RELEASED)
@pytest.mark.parametrize("release", FROZEN)
def test_the_table_is_frozen(release, size):
    """M's and L's rows, every value. Options added after the release are off."""
    stored, now = _stored(release)["table"][size], _table(release)[size]
    assert {name: now[name] for name in stored} == pytest.approx(stored, rel=1e-12)
    assert set(now) - set(stored) == ADDED[release] and all(now[name] == 0 for name in ADDED[release])


@pytest.mark.parametrize("release, name", [(release, name) for release in FROZEN for name in _cases(release)])
def test_the_geometry_is_frozen(release, name):
    stored = _stored(release)["bodies"][name]
    got = measure(*_cases(release)[name])
    for body in ("pin", "negative", "socket"):
        for key in ("volume", "area"):
            assert got[body][key] == pytest.approx(stored[body][key], rel=1e-7), f"{name}: {body} {key}"
        for key in ("min", "max"):
            assert got[body][key] == pytest.approx(stored[body][key], abs=1e-6), f"{name}: {body} {key}"


# %% Write the frozen values
# Write the frozen values: only once per release
if __name__ == "__main__":
    for release, file in FROZEN.items():
        if file.exists():
            print(f"{file} exists: not overwritten")
            continue
        data = dict(note=NOTES[release], table=_table(release), bodies={name: measure(*case) for name, case in _cases(release).items()})
        file.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {file}: {len(data['bodies'])} cases")

# %%
