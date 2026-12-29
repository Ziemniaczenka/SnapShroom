"""pytest               about 4 minutes
pytest -m slow       every size in steps of 15°, and 60 random parameter sets: about 8 minutes
"""

import random
from dataclasses import fields, replace
from math import cos, radians, sin
from types import SimpleNamespace

import pytest
import snapshroom as sf
import test_bodies as bodies
from build123d import *
from checks import check, estimate, flat_ceilings, hanging_edges, hanging_loop, islands, random_params
from snapshroom import SIDE_AIR, SIZES, SnapDoublePin, SnapPin, SnapSocket, SnapSocketNegative, mate_location, snapfit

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
    """Both are only there at some angles: the sizes' own tests don't see every case. The rib only with a bridge."""
    p = replace(M, post=0.0, **values)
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
    assert SnapPin("M").volume == pytest.approx(SnapPin("M", arm_l=3, arm_t=1.2, preload=0, preload90=0.4, post=0.8).volume, rel=1e-9)


@pytest.mark.parametrize("size", "ML")  # no strong S (plate 12)
def test_strong_has_the_same_pin(size):
    """Medium and strong (F) sockets take the same pins."""
    pin_fields = [f.name for f in fields(sf.SnapParams)][: [f.name for f in fields(sf.SnapParams)].index("shaft_l") + 1]
    assert all(getattr(SIZES[size], name) == getattr(SIZES[size + "F"], name) for name in pin_fields)
    assert SnapPin(size + "F").volume == pytest.approx(SnapPin(size).volume, rel=1e-9)


def test_who_has_a_post():
    """M since 1.1. The others keep the bridge to the wall, as printed."""
    assert {name: p.post for name, p in SIZES.items()} == {"S": 0, "M": 0.4, "L": 0, "MF": 0, "LF": 0}


@pytest.mark.parametrize("beta, post", [(0, 0.8), (90, 0.8), (90, 0.4), pytest.param(0, 0.4, marks=pytest.mark.slow)]
                         + [pytest.param(beta, post, marks=pytest.mark.slow) for beta in (-90, -45, 45) for post in (0.8, 0.4)])
def test_post(beta, post):
    """A post under the arm's end instead of the bridge to the wall (plate 12): the bridge ends on it, no rib."""
    p = replace(SIZES["M"], post=post)
    assert check(p, beta) == []
    side = sf._arm_parts(p, beta)
    assert side.rib is None and side.post.distance_to(side.bridge) < 1e-6


@pytest.mark.parametrize("beta, longer", [(90, 2.5), (45, 1.64)] + [pytest.param(beta, longer, marks=pytest.mark.slow) for beta, longer in ((75, 2.5), (60, 2.5), (-90, 2.5))])
def test_long_bridge(beta, longer):
    """A longer bridge from the arm's end to the wall (plate 18): only the slot gets longer, no deeper. At 45 the slanted
    front wall ends it: 1.64 along its underside, 1.44 along its top."""
    p = replace(SIZES["M"], post=0.0, bridge_l=2.5)
    assert check(p, beta) == []
    y0, y1 = sf._room(p, beta).y0, -p.tooth_w / 2
    assert y1 - y0 == pytest.approx(2.5)
    free = sf._arm_parts(p, beta).slot & sf._room(p, beta).plane * sf._box((2.4, 2.5), (-99, y1), (-p.arm_height(beta) / 2, -p.arm_height(beta) / 2 + 0.2))
    length = (sf._room(p, beta).plane.location.inverse() * free).bounding_box()
    assert y1 - length.min.Y == pytest.approx(longer, abs=0.01)
    released, now = (SnapSocketNegative("M", beta, post=0.0, bridge_l=length).bounding_box() for length in (0, 2.5))
    assert now.size.Z == pytest.approx(released.size.Z, abs=1e-6) and now.size.X == pytest.approx(released.size.X, abs=1e-6)


@pytest.mark.parametrize("beta", [90, 45] + [pytest.param(beta, marks=pytest.mark.slow) for beta in (60, 0, -45, -90)])
def test_stand(beta):
    """A stand under the arm's end, one layer of air between, instead of the bridge to the wall (plate 18)."""
    p = replace(SIZES["M"], post=0.0, stand=0.2)
    assert check(p, beta) == []
    side = sf._arm_parts(p, beta)
    assert side.post is None and side.rib.distance_to(side.bridge) == pytest.approx(0.2, abs=1e-6)


@pytest.mark.parametrize("size", SIZES)
def test_preload_by_angle(size):
    """preload at 0, preload90 at ±90, a mix between. The slot widens only where the arm bends further."""
    p = SIZES[size]
    for beta in (0, 30, 45, -45, 60, 90, -90):
        mix = p.preload * cos(radians(beta)) ** 2 + p.preload90 * sin(radians(beta)) ** 2
        q, e = p.at(beta), estimate(p, beta)
        assert q.preload == pytest.approx(mix)
        assert q.gap_side == pytest.approx(max(p.gap_side, p.click + mix + SIDE_AIR))
        assert e["rest bend mm"] == pytest.approx(mix, abs=0.02)
        assert e["max bend mm"] == pytest.approx(p.click + mix, abs=0.01)
        assert q.at(beta) == q
    assert replace(p, preload=0.2, preload90=0.2, gap_side=0.6).at(0) == replace(p, preload=0.2, preload90=0.2, gap_side=0.6)


@pytest.mark.parametrize("size", SIZES)
def test_tooth_rests_on_the_steep_slope(size):
    """What sorted plates 9 and 10 at 0: the tooth rests on the steep slope under the head, and the pin's layer
    steps leave enough of the click. Higher up (plate 10: the arm travels 0.15 until the head passes) both got worse,
    and so did the pins."""
    p = SIZES[size]
    for beta in (0, 45, 90):
        e = estimate(p, beta)
        assert e["contact at rest deg"] > 55
        assert e["click left mm"] > 0.15
    e = estimate(replace(p, tooth_gap=p.tooth_gap + p.click - 0.15))
    assert e["contact at rest deg"] < 55
    assert e["click left mm"] < 0.15


@pytest.mark.parametrize(
    "make, message",
    [
        (lambda: SnapPin("M", neck_d=4), "bites only"),
        (lambda: SnapSocket("M", 100), "between -90"),
        (lambda: SnapSocket("M", 90, gap_front=1.2), "doesn't fit behind the front wall"),
        (lambda: SnapSocket("M", 90, neck_d=3.1, groove_r=0.55, to_neck=1.0, tip_l=1.6, arm_l90=2.5, preload90=0.2, first_touch=0.45), "first touches the tooth only 0.26"),  # plate 6's block 22 at 90
        (lambda: SnapSocket("M", 90, to_neck=0.9), "first touches the tooth only 0.18"),
        (lambda: SnapPin("L", shaft_l=0.5), "shaft_l"),
        (lambda: SnapSocket("M", 0, arm_h=3.4), "too high"),
        (lambda: SnapPin("M", tip_l=0.5), "tip_l"),
        (lambda: SnapPin("M", gap_side=0.3), "gap_side 0.3 must be at least 0.4"),
        (lambda: SnapPin("M", rib=0.1), "rib"),
        (lambda: SnapPin("M", preload90=-0.1), "must not be negative"),
        (lambda: SnapPin("M", post=0.2), "post 0.2 must be 0"),
        (lambda: SnapPin("M", stand=0.1), "stand 0.1 must be 0"),
        (lambda: SnapPin("L", stand=0.2, bridge_l=2.5), "only one of"),
        (lambda: SnapPin("M", stand=0.2), "set post=0"),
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
        assert (plane.y_dir * cos(b) - plane.z_dir * sin(b) - up).length < 1e-6  # print-up, as snapshroom.py defines it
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
    assert 0 < (case & lid).volume < 0.8  # only the teeth touch the pin (0.70 with M's preload 0.25 at 90)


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
@pytest.mark.parametrize("version, size, beta, overrides", bodies.TESTS + bodies.RELEASE)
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


def test_strip():
    """A strip's face is `raised` above a whole layer, and its pins are `off` further out than the sockets' middles."""
    strip, *plates = bodies.test_pair("M", 90, "74", strip=(0, 0.1), raised=0.05)
    assert strip.bounding_box().size.Z == pytest.approx(5.05, abs=1e-3) and len(plates) == 2
    for plate, off in zip(plates, (0, 0.1)):
        tips = [f.center().X for f in plate.faces() if f.normal_at().Z > 0.99 and f.center().Z > 5]
        assert max(tips) - min(tips) == pytest.approx(bodies.STRIP_PITCH + 2 * off, abs=1e-3)
    pin = SnapPin("M", mode=Mode.PRIVATE)
    pointed = bodies._pointed(pin, 1.2)  # only its tip is smaller: it fits every socket the pin fits
    assert pointed.is_valid and len(pointed.solids()) == 1 and 0 < pin.volume - pointed.volume < 0.1 * pin.volume
    assert pointed.bounding_box().size.Z == pytest.approx(pin.bounding_box().size.Z, abs=1e-3)
    with pytest.raises(ValueError, match="need a reach"):
        bodies.test_pair("M", 0, "74", strip=(0,))
    with pytest.raises(ValueError, match="2 more than the mating face"):
        bodies.test_pair("M", 0, "74", strip=(0,), reach=5)


@pytest.mark.parametrize("size, beta", [("M", beta) for beta in (90, 60, 45, 0, -45, -90)] + [("L", beta) for beta in (60, 45, -45)])
def test_strip_at_every_beta(size, beta):
    """One kind of pin plate fits the strips of every beta, either way round, and touches only the teeth. The strip's
    back is parallel to its openings, except at 60: there the plate stays clear of the table the strip stands on."""
    reach = {"M": bodies.REACH_M, "L": 8.0}[size]
    strip = bodies.SnapTestStrip(size, 2, "97", beta=beta, post=0.4, mode=Mode.PRIVATE)
    plate = bodies.SnapTestPins(size, version="97", reach=reach, post=0.4, mode=Mode.PRIVATE)
    first, second = (mate.position for mate in strip.mates)
    middle = Pos((first + second) / 2) * bodies.print_location(beta)
    strip = middle.inverse() * Part(strip.wrapped)  # in the joints' frame, between two of them
    p = replace(SIZES[size], post=0.4)
    teeth = (SnapPin(p, mode=Mode.PRIVATE) & SnapSocket(p, beta, mode=Mode.PRIVATE)).volume  # what they press on one pin
    for turn in (0, 180):
        inside = Rot(Z=turn) * Pos(0, 0, -bodies.WING_T) * Part(plate.wrapped) & strip
        assert len(inside.solids()) == 4 and inside.volume == pytest.approx(2 * teeth, rel=0.01)
    deepest = max(v.Z for v in strip.vertices())
    backs = [f for f in strip.faces().filter_by(GeomType.PLANE) if f.normal_at().Z > 0.9999 and f.center().Z > deepest - 1e-4]
    if beta == 60:
        assert not backs
        low = min((middle * Pos(0, y, 0)).position.Z for y in (-reach, reach))
        assert low > 1  # the strip stands on z = 0
    else:  # it reaches REST to both sides of the pins
        back = max(backs, key=lambda f: f.area).bounding_box()
        assert back.min.Y < 0.1 - bodies.REST and back.max.Y > bodies.REST - 0.1


def test_tool():
    """The two-ended tool: seated like a pin, end 1 bends each arm half as far as end 2, the released pin."""
    tool = bodies.SnapTestTool("M", mode=Mode.PRIVATE)
    strip = bodies.SnapTestStrip("M", 1, "85", mode=Mode.PRIVATE)
    seat, low = Pos(0, 0, strip.bounding_box().max.Z) * bodies.print_location(90), {}
    for end in "12":
        placed = seat * tool.joints[end].relative_location.inverse() * Part(tool.wrapped)
        low[end] = min(v.Z for v in placed.tessellate(0.01)[0])
        inside = placed & strip
        assert len(inside.solids()) == 2  # only the two teeth are in its way
        tooth, lines = inside.solids()[0], [Edge.make_line((-9, 0, 2.7 + 0.05 * i), (9, 0, 2.7 + 0.05 * i)) for i in range(24)]
        cuts = [line.intersect(tooth) for line in lines]  # along the way the arms bend, through the pin's axis
        across = max(sum(edge.length for edge in cut.edges()) for cut in cuts if cut)  # the most it pushes a tooth aside
        # end 1: half of the 0.60 the head bends it on its way in. End 2, clicked in: the preload
        assert across == pytest.approx({"1": 0.3, "2": 0.25}[end], abs=0.01)
    assert low["1"] == pytest.approx(low["2"], abs=1e-3)
    with pytest.raises(ValueError, match="test tool"):
        bodies.SnapTestTool("M", part=1.0)


def test_bad_marking():
    strip, *_ = bodies.test_pair("M", 90, "85", strip=(0,), bad=True)
    assert strip.label == "strip 85 BAD"  # its name in the slicer: which bodies get the bad settings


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
