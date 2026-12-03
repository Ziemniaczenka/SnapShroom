"""The old Fusion snap fits next to the new ones. Run one cell, look, run the next.

Every picture is already cut open with the viewer's clipping. To look through: the Clip tab on the left,
the slider of plane 2 (along the pin) or plane 3 (across the pin). A new cell sets its own cut.

    side by side    old on the left, new on the right, each with its pin
    overlap         only the holes (negatives), in the same place: red = old, blue = new

Both use the same frame: the mating face is z = 0 and the pin points to +Z. Old "horizontal" is beta = 0,
old "vertical" is beta = 90 (it had bridges on both sides, so it could also be printed at -90).

The old STEP files are in reference/ but not in git.
Cells: Setup → Numbers → M horizontal (2) → M vertical (2) → S → L → Your own.
"""

# %% Setup
import importlib
from pathlib import Path

from build123d import *
from ocp_vscode import Camera, show

import snapfit

importlib.reload(snapfit)  # the console keeps the OLD module until you reload it
from snapfit import SIZES, SnapPin, SnapSocket, SnapSocketNegative  # noqa: E402

OLD = Path(__file__).resolve().parents[1] / "reference"
FILES = {"S": "Small", "M": "Medium", "L": "Large"}
if "old_bodies" not in globals():
    old_bodies = {}  # loaded STEP files stay in the console


def old(size: str, kind: str) -> tuple[Solid, Solid, Solid]:
    """(socket, pin, negative) from the Fusion export. kind: "Horizontal" or "Vertical"."""
    if (size, kind) not in old_bodies:
        old_bodies[size, kind] = tuple(import_step(OLD / f"{kind}_{FILES[size]}.step").solids())
    return old_bodies[size, kind]


def cut_view(objs: list, names: list, colors: list, alphas: list, axis: str, at: float) -> None:
    """show() cut open by one clipping plane, seen straight from the cut side.

    axis "Y": along the pin, what's behind y = at stays. "Z": across the pin, what's deeper than z = at stays.
    """
    i = "XYZ".index(axis)
    center = tuple(Compound(children=[Compound(o.solids()) for o in objs]).bounding_box().center())[i]
    show(
        *objs, names=names, colors=colors, alphas=alphas, tab="clip", clip_object_colors=True,
        reset_camera=Camera.FRONT if axis == "Y" else Camera.BOTTOM,
        **{f"clip_normal_{i}": tuple(float(k == i) for k in range(3)), f"clip_slider_{i}": center - at},  # the slider counts from the center
    )  # fmt: skip


def side_by_side(size: str, kind: str, axis: str = "Y", at: float = 0.0, **overrides: float) -> None:
    beta = 0 if kind == "Horizontal" else 90
    (old_socket, old_pin, _), gap = old(size, kind), 8 if size == "L" else 6
    gap = gap if axis == "Y" else -gap  # seen from the opening, +x is on the left
    new = [Pos(gap, 0, 0) * SnapSocket(size, beta, **overrides), Pos(gap, 0, 0) * SnapPin(size, **overrides)]
    cut_view(
        [Pos(-gap, 0, 0) * old_socket, Pos(-gap, 0, 0) * old_pin, *new],
        ["old socket", "old pin", "new socket", "new pin"],
        ["indianred", "orange", "steelblue", "orange"], [1, 1, 1, 1], axis, at,
    )  # fmt: skip


def overlap(size: str, kind: str, axis: str = "Y", at: float = 0.0, **overrides: float) -> None:
    beta = 0 if kind == "Horizontal" else 90
    cut_view(
        [old(size, kind)[2], SnapSocketNegative(size, beta, mode=Mode.ADD, **overrides)],
        ["old negative", "new negative"], ["indianred", "steelblue"], [0.5, 0.5], axis, at,
    )  # fmt: skip


# %% Numbers: the room each socket needs, and the arms
OLD_ARMS = {  # measured in the STEP files: arm_t, arm_h, arm_l, how far it bends
    ("S", "Horizontal"): (0.8, 1.5, 2.5, 0.54), ("M", "Horizontal"): (0.8, 2.0, 2.5, 0.54), ("L", "Horizontal"): (0.8, 2.5, 2.5, 0.54),
    ("M", "Vertical"): (0.8, 1.36, 3.4, 0.44), ("L", "Vertical"): (0.8, 1.36, 3.9, 0.53),
}  # fmt: skip


def numbers() -> None:
    """Sizes of the negatives (no walls), so old and new are measured the same way."""
    print(f"{'':16}{'width x':>8}{'height y':>9}{'depth z':>8}{'pin length':>11}{'arm t x h x l':>17}{'bends':>7}{'force N':>9}{'strain %':>9}")
    for (size, kind), (t, h, length, bend) in OLD_ARMS.items():
        beta = 0 if kind == "Horizontal" else 90
        p = SIZES[size]
        rows = [
            ("old", old(size, kind)[2], old(size, kind)[1], (t, h, length, bend)),
            ("new", SnapSocketNegative(size, beta, mode=Mode.ADD), SnapPin(size), (p.arm_t, p.arm_h, p.arm_l, p.bite)),
        ]
        for name, negative, pin, (t, h, length, bend) in rows:
            room, pin_l = negative.bounding_box().size, pin.bounding_box().max.Z
            force = 2000 * h * t**3 / (4 * length**3) * bend  # on one arm, when the head passes (PETG: 2000 MPa)
            strain = 150 * t * bend / length**2
            arm = f"{t:g} x {h:g} x {length:g}"
            print(f"{size} {kind[:10]:10} {name}{room.X:8.2f}{room.Y:9.2f}{room.Z:8.2f}{pin_l:11.2f}{arm:>17}{bend:7.2f}{force:9.1f}{strain:9.1f}")


if __name__ == "__main__":
    numbers()


# %% M horizontal (beta 0), side by side: cut along the arms
if __name__ == "__main__":
    side_by_side("M", "Horizontal")

# %% M horizontal, overlap
if __name__ == "__main__":
    overlap("M", "Horizontal")

# %% M vertical (beta 90), side by side: cut at the height of the teeth, seen from the opening
if __name__ == "__main__":
    side_by_side("M", "Vertical", axis="Z", at=1.5)

# %% M vertical, overlap: cut along the pin
if __name__ == "__main__":
    overlap("M", "Vertical")

# %% S horizontal, side by side
if __name__ == "__main__":
    side_by_side("S", "Horizontal")

# %% L horizontal, side by side
if __name__ == "__main__":
    side_by_side("L", "Horizontal")

# %% L vertical, side by side
if __name__ == "__main__":
    side_by_side("L", "Vertical", axis="Z", at=1.5)

# %% Your own: any parameter, to see what it changes
if __name__ == "__main__":
    side_by_side("M", "Horizontal", arm_l=3.4, neck_d=3.1)

# %%
