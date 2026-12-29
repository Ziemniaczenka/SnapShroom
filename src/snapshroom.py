"""SnapShroom: a parametric snap fit for 3D printing. A round pin, and a socket with two flexing arms.

    SnapPin("M")                        the pin: the same for every printing direction
    SnapSocketNegative("M", beta=45)    subtract it from your part: that makes the socket
    SnapSocket("M", beta=45)            a block with the socket in it: shows the room it needs
    snapfit("M", beta=45)               all three at once
    SnapPin("M", neck_d=3.2)            a row of the table + overrides
    SnapDoublePin("M")                  a loose pin for two sockets, printed lying on its flat side
    SnapPin("L", shaft_l=6)             a dowel: a round shaft before the snap carries bending. The socket
                                        needs the same shaft_l: SnapSocketNegative("L", 0, shaft_l=6)

THE FRAME, shared by all bodies (so a pin and its socket go to the same place):
    origin  pin axis, on the face where the two parts touch
    Z       insertion direction: the pin points to +Z, the socket is at z > 0
    X       the arms bend along X (always horizontal when printing)

BETA, the angle the SOCKET is printed at (the pin doesn't care):
     90  opening faces up, the pin goes down into it
      0  opening faces sideways
    -90  opening lies on the build plate
In the frame above, print-up is (0, cos beta, -sin beta). mate_location() works it out for you.

The arms always lie flat when printing, so they bend within the layers at every beta. Only the tooth
and the opening turn with beta.

IN A DESIGN:
    from snapshroom import SnapPin, SnapSocketNegative, mate_location

    place, beta = mate_location((10, 0, 5), insert=(0, 0, -1), print_up=(0, 0, 1))
    bottom -= place * SnapSocketNegative("M", beta=beta)
    lid += place * SnapPin("M")

After changing this file or the table: run the tests (pytest). For printing: tools/test_bodies.py.

Cells: Setup → The table → Profiles → The socket's shape → The components → Placement → Preview → Export.
"""

# %% Setup
import warnings
from dataclasses import dataclass, fields, replace
from functools import lru_cache
from math import acos, asin, atan, atan2, ceil, cos, degrees, hypot, inf, radians, sin, sqrt, tan
from types import SimpleNamespace

import numpy as np
from build123d import *


LAYER = 0.2  # the printing layers the socket is made for. Thinner ones work too
SHAFT_CHAMFER = 0.5  # a dowel's root: a 45° chamfer, stronger than a corner. Its bore's mouth: 0.1 wider
DOWEL_FLAT = 0.3  # a dowel printed lying (SnapDoublePin): its flat side, so deep. The bore still holds it all around
SIDE_AIR = 0.05  # the side wall stays at least this far beyond the arm's furthest bend: every printed M and L had it
STAND_L = 0.6  # a stand under the arm (stand > 0): so far it reaches under the arm, from its free end
POST_L = 0.8  # a post under the arm (post > 0): so long along the arm, from its free end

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
    groove_r: float = 0.4  # radius at the neck. The tooth's round nose follows it: bigger = a longer tooth along the pin
    release_angle: float = 60.0  # alpha: slope under the head, from the pin's axis. 90 = round groove only
    head_fillet: float = 0.15  # edge between that slope and the head
    head_l: float = 0.1  # the head's straight part, at full radius, between the fillet and the tip's round edge
    fit: float = 0.05  # the head's radius is this much smaller than the opening's
    shaft_l: float = 0.0  # a dowel: a round shaft this long between the mating face and the snap, as thick as the
    #   pin's base. It carries bending, the snap only holds along the pin. The socket gets as much deeper. 0 = no shaft

    # --- ARMS. They decide the socket's depth at beta = 0, and how long the joint stays tight:
    #     force ~ bend · arm_h · arm_t³ / arm_l³     strain ~ bend · arm_t / arm_l²
    #     A PETG arm of 0.8 x 2.5 springs back about 0.2 mm. The rest of its first bend stays
    arm_t: float = 0.8  # thickness, the bending direction. 0.4 nozzle: 0.8 (2 lines) to 1.2 (3 lines)
    arm_h: float = 2.0  # height when printing, at beta = 0. More force for the same strain
    arm_h90: float = 2.0  # the same at beta = ±90, where it costs depth. Between: a mix of both. Too low: the
    #   pin drags the tooth along instead of pushing it aside
    arm_l: float = 2.5  # from the tooth to the root, at beta = 0, where it costs depth
    arm_l90: float = 2.5  # the same at beta = ±90, where it costs only room beside the socket. Between: a mix
    tooth_w: float = 2.0  # width of the tooth along the arm
    root_fillet: float = 0.3

    # --- FIT
    preload: float = 0.3  # at beta = 0: the arm stays bent this much when the joint is closed, and presses the pin in.
    #   The short arm at 0 loses part of it after the first click: with 0.2 the pin turned, with 0.35 it held strongly
    preload90: float = 0.2  # the same at ±90, where the arm is longer and keeps it. More makes the first push harder,
    #   and the first push is what breaks things at 90. Between: a mix
    tooth_gap: float = 0.05  # between the tooth's nose and the neck, when closed: the tooth rests on the steep slope under
    #   the head. More puts it higher, on the head's round edge: a flatter contact that holds less (plate 10)
    mouth_gap: float = 0.10  # around the pin's cone, in the front wall
    tip_gap: float = 0.3  # behind the pin's tip
    gap_side: float = 0.6  # least air from the arm to the side wall. Where the arm bends further (more preload), the
    #   slot gets wider by itself: SIDE_AIR beyond the furthest bend. The wall stops the arm before it stays bent
    shaft_gap: float = 0.05  # around a dowel's shaft, in its bore. Where the bore gets a roof, up to 15 % more upwards.
    #   0.1 let the dowel pivot (plate 8), 0.05 not when printed lying (plate 9)

    # --- PRINTING (heights: whole layers of 0.2). Too little air and the arms fuse with the case
    overhang: float = 30.0  # gamma: flattest slope that prints without support, from horizontal
    gap_top: float = 0.8  # air above the arm: the ceiling sags
    gap_bottom: float = 0.6  # air below the arm
    gap_front: float = 0.4  # air between the arm and the front wall with the opening up (beta > 0): the wall is above
    #   the arm. More air puts the arm deeper, so its upper edge comes closer to the tooth: see first_touch
    gap_front_down: float = 0.6  # the same with the opening down (beta < 0): the wall is below the arm
    gap_xy: float = 0.4  # between the arm's free end and the wall, when printed side by side
    bridge_t: float = 0.2  # one layer. The arm's lowest layer is a bridge from the root to the wall, the rest is
    #   built on it. It should break off the wall at the first use: until then, the arm can't bend freely.
    #   Best: your layer height, then it's always one layer. 0.2 is safe for every layer up to 0.2. Thinner than
    #   a layer, it disappears at some heights, and the arm is printed in mid-air
    bridge_w: float = 0.8  # its width, never more than arm_t. 0.8 = two lines, and the slicer makes each one part of
    #   the loop around the hole beside it: it starts on the wall. One line (up to 0.6) is a path of its own that
    #   starts in mid-air at the wall's edge: at 0 it printed badly (plate 4). For arms thicker than 1.3 it gets
    #   wider by itself, so the arm's outer lines still have something to lie on
    bridge_l: float = 0.0  # at least so long from the arm's free end to the wall: a longer bridge gives way more easily, and
    #   until it breaks a straight push at 90 jams the tooth (plate 17). Costs only room beyond the arm's end, no depth.
    #   Opening up down to 60 there's room for 2.5, at 45 the front wall ends it at 1.4, towards 0 hardly any. An
    #   experiment (plate 18). 0 = the air there: 0.5
    beam: float = 0.5  # only near beta = 0 (up to ±30): first a beam this wide beside the hole, then the ceiling on
    #   top of it, across the arms. Everywhere else, or with 0: the ceiling is laid along the arms
    rib: float = 0.4  # only near ±90 (from ±60): a rib under the arm's free end, this far below it, so the pin can't
    #   push the arm down. 0.4 = two layers of air: one layer can fuse. 0 = no rib
    post: float = 0.0  # instead of the bridge across to the wall: a post under the arm's free end, this wide, under its
    #   inner edge (the arm bends away from it). The bridge ends at the arm's end, and the first push shears the arm off
    #   the post's top. Then no rib. 0 = the bridge (since plate 2). The user's idea (plate 12), M's since 1.1: tied to the
    #   wall, its arms at 90 broke when two pins were pushed straight in, 6 of 16, on the post 0 of 16 (plates 18, 19).
    #   Only from about 15 up and near -90 is it a real post: between 0 and -60 the front wall holds the arm's end
    stand: float = 0.0  # instead of the bridge across to the wall: a stand in the slot's corner under the arm's free end,
    #   with this much air between, like a slicer's support. The arm's first layer sags onto it and should come off
    #   easily. It's the rib as well. One layer: 0.2. An experiment (plate 18). 0 = the bridge
    first_touch: float = 0.25  # opening up (beta > 0): the pin's head must first touch the tooth at least this far below
    #   the arm's upper edge. Closer to the arm's last layers, the arm turns aside or its teeth get squashed
    first_touch_max: float = 0.55  # ... and from 80 on a warning beyond this: 0.60 failed at 90 (plate 7). Towards 0 the
    #   first touch gets deeper by itself (M: 0.74 at 45), and that works
    wall: float = 0.8  # least material around the socket

    def __post_init__(self):  # checks every row AND every override
        def need(ok: bool, message: str):
            if not ok:
                raise ValueError(f"snap fit: {message}")

        need(0 < self.overhang < 60, f"overhang {self.overhang} must be between 0 and 60")
        need(10 <= self.release_angle <= 90, f"release_angle {self.release_angle} must be between 10 and 90")
        need(self.click > 0.1, f"the tooth bites only {self.click:.2f}: make neck_d {self.neck_d} smaller or opening_d {self.opening_d} bigger")
        need(self.tooth_gap < self.groove_r, f"tooth_gap {self.tooth_gap} must be smaller than groove_r {self.groove_r}")
        need(min(self.preload, self.preload90) >= 0, f"preload {self.preload} and preload90 {self.preload90} must not be negative")
        need(self.head_fillet < self.head_r, f"head_fillet {self.head_fillet} is bigger than the head")
        need(self.head_l >= 0.05, f"head_l {self.head_l} must be at least 0.05")
        need(self.to_neck > self.groove_r, f"to_neck {self.to_neck} must be bigger than groove_r {self.groove_r}")
        need(min(self.arm_h, self.arm_h90) / 2 - self.bridge_t > 0.2, f"arm_h {self.arm_h} / {self.arm_h90} leaves no room for a tooth above the bridge")
        for name, gap in (("gap_top", self.gap_top), ("gap_bottom", self.gap_bottom)):
            need(self.arm_h / 2 + gap < 0.93 * self.opening_d / 2, f"arm_h {self.arm_h} with {name} {gap} is too high for opening_d {self.opening_d}")
        for name in ("gap_front", "gap_front_down"):
            need(getattr(self, name) > 0.3, f"{name} {getattr(self, name)} is too small: the arms would fuse with the front wall")
        need(self.gap_side >= 0.4, f"gap_side {self.gap_side} must be at least 0.4: closer, the arm fuses with the wall")
        need(self.bridge_w >= 0.3, f"bridge_w {self.bridge_w} must be at least 0.3")
        need(self.rib == 0 or LAYER <= self.rib < min(self.gap_bottom, self.gap_front_down), f"rib {self.rib} must be 0 or from {LAYER} to less than the air under the arm")
        need(self.post == 0 or 0.3 <= self.post <= self.bridge + 1e-9, f"post {self.post} must be 0 (the bridge) or from 0.3 to the bridge's width {self.bridge:.2f}")
        need(self.bridge_l >= 0, f"bridge_l {self.bridge_l} must not be negative")
        need(self.stand == 0 or LAYER <= self.stand < min(self.gap_bottom, self.gap_front_down), f"stand {self.stand} must be 0 or from {LAYER} to less than the air under the arm")
        need(sum(value > 0 for value in (self.post, self.stand, self.bridge_l)) <= 1, "only one of post, stand and bridge_l: each replaces the bridge to the wall. M has a post: set post=0 for another")
        need(self.tooth_w / 2 + self.gap_xy < self.opening_d / 2, f"tooth_w {self.tooth_w} is too wide for opening_d {self.opening_d}")
        for name in ("arm_l", "arm_l90"):
            need(getattr(self, name) > self.tooth_w / 2 + self.root_fillet, f"{name} {getattr(self, name)} is shorter than the tooth")
            need(getattr(self, name) > self.arm_t, f"{name} {getattr(self, name)} must be longer than arm_t {self.arm_t}")
        most = self.click + max(self.preload, self.preload90)
        need(self.lead_in > most + 0.1, f"lead_in {self.lead_in} is too narrow: the arms would land on the tip's flat end")
        z_dome = self.profile().z_dome
        need(self.neck_z + self.tip_l > z_dome + 0.2, f"tip_l {self.tip_l} must be bigger than {z_dome + 0.2 - self.neck_z:.2f}")
        need(self.shaft_l == 0 or self.shaft_l >= 2 * SHAFT_CHAMFER, f"shaft_l {self.shaft_l} must be 0 (no dowel) or at least {2 * SHAFT_CHAMFER}")
        need(self.shaft_gap >= 0, f"shaft_gap {self.shaft_gap} must not be negative")

    # derived values: properties, never stored
    @property
    def head_r(self) -> float:
        return self.opening_d / 2 - self.fit

    @property
    def tip_flat_r(self) -> float:
        """Radius of the tip's flat end. 0 = a full dome."""
        return max(0.0, self.head_r - self.lead_in)

    @property
    def neck_z(self) -> float:  # from the snap's front: the mating face, or the end of a dowel's shaft
        return self.front_t + self.to_neck

    @property
    def shaft_r(self) -> float:
        """A dowel's shaft: as thick as the pin's base, its widest point."""
        return self.profile().base_r

    @property
    def nose_r(self) -> float:
        """How close the tooth's nose comes to the axis, without a pin. In the closed joint the arm is bent
        by `preload`, and the nose stays `tooth_gap` away from the neck."""
        return self.neck_d / 2 + self.tooth_gap - self.preload

    @property
    def tooth_z(self) -> float:
        """The tooth sits a bit deeper than the neck, so it rests on the slope under the head, not in
        the bottom of the groove. That's what pulls the pin in, and takes up some wear."""
        return self.neck_z + self.tooth_gap / sin(self.profile().alpha)

    @property
    def click(self) -> float:
        """How far the arm moves from the closed position until the head passes."""
        return self.head_r - self.neck_d / 2 - self.tooth_gap

    @property
    def bite(self) -> float:
        """How far the arm bends in all when the head passes. At beta: at(beta).bite"""
        return self.click + self.preload

    def arm_height(self, beta: float) -> float:
        return self.arm_h * cos(radians(beta)) ** 2 + self.arm_h90 * sin(radians(beta)) ** 2

    def arm_length(self, beta: float) -> float:
        return self.arm_l * cos(radians(beta)) ** 2 + self.arm_l90 * sin(radians(beta)) ** 2

    def at(self, beta: float) -> "SnapParams":
        """The values a socket at beta is drawn with: preload and preload90 mixed, and the slot as wide as the arm's
        bend needs there. The pin doesn't change. Calling it again changes nothing."""
        c = cos(radians(beta)) ** 2
        preload = round(self.preload * c + self.preload90 * (1 - c), 9)
        gap = max(self.gap_side, round(self.click + preload + SIDE_AIR, 9))
        if preload == self.preload == self.preload90 and gap == self.gap_side:
            return self
        return replace(self, preload=preload, preload90=preload, gap_side=gap)

    @property
    def bridge(self) -> float:
        """The bridge's real width: bridge_w, but never wider than the arm, nor more than 0.5 narrower."""
        return min(self.arm_t, max(self.bridge_w, self.arm_t - 0.5))

    @property
    def arm_x(self) -> float:
        """Inner face of the arm. Not exactly at the opening's radius: touching faces break booleans."""
        return self.opening_d / 2 + 0.05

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
            z_dome=fillet_z + p.head_l, z_tip=p.neck_z + p.tip_l,
        )  # fmt: skip


SIZES: dict[str, SnapParams] = {  # the table's rows. What was printed, and how it went: docs/test_prints.md
    # the pin: plate 8's groove, deep enough for the strong step and for the long arms at ±90
    # preload: more at 0, where the short arm loses part of it (plates 10 and 11). At ±90 what works there since plate 8,
    #   M a bit more (53 got weaker at 90). M on a post since 1.1 (97, plate 19), L still on the bridge: it never broke (99).
    #   S at 0: also taller and a bit longer arms (54 and 59 got weaker after many clicks)
    "S": SnapParams(opening_d=3, neck_d=2.2, to_neck=1.0, tip_l=1.9, front_t=0.4, arm_h=1.5, arm_h90=1.5, arm_l=2.25, arm_l90=3.1, tooth_w=1.6, preload=0.3, preload90=0.15, gap_top=0.6),
    "M": SnapParams(opening_d=4, neck_d=3.1, to_neck=1.1, tip_l=2.0, front_t=0.4, groove_r=0.55, arm_l90=3.2, preload90=0.25, post=0.4),
    "L": SnapParams(opening_d=6, neck_d=5.1, to_neck=1.1, tip_l=2.1, front_t=0.4, groove_r=0.55, arm_h=2.4, arm_h90=2.4, arm_l90=3.2, tooth_w=2.4),
}
# the strong step: F ("firm") after the size, the same pins. At 0 more preload (49 and 58 held strongly with 0.35, plate 11).
#   At ±90 more preload and taller arms, up to the old Fusion socket's depth (4.4 at -90). Strong from taller arms, not
#   thicker: thicker ones strain their root more (38, plate 8).
#   MF keeps the bridge it was printed with: with M's post it wasn't tried. No strong S: SF (plate 12) was barely
#   stronger than S and lost its force at 0
SIZES |= {
    "MF": replace(SIZES["M"], preload=0.35, preload90=0.3, arm_h90=2.6, post=0.0),
    "LF": replace(SIZES["L"], preload=0.35, preload90=0.3, arm_h90=2.6),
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


def _snap(p: SnapParams) -> SnapParams:
    """The same without a dowel's shaft: the snap is drawn without it, and then moved deeper by shaft_l."""
    return replace(p, shaft_l=0.0)


def _pin(p: SnapParams, root: bool = True) -> Part:
    """The pin. A dowel: its shaft first, with a chamfer at the root (root=False: none, for a double pin)."""
    if s := p.shaft_l:
        r, c = p.shaft_r, SHAFT_CHAMFER if root else 0.0
        corner = [(r + c, 0), (r, c)] if c else [(r, 0)]
        shaft = revolve(Plane.XZ * Polygon((0, 0), *corner, (r, s), (0, s), align=None), Axis.Z)
        return shaft + Pos(0, 0, s) * _pin(_snap(p))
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
        if hi < radians(92):  # two lines, then the rest of the dome (from 89° on there's no rest: a flat end)
            hi = radians(90) if hi > radians(89) else hi
            det = sin(hi - lo)
            corner = ((reach(lo) * sin(hi) - reach(hi) * sin(lo)) / det, z0 + (reach(hi) * cos(lo) - reach(lo) * cos(hi)) / det)
            edges += [Line(on(lo), corner), Line(corner, on(hi))]
            if hi < radians(90):
                edges.append(ellipse(t(hi), radians(90)))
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

@lru_cache(maxsize=256)
def _room(p: SnapParams, beta: float) -> SimpleNamespace:
    """Where the arm is, and the slot around it.

    .plane is the plane the arms lie in. Local x: bending, y: towards the root, z: print-up. Origin: on
    the pin's axis, at the depth .arm_z. .h (half the arm's height), .floor and .ceiling count from there.
    """
    p = p.at(beta)
    if s := p.shaft_l:  # a dowel: the snap's room, moved deeper
        m = _room(_snap(p), beta)
        plane = Plane(m.plane.origin + Vector(0, 0, s), x_dir=m.plane.x_dir, z_dir=m.plane.z_dir)
        return SimpleNamespace(**{**vars(m), "plane": plane, "arm_z": m.arm_z + s})
    b, r = radians(beta), p.opening_d / 2
    sinb, cosb, steep = sin(b), cos(b), abs(sin(b))
    h = p.arm_height(beta) / 2

    # the arm is as deep as the tooth, or deeper if it needs the air behind the front wall (near ±90)
    air = p.gap_front if beta > 0 else p.gap_front_down
    arm_z = max(p.tooth_z, p.front_t + (h + air) * steep)
    shift = (arm_z - p.tooth_z) * steep  # how far the tooth is off the arm's middle: up (beta > 0) or down
    nose, slope = p.groove_r - p.tooth_gap, p.bridge_t + (p.arm_x - p.nose_r) * tan(radians(p.overhang))
    # opening up: the tooth's working half must be on the arm. Opening down: the slope that the tooth grows
    # on may cut a bit off the nose, but not more than 0.03 of the bite
    most = h - 0.1 if beta > 0 else h - slope + sqrt(0.06 * nose - 0.0009)
    if steep > 0.01 and shift > most + 1e-6:
        raise ValueError(f"snap fit: arm_h90 {p.arm_h90} doesn't fit behind the front wall at beta {beta:g}: to_neck must be at least {p.to_neck + (shift - most) / steep:.2f}")

    front_gap = p.gap_xy * cosb + air * steep  # from the arm to the front wall, along the axis
    y0, y1 = -p.tooth_w / 2 - max(p.gap_xy + 0.1, p.bridge_l), p.arm_length(beta)  # the slot's ends
    slot_x = p.arm_x + p.arm_t + p.gap_side

    ceiling = ceil((2 * h + p.gap_top) / LAYER - 1e-6) * LAYER - h  # whole layers above the arm's underside
    if ceiling * cosb > 0.95 * r:
        ceiling = h + p.gap_top
    if beta > 0:  # or the front wall is the ceiling
        ceiling = min(ceiling, (arm_z - p.front_t + y1 * cosb) / sinb)
    if flat := beta < -89.9:  # the slots are as deep as the hole: one ceiling over everything
        end = p.neck_z + p.tip_l + p.tip_gap - arm_z
        ceiling = max(ceiling, ceil((end + h) / LAYER - 1e-6) * LAYER - h)
    floor = h + p.gap_bottom

    # the slot's inner wall: it must reach into the round hole, with room around the tooth
    reach, beside = max(ceiling * cosb, floor * cosb), p.tooth_w / 2 + p.gap_xy
    slot_in = min(p.arm_x - p.gap_xy, sqrt(r**2 - max(reach, beside) ** 2) - 0.05)
    q = p.profile()  # the hole's round end may start beside the tooth: how wide is it at the tooth's deepest point?
    deepest = p.tooth_z + nose * sin(q.alpha) + (p.arm_x - p.nose_r - nose * (1 - cos(q.alpha))) / tan(q.alpha)
    if deepest > q.z_dome:
        part = min(1.0, (deepest - q.z_dome) / (q.z_tip + p.tip_gap - q.z_dome))
        width = p.tip_flat_r + (r - p.tip_flat_r) * sqrt(1 - part**2)
        slot_in = min(slot_in, sqrt(max(width**2 - beside**2, 0.25)) - 0.05)

    # the hole in the ceiling's first layer: straight along the slot, as wide as the round hole at its widest
    # place. A bit wider if the next layer still has something to lie on: the edge may sag a bit
    roof = radians(_roof_angle(p, beta, atan((p.profile().base_r + p.mouth_gap - r) / p.front_t)))

    def widest(z: float) -> float:  # half the hole's width at the height z, anywhere along the slot
        ends = [y * sinb + z * cosb for y in (y0, y1)]  # distance from the pin's axis
        d = 0.0 if ends[0] * ends[1] < 0 else min(abs(e) for e in ends)
        return sqrt(r**2 - d**2) if d <= r * cos(roof) else max(0.0, (r - d * cos(roof)) / sin(roof))

    # the bridge: the arm on top of it sticks out equally far on both sides. Towards the pin, the tooth starts as well
    bridge_w = p.bridge
    inside = max(0.0, (p.arm_t - bridge_w - LAYER / 2 / tan(radians(p.overhang))) / 2)

    step = p.bridge_t + 0.01  # never exactly one layer: at some heights it would fall between two
    mouth = step * max(0.0, sinb) * (p.profile().base_r + p.mouth_gap - r) / p.front_t  # the hole gets wider towards the front
    slope = LAYER / tan(radians(p.overhang))  # so much narrower may the next layer be
    now, above = widest(ceiling + 0.5 * LAYER), widest(ceiling + 1.5 * LAYER)
    edge = now + mouth + 0.02 + min(0.13 * cosb, max(0.0, slope - (now - above)))
    edges = [edge]
    if above < 1.0:  # near 0 the hole is almost over at that height: close it in straight steps
        while edges[-1] - slope > 0.15:
            edges.append(edges[-1] - slope)
    tooth_y = sqrt(r**2 - slot_in**2) - p.gap_xy  # the tooth's corners, when tilted, would touch the hole's wall beyond
    return SimpleNamespace(
        plane=Plane((0, 0, arm_z), x_dir=(-1, 0, 0), z_dir=(0, cosb, -sinb)), arm_z=arm_z, h=h, front_gap=front_gap, tooth_y=tooth_y,
        y0=y0, y1=y1, slot_in=slot_in, slot_x=slot_x, floor=floor, ceiling=ceiling, flat=flat, edge=edge, edges=edges, step=step,
        bridge_x=(p.arm_x + inside, p.arm_x + inside + bridge_w), beam=p.beam if abs(beta) <= 30 else 0.0, rib=p.rib if abs(beta) >= 60 else 0.0,
    )  # fmt: skip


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


def _roofed(half: Face, roof: float, reach: float) -> Part:
    """A half section (radius, z) revolved around Z, with a roof (teardrop) of `roof` degrees on top. 0 = round.

    Revolve everything but the top. The gap is closed by extruding the two open ends until they meet above the
    middle (at x = 0): flat walls that continue the round ones without an edge. All pieces share complete faces,
    which is the easiest case for a boolean. reach: more than the widest radius.
    """
    half = Plane.XZ * half
    if not roof:
        return revolve(half, Axis.Z)
    side = Rot(Z=90 + roof) * half
    round_part = revolve(side, Axis.Z, 360 - 2 * roof)
    wall = extrude(side, amount=2 * reach, dir=(cos(radians(roof)), sin(radians(roof)), 0))
    wall = split(wall, Plane.YZ, keep=Keep.BOTTOM)  # x < 0
    return round_part + [wall, mirror(wall, Plane.YZ)]


def _pocket(p: SnapParams, beta: float) -> Part:
    """The hole for the pin: round, with a roof where it would be too flat to print. A dowel: its bore first."""
    if s := p.shaft_l:
        return _bore(p, beta) + Pos(0, 0, s) * _pocket(_snap(p), beta)
    half, mouth_angle = _pocket_profile(p, beta)
    return _roofed(half, _roof_angle(p, beta, mouth_angle), 2 * p.opening_d)


def _bore(p: SnapParams, beta: float) -> Part:
    """The hole for a dowel's shaft, from the mating face to the snap's front: a 45° chamfer at the mouth (room for
    the pin's root, and against the elephant's foot), and a roof where it would be too flat to print. The roof
    is a teardrop: its walls touch the shaft, so it can go up hardly further than sideways. The mouth gets its
    own: opening down, its upper side gets flat sooner (at -45 it's a ceiling), and the shaft shouldn't pay for it."""
    big, c, end = p.shaft_r + p.shaft_gap, SHAFT_CHAMFER + 0.1, p.shaft_l + 0.01
    mouth = Polygon((0, 0), (big + c, 0), (big, c), (0, c), align=None)
    shaft = Polygon((0, c), (big, c), (big, end), (0, end), align=None)
    return _roofed(mouth, _roof_angle(p, beta, radians(45)), big + c) + _roofed(shaft, _roof_angle(p, beta, 0.0), big + c)


def _box(x: tuple, y: tuple, z: tuple) -> Part:
    """A box from its limits: (from, to) for each axis."""
    return Pos(*((lo + hi) / 2 for lo, hi in (x, y, z))) * Box(*(hi - lo for lo, hi in (x, y, z)))


def _tooth_ring(p: SnapParams) -> Part:
    """The tooth's shape as a ring: a round nose, then slopes out into the arm. For the side x < 0.

    The ring is as wide as the pin's HEAD, and moved sideways until its nose is where it should be.
    So the whole width of the tooth slides over the head, not only its two corners.
    """
    r, a = p.groove_r - p.tooth_gap, p.profile().alpha
    cx, out = p.head_r + r, p.head_r + 4
    x, dz = cx - r * cos(a), r * sin(a)
    dz_out = dz + (out - x) / tan(a)
    ring = [
        CenterArc((cx, p.tooth_z), r, 180 - degrees(a), 2 * degrees(a)),
        Line((x, p.tooth_z - dz), (out, p.tooth_z - dz_out)),
        Line((out, p.tooth_z - dz_out), (out, p.tooth_z + dz_out)),
        Line((out, p.tooth_z + dz_out), (x, p.tooth_z + dz)),
    ]
    return Pos(p.head_r - p.nose_r, 0, 0) * revolve(Plane.XZ * make_face(ring), Axis.Z)


def _slot(p: SnapParams, beta: float) -> Part:
    """One side (x < 0): the room around the arm, with a ceiling that only has straight edges over the arm."""
    m, far = _room(p, beta), 100.0
    behind = lambda z: _box((-far, far), (-far, far), (z, far))  # everything deeper than z
    box = lambda x0, x1, z0, z1: m.plane * _box((x0, x1), (m.y0, m.y1), (z0, z1))
    slot = box(m.slot_in, m.slot_x, -m.floor, m.ceiling) & behind(p.front_t)
    if m.flat:  # the hole's end gets flat as well
        end = _box((-m.slot_in - 0.1, 0.1), (-0.4 * p.opening_d, 0.4 * p.opening_d), (m.arm_z + m.ceiling - 0.6, m.arm_z + m.ceiling))
        return slot + end
    # for one layer, the hole is straight along the slot. Then it's round again, and the rest of the ceiling
    # is laid on that layer
    z0, z1 = m.ceiling - 0.05, m.ceiling + m.step
    notch = box(min(m.slot_in, m.edge - 0.5), m.edge, z0, z1)
    if m.beam:  # only a beam in that layer, open behind it
        notch = notch + box(m.edge + m.beam, m.slot_x, z0, z1)
    for i, edge in enumerate(m.edges[1:], 1):
        notch = notch + box(-0.1, edge, z0, z1 + i * LAYER)
    return slot + (notch & behind(p.front_t - (m.step + 0.001) * max(0.0, sin(radians(beta)))))


def _arm_parts(p: SnapParams, beta: float) -> SimpleNamespace:
    """One side (x < 0): the .slot to cut away, and what stays in it: .arm, .tooth, .bridge, .rib and .post (or None)."""
    p = p.at(beta)
    if s := p.shaft_l:  # a dowel: the snap's, moved deeper
        parts = _arm_parts(_snap(p), beta)
        return SimpleNamespace(**{name: part and Pos(0, 0, s) * part for name, part in vars(parts).items()})
    m, far = _room(p, beta), 100.0
    arms, h = m.plane, m.h
    x0, x1 = p.arm_x, p.arm_x + p.arm_t
    free_end = -p.tooth_w / 2
    behind = lambda z: _box((-far, far), (-far, far), (z, far))

    # the arm: an outline with fillets at the root, extruded up from the bridge. It goes 1 mm into the wall
    f, y_root = p.root_fillet, p.arm_length(beta)
    outline = Pos((x0 + x1) / 2, (free_end + y_root + 1) / 2) * Rectangle(p.arm_t, y_root + 1 - free_end)
    for x, s in ((x0, -1), (x1, 1)):
        outline += Pos(x + s * f / 2, y_root + (1 - f) / 2) * Rectangle(f, 1 + f) - Pos(x + s * f, y_root - f) * Circle(f)
    arm = arms * extrude(Pos(0, 0, p.bridge_t - h) * outline, amount=2 * h - p.bridge_t) & behind(p.front_t + m.front_gap)

    # the bridge: the arm's lowest layer, from the root to the wall. The rest is built on it. With a post or a stand: to
    # the arm's end, and that carries it there
    bridge = arms * _box(m.bridge_x, (free_end if p.post or p.stand else m.y0 - 1, y_root + 1), (-h, -h + p.bridge_t)) & behind(p.front_t - 0.05)
    post = arms * _box((m.bridge_x[0], m.bridge_x[0] + p.post), (free_end, free_end + POST_L), (-m.floor - 1, -h)) if p.post else None
    rib = arms * _box((x0, m.slot_x + 1), (free_end, free_end + 0.5), (-m.floor - 1, -h - m.rib)) if m.rib and not p.post else None
    if p.stand:  # in place of the rib: part of the wall at the arm's end, and longer under the arm
        rib = arms * _box((x0, m.slot_x + 1), (m.y0 - 1, free_end + STAND_L), (-m.floor - 1, -h - p.stand))

    # the tooth: a piece of the ring. It starts above the bridge's layer and grows out of the arm at a
    # printable slope. Its top needs no slope
    z_start = -h + p.bridge_t
    z_in = min(z_start + x0 * tan(radians(p.overhang)), h - 0.01)  # the slope's height at x_in
    x_in = x0 - (z_in - z_start) / tan(radians(p.overhang))
    section = Polygon((x1 - 0.1, h), (x_in, h), (x_in, z_in), (x0, z_start), (x1 - 0.1, z_start), align=None)
    tooth = _tooth_ring(p) & arms * extrude(Plane.XZ * section, amount=p.tooth_w / 2, both=True) & behind(p.front_t + m.front_gap)
    tooth &= _box((-far, far), (-m.tooth_y, m.tooth_y), (-far, far))
    return SimpleNamespace(slot=_slot(p, beta), arm=arm, tooth=tooth, bridge=bridge, rib=rib, post=post)


def _arm_h_needed(p: SnapParams, beta: float) -> float:
    """Opening up (beta > 0): the tooth's working face points down, and the slope that starts above the
    bridge must not reach it. Checked at both ends of the face."""
    p = _snap(p.at(beta))  # a dowel: the snap's own frame
    q, needed = p.profile(), 0.0
    for x, z in (q.arc_end, q.fillet_start):
        depth = (z - _room(p, beta).arm_z) * sin(radians(beta))  # how far below the arm's middle
        needed = max(needed, 2 * (depth + (p.arm_x - x + p.preload) * tan(radians(p.overhang)) + p.bridge_t))
    return needed if beta > 0 else 0.0


@lru_cache(maxsize=256)
def _first_touch(p: SnapParams, beta: float) -> float:
    """Opening up (beta > 0): how far below the arm's upper edge the head first touches the tooth on its way in.

    Samples the tooth's inner face (a piece of the ring, see _tooth_ring) where it is on the arm, with the same
    limits as in _arm_parts, and finds the point the head's dome reaches first. inf at beta <= 0.
    """
    if beta <= 0:
        return inf
    p = p.at(beta)
    if p.shaft_l:
        return _first_touch(_snap(p), beta)
    m, q = _room(p, beta), p.profile()
    sinb, cosb, slope = sin(radians(beta)), cos(radians(beta)), tan(radians(p.overhang))
    r, a = p.groove_r - p.tooth_gap, q.alpha
    cx, dz = p.head_r + r, r * sin(a)
    z = np.linspace(p.tooth_z - dz - p.bite / tan(a) - 0.1, p.tooth_z + dz, 500)[:, None]  # along the pin
    rel = z - p.tooth_z
    ring = np.where(rel < -dz, cx - r * cos(a) - (rel + dz) * tan(a), cx - np.sqrt(np.clip(r * r - rel * rel, 0, None)))
    turn = np.linspace(-1.0, 1.0, 201)[None, :]  # around the ring's axis, which is p.bite off the pin's axis
    x, y = p.bite - ring * np.cos(turn), ring * np.sin(turn)
    along, up = y * sinb + (z - m.arm_z) * cosb, y * cosb - (z - m.arm_z) * sinb  # in the arm's plane
    out = -x  # the plane's x points away from the axis, on this side
    z_start = p.bridge_t - m.h
    x_in = p.arm_x - (min(z_start + p.arm_x * slope, m.h - 0.01) - z_start) / slope
    rho = np.hypot(x, y)
    on = (out >= x_in) & (out <= p.arm_x + p.arm_t - 0.1) & (up <= m.h) & (up >= z_start + np.clip(p.arm_x - out, 0, None) * slope)
    on &= (np.abs(along) <= p.tooth_w / 2) & (z >= p.front_t + m.front_gap) & (np.abs(y) <= m.tooth_y) & (rho < p.head_r)
    if not on.any():
        return inf
    flat, wide, high = p.tip_flat_r, p.head_r - p.tip_flat_r, q.z_tip - q.z_dome  # the dome: a quarter ellipse
    reach = np.where(rho <= flat, q.z_tip, q.z_dome + high * np.sqrt(np.clip(1 - ((rho - flat) / wide) ** 2, 0, None)))
    first = np.unravel_index(np.argmin(np.where(on, z - reach, inf)), on.shape)
    return float(m.h - up[first])


@lru_cache(maxsize=64)  # asking for the same socket again costs nothing
def _negative(p: SnapParams, beta: float) -> Part:
    """What to cut away: the pin's hole + 2 slots - (2 arms with their teeth, bridges and ribs)."""
    if not -90 <= beta <= 90:
        raise ValueError(f"snap fit: beta {beta} must be between -90 (opening down) and 90 (opening up)")
    p = p.at(beta)
    if (needed := _arm_h_needed(p, beta)) > p.arm_height(beta) + 1e-6:
        raise ValueError(f"snap fit: the arm's height {p.arm_height(beta):.2f} (arm_h, arm_h90) must be at least {needed:.2f} at beta {beta:g}: the slope under the tooth cuts off the face that holds the pin")
    if (touch := _first_touch(p, beta)) < p.first_touch - 1e-6:
        neck = p.to_neck + (p.first_touch - touch) / sin(radians(beta))
        raise ValueError(f"snap fit: at beta {beta:g} the pin first touches the tooth only {touch:.2f} below the arm's upper edge, {p.first_touch} needed (first_touch): make to_neck at least {neck:.2f}, or gap_front {p.gap_front} smaller")
    if beta >= 80 and touch > p.first_touch_max + 1e-6:
        warnings.warn(f"snap fit: at beta {beta:g} the pin first touches the tooth {touch:.2f} below the arm's upper edge, more than first_touch_max {p.first_touch_max}: that failed at 90 (plate 7)", stacklevel=2)
    if s := p.shaft_l:
        return _bore(p, beta) + Pos(0, 0, s) * _negative(_snap(p), beta)
    side = _arm_parts(p, beta)
    cut = side.slot - [part for part in (side.arm, side.bridge, side.rib, side.post) if part]
    hole, m = _pocket(p, beta), _room(p, beta)
    if m.flat:
        hole &= _box((-99, 99), (-99, 99), (-1, m.arm_z + m.ceiling))
    negative = hole + [cut, mirror(cut, Plane.YZ)]
    return negative - [side.tooth, mirror(side.tooth, Plane.YZ)]


@lru_cache(maxsize=64)
def _block(p: SnapParams, beta: float) -> Part:
    """The smallest cuboid that has `wall` around the negative. Its front is the mating face."""
    bb, w = _negative(p, beta).bounding_box(), p.wall
    return _box((bb.min.X - w, bb.max.X + w), (bb.min.Y - w, bb.max.Y + w), (0, bb.max.Z + w))


# %% The components
def lying_bed(p: SnapParams) -> float:
    """A pin printed lying gets a flat side: where it is cut (y, in the pin's frame). The neck just touches the bed
    too: one long first layer. A dowel: only DOWEL_FLAT off its shaft, so that its bore still holds it."""
    return DOWEL_FLAT - p.shaft_r if p.shaft_l else 0.05 - p.neck_d / 2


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


class SnapDoublePin(BasePartObject):
    """A loose pin for two sockets, when neither part can have a pin. Two pins, base to base.

    Origin: its middle, where the two parts touch. Joint: "mate" at the origin, as the pin's.
    flat=True: a flat side (towards -Y) to lie on when printing, `Rot(X=90) * pin`: then its layers run along
    the pin. Plug it in with the flat side facing up or down, as the sockets are printed, never the arms.
    A dowel (shaft_l): the flat side up, into the bores' roofs, if they have one (beta near 0).
    flat=False: round, printed standing on one of its ends.
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        *,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        flat: bool = True,
        **overrides: float,
    ):
        p = _params(variant, overrides)
        pin = _pin(p, root=False)
        body = pin + mirror(pin, Plane.XY)
        if flat:
            body &= _box((-99, 99), (lying_bed(p), 99), (-99, 99))
        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.p = p
        self.label, self.color = f"snap double pin {variant if isinstance(variant, str) else 'custom'}", Color("orange")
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
        cut = _box((-20, 20), (-20, 20), (-20, 20)) & _room(joint.socket.p, beta).plane * _box((-20, 20), (-20, 20), (-20, 0))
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
                bodies = Compound(label=f"snapshroom {name} b{beta}", children=[joint.pin, joint.socket_negative, joint.socket])
                export_step(bodies, OUT / f"snapshroom_{name}_b{beta}.step")
    else:
        print("export skipped: EXPORT = False")

# %%
