"""Parametric snap fit for 3D printing: a round pin, and a socket with two flexing arms.

    SnapPin("M")                        the pin: the same for every printing direction
    SnapSocketNegative("M", beta=45)    subtract it from your part: that makes the socket
    SnapSocket("M", beta=45)            a block with the socket in it: shows the room it needs
    snapfit("M", beta=45)               all three at once
    SnapPin("M", neck_d=3.2)            a row of the table + overrides

THE FRAME, shared by all bodies (so a pin and its socket go to the same place):
    origin  pin axis, on the face where the two parts touch
    Z       insertion direction: the pin points to +Z, the socket is at z > 0
    X       the arms bend along X (always horizontal when printing)

BETA, the angle the SOCKET is printed at (the pin doesn't care):
     90  opening faces up, the pin goes down into it
      0  opening faces sideways
    -90  opening lies on the build plate
In the frame above, print-up is (0, cos beta, -sin beta). mate_location() works it out for you.

The arms always lie flat when printing, so they bend within the layers and have the same
strength at every beta. Only the tooth and the opening turn with beta.

IN A DESIGN:
    from snapfit import SnapPin, SnapSocketNegative, mate_location

    place, beta = mate_location((10, 0, 5), insert=(0, 0, -1), print_up=(0, 0, 1))
    bottom -= place * SnapSocketNegative("M", beta=beta)
    lid += place * SnapPin("M")

After changing this file or the table: run the tests (pytest). For printing: tools/test_bodies.py.

Cells: Setup → The table → Profiles → The socket's shape → The components → Placement → Preview → Export.
"""

# %% Setup
from dataclasses import dataclass, fields, replace
from functools import lru_cache
from math import acos, asin, atan, atan2, cos, degrees, hypot, radians, sin, sqrt, tan
from types import SimpleNamespace

from build123d import *


# %% The table: columns (dataclass) and rows (SIZES)
@dataclass(frozen=True)
class SnapParams:
    """One size. Lengths in mm, angles in degrees.

    The PIN group defines the pin: change it and old pins don't fit new sockets any more.
    The other groups only change the socket, so you can tune them and keep your pins.
    """

    # --- PIN
    opening_d: float  # the hole in the socket's front wall
    neck_d: float  # thinnest place of the pin
    to_neck: float  # from the back of the front wall to the neck
    tip_l: float  # from the neck to the tip
    lead_in: float = 1.0  # width of the tip's round edge. The rest of the tip is flat: round would only be longer
    front_t: float = 0.6  # the socket's front wall
    groove_r: float = 0.4  # radius at the neck
    release_angle: float = 60.0  # alpha: slope under the head, from the pin's axis. 90 = round groove only
    head_fillet: float = 0.15  # edge between that slope and the head
    fit: float = 0.05  # the head's radius is this much smaller than the opening's

    # --- ARMS. They decide the socket's depth at beta = 0, and how long the joint stays tight:
    #     force ~ bite · arm_h · arm_t³ / arm_l³     strain ~ bite · arm_t / arm_l²
    #     A shorter arm needs a smaller bite (a thicker neck), or it stays bent after a few uses
    arm_t: float = 0.8  # thickness, the bending direction. 0.4 nozzle: use 0.8 or 1.2
    arm_h: float = 1.4  # height when printing. More force for the same strain. At beta = ±90 limited by to_neck
    arm_l: float = 2.5  # from the tooth to the root
    tooth_w: float = 2.0  # width of the tooth along the arm
    root_fillet: float = 0.3

    # --- FIT
    preload: float = 0.08  # the arm stays bent this much when the joint is closed: pulls the pin in
    tooth_gap: float = 0.05  # between the tooth's nose and the neck
    mouth_gap: float = 0.10  # around the pin's cone, in the front wall
    tip_gap: float = 0.3  # behind the pin's tip
    play: float = 0.15  # free space left behind a fully bent arm

    # --- PRINTING (heights: whole layers of 0.2)
    overhang: float = 30.0  # gamma: flattest slope that prints without support, from horizontal
    gap_z: float = 0.4  # above and below the arm
    gap_front: float = 0.2  # the same towards the front wall (beta = ±90), where space is tight
    gap_xy: float = 0.4  # between the arm's free end and the wall, when printed side by side
    bridge_t: float = 0.2  # the arm's first layer reaches the wall. It breaks at the first use
    wall: float = 0.8  # least material around the socket

    def __post_init__(self):  # checks every row AND every override
        def need(ok: bool, message: str):
            if not ok:
                raise ValueError(f"snap fit: {message}")

        need(0 < self.overhang < 60, f"overhang {self.overhang} must be between 0 and 60")
        need(10 <= self.release_angle <= 90, f"release_angle {self.release_angle} must be between 10 and 90")
        need(self.bite > 0.1, f"the tooth bites only {self.bite:.2f}: make neck_d {self.neck_d} smaller or opening_d {self.opening_d} bigger")
        need(self.tooth_gap < self.groove_r, f"tooth_gap {self.tooth_gap} must be smaller than groove_r {self.groove_r}")
        need(self.head_fillet < self.head_r, f"head_fillet {self.head_fillet} is bigger than the head")
        need(self.to_neck > self.groove_r, f"to_neck {self.to_neck} must be bigger than groove_r {self.groove_r}")
        need(self.arm_h / 2 - self.bridge_t > 0.2, f"arm_h {self.arm_h} leaves no room for a tooth above the bridge")
        need(self.arm_h / 2 + self.gap_z < self.opening_d / 2, f"arm_h {self.arm_h} is too high for opening_d {self.opening_d}")
        need(self.tooth_w / 2 + self.gap_xy < self.opening_d / 2, f"tooth_w {self.tooth_w} is too wide for opening_d {self.opening_d}")
        need(self.arm_l > self.tooth_w / 2 + self.root_fillet, f"arm_l {self.arm_l} is shorter than the tooth")
        need(self.arm_l > self.arm_t, f"arm_l {self.arm_l} must be longer than arm_t {self.arm_t}")
        need(self.lead_in > self.bite + 0.1, f"lead_in {self.lead_in} is too narrow: the arms would land on the tip's flat end")
        z_dome = self.profile().z_dome
        need(self.neck_z + self.tip_l > z_dome + 0.2, f"tip_l {self.tip_l} must be bigger than {z_dome + 0.2 - self.neck_z:.2f}")

    # derived values: properties, never stored
    @property
    def head_r(self) -> float:
        return self.opening_d / 2 - self.fit

    @property
    def tip_flat_r(self) -> float:
        """Radius of the tip's flat end. 0 = a full dome."""
        return max(0.0, self.head_r - self.lead_in)

    @property
    def neck_z(self) -> float:  # from the mating face
        return self.front_t + self.to_neck

    @property
    def tooth_z(self) -> float:
        """The tooth sits a bit deeper than the neck, so it rests on the slope under the head, not in
        the bottom of the groove. That's what pulls the pin in, and takes up some wear."""
        a = self.profile().alpha
        return self.neck_z + (self.preload * cos(a) + self.tooth_gap) / sin(a)

    @property
    def bite(self) -> float:
        """How far the arm bends when the head passes."""
        return self.head_r - self.neck_d / 2 - self.tooth_gap

    @property
    def arm_x(self) -> float:
        """Inner face of the arm. Not exactly at the opening's radius: touching faces break booleans."""
        return self.opening_d / 2 + 0.05

    @property
    def slot_in(self) -> float:
        """Inner wall of the slot. It must reach into the round hole, with room around the tooth."""
        reach = max(self.arm_h / 2 + self.gap_z, self.tooth_w / 2 + self.gap_xy)
        return min(self.arm_x - 0.3, sqrt((self.opening_d / 2) ** 2 - reach**2) - 0.05)

    @property
    def slot_x(self) -> float:
        """Outer wall of the slot: the arm's free end moves more than the tooth does."""
        free_end = self.bite * (1 + 1.5 * (self.tooth_w / 2) / self.arm_l)
        return self.arm_x + self.arm_t + free_end + self.play

    def profile(self) -> SimpleNamespace:
        """The points of the pin's half section, computed (no fillet() that could fail).

        From the bottom: cone → groove (arc) → slope under the head → head fillet → head → dome.
        The cone is the line through the opening's edge that touches the groove.
        """
        p, head_r, r = self, self.head_r, self.groove_r
        cx, cz = p.neck_d / 2 + r, p.neck_z  # center of the groove's arc

        # the cone: tangent from the opening's edge (head_r, front_t) to the groove's arc
        dx, dz = cx - head_r, cz - p.front_t
        dist = hypot(dx, dz)
        direction = atan2(dz, dx) + asin(min(r / dist, 1))
        length = sqrt(max(dist**2 - r**2, 0))
        cone_end = (head_r + length * cos(direction), p.front_t + length * sin(direction))
        cone_angle = direction - radians(90)  # from the axis
        base_r = head_r + p.front_t * tan(cone_angle)

        # under the head. alpha_arc: the steepest slope the arc reaches before the head fillet takes over
        f, alpha = p.head_fillet, radians(p.release_angle)
        alpha_arc = acos(min((cx - head_r + f) / (r + f), 1))
        if alpha_arc <= alpha:  # the arc runs straight into the fillet: no slope between them
            alpha = alpha_arc
            fillet_z = cz + (r + f) * sin(alpha)
        else:
            arc_end_x = cx - r * cos(alpha)
            corner_z = cz + r * sin(alpha) + (head_r - arc_end_x) / tan(alpha)
            fillet_z = corner_z + f * tan(alpha / 2)
        arc_end = (cx - r * cos(alpha), cz + r * sin(alpha))
        fillet_start = (head_r - f + f * cos(alpha), fillet_z - f * sin(alpha))

        return SimpleNamespace(
            center=(cx, cz), base_r=base_r, cone_angle=cone_angle, cone_end=cone_end,
            alpha=alpha, arc_end=arc_end, fillet_start=fillet_start, fillet_z=fillet_z,
            z_dome=fillet_z + 0.1, z_tip=p.neck_z + p.tip_l,
        )  # fmt: skip


SIZES: dict[str, SnapParams] = {  # the table's rows. NOT TESTED YET: starting values for the first prints
    "S": SnapParams(opening_d=3, neck_d=2.3, to_neck=0.8, tip_l=1.5, front_t=0.4, arm_l=2.4, tooth_w=1.6),
    "M": SnapParams(opening_d=4, neck_d=3.3, to_neck=0.8, tip_l=1.6),
    "L": SnapParams(opening_d=6, neck_d=5.3, to_neck=1.0, tip_l=1.7, arm_h=1.8, tooth_w=2.4),
}


def print_table(variants: dict[str, SnapParams] = SIZES) -> None:
    """Sizes side by side, one parameter per line."""
    print("".ljust(15) + "".join(name.rjust(8) for name in variants))
    for f in fields(SnapParams):
        print(f.name.ljust(15) + "".join(f"{getattr(row, f.name):g}".rjust(8) for row in variants.values()))


def _params(variant: str | SnapParams, overrides: dict) -> SnapParams:
    return replace(SIZES[variant] if isinstance(variant, str) else variant, **overrides)


# %% Profiles: half sections, drawn as (radius, z) and revolved around Z
def _angle(center: tuple, point: tuple) -> float:
    return degrees(atan2(point[1] - center[1], point[0] - center[0])) % 360


def _pin(p: SnapParams) -> Part:
    q, r, f = p.profile(), p.groove_r, p.head_fillet
    a0, a1 = _angle(q.center, q.cone_end), _angle(q.center, q.arc_end)
    edges = [
        Line((0, 0), (q.base_r, 0)),
        Line((q.base_r, 0), q.cone_end),
        CenterArc(q.center, r, a0, a1 - a0),
        CenterArc((p.head_r - f, q.fillet_z), f, -degrees(q.alpha), degrees(q.alpha)),
        Line((p.head_r, q.fillet_z), (p.head_r, q.z_dome)),
        EllipticalCenterArc((p.tip_flat_r, q.z_dome), p.head_r - p.tip_flat_r, q.z_tip - q.z_dome, 0, arc_size=90),
        Line((0, q.z_tip), (0, 0)),
    ]
    if p.tip_flat_r:
        edges.append(Line((p.tip_flat_r, q.z_tip), (0, q.z_tip)))
    if hypot(q.fillet_start[0] - q.arc_end[0], q.fillet_start[1] - q.arc_end[1]) > 1e-5:
        edges.append(Line(q.arc_end, q.fillet_start))
    return revolve(Plane.XZ * make_face(edges), Axis.Z)


def _pocket_profile(p: SnapParams, beta: float) -> tuple[Sketch, float]:
    """Half section of the hole for the pin, and the cone angle of its mouth.

    Opening down (beta < 0): the hole's round end becomes a ceiling. The part that would be too flat
    to print is replaced by two lines that touch the dome: a corner that points up (at -90: a cone).
    """
    q = p.profile()
    r, flat, z0 = p.opening_d / 2, p.tip_flat_r, q.z_dome  # the end: a quarter ellipse (a wide, b high) that starts
    a, b = r - flat, q.z_tip + p.tip_gap - z0  # at (r, z0) and ends at the flat part
    tilt, gamma = radians(max(0, -beta)), radians(p.overhang)

    # the direction a dome point faces: 0 = sideways, 90° = along the axis. Too flat between lo and hi:
    lo = max(0, tilt - gamma)
    hi = 2 * atan(sin(tilt) / cos(gamma)) if tilt < gamma else tilt + gamma
    t = lambda psi: atan2(b * sin(psi), a * cos(psi))  # ellipse parameter of the point facing psi
    on = lambda psi: (flat + a * cos(t(psi)), z0 + b * sin(t(psi)))
    reach = lambda psi: flat * cos(psi) + hypot(a * cos(psi), b * sin(psi))  # distance of the tangent line facing psi
    ellipse = lambda start, end: EllipticalCenterArc((flat, z0), a, b, degrees(start), arc_size=degrees(end - start))

    base_r = q.base_r + p.mouth_gap
    edges = [Line((0, 0), (base_r, 0)), Line((base_r, 0), (r, p.front_t)), Line((r, p.front_t), (r, z0))]
    if hi - lo < radians(1):
        edges.append(ellipse(0, radians(90)))
        z_end, end_r = z0 + b, flat
    else:
        if lo > radians(0.5):
            edges.append(ellipse(0, t(lo)))
        else:
            lo = 0
        if hi < radians(89):  # two lines, then the rest of the dome
            det = sin(hi - lo)
            corner = ((reach(lo) * sin(hi) - reach(hi) * sin(lo)) / det, z0 + (reach(hi) * cos(lo) - reach(lo) * cos(hi)) / det)
            edges += [Line(on(lo), corner), Line(corner, on(hi)), ellipse(t(hi), radians(90))]
            z_end, end_r = z0 + b, flat
        else:  # a cone with a small flat end: up to Ø2 bridges fine, and a sharp cone would go much deeper
            end_r = min(1.0, (reach(lo) - b * sin(lo)) / cos(lo))  # second value: where the line is as high as the dome
            z_end = z0 + (reach(lo) - end_r * cos(lo)) / sin(lo)
            edges.append(Line(on(lo), (end_r, z_end)))
    if end_r > 0:
        edges.append(Line((end_r, z_end), (0, z_end)))
    edges.append(Line((0, z_end), (0, 0)))
    return make_face(edges), atan((base_r - r) / p.front_t)


# %% The socket's shape
def _arm_z(p: SnapParams, beta: float) -> float:
    """Depth of the arm's middle: at the tooth. Near ±90, where the arm lies flat behind the front wall,
    a bit deeper if it needs the room. (The tooth stays where the pin wants it.)"""
    return max(p.tooth_z, p.front_t + (p.arm_h / 2 + p.gap_front) * abs(sin(radians(beta))))


def _arm_plane(p: SnapParams, beta: float) -> Plane:
    """The plane the arms lie in. Local x: bending, y: towards the root, z: print-up. Origin: near the tooth."""
    b = radians(beta)
    return Plane((0, 0, _arm_z(p, beta)), x_dir=(-1, 0, 0), z_dir=(0, cos(b), -sin(b)))


def _roof_angle(p: SnapParams, beta: float, mouth_angle: float) -> float:
    """Half angle of the roof (teardrop) on the hole, in degrees. 0 = round is fine.

    A wall facing `around` degrees from the top and `slope` along the axis is too flat when
    cos(around)·cos(slope)·cos(beta) - sin(slope)·sin(beta) > cos(overhang). Solved for `around`.
    """
    b, needed = radians(beta), 0.0
    for slope in (0.0, mouth_angle):  # the hole, and its cone-shaped mouth
        width = cos(slope) * cos(b)
        if width > 1e-9:
            c = (cos(radians(p.overhang)) + sin(slope) * min(0.0, sin(b))) / width
            needed = max(needed, acos(max(min(c, 1.0), 0.0)))
    return degrees(needed) if needed > radians(3) else 0.0


def _pocket(p: SnapParams, beta: float) -> Part:
    """The hole for the pin: round, with a roof where it would be too flat to print."""
    half, mouth_angle = _pocket_profile(p, beta)
    half = Plane.XZ * half
    roof = _roof_angle(p, beta, mouth_angle)
    if not roof:
        return revolve(half, Axis.Z)
    # Revolve everything but the top. The gap is closed by extruding the two open ends until they
    # meet above the middle (at x = 0): flat walls that continue the round ones without an edge.
    # All pieces share complete faces, which is the easiest case for a boolean.
    side = Rot(Z=90 + roof) * half
    round_part = revolve(side, Axis.Z, 360 - 2 * roof)
    wall = extrude(side, amount=4 * p.opening_d, dir=(cos(radians(roof)), sin(radians(roof)), 0))
    wall = split(wall, Plane.YZ, keep=Keep.BOTTOM)  # x < 0
    return round_part + [wall, mirror(wall, Plane.YZ)]


def _box(x: tuple, y: tuple, z: tuple) -> Part:
    """A box from its limits: (from, to) for each axis."""
    return Pos(*((lo + hi) / 2 for lo, hi in (x, y, z))) * Box(*(hi - lo for lo, hi in (x, y, z)))


def _tooth_ring(p: SnapParams) -> Part:
    """The groove's shape as a ring around the pin: a round nose, then slopes out into the arm."""
    r, a = p.groove_r - p.tooth_gap, p.profile().alpha
    cx, out = p.neck_d / 2 + p.groove_r, p.slot_x + 2
    x, dz = cx - r * cos(a), r * sin(a)
    dz_out = dz + (out - x) / tan(a)
    ring = [
        CenterArc((cx, p.tooth_z), r, 180 - degrees(a), 2 * degrees(a)),
        Line((x, p.tooth_z - dz), (out, p.tooth_z - dz_out)),
        Line((out, p.tooth_z - dz_out), (out, p.tooth_z + dz_out)),
        Line((out, p.tooth_z + dz_out), (x, p.tooth_z + dz)),
    ]
    return revolve(Plane.XZ * make_face(ring), Axis.Z)


def _arm_parts(p: SnapParams, beta: float) -> SimpleNamespace:
    """One side (x < 0): the .slot to cut away, and what stays in it: .arm, .bridge and .tooth."""
    arms = _arm_plane(p, beta)
    b, far = radians(beta), 100.0
    x0, x1, h = p.arm_x, p.arm_x + p.arm_t, p.arm_h / 2
    free_end, end_gap = -p.tooth_w / 2, p.gap_xy + 0.1
    behind = lambda z: _box((-far, far), (-far, far), (z, far))  # everything deeper than z

    slot_h = h + p.gap_z
    slot = arms * _box((p.slot_in, p.slot_x), (free_end - end_gap, p.arm_l), (-slot_h, slot_h)) & behind(p.front_t)

    # the arm: an outline with fillets at the root, extruded up. It goes 1 mm into the wall
    f, y_root = p.root_fillet, p.arm_l
    outline = Pos((x0 + x1) / 2, (free_end + y_root + 1) / 2) * Rectangle(p.arm_t, y_root + 1 - free_end)
    for x, s in ((x0, -1), (x1, 1)):
        outline += Pos(x + s * f / 2, y_root + (1 - f) / 2) * Rectangle(f, 1 + f) - Pos(x + s * f, y_root - f) * Circle(f)
    gap = p.gap_xy * cos(b) + p.gap_front * abs(sin(b))  # to the front wall: beside it at 0, above it at ±90
    arm = arms * extrude(Pos(0, 0, -h) * outline, amount=2 * h) & behind(p.front_t + gap)

    # the bridge: the arm's first layer goes on to the wall, so it doesn't start in mid-air
    bridge = arms * _box((x0, x1), (free_end - end_gap - 1, 0), (-h, -h + p.bridge_t)) & behind(p.front_t - 0.05)

    # the tooth: a piece of the ring. It starts above the bridge's layer and grows out of the arm at a
    # printable slope. Its top needs no slope
    z_start = -h + p.bridge_t
    z_in = min(z_start + x0 * tan(radians(p.overhang)), h - 0.01)  # the slope's height at x_in
    x_in = x0 - (z_in - z_start) / tan(radians(p.overhang))
    section = Polygon((x1 - 0.1, h), (x_in, h), (x_in, z_in), (x0, z_start), (x1 - 0.1, z_start), align=None)
    tooth = _tooth_ring(p) & arms * extrude(Plane.XZ * section, amount=p.tooth_w / 2, both=True) & behind(p.front_t + gap)
    y_max = sqrt((p.opening_d / 2) ** 2 - p.slot_in**2) - p.gap_xy  # when tilted, its corners would touch the hole's wall
    tooth &= _box((-far, far), (-y_max, y_max), (-far, far))
    return SimpleNamespace(slot=slot, arm=arm, bridge=bridge, tooth=tooth)


def _arm_h_needed(p: SnapParams, beta: float) -> float:
    """Opening up (beta > 0): the tooth's working face points down, and the slope that starts above the
    bridge must not reach it. Checked at both ends of the face."""
    q, needed = p.profile(), 0.0
    for x, z in (q.arc_end, q.fillet_start):
        depth = (z - _arm_z(p, beta)) * sin(radians(beta))  # how far below the arm's middle
        if depth > 0:
            needed = max(needed, 2 * (depth + (p.arm_x - x) * tan(radians(p.overhang)) + p.bridge_t))
    return needed


@lru_cache(maxsize=64)  # asking for the same socket again costs nothing
def _negative(p: SnapParams, beta: float) -> Part:
    """What to cut away: the pin's hole + 2 slots - (2 arms with their teeth and bridges)."""
    if not -90 <= beta <= 90:
        raise ValueError(f"snap fit: beta {beta} must be between -90 (opening down) and 90 (opening up)")
    if (shift := _arm_z(p, beta) - p.tooth_z) > 0.15:
        raise ValueError(f"snap fit: arm_h {p.arm_h} doesn't fit behind the front wall at beta {beta:g}: to_neck must be at least {p.to_neck + shift - 0.15:.2f}")
    if (needed := _arm_h_needed(p, beta)) > p.arm_h + 1e-6:
        raise ValueError(f"snap fit: arm_h {p.arm_h} must be at least {needed:.2f} at beta {beta:g}: the slope under the tooth cuts off the face that holds the pin")
    side = _arm_parts(p, beta)
    cut = side.slot - [side.arm, side.bridge]
    negative = _pocket(p, beta) + [cut, mirror(cut, Plane.YZ)]
    return negative - [side.tooth, mirror(side.tooth, Plane.YZ)]


@lru_cache(maxsize=64)
def _block(p: SnapParams, beta: float) -> Part:
    """The smallest cuboid that has `wall` around the negative. Its front is the mating face."""
    bb, w = _negative(p, beta).bounding_box(), p.wall
    return _box((bb.min.X - w, bb.max.X + w), (bb.min.Y - w, bb.max.Y + w), (0, bb.max.Z + w))


# %% The components
class SnapPin(BasePartObject):
    """The pin, pointing to +Z. Origin: center of its base. Joint: "mate" at the origin."""

    def __init__(
        self,
        variant: str | SnapParams = "M",
        *,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        p = _params(variant, overrides)
        super().__init__(part=_pin(p), rotation=rotation, align=align, mode=mode)
        self.p = p
        self.label, self.color = f"snap pin {variant if isinstance(variant, str) else 'custom'}", Color("orange")
        RigidJoint("mate", self, Location())


class SnapSocketNegative(BasePartObject):
    """What to cut out of a part to get the socket: `part -= place * SnapSocketNegative("M", beta=0)`.

    Origin: center of the opening, on the part's face, Z going into the part. Joint: "mate" at the origin.
    Inside `with BuildPart():` it subtracts by itself.
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        beta: float = 0.0,
        *,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.SUBTRACT,
        **overrides: float,
    ):
        p = _params(variant, overrides)
        super().__init__(part=_negative(p, beta), rotation=rotation, align=align, mode=mode)
        self.p, self.beta = p, beta
        self.label = f"snap socket negative {variant if isinstance(variant, str) else 'custom'} b{beta:g}"
        self.color = Color("tomato")
        RigidJoint("mate", self, Location())


class SnapSocket(BasePartObject):
    """A block with the socket in it and the least wall around. Is there enough material in your part?

    Origin and joint as SnapSocketNegative.
    Helper: block(), the cuboid without the socket. What sticks out of your part is missing:
            missing = place * SnapSocket("M", beta=0).block() - part
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        beta: float = 0.0,
        *,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        p = _params(variant, overrides)
        super().__init__(part=_block(p, beta) - _negative(p, beta), rotation=rotation, align=align, mode=mode)
        self.p, self.beta = p, beta
        self.label = f"snap socket {variant if isinstance(variant, str) else 'custom'} b{beta:g}"
        self.color = Color("steelblue")
        RigidJoint("mate", self, Location())

    def block(self) -> Part:
        return self.location * _block(self.p, self.beta)


def snapfit(variant: str | SnapParams = "M", beta: float = 0.0, **overrides: float) -> SimpleNamespace:
    """The whole joint: .pin, .socket_negative, .socket. All in the same frame, already assembled."""
    return SimpleNamespace(
        pin=SnapPin(variant, **overrides),
        socket_negative=SnapSocketNegative(variant, beta, **overrides),
        socket=SnapSocket(variant, beta, **overrides),
    )


# %% Placement
def mate_location(
    point: VectorLike,
    insert: VectorLike,
    print_up: VectorLike = (0, 0, 1),
    arm_dir: VectorLike | None = None,
) -> tuple[Location, float]:
    """Where to put the joint in your design, and the socket's beta. Turns the arms flat for printing.

    point     center of the opening, on the face where the parts touch
    insert    the way the pin goes in (into the socket's part)
    print_up  the way up when the SOCKET's part is printed, in the same coordinates
    arm_dir   only for beta = ±90 (any direction works there): where the arms' roots should be

        place, beta = mate_location((10, 0, 5), insert=(0, 0, -1))
        bottom -= place * SnapSocketNegative("M", beta=beta)
        lid    += place * SnapPin("M")
    """
    z, up = Vector(*insert).normalized(), Vector(*print_up).normalized()
    beta = -degrees(asin(max(-1.0, min(1.0, up.dot(z)))))
    if abs(beta) > 89.99:
        beta = 90.0 if beta > 0 else -90.0
        root = Vector(*arm_dir) if arm_dir is not None else Plane((0, 0, 0), z_dir=z).x_dir
        root = root - z * root.dot(z)  # the part of it that lies flat
        if root.length < 1e-6:
            raise ValueError("snap fit: arm_dir must not point along the pin")
        y = root.normalized() * (1 if beta > 0 else -1)
    else:
        y = (up - z * up.dot(z)).normalized()
    return Location(Plane(Vector(*point), x_dir=y.cross(z), z_dir=z)), round(beta, 6) + 0.0  # + 0.0: no "-0.0"


def print_location(beta: float) -> Location:
    """Turns a socket from the joint's frame to the way it's printed: `print_location(45) * socket`."""
    b = radians(beta)
    return Location(Plane((0, 0, 0), x_dir=(-1, 0, 0), z_dir=(0, cos(b), -sin(b)))).inverse()


# %% Preview: runs in the console and as a script, NOT when another file imports this one
if __name__ == "__main__":
    from ocp_vscode import show

    print_table()
    objs, names = [], []
    for i, beta in enumerate((90, 45, 0, -45, -90)):  # in the printing direction, the pin above its socket
        joint, place = snapfit("M", beta), Pos(i * 15, 0, 0) * print_location(beta)
        cut = _box((-20, 20), (-20, 20), (-20, 20)) & _arm_plane(joint.socket.p, beta).location * _box((-20, 20), (-20, 20), (-20, 0))
        objs += [place * joint.socket, place * joint.pin, Pos(0, 15, 0) * place * (joint.socket & cut), Pos(0, 30, 0) * place * joint.socket_negative]
        names += [f"socket {beta}", f"pin {beta}", f"cut open {beta}", f"negative {beta}"]
    show(*objs, names=names)


# %% Export: the three bodies of every size as STEP, for other CAD programs
if __name__ == "__main__":
    EXPORT = False  # True: export on every run
    if EXPORT:
        from pathlib import Path

        OUT = Path(__file__).resolve().parents[1] / "out"
        OUT.mkdir(exist_ok=True)
        for name in SIZES:
            for beta in (0, 90, -90):
                joint = snapfit(name, beta)
                bodies = Compound(label=f"snapfit {name} b{beta}", children=[joint.pin, joint.socket_negative, joint.socket])
                export_step(bodies, OUT / f"snapfit_{name}_b{beta}.step")
    else:
        print("export skipped: EXPORT = False")

# %%
