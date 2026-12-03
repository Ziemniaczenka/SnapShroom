"""Test bodies for snapfit.py: a pin on a plate and a socket block, with wings to pull on and a marking.

    SnapTestSocket("M", beta=45, version="A")    the block, marked "M45A": size, beta, version
    SnapTestPin("M", beta=45, version="A")       its pin, with the same marking
    test_pair("M", 45, "A", arm_l=3)             both, turned the way they're printed, side by side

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
from math import cos, radians, sin, tan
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
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        negative = SnapSocketNegative(variant, beta, mode=Mode.ADD, **overrides)
        p, to_print = negative.p, print_location(beta)
        if -90 < beta < p.overhang - 90:
            raise ValueError(f"test body: at beta {beta:g} the block's own face is too flat to print. Use -90, or {p.overhang - 90:g} and more")

        # seen from the side (XZ): the core, and the wings. Opening down: their underside is a slope
        core, outer = p.slot_x + WALL, max(GRIP_W / 2, p.slot_x + WALL + 3)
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
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
        **overrides: float,
    ):
        pin = SnapPin(variant, **overrides)
        p = pin.p
        width, height = max(GRIP_W, 2 * (p.slot_x + WALL + 3)), max(8.0, p.opening_d + 4)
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
    socket = SnapTestSocket(variant, beta, version, **overrides)
    pin = SnapTestPin(variant, beta, version, **overrides)
    return [_on_bed(socket, print_location(beta), x, y + 10), _on_bed(pin, Location(), x, y - 5)]


# %% The test plate: one row = one printed pair (version, size, beta, values that differ from the table)
LOOSE = dict(preload=0)  # the teeth only touch the pin, they don't press. Is pre-tension worth it?
BITE = dict(neck_d=3.1)  # the teeth go 0.35 deep instead of 0.25: holds harder, but wears faster?
STRONG = dict(neck_d=3.1, arm_h=2.0)  # and higher arms, like the old horizontal M. Only fits at beta 0
TESTS: list[tuple[str, str, float, dict]] = [
    ("A", "M", 0, {}),
    ("A", "M", 90, {}),
    ("A", "M", -90, {}),
    ("A", "M", 45, {}),
    ("A", "M", -45, {}),
    ("B", "M", 0, LOOSE),
    ("B", "M", 90, LOOSE),
    ("C", "M", 0, BITE),
    ("C", "M", 90, BITE),
    ("D", "M", 0, STRONG),
]


def test_plate(tests: list[tuple[str, str, float, dict]] = TESTS, columns: int = 5) -> Compound:
    """All pairs on the build plate, ready for the slicer."""
    bodies = []
    for i, (version, size, beta, overrides) in enumerate(tests):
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
