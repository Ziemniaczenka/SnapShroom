"""Test bodies for snapfit.py: a pin on a plate and a socket block, with wings to pull on and a marking.

    SnapTestSocket("M", beta=45, version="A")    the block, marked "M45A": size, beta, version
    SnapTestPin("M", beta=45, version="A")       its pin, with the same marking
    test_pair("M", 45, "A", arm_l=3)             both, turned the way they're printed, side by side

Instead of values, two special bodies:
    old=True        the old Fusion socket or pin (needs reference/, not in git). beta 0 = "horizontal", 90 = "vertical"
    ceiling=False   everything above the arms is missing: you can watch them. Only beta 0. No pin: use another one

THE TEST PLATE: the TESTS list. One row = one printed pair. Give every set of values its own version
and write it down in docs/test_prints.md: it's the only thing that tells two printed blocks apart.
Short versions (a letter) make a big marking that prints well.

Print as it lies, without supports, in 0.2 mm layers: the gaps and bridges are made for that.
Every pin is the same within a size, but keep the pairs together: you'll see the wear of each.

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
import snapfit  # noqa: E402

importlib.reload(snapfit)  # the console keeps the OLD module until you reload it
from cad_tools import export  # noqa: E402
from snapfit import SnapParams, SnapPin, SnapSocketNegative, print_location  # noqa: E402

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


def _name(variant: str | SnapParams, beta: float, version: str) -> str:
    """"M45A", "M-90A". A version that starts with a digit gets a space: "M45 2"."""
    return f"{variant if isinstance(variant, str) else 'X'}{beta:.0f}{' ' if version[:1].isdigit() else ''}{version}"


class SnapTestSocket(BasePartObject):
    """A block with the socket, in the joint's frame (see snapfit.py). Flat bottom for printing at `beta`.

    Joint: "mate" at the origin. Marking: on the biggest face across the wings: the back wall, or for a
    socket that opens up / down the bottom / the top.
    """

    def __init__(
        self,
        variant: str | SnapParams = "M",
        beta: float = 0.0,
        version: str = "A",
        *,
        old: bool = False,
        ceiling: bool = True,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        negative = SnapSocketNegative(variant, beta, mode=Mode.ADD, **overrides)
        p, to_print, arm = negative.p, print_location(beta), snapfit._room(negative.p, beta)
        if old:
            negative = old_bodies(variant, beta)[2]
        if not ceiling and beta:
            raise ValueError("test body: ceiling=False only makes sense at beta 0")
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
            z = (under - snapfit.LAYER * ceil((under - z[0]) / snapfit.LAYER - 1e-6), z[1])
        if not ceiling:
            z = (z[0], arm.ceiling - snapfit.LAYER)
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
            low, high = max(y[0], (wings + at * sinb) / cosb), y[1]
            face = Plane((0, (low + high) / 2, at), x_dir=(up, 0, 0), z_dir=(0, 0, up))
        text = _marking(_name(variant, beta, version), 2 * outer - 2.4, high - low - 1.6)
        body -= to_print.inverse() * extrude(face * text, amount=-ENGRAVE)
        body -= negative

        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.p, self.beta = p, beta
        self.label, self.color = f"socket {_name(variant, beta, version)}", Color("steelblue")
        RigidJoint("mate", self, Location())


class SnapTestPin(BasePartObject):
    """The pin on a plate with the same wings. Marking on the plate's outer side. Joint: "mate"."""

    def __init__(
        self,
        variant: str | SnapParams = "M",
        beta: float = 0.0,  # only for the marking: which socket it belongs to
        version: str = "A",
        *,
        old: bool = False,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        pin = SnapPin(variant, **overrides)
        p = pin.p
        if old:
            pin = old_bodies(variant, beta)[1]
        width, height = GRIP_W, max(8.0, p.opening_d + 4)
        outline = chamfer(Rectangle(width, height).vertices(), 0.8)
        body = extrude(outline, amount=-WING_T) + pin
        text = _marking(_name(variant, beta, version), width - 2.4, height - 1.6)
        body -= extrude(Plane((0, 0, -WING_T), x_dir=(-1, 0, 0), z_dir=(0, 0, -1)) * text, amount=-ENGRAVE)

        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.p = p
        self.label, self.color = f"pin {_name(variant, beta, version)}", Color("orange")
        RigidJoint("mate", self, Location())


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
    bb = (turn * body).bounding_box()
    return Pos(x - bb.center().X, y - bb.center().Y, -bb.min.Z) * turn * body


def test_pair(variant: str | SnapParams, beta: float, version: str, x: float = 0, y: float = 0, **overrides: float) -> list[Part]:
    """Socket and pin as they are printed: the pin in front of the socket, standing upright."""
    socket = _on_bed(SnapTestSocket(variant, beta, version, **overrides), print_location(beta), x, y + 10)
    if not overrides.get("ceiling", True):
        return [socket]
    return [socket, _on_bed(SnapTestPin(variant, beta, version, **overrides), Location(), x, y - 5)]


# %% The test plate: one row = one printed pair (version, size, beta, values that differ from the table)
STRONG = dict(arm_t=1.0, beam=0.5)  # thicker arms, and the other ceiling: laid across the arms, on a beam
STRONG_90 = dict(arm_t=1.2, arm_l=3.4, beam=0.5)  # at 90 a longer arm costs no depth
PULL = dict(neck_d=3.3, preload=0.3)  # bends as far as E, but more of it stays when closed: pulls harder, smaller click
TESTS: list[tuple[str, str, float, dict]] = [
    ("E", "M", 0, {}),
    ("E", "M", 90, {}),
    ("E", "M", -90, {}),
    ("E", "M", 45, {}),
    ("E", "M", -45, {}),
    ("F", "M", 0, STRONG),
    ("F", "M", 90, STRONG_90),
    ("G", "M", 0, PULL),
    ("G", "M", 90, PULL),
    ("N", "M", 0, dict(ceiling=False)),  # use the pin of M0E
    ("R", "M", 0, dict(old=True)),
    ("R", "M", 90, dict(old=True)),
]


def test_plate(tests: list[tuple[str, str, float, dict]] = TESTS, columns: int = 5) -> Compound:
    """All pairs on the build plate, ready for the slicer."""
    bodies = []
    for i, (version, size, beta, overrides) in enumerate(tests):
        if overrides.get("old") and not OLD.exists():
            print(f"{size}{beta}{version} left out: the old STEP files are missing (reference/)")
            continue
        bodies += test_pair(size, beta, version, x=(i % columns) * 24, y=-(i // columns) * 34, **overrides)
    return Compound(label="snapfit test plate", children=bodies)


# %% Preview: runs in the console and as a script, NOT when another file imports this one
if __name__ == "__main__":
    from ocp_vscode import show

    plate = test_plate()
    closed = [SnapTestSocket("M", 0), SnapTestPin("M", 0)]  # a pair put together, behind the plate
    show(plate, *[Pos(0, 45, 5) * body for body in closed], names=["plate", "closed socket", "closed pin"])


# %% Export: the plate for the slicer (3MF + STEP). Save your slicer project under ANOTHER name: an export overwrites
if __name__ == "__main__":
    EXPORT = False  # True: export on every run (a file changes only when the geometry did)
    OUT = HERE.parent / "out"
    if EXPORT:
        versions = "".join(sorted({test[0] for test in TESTS}))
        export(plate, OUT / f"test_plate_{versions}", formats=("step", "3mf"), tolerance=0.005)
        # one pair: export(Compound(children=test_pair("M", 45, "E", arm_l=3)), OUT / "snapfit_M45E")
    else:
        print("export skipped: EXPORT = False")

# %%
