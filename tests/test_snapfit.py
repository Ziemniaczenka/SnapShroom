"""pytest               about 4 minutes
pytest -m slow       every size in steps of 15°, and 60 random parameter sets: about 8 minutes
"""

import random
from dataclasses import fields, replace
from math import cos, radians, sin
from types import SimpleNamespace

import pytest
import snapfit as sf
import test_bodies as bodies
from build123d import *
from checks import check, estimate, flat_ceilings, hanging_edges, hanging_loop, islands, random_params
from snapfit import SIZES, SnapDoublePin, SnapPin, SnapSocket, SnapSocketNegative, mate_location, snapfit

M = SIZES["M"]
PARAMS = {f.name for f in fields(sf.SnapParams)}


def clear():
    for cached in (sf._room, sf._negative, sf._block, sf._first_touch):
        cached.cache_clear()


@pytest.fixture(autouse=True)
def empty_cache():
    """Some tests break the model on purpose: no other test may get their shapes."""
    yield
    clear()


# --- the joint
@pytest.mark.parametrize("beta", (-90, -45, 0, 45, 90))
@pytest.mark.parametrize("size", SIZES)
def test_sizes(size, beta):
    assert check(SIZES[size], beta) == []


@pytest.mark.slow
@pytest.mark.parametrize("beta", range(-90, 91, 15))
@pytest.mark.parametrize("size", SIZES)
def test_every_beta(size, beta):
    assert check(SIZES[size], beta) == []


_rng = random.Random(1)  # the same "random" cases every time
RANDOM = [(random_params(_rng), _rng.choice([-90, 0, 90, round(_rng.uniform(-90, 90), 1)])) for _ in range(60)]


@pytest.mark.slow
@pytest.mark.parametrize("case", range(len(RANDOM)))
def test_random_parameters(case):
    assert check(*RANDOM[case]) == []


def test_preload():
    """The arm's bend in the closed joint comes out of the profiles, not out of the parameter."""
    for p in SIZES.values():
        assert estimate(p)["rest bend mm"] == pytest.approx(p.preload, abs=0.02)


@pytest.mark.parametrize("beta, values", [(0, dict(beam=0)), (-30, {}), (30, {}), (60, {}), (90, {}), (-90, {}), (90, dict(rib=0))])
def test_beam_and_rib(beta, values):
    """Both are only there at some angles: the sizes' own tests don't see every case."""
    p = replace(M, **values)
    assert check(p, beta) == []
    assert bool(sf._arm_parts(p, beta).rib) == (p.rib > 0 and abs(beta) >= 60)


@pytest.mark.parametrize("size, values", [("M", {}), ("L", dict(shaft_l=6.0))])  # and a double dowel
@pytest.mark.parametrize("flat, bottom_axis, area", [(True, Axis.Y, 8), (False, Axis.Z, 2)])
def test_double_pin(size, values, flat, bottom_axis, area):
    """It sits in both sockets like a normal pin does, and the teeth don't notice its flat side."""
    p = replace(SIZES[size], **values)
    pin, socket = SnapDoublePin(p, flat=flat), SnapSocket(p, 0)
    normal = (SnapPin(p) & socket).volume
    for side in (socket, mirror(socket, Plane.XY)):
        assert (pin & side).volume == pytest.approx(normal, rel=1e-3)
    assert pin.is_valid and len(pin.solids()) == 1
    bottom = pin.faces().group_by(bottom_axis)[0]  # lying on its flat side (a dowel: shaft and heads), or standing on a tip
    assert all(face.geom_type == GeomType.PLANE for face in bottom) and sum(face.area for face in bottom) > area


@pytest.mark.parametrize("beta", (-90, -45, 0, 45, 90))
def test_dowel(beta):
    """The snap is the same as without the shaft, only deeper. The bore holds the shaft all around: it touches the
    bore when moved 1.25 shaft_gap in any direction (a roof gives 1.15 upwards), and not when moved 0.9."""
    p = replace(SIZES["L"], shaft_l=6.0)
    assert check(p, beta) == []
    snap, dowel = SnapSocketNegative("L", beta), SnapSocketNegative(p, beta)
    assert (dowel & Pos(0, 0, 6) * snap).volume == pytest.approx(snap.volume, rel=1e-4)
    socket = SnapSocket(p, beta)
    shaft = Pos(0, 0, 1) * Cylinder(p.shaft_r, 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for turn in range(0, 360, 45):
        way = Vector(cos(radians(turn)), sin(radians(turn)), 0) * p.shaft_gap
        assert (Pos(way * 0.9) * shaft & socket).volume < 1e-7
        assert (Pos(way * 1.25) * shaft & socket).volume > 1e-5


def test_first_touch_max_warns():
    with pytest.warns(UserWarning, match="first_touch_max"):
        SnapSocketNegative("M", 90, to_neck=1.4)


@pytest.mark.parametrize("beta", (-5, 0, 5))
@pytest.mark.parametrize("size", ("S", "M"))
def test_hole_is_closed_in_steps(size, beta):
    assert hanging_loop(SIZES[size], beta) < 0.45


def test_pin_does_not_depend_on_the_arms():
    assert SnapPin("M").volume == pytest.approx(SnapPin("M", arm_l=3, arm_t=1.2, preload=0, travel=0.2).volume, rel=1e-9)


@pytest.mark.parametrize("size", SIZES)
def test_travel(size):
    """At 0 the arm travels `travel` from the closed joint until the head passes, at ±90 the whole groove, between a
    mix. The tooth only sits higher on the slope under the head: it still rests there with the arm bent by preload."""
    p = SIZES[size]
    whole = replace(p, travel=0.0).click
    for beta, travel in ((0, p.travel), (45, (p.travel + whole) / 2), (-45, (p.travel + whole) / 2), (90, whole), (-90, whole)):
        e = estimate(p, beta)
        assert p.at(beta).click == pytest.approx(travel)
        assert e["max bend mm"] == pytest.approx(travel + p.preload, abs=0.01)
        assert e["rest bend mm"] == pytest.approx(p.preload, abs=0.02)
        assert p.at(beta).at(beta) == p.at(beta)
    assert replace(p, travel=0.0).at(0) == replace(p, travel=0.0)


@pytest.mark.parametrize(
    "make, message",
    [
        (lambda: SnapPin("M", neck_d=4), "bites only"),
        (lambda: SnapSocket("M", 100), "between -90"),
        (lambda: SnapSocket("M", 90, gap_front=1.2), "doesn't fit behind the front wall"),
        (lambda: SnapSocket("M", 90, neck_d=3.1, groove_r=0.55, to_neck=1.0, tip_l=1.6, arm_l90=2.5, first_touch=0.45), "first touches the tooth only 0.26"),  # plate 6's block 22 at 90
        (lambda: SnapSocket("M", 90, to_neck=0.9), "first touches the tooth only 0.20"),
        (lambda: SnapPin("L", shaft_l=0.5), "shaft_l"),
        (lambda: SnapSocket("M", 0, arm_h=3.4), "too high"),
        (lambda: SnapPin("M", tip_l=0.5), "tip_l"),
        (lambda: SnapPin("M", gap_side=0.4), "so far the arm bends"),
        (lambda: SnapPin("M", rib=0.1), "rib"),
        (lambda: SnapPin("M", travel=0.5), "travel 0.5 must be 0"),
        (lambda: SnapPin("M", travel90=0.1), "travel90 0.1 must be 0"),
    ],
)
def test_errors_say_what_is_wrong(make, message):
    with pytest.raises(ValueError, match=message):
        make()


# --- would the checks notice? Each test breaks the model in one way
def test_notices_a_missing_roof(monkeypatch):
    monkeypatch.setattr(sf, "_roof_angle", lambda *a: 0.0)
    clear()
    assert any("overhang" in problem for problem in check(SIZES["L"], 0))  # in S and M, the straight steps close the hole


def test_notices_a_short_hole(monkeypatch):
    original = sf._pocket_profile
    monkeypatch.setattr(sf, "_pocket_profile", lambda p, beta: original(replace(p, tip_gap=-0.02), beta))
    assert any(problem.startswith("pin: only") for problem in check(M, 90))


def test_notices_a_stuck_arm(monkeypatch):
    original = sf._arm_parts

    def with_a_post(p, beta):
        parts = original(p, beta)
        parts.arm += sf._room(p, beta).plane * sf._box((2.2, 2.4), (0, 0.2), (-3, 3))
        return parts

    monkeypatch.setattr(sf, "_arm_parts", with_a_post)
    assert any(problem.startswith("arm: only") for problem in check(M, 45))


def test_notices_a_round_ceiling(monkeypatch):
    """The first test print: the ceiling's first layer ended in curves over the arms, and sagged onto them."""
    original = sf._room

    def without_steps(p, beta):
        m = SimpleNamespace(**vars(original(p, beta)))
        m.edge, m.edges = m.slot_in, [m.slot_in]
        return m

    assert len(hanging_edges(M, 90)) == 2
    monkeypatch.setattr(sf, "_room", without_steps)
    sf._negative.cache_clear()
    assert any(problem.startswith("ceiling") for problem in check(M, 90))


def test_notices_a_short_bridge(monkeypatch):
    """The second test print: near -45 the bridge didn't reach all the way, and the arm's first layer stopped in mid-air."""
    original = sf._arm_parts

    def short(p, beta):
        parts = original(p, beta)
        parts.bridge &= sf._room(p, beta).plane * sf._box((-9, 9), (-9, 0), (-9, 9))
        return parts

    monkeypatch.setattr(sf, "_arm_parts", short)
    for beta in (0, -45, 90):
        assert any("bridge" in problem for problem in check(M, beta))


def test_notices_a_socket_printed_the_wrong_way():
    area, _, _ = flat_ceilings(SnapSocket("M", 0), M, -90)
    assert area > 3.2


# --- placing it in a design
def test_mate_location():
    rng = random.Random(3)
    direction = lambda: Vector(*(rng.gauss(0, 1) for _ in range(3))).normalized()
    for i in range(300):
        insert, up, arm = direction(), direction(), None
        if i % 10 == 0:  # exactly ±90
            up, arm = (insert if i % 20 else -insert), direction()
        place, beta = mate_location((1, 2, 3), insert, up, arm)
        plane, b = Plane(place), radians(beta)
        assert (plane.origin - Vector(1, 2, 3)).length < 1e-6
        assert (plane.z_dir - insert).length < 1e-6
        assert (plane.y_dir * cos(b) - plane.z_dir * sin(b) - up).length < 1e-6  # print-up, as snapfit.py defines it
        if arm:
            assert (plane.y_dir * sin(b) + plane.z_dir * cos(b)).dot(arm) > 0  # the roots point where they should


def test_in_a_design():
    case, lid = Pos(0, 0, 5) * Box(30, 20, 10), Pos(0, 0, 11.5) * Box(30, 20, 3)
    place, beta = mate_location((0, 0, 10), insert=(0, 0, -1))
    assert beta == 90
    assert not (place * SnapSocket("M", beta).block() - case)  # enough material around the socket
    case -= place * SnapSocketNegative("M", beta)
    lid += place * SnapPin("M")
    assert len(case.solids()) == len(lid.solids()) == 1 and case.is_valid and lid.is_valid
    assert 0 < (case & lid).volume < 0.6  # only the teeth touch the pin


def test_joint_and_builder_mode():
    joint = snapfit("M", 45)
    together = (joint.socket & joint.pin).volume  # assembled as they come
    socket = Pos(5, 6, 7) * Rot(20, 30, 40) * joint.socket
    socket.joints["mate"].connect_to(joint.pin.joints["mate"])  # moves the pin
    assert (socket & joint.pin).volume == pytest.approx(together, rel=1e-3)
    with BuildPart() as block:
        Box(20, 20, 10, align=(Align.CENTER, Align.CENTER, Align.MAX))
        with Locations(Location((0, 0, 0), (180, 0, 0))):
            SnapSocketNegative("M", 90)
    assert 4000 - block.part.volume == pytest.approx(SnapSocketNegative("M", 90, mode=Mode.PRIVATE).volume, rel=1e-3)


# --- the printed test bodies
@pytest.mark.parametrize("version, size, beta, overrides", bodies.TESTS)
def test_test_bodies(version, size, beta, overrides):
    if overrides.get("old") and not bodies.OLD.exists():
        pytest.skip("the old STEP files are not in git")
    values = {k: v for k, v in overrides.items() if k in PARAMS}
    if not overrides.get("old") and (values or beta is not None):  # a block of a table row: test_sizes checks those
        for one in bodies.BLOCK_BETAS if beta is None else (beta,):  # None: a block with all five
            assert check(replace(SIZES[size], **values), one) == []
    for body in bodies.test_pair(size, beta, version, **overrides):
        assert len(body.solids()) == 1 and body.is_valid
        # a pin printed tilted: the head's lower rim and the insides of the letters start in mid-air, small
        allowed = 0.5 if 0 < getattr(body, "tilt", 0) < 90 else 0.0
        for layer, first in ((0.2, None), (0.16, 0.2)):
            assert all(area <= allowed for _, area in islands(body, layer, first=first))


def test_notices_a_missing_bridge(monkeypatch):
    """Without its bridge, the arm's free end starts in mid-air. (At 90 the whole arm still hangs on its root,
    so the root is cut here as well.)"""
    original = sf._arm_parts

    def without_bridge(p, beta):
        parts = original(p, beta)
        parts.bridge = Pos(0, 0, 99) * Box(1, 1, 1)
        parts.arm -= sf._room(p, beta).plane * sf._box((-9, 9), (p.arm_length(beta) - 0.4, p.arm_length(beta) - 0.1), (-9, 0.3))
        return parts

    monkeypatch.setattr(sf, "_arm_parts", without_bridge)
    assert islands(bodies.test_pair("M", 90, "A")[0], 0.2) != []
