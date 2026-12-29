"""Test bodies for snapshroom.py: a pin on a plate and a socket block, with wings to pull on and a marking.

    SnapTestSocket("M", beta=45, version="22")   the block, marked "22 45": version, beta
    SnapTestPin("M", beta=45, version="22")      its pin, with the same marking. beta None: only "22"
    SnapTestPin("M", 0, "22", tilt=90)           a pin printed lying (45: tilted). The plate stands on its edge
    SnapTestBlock("M", version="22")             one block with five sockets: 90, 45, 0, -45 and -90. Marked "22"
    test_pair("M", 45, "22", arm_l=3)            socket and pin, turned the way they're printed, side by side
    test_pair("M", None, "22")                   the block and three pins, marked "22"
    test_pair("M", 90, "74", strip=(0, 0.1))     a strip of sockets, a plate with two pins for every two of them
    test_plate(RELEASE)                          the release to try: M and L blocks, two pins each (tools/try_plate.py)

Besides values, some special bodies:
    window=True     a socket with a shaft over each arm: you can watch them. From above, or from below when the
                    opening faces up. No pin: use the one of the same socket without windows
    double=True     two sockets and two loose double pins. tilt=90: both lying, 0: both standing, (90, 0): one each
    tilt=45         the pin printed tilted, 90 = lying on a flat side (pins only: the socket is the normal one)
    pin=False       the socket alone: use a pin of the same version
    strip=(0, 0.1)  many sockets in one strip. Each number: two sockets and a plate with two pins, which are twice that
                    further apart than the sockets: each pin is held so far off its socket's middle
    reach=9         a strip's pin plates reach so far to both sides of the pins: the same plate for every beta. The
                    strip's marking then has its beta. Needed for strips at another beta than 90
    raised=0.05     the strip so much higher: its sockets no longer start on a whole layer
    cone=1.2        a strip's pins with a pointier tip: a cone from the head to this radius (see _pointed)
    tool=True       beside a strip: a SnapTestTool, to open its sockets before the pins go in
    bad=True        a strip to be printed with the slicer settings suspected of breaking the arms (BAD). Marked "BAD"
    old=True        the old Fusion socket or pin (needs reference/, not in git). beta 0 = "horizontal", 90 = "vertical"

THE TEST PLATE: the TESTS list. One row = one printed pair, or a block (beta None). Give every set of values its
own version, a number of two digits that no earlier plate had, and write it down in docs/test_prints.md: it's the
only thing that tells two printed blocks apart. Windows, and pins printed another way, keep the number: the joint
is the same. The number stands for the size too, so the marking has none: it starts with a digit and never looks
like a finished socket's name (size, beta, variant letter: "M90", "M-45F"). Plates 1 to 5 had letters: "M45A".
The sockets with windows get their own file: print them in a bright color.

Print as it lies, without supports, in 0.2 mm layers: the gaps and bridges are made for that.
The pin is the same at every beta. A pair's pin carries the socket's marking, a block's pins only the number.
A double pin printed standing stands on its tip: give it a brim.

Cells: Setup → The bodies → The test plate → Preview → Export.
"""

# %% Setup
import importlib
import sys
from functools import lru_cache
from math import ceil, cos, radians, sin, tan
from pathlib import Path

from build123d import *

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:  # the folder with cad_tools.py
    sys.path.insert(0, str(HERE))
import snapshroom  # noqa: E402

importlib.reload(snapshroom)  # the console keeps the OLD module until you reload it
from cad_tools import export  # noqa: E402
from snapshroom import SnapDoublePin, SnapParams, SnapPin, SnapSocketNegative, print_location  # noqa: E402

GRIP_W = 18.0  # width over the wings
WING_T = 2.5  # thickness of the wings and the pin's plate
FINGER = 3.5  # from the mating face to the wings: room for your nails
WALL = 1.2  # around the socket
ENGRAVE = 0.4  # depth of the marking
OLD = HERE.parent / "reference"


@lru_cache
def old_bodies(size: str, beta: float) -> tuple[Solid, Solid, Solid]:
    """(socket, pin, negative) from the Fusion export."""
    name = {0: "Horizontal", 90: "Vertical"}[beta] + "_" + {"S": "Small", "M": "Medium", "L": "Large"}[size]
    return tuple(import_step(OLD / f"{name}.step").solids())


# %% The bodies
def _marking(text: str, width: float, height: float) -> Sketch:
    """Text centered on the origin, as big as fits into width x height. Bold: thin strokes don't print."""
    sketch = Text(text, font_size=10, font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER))
    size = sketch.bounding_box().size
    sketch = scale(sketch, min(width / size.X, height / size.Y, 0.7))  # 0.7: letters up to 5 mm high
    return Pos(*(-sketch.bounding_box().center())) * sketch


def _windows(p: SnapParams, beta: float) -> list[Part]:
    """Two shafts to cut away, from the arms to the outside: up, or down when the opening faces up."""
    m = snapshroom._room(p, beta)
    x = m.edge + 0.5 if m.edge < p.at(beta).nose_r else m.slot_in  # near 0 the hole is closed by then: leave its ceiling something to lie on
    z = (-99, 0.1 - m.floor) if beta > 0 else (m.ceiling - 0.1, 99)
    shaft = m.plane * snapshroom._box((x, m.slot_x), (m.y0, m.y1), z) & Pos(0, 0, p.shaft_l + p.front_t) * Box(99, 99, 99, align=(Align.CENTER, Align.CENTER, Align.MIN))
    if (m.rib or p.post) and beta > 0:  # the rib or the post stands on the bed
        stand = snapshroom.POST_L if p.post else 0.5
        shaft -= m.plane * snapshroom._box((-99, 99), (-p.tooth_w / 2, stand - p.tooth_w / 2), (-99, 99))
    return [shaft, mirror(shaft, Plane.YZ)]


def _name(variant: str | SnapParams, beta: float | None, version: str) -> str:
    """A number (from plate 6 on): "22 90", "22-45", only "22" without beta. A letter (plates 1 to 5): "M45A"."""
    if beta is None:
        return version
    if version[:1].isdigit():
        return f"{version}{'' if beta < 0 else ' '}{beta:.0f}"
    return f"{variant if isinstance(variant, str) else 'X'}{beta:.0f}{version}"


class SnapTestSocket(BasePartObject):
    """A block with the socket, in the joint's frame (see snapshroom.py). Flat bottom for printing at `beta`.

    Joint: "mate" at the origin. Marking: on the biggest face across the wings: the back wall, or for a
    socket that opens up / down the bottom / the top (beside the windows: then it's longer).
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        beta: float = 0.0,
        version: str = "22",
        *,
        old: bool = False,
        window: bool = False,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        negative = SnapSocketNegative(variant, beta, mode=Mode.ADD, **overrides)
        p, to_print, arm = negative.p, print_location(beta), snapshroom._room(negative.p, beta)
        if old:
            negative = old_bodies(variant, beta)[2]
        if -90 < beta < p.overhang - 90:
            raise ValueError(f"test body: at beta {beta:g} the block's own face is too flat to print. Use -90, or {p.overhang - 90:g} and more")

        # seen from the side (XZ): the core, and the wings. Opening down: their underside is a slope
        core = negative.bounding_box().max.X + WALL
        outer = max(GRIP_W / 2, core + 3)
        slope = (outer - core) * tan(radians(p.overhang)) if beta < p.overhang - 90 else 0.0
        depth = max(FINGER + slope + WING_T, negative.bounding_box().max.Z + WALL)
        c = 0.8  # chamfer on the wings' corners
        right = [(core, 0), (core, FINGER), (outer, FINGER + slope), (outer, 99)]
        profile = make_face(Polyline(*right, *[(-x, z) for x, z in reversed(right)], close=True))

        # the box it's cut from, in the printing direction: flat on the bed, around the negative, and
        # deep enough for the wings
        around = (to_print * negative).bounding_box()
        back = (to_print * (Pos(0, 0, depth) * Rectangle(1, 6))).bounding_box()
        y = (min(around.min.Y - WALL, back.min.Y), max(around.max.Y + WALL, back.max.Y))
        z = (min(around.min.Z - WALL, back.min.Z), max(around.max.Z + WALL, back.max.Z))
        if beta > -90:  # the arms' underside is a whole number of layers above the bed
            under = (to_print * arm.plane.location).position.Z - arm.h
            z = (under - snapshroom.LAYER * ceil((under - z[0]) / snapshroom.LAYER - 1e-6), z[1])
        beside = y[1]  # the marking starts here when there are windows
        if window and abs(beta) > 45:
            y = (y[0], y[1] + 6.5)
        if -90 < beta < 0:  # the mating face leans forward: make the block longer until it stands safely
            y = (y[0], _standing_length(beta, y, z))
        outline = Pos(0, sum(y) / 2) * Rectangle(2 * outer, y[1] - y[0])
        outline = chamfer(outline.vertices(), c)
        box = extrude(Pos(0, 0, z[0]) * outline, amount=z[1] - z[0])
        body = extrude(Plane.XZ * profile, amount=99, both=True) & to_print.inverse() * box

        # the marking, on a face as wide as the wings. How deep is a point (y, z) of the printing
        # direction behind the mating face? y·cos(beta) - z·sin(beta). The wings start at `wings`.
        wings, cosb, sinb = FINGER + slope, cos(radians(beta)), sin(radians(beta))
        if abs(beta) <= 45:  # the wall at max y
            low, high = z
            if beta:
                edge = (y[1] * cosb - wings) / sinb
                low, high = (max(low, edge), high) if beta < 0 else (low, min(high, edge))
            face = Plane((0, y[1], (low + high) / 2), x_dir=(-1, 0, 0), z_dir=(0, 1, 0))
        else:  # the bottom (opening up) or the top (opening down)
            at, up = (z[0], -1) if beta > 0 else (z[1], 1)
            low, high = max(beside - 0.8 if window else y[0], (wings + at * sinb) / cosb), y[1]
            face = Plane((0, (low + high) / 2, at), x_dir=(up, 0, 0), z_dir=(0, 0, up))
        text = _marking(_name(variant, beta, version), 2 * outer - 2.4, high - low - 1.6)
        body -= to_print.inverse() * extrude(face * text, amount=-ENGRAVE)
        body -= negative
        if window:
            body -= _windows(p, beta)

        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.p, self.beta = p, beta
        self.label, self.color = f"socket {_name(variant, beta, version)}", Color("steelblue")
        RigidJoint("mate", self, Location())


class SnapTestPin(BasePartObject):
    """The pin on a plate with the same wings. Marking on the plate's outer side. Joint: "mate".

    tilt: how it's printed. 0 = standing on the plate. 45 or 90 (lying): turned by Rot(X=tilt), and cut off
    flat where it's on the bed. Lying, the pin gets a flat side facing -Y, as SnapDoublePin.
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        beta: float | None = 0.0,  # only for the marking: which socket it belongs to. None: the version alone
        version: str = "22",
        *,
        old: bool = False,
        tilt: float = 0.0,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        pin = SnapPin(variant, **overrides)
        p = pin.p
        if old:
            pin = old_bodies(variant, beta)[1]
        if not 0 <= tilt <= 90:
            raise ValueError(f"test pin: tilt {tilt} must be between 0 (standing) and 90 (lying)")
        width, height = GRIP_W, max(8.0, p.opening_d + 4)
        low, high = -height / 2, height / 2  # the plate along Y, and where its outer side has room for the marking
        plate = low
        if tilt:  # where the bed is, seen from the turned pin: under its flat side, or a bit under its base
            t = radians(tilt)
            bed = snapshroom.lying_bed(p) if tilt > 89.99 else -p.profile().base_r * sin(t) - 0.4
            low = (bed + WING_T * cos(t)) / sin(t)  # there the outer side reaches the bed
            high = max(high, low + height)
            plate = bed / sin(t) - 0.5  # beyond where the inner side reaches the bed: cut off below
        outline = chamfer((Pos(0, (plate + high) / 2) * Rectangle(width, high - plate)).vertices(), 0.8)
        body = extrude(Pos(0, 0, -WING_T) * outline, amount=WING_T) + pin
        text = Pos(0, (high + low) / 2) * _marking(_name(variant, beta, version), width - 2.4, high - low - 1.6)
        body -= extrude(Plane((0, 0, -WING_T), x_dir=(-1, 0, 0), z_dir=(0, 0, -1)) * text, amount=-ENGRAVE)
        if tilt:
            body &= Rot(X=tilt).inverse() * snapshroom._box((-99, 99), (-99, 99), (bed, 99))

        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.p, self.tilt = p, tilt
        self.label, self.color = f"pin {_name(variant, beta, version)}" + (f" tilt {tilt:g}" if tilt else ""), Color("orange")
        RigidJoint("mate", self, Location())


BLOCK_BETAS = (90, 45, 0, -45, -90)  # the faces of a SnapTestBlock, from the top down
BLOCK_PINS = 3  # pins beside a block: they are all the same


class SnapTestBlock(BasePartObject):
    """Five sockets of one version in one block, printed as it lies: 90 on top, 45 on the upper chamfer, 0 in
    front, -45 on the lower chamfer, -90 underneath. The marking (the version) on the back.

    In the printing frame: z up, standing on z = 0, the front faces -Y, the arms bend along X. Each socket sits
    in the middle of its face, moved a bit along it so that its arms start on a whole layer. The block grows
    until the sockets are WALL apart. .mates: beta -> where that socket's joint is.
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        version: str = "22",
        *,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        cut = {beta: SnapSocketNegative(variant, beta, mode=Mode.ADD, **overrides) for beta in BLOCK_BETAS}
        p, layer = cut[0].p, snapshroom.LAYER
        under = {beta: (print_location(beta) * snapshroom._room(p, beta).plane.location).position.Z - snapshroom._room(p, beta).h for beta in BLOCK_BETAS}
        if abs(under[-90] / layer - round(under[-90] / layer)) > 1e-6:
            raise ValueError(f"test block: at -90 the arms start {under[-90]:.2f} above the bed, not on a whole layer")
        box = {beta: negative.bounding_box() for beta, negative in cut.items()}
        need = {beta: bb.size.Y + 2 * WALL + 0.6 for beta, bb in box.items()}  # along the face. 0.6: room to move it
        width = 2 * max(max(abs(bb.min.X), abs(bb.max.X)) for bb in box.values()) + 2 * WALL
        c, front = max(need[45], need[-45]) / 2**0.5, need[0]  # the chamfers' legs, the front's height
        depth, s = c + max(need[90], need[-90]), 0.5**0.5
        for _ in range(20):
            high = ceil((2 * c + front + under[90]) / layer - 1e-6) * layer - under[90]  # the top socket's arms on a layer
            faces = {  # beta: (start, direction along the face, length), as (y, z). The direction is the joint's Y
                90: ((c, high), (1, 0), depth - c),
                45: ((0, high - c), (s, s), c * 2**0.5),
                0: ((0, c), (0, 1), high - 2 * c),
                -45: ((c, 0), (-s, s), c * 2**0.5),
                -90: ((depth, 0), (-1, 0), depth - c),
            }
            self.mates, placed = {}, []
            for beta, ((y, z), (dy, dz), length) in faces.items():
                bb = box[beta]
                at = (length - bb.size.Y) / 2 - bb.min.Y  # centered on the face
                if dz > 1e-9:  # then down along the face until the arms start on a layer
                    arms = z + dz * at + under[beta]
                    at -= (arms - layer * int(arms / layer + 1e-6)) / dz
                self.mates[beta] = Pos(0, y + dy * at, z + dz * at) * print_location(beta)
                placed.append(self.mates[beta] * cut[beta])
            if self._fits(placed, depth, high, c):
                break
            c, front, depth = c + 0.5, front + 0.5, depth + 0.5
        else:
            raise ValueError("test block: the sockets don't fit, even in a big block")
        outline = make_face(Polyline((c, 0), (depth, 0), (depth, high), (c, high), (0, high - c), (0, c), close=True))
        body = extrude(Plane.YZ * outline, amount=width / 2, both=True)  # seen from the side (y, z), along x
        text = _marking(version, width - 2.4, high - 2.4)
        body -= extrude(Plane((0, depth, high / 2), x_dir=(-1, 0, 0), z_dir=(0, 1, 0)) * text, amount=-ENGRAVE)
        body -= placed

        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.p = p
        self.label, self.color = f"block {version}", Color("steelblue")

    @staticmethod
    def _fits(placed: list[Part], depth: float, high: float, c: float) -> bool:
        """Every socket WALL inside the block's other faces, and WALL away from the other sockets."""
        s = 0.5**0.5  # outward normal (y, z) and distance of each face: top, 45, front, -45, bottom (as BLOCK_BETAS), back
        planes = [((0, 1), high), ((-s, s), (high - c) * s), ((-1, 0), 0.0), ((-s, -s), -c * s), ((0, -1), 0.0), ((1, 0), depth)]
        for i, negative in enumerate(placed):
            points = negative.tessellate(0.05)[0]
            for j, ((ny, nz), d) in enumerate(planes):
                # its own face: it may reach it. The next face (135° away): WALL along the face is 0.7 WALL from
                # the other face, at the rim only
                allowed = 0.0 if j == i else 0.8 if abs(j - i) == 1 and j < 5 else WALL
                if max(v.Y * ny + v.Z * nz for v in points) > d - allowed + 1e-6:
                    return False
        return all(a.distance_to(b) >= WALL for i, a in enumerate(placed) for b in placed[i + 1 :])


STRIP_PITCH = 9.0  # between the sockets of a strip, at least
REST = 2.5  # a strip's back, parallel to its openings, reaches so far to both sides of the pins: it lies on it while you push


def _pitch(variant: str | SnapParams, **overrides: float) -> float:
    """From one socket of a strip to the next, the same at every beta: at 0 the socket is widest. M 9, L 10.5."""
    width = SnapSocketNegative(variant, 0, mode=Mode.PRIVATE, **overrides).bounding_box().size.X
    return max(STRIP_PITCH, ceil(2 * (width + WALL) - 1e-6) / 2)


def _clip(points: list[tuple], a: float, b: float, d: float) -> list[tuple]:
    """The part of a convex outline where a·y + b·z >= d."""
    kept = []
    for (y0, z0), (y1, z1) in zip(points, points[1:] + points[:1]):
        h0, h1 = a * y0 + b * z0 - d, a * y1 + b * z1 - d
        if h0 >= -1e-9:
            kept.append((y0, z0))
        if h0 * h1 < 0 and min(abs(h0), abs(h1)) > 1e-9:
            kept.append((y0 + (y1 - y0) * h0 / (h0 - h1), z0 + (z1 - z0) * h0 / (h0 - h1)))
    return kept


def _strip_side(negative: Part, beta: float, raised: float) -> list[tuple]:
    """A strip seen from the side (y, z), as printed, the pins' axis through (0, 0) on the mating face. WALL around the
    socket, its arms on whole layers (`raised` above them with that), its center of mass 1.5 inside the bottom. The back
    is parallel to the mating face up to beta 45: beyond, it would hang over too flat to print without supports."""
    p, turn, layer = negative.p, print_location(beta), snapshroom.LAYER
    room, around, thick = snapshroom._room(p, beta), (turn * negative).bounding_box(), negative.bounding_box().max.Z + WALL
    under = (turn * room.plane.location).position.Z - room.h
    c, s = round(cos(radians(beta)), 12), round(sin(radians(beta)), 12)  # the pin goes in along (c, -s)
    flat_back, leans = beta <= 45, -90 < beta < 0
    for step in range(200):  # until it stands: longer to the back when it leans forward, then thicker
        more, longer = divmod(step, 9) if leans else (step, 0)
        deep = thick + 0.5 * more
        y0, y1 = around.min.Y - WALL, around.max.Y + WALL
        z0, z1 = around.min.Z - WALL, around.max.Z + WALL
        if flat_back and abs(beta) != 90:  # room for the back: REST to both sides of the pins
            y1 = max(y1, REST * abs(s) + deep * c)
            z0, z1 = (min(z0, -REST * c - deep * s), z1) if beta > 0 else (z0, max(z1, REST * c - deep * s))
        y1 += 0.5 * longer
        if beta > -90:
            z0 = under - layer * ceil((under - z0) / layer - 1e-6) - raised
        side = _clip([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], c, -s, 0)  # the mating face
        if flat_back:
            side = _clip(side, -c, s, -deep)
        bottom = [y for y, z in side if z < min(z for _, z in side) + 1e-6]
        middle = make_face(Polyline(*side, close=True)).center(CenterOf.MASS).X
        if min(bottom) + 1.5 <= middle <= max(bottom) - 1.5:
            return side
    raise ValueError(f"test strip: at beta {beta:g} it doesn't stand")


class SnapTestStrip(BasePartObject):
    """`count` sockets in a row along X, the way their arms bend, as printed: on z = 0. At 90 the mating face is on top.
    Their arms lie on whole layers, `raised` above them with that. Marked with the version, at the back.

    To push the pins straight down, lay it on its back: parallel to the mating face, except between 45 and 90.
    .mates: where the sockets' joints are. .face: how far the mating face reaches along the joint's Y, from the pins.
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        count: int = 8,
        version: str = "22",
        *,
        beta: float = 90.0,
        raised: float = 0.0,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        negative, pitch = SnapSocketNegative(variant, beta, mode=Mode.ADD, **overrides), _pitch(variant, **overrides)
        if -90 < beta < negative.p.overhang - 90:
            raise ValueError(f"test strip: at beta {beta:g} the mating face is too flat to print. Use -90, or {negative.p.overhang - 90:g} and more")
        side = _strip_side(negative, beta, raised)
        low, half = min(z for _, z in side), count * pitch / 2
        side = [(y, z - low) for y, z in side]  # standing on z = 0
        front, back, high = min(y for y, _ in side), max(y for y, _ in side), max(z for _, z in side)
        body = extrude(Plane.YZ * make_face(Polyline(*side, close=True)), amount=half, both=True)
        body &= extrude(chamfer((Pos(0, (front + back) / 2) * Rectangle(2 * half, back - front)).vertices(), 0.8), amount=high)

        # the marking: on the back wall, or on the sloping back when that is bigger (opening down)
        c, s = cos(radians(beta)), sin(radians(beta))
        faces = []  # (length, middle, normal), as (y, z)
        for (ya, za), (yb, zb) in zip(side, side[1:] + side[:1]):
            long = ((yb - ya) ** 2 + (zb - za) ** 2) ** 0.5
            ny, nz = (zb - za) / long, (ya - yb) / long
            if ny > 0.1 and nz > -0.1:
                faces.append((long, ((ya + yb) / 2, (za + zb) / 2), (ny, nz)))
        long, (y, z), (ny, nz) = max(faces)
        text = _marking(version, 2 * half - 2.4, long - 1.6)
        body -= extrude(Plane((0, y, z), x_dir=(-1, 0, 0), z_dir=(0, ny, nz)) * text, amount=-ENGRAVE)
        self.mates = [Pos((i - (count - 1) / 2) * pitch, 0, -low) * print_location(beta) for i in range(count)]
        body -= [mate * negative for mate in self.mates]

        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        along = [y * s + (z + low) * c for y, z in side if abs(y * c - (z + low) * s) < 1e-6]
        self.p, self.beta, self.face = negative.p, beta, (min(along), max(along))
        self.label, self.color = f"strip {version}", Color("steelblue")


def _pointed(pin: SnapPin, edge: float) -> Part:
    """The pin with a straight cone from the head's end down to the radius `edge`, where it meets its round tip again.
    Only takes away from the tip: it fits every socket the pin fits. Steeper where it first touches the teeth, so it
    pushes the arms aside more and down less."""
    p, q = pin.p, pin.p.profile()
    if not p.tip_flat_r < edge < p.nose_r:
        raise ValueError(f"pointed pin: cone {edge} must be between the tip's flat end {p.tip_flat_r:.2f} and the teeth {p.nose_r:.2f}")
    end = q.z_dome + (q.z_tip - q.z_dome) * (1 - ((edge - p.tip_flat_r) / (p.head_r - p.tip_flat_r)) ** 2) ** 0.5
    out = p.head_r + 1
    return pin - revolve(Plane.XZ * Polygon((p.head_r, q.z_dome), (edge, end), (out, end), (out, q.z_dome), align=None), Axis.Z)


class SnapTestPins(BasePartObject):
    """Two pins on a plate for a SnapTestStrip, each `off` further out than its socket's middle, as printed. The plate
    sticks out 2.5 beyond a strip at 90 at the front and back, to pull on. With `reach` it reaches that far to both sides
    of the pins instead: one plate for the strips of every beta, whichever way round. Marked underneath: version, and
    `off` in tenths of a mm (not when it's 0). cone: see _pointed.
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        off: float = 0.0,
        version: str = "22",
        *,
        cone: float = 0.0,
        reach: float = 0.0,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        pin, bb = SnapPin(variant, mode=Mode.ADD, **overrides), SnapSocketNegative(variant, 90, mode=Mode.ADD, **overrides).bounding_box()
        low, high = (-reach, reach) if reach else (bb.min.Y - WALL - 2.5, bb.max.Y + WALL + 2.5)
        pitch = _pitch(variant, **overrides)
        width = 2 * pitch - 1
        body = extrude(chamfer((Pos(0, (low + high) / 2) * Rectangle(width, high - low)).vertices(), 0.8), amount=WING_T)
        p, pin = pin.p, _pointed(pin, cone) if cone else pin
        body += [Pos(x, 0, WING_T) * pin for x in (-pitch / 2 - off, pitch / 2 + off)]
        text = _marking(f"{version} {off * 10:.0f}" if off else version, width - 2.4, high - low - 1.6)
        body -= extrude(Plane((0, (low + high) / 2, 0), x_dir=(-1, 0, 0), z_dir=(0, 0, -1)) * text, amount=-ENGRAVE)

        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.p, self.off = p, off
        self.label, self.color = f"pins {version} {off * 10:.0f}", Color("orange")


class SnapTestTool(BasePartObject):
    """Opens a socket in two steps, like a set of taps (the user's idea, Dec 24, 2026). As printed: lying, along X.

    End 1 (-X): a slim wedge without a head. It bends the arms `part` of the whole way, breaks their bridges off the
    wall, and comes out again by itself. End 2 (+X): the released pin, for the first click. Both go in up to the
    stem's shoulder. Held so that its wide side lies along the way the arms bend (along the strip): the flat side it
    prints on must not face an arm. Joints "1" and "2": as a pin's "mate".
    """

    STEM = (6.4, 14.0)  # width, length: reaches into a bar's pocket
    HANDLE = (14.0, 26.0)
    HIGH = 4.6
    WEDGE_TIP = 1.0  # radius at the wedge's end. Its flat side is as far off its axis, so it lies on the bed all along

    def __init__(
        self,
        variant: str | SnapParams = "M",
        *,
        part: float = 0.5,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        pin = SnapPin(variant, mode=Mode.PRIVATE, **overrides)
        p, tip = pin.p, pin.p.profile().z_tip
        nose = p.neck_d / 2 + p.tooth_gap - p.preload90  # the teeth at 90, without a pin
        r = nose + part * (p.head_r - nose)
        if not self.WEDGE_TIP < r < p.head_r:
            raise ValueError(f"test tool: end 1 with radius {r:.2f} must be between its tip {self.WEDGE_TIP} and the head {p.head_r:.2f}")
        wedge = revolve(Plane.XZ * Polygon((0, 0), (r, 0), (r, p.neck_z), (self.WEDGE_TIP, tip - 0.2), (self.WEDGE_TIP - 0.2, tip), (0, tip), align=None), Axis.Z)
        (stem_w, stem_l), (handle_w, handle_l) = self.STEM, self.HANDLE
        end = handle_l / 2 + stem_l
        grip = chamfer(Rectangle(handle_l, handle_w).vertices(), (handle_w - stem_w) / 2 - 0.01)
        body = extrude(grip + Rectangle(2 * end, stem_w), amount=self.HIGH)
        flats = {1: -self.WEDGE_TIP, 2: snapshroom.lying_bed(p)}
        ends = {1: Plane((-end, 0, -flats[1]), x_dir=(0, -1, 0), z_dir=(-1, 0, 0)), 2: Plane((end, 0, -flats[2]), x_dir=(0, 1, 0), z_dir=(1, 0, 0))}
        for number, shape in ((1, wedge), (2, pin)):
            above = Pos(0, flats[number] + 50, 0) * Box(100, 100, 100)
            body += ends[number].location * (Part() + (shape & above))
            text = _marking(str(number), 6, 6)
            body -= extrude(Pos((-1 if number == 1 else 1) * (handle_l / 2 - 5), 0, self.HIGH) * text, amount=-ENGRAVE)

        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.p, self.wedge_r = p, r
        self.label, self.color = "tool", Color("firebrick")
        for number, plane in ends.items():
            RigidJoint(str(number), self, plane.location)


def _standing_length(beta: float, y: tuple, z: tuple) -> float:
    """The smallest y max (printing direction) with the center of mass 2 mm inside the bottom."""
    lean = Rot(Z=-90 - beta) * Pos(0, -50) * Rectangle(400, 100)  # what the mating face cuts off, side view (y, z)
    front = max(y[0], z[0] * tan(radians(beta)))  # where the bottom starts
    end = max(y[1], front + 5)
    while True:
        side = Pos((y[0] + end) / 2, sum(z) / 2) * Rectangle(end - y[0], z[1] - z[0]) - lean
        if side.center(CenterOf.MASS).X > front + 2:
            return end
        end += 0.5


def _on_bed(body: Part, turn: Location, x: float = 0, y: float = 0) -> Part:
    """Turned for printing, standing on z = 0, centered at (x, y)."""
    body = turn * body
    center, low = body.bounding_box().center(), min(v.Z for v in body.vertices())  # the box of a cut round body is too big
    return Pos(x - center.X, y - center.Y, -low) * body


def _in_a_row(bodies: list[Part], gap: float = 3.0) -> list[Part]:
    """Side by side along x, 3 mm apart, starting at x = 0, their fronts (min y) on y = 0."""
    placed, x = [], 0.0
    for body in bodies:
        bb = body.bounding_box()
        placed.append(Pos(x - bb.min.X, -bb.min.Y) * body)
        x += bb.size.X + gap
    return placed


def test_pair(variant: str | SnapParams, beta: float | None, version: str, x: float = 0, y: float = 0, **overrides: float) -> list[Part]:
    """Socket and pin as they are printed: the pin in front of the socket, standing upright.
    beta None: a SnapTestBlock, with BLOCK_PINS pins beside it (or `pins=2`)."""
    overrides = {k: v for k, v in overrides.items() if k != "pla"}  # the material only picks the plate
    if beta is None:
        count = overrides.pop("pins", BLOCK_PINS)
        block = _on_bed(SnapTestBlock(variant, version, **overrides), Location(), x, y)
        right, pins = block.bounding_box().max.X + 3, []
        columns = 1 if count <= 2 else 2
        rows = ceil(count / columns)
        for i in range(count):  # beside the block, centered on it
            pin = _on_bed(SnapTestPin(variant, None, version, **overrides), Location(), 0, 0)
            size = pin.bounding_box().size
            pins.append(Pos(right + (i % columns) * (size.X + 2) + size.X / 2, y + ((rows - 1) / 2 - i // columns) * (size.Y + 2)) * pin)
        return [block, *pins]
    overrides = dict(overrides)
    if offs := overrides.pop("strip", None):  # the strip, and in front of it its pins
        reach = overrides.pop("reach", 0.0)
        if beta != 90 and not reach:
            raise ValueError(f"test strip: at beta {beta:g} its pins need a reach")
        raised, cone = overrides.pop("raised", 0.0), overrides.pop("cone", 0.0)
        tool, bad = overrides.pop("tool", False), overrides.pop("bad", False)
        marked = (_name(variant, beta, version) if reach else version) + " BAD" * bad  # with a reach the pins fit every beta
        strip = SnapTestStrip(variant, 2 * len(offs), marked, beta=beta, raised=raised, **overrides)
        if reach and reach < max(-strip.face[0], strip.face[1]) + 2:
            raise ValueError(f"test strip: reach {reach:g} must be 2 more than the mating face's, {strip.face[0]:.1f} to {strip.face[1]:.1f}")
        strip = _on_bed(strip, Location(), x, y)
        pins = _in_a_row([_on_bed(SnapTestPins(variant, off, version, cone=cone, reach=reach, **overrides), Location()) for off in offs], gap=2.0)
        box, deep = strip.bounding_box(), max(pin.bounding_box().max.Y for pin in pins)
        pins = [Pos(box.min.X, box.min.Y - 3 - deep) * pin for pin in pins]
        if tool:  # in front of the pins
            front = min(pin.bounding_box().min.Y for pin in pins)
            pins.append(_on_bed(SnapTestTool(variant), Location(), box.center().X, front - 3 - SnapTestTool.HANDLE[0] / 2))
        return [strip, *pins]
    tilt, double, with_pin = overrides.pop("tilt", 0), overrides.pop("double", False), overrides.pop("pin", True)
    if double:  # tilt: one for both pins, or one each: (90, 0) = one lying, one standing
        socket = _on_bed(SnapTestSocket(variant, beta, version, **overrides), print_location(beta))
        tilts = tilt if isinstance(tilt, tuple) else (tilt, tilt)
        pins = _in_a_row([_on_bed(SnapDoublePin(variant, flat=t > 89.99, **overrides), Rot(X=t)) for t in tilts])
        sockets = _in_a_row([socket, socket])
        below = max(pin.bounding_box().max.Y for pin in pins) + 3
        return [Pos(x, y) * body for body in sockets + [Pos(0, -below) * pin for pin in pins]]
    socket = _on_bed(SnapTestSocket(variant, beta, version, **overrides), print_location(beta), x, y + 10)
    if overrides.get("window") or not with_pin:
        return [socket]
    pin = _on_bed(SnapTestPin(variant, beta, version, tilt=tilt, **overrides), Rot(X=tilt), x, y - 5)
    gap = socket.bounding_box().min.Y - pin.bounding_box().max.Y
    return [socket, Pos(0, min(0, gap - 3)) * pin]  # at least 3 mm apart (long sockets: L at -45)


# %% The test plate: one row = one printed pair (version, size, beta, values that differ from the table)
STRONG_L0 = dict(arm_h=3.8, arm_t=1.0)  # the strong step for L at 0: taller arms give force without more strain. M's can't grow
WINDOW = dict(window=True)  # no pins: use the pins of the same version
ALONE = dict(pin=False)  # the socket alone: use a pin of the same version
DOWEL = dict(shaft_l=6.0, double=True, tilt=(90, 0))  # two sockets, a double dowel lying, one standing
POST = dict(post=0.8)  # a post under the arm's end instead of the bridge to the wall, as wide as the arm (two lines)
POST_IN = dict(post=0.4)  # ... under its inner line only: the arm bends away from it
PLA = dict(pla=True)  # printed in PLA: on a plate of its own
EIGHT = (0, 0, 0, 0)  # a strip of eight sockets, their pins on the middle
FOUR = (0, 0)  # a strip of four
WORST = dict(strip=EIGHT, gap_side=0.85)  # 75's socket (plate 14): 6 of 8 destroyed. What helps shows best here
REACH_M = 7.0  # M's pin plates for strips at every beta reach so far to both sides of the pins
BAD = dict(bad=True)  # to print with the slicer setting under suspicion: overhang walls with 10 % more plastic (`overhang_flow_ratio` 1.1)
TESTS: list[tuple[str, str, float | None, dict]] = [  # beta None: a block with all five
    # The release check for 1.1.0 (plate 19), two pins pushed straight in at once. M with post 0.4 (the table's since then):
    # eight where the pin pushes the arm down onto its post, four where nothing has failed. One kind of pin plate for all
    *[("97", "M", beta, dict(strip=EIGHT if beta > 0 else FOUR, reach=REACH_M) | POST_IN) for beta in (90, 60, 45, 0, -45, -90)],
    ("99", "L", 90, dict(strip=EIGHT)),  # L as released, with its bridge: does it need a change at all?
]

# The release to try out (tools/try_plate.py): M and L, each a block with the five angles and two pins. Marked
# with the size alone: the table as released, no test version
RELEASE = [(size, size, None, dict(pins=2)) for size in ("M", "L")]

def test_plate(tests: list[tuple[str, str, float | None, dict]] = TESTS, width: float = 150) -> Compound:
    """All pairs and blocks on the build plate, ready for the slicer: in rows, each as wide as fits."""
    bodies, x, y, row = [], 0.0, 0.0, 0.0
    for version, size, beta, overrides in tests:
        if overrides.get("old") and not OLD.exists():
            print(f"{size}{beta}{version} left out: the old STEP files are missing (reference/)")
            continue
        group = test_pair(size, beta, version, **overrides)
        bb = Compound(children=group).bounding_box()
        if x and x + bb.size.X > width:
            x, y, row = 0.0, y - row - 4, 0.0
        bodies += [Pos(x - bb.min.X, y - bb.max.Y) * body for body in group]
        x, row = x + bb.size.X + 4, max(row, bb.size.Y)
    return Compound(label="snapshroom test plate", children=bodies)


def plates(tests: list[tuple[str, str, float | None, dict]] = TESTS) -> dict[str, Compound]:
    """One plate with the pairs, one with the sockets that have windows, one for each in PLA. The names say which
    versions are on it."""
    found = {}
    for pla in (False, True):
        for window in (False, True):
            if rows := [test for test in tests if bool(test[3].get("window")) == window and bool(test[3].get("pla")) == pla]:
                versions = list(dict.fromkeys(test[0] for test in rows))
                name = f"{min(versions)}-{max(versions)}" if versions[0][:1].isdigit() and len(versions) > 1 else "".join(versions)
                found["test_plate_" + name + ("_windows" if window else "") + ("_PLA" if pla else "")] = test_plate(rows)
    return found


# %% Preview: runs in the console and as a script, NOT when another file imports this one
if __name__ == "__main__":
    from ocp_vscode import show

    both = plates()
    closed = [SnapTestSocket("M", 0), SnapTestPin("M", 0)]  # a pair put together, behind the plates
    show(*[Pos(0, -120 * i) * plate for i, plate in enumerate(both.values())], *[Pos(0, 45, 5) * body for body in closed], names=[*both, "closed socket", "closed pin"])


# %% Export: the plates for the slicer (3MF + STEP). Save your slicer project under ANOTHER name: an export overwrites
if __name__ == "__main__":
    EXPORT = False  # True: export on every run (a file changes only when the geometry did)
    OUT = HERE.parent / "out"
    if EXPORT:
        for name, plate in both.items():
            export(plate, OUT / name, formats=("step", "3mf"), tolerance=0.005)
        # one pair: export(Compound(children=test_pair("M", 45, "28", arm_l=3)), OUT / "snapshroom_28_45")
    else:
        print("export skipped: EXPORT = False")

# %%
