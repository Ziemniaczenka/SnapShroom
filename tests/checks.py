"""Checks for snapfit.py: geometry, printability, and a rough force estimate.

    check(p, beta)        all problems of one joint, as text
    islands(body)         cuts a body into layers: does anything start in mid-air?
    estimate(p)           push-in and pull-out force, strain

pytest runs them (test_snapfit.py). By hand, to try values: the last cell, or `python tests/checks.py`.
"""

# %% Setup
import importlib
import random
from dataclasses import replace
from math import cos, radians, sin, tan

import numpy as np
import snapfit as sf
from build123d import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check

if __name__ == "__main__":
    importlib.reload(sf)  # the console keeps the OLD module until you reload it
from snapfit import SIZES, SnapParams, SnapPin, SnapSocket, SnapSocketNegative  # noqa: E402


# %% Geometry and printability
def flat_ceilings(socket: Part, p: SnapParams, beta: float) -> tuple[float, float, tuple]:
    """What the printer can't reach without support: total area (mm²), flattest slope (°), center.

    Looks at the mesh of the cut: every triangle that faces down and is flatter than p.overhang.
    The slots' own ceilings (above and in front of an arm) are left out: they are short bridges.
    """
    up = np.array([0, cos(radians(beta)), -sin(radians(beta))])
    vertices, triangles = socket.tessellate(0.01, 0.1)
    t = np.array([tuple(v) for v in vertices])[np.array(triangles)]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    size = np.linalg.norm(n, axis=1)
    t, n, size = t[size > 1e-9], n[size > 1e-9], size[size > 1e-9]
    n, area, c = n / size[:, None], size / 2, t.mean(axis=1)
    slope = np.degrees(np.arccos(np.clip(-(n @ up), -1, 1)))  # 0 = flat ceiling, 90 = wall

    bb = socket.bounding_box()
    outside = np.zeros(len(c), bool)  # the block's own faces
    for axis in range(3):
        for limit in (tuple(bb.min)[axis], tuple(bb.max)[axis]):
            outside |= np.abs(t[:, :, axis] - limit).max(axis=1) < 1e-4
    in_slot = np.abs(c[:, 0]) > p.slot_in - 1e-3
    bad = (slope < p.overhang - 1.5) & ~outside & ~in_slot
    if not bad.any():
        return 0.0, 90.0, (0.0, 0.0, 0.0)
    center = (c[bad] * area[bad, None]).sum(axis=0) / area[bad].sum()
    return float(area[bad].sum()), float(slope[bad].min()), tuple(round(float(v), 2) for v in center)


def self_crossing(shape: Part) -> bool:
    """is_valid misses faces that cut through each other. This finds them."""
    return not BRepAlgoAPI_Check(shape.wrapped, True, True).IsValid()


def check(p: SnapParams, beta: float) -> list[str]:
    """All problems of one joint, as text. Empty = fine."""
    problems = []
    pin, negative, socket = SnapPin(p), SnapSocketNegative(p, beta), SnapSocket(p, beta)
    for name, body in (("pin", pin), ("negative", negative), ("socket", socket)):
        if not body.is_valid or self_crossing(body):
            problems.append(f"{name}: not a valid solid")
        if len(body.solids()) != 1:
            problems.append(f"{name}: {len(body.solids())} solids")

    # closed joint: the pin may touch the teeth, and nothing else
    side = sf._arm_parts(p, beta)
    teeth = [side.tooth, mirror(side.tooth, Plane.YZ)]
    walls = socket - teeth
    gap = min(p.fit, p.mouth_gap) * cos(p.profile().cone_angle)  # planned along the radius, measured square to the cone
    if pin.distance_to(walls) < gap * 0.97:
        problems.append(f"pin: only {pin.distance_to(walls):.3f} to the socket's walls, {gap:.3f} planned")
    common = pin & socket
    if p.preload > 0.02 and not (common and common.volume > 1e-4):
        problems.append("the teeth don't press on the pin")

    # open joint: an arm without its bridge touches nothing but its root
    # (the walls = the block without the slots and the hole)
    slots = [side.slot, mirror(side.slot, Plane.YZ)]
    solid_walls = sf._block(p, beta) - sf._pocket(p, beta) - slots
    free = sf._arm_plane(p, beta) * sf._box((-99, 99), (-99, p.arm_l - p.gap_xy - p.root_fillet), (-99, 99))
    bridge_layer = sf._arm_plane(p, beta) * sf._box((-99, 99), (-99, 99), (-p.arm_h / 2, -p.arm_h / 2 + p.bridge_t))
    arm = ((side.arm + side.tooth) & free) - bridge_layer
    need = min(p.gap_xy, p.gap_z, p.gap_front)
    if (d := arm.distance_to(solid_walls)) < need * 0.95:
        problems.append(f"arm: only {d:.3f} to the walls, {need:.3f} planned")
    bridge = side.bridge & side.slot
    if not bridge or bridge.distance_to(solid_walls) > 1e-4:
        problems.append("the bridge doesn't reach the wall")

    area, slope, center = flat_ceilings(socket, p, beta)
    if area > 3.2:  # up to a Ø2 spot: bridges fine
        problems.append(f"overhang: {area:.1f} mm2 too flat, down to {slope:.0f} deg, around {center}")
    return problems


def islands(body: Part, layer: float = 0.2, first: float | None = None, per_mm: int = 25) -> list[tuple[float, float]]:
    """Slices a body that stands on z = 0, like a slicer. Returns what starts in mid-air: (height, mm²)."""
    vertices, triangles = body.tessellate(0.02, 0.3)
    t = np.array([tuple(v) for v in vertices])[np.array(triangles)]
    low = t.reshape(-1, 3).min(axis=0) - 0.5
    w, h = (int(n) + 1 for n in (t.reshape(-1, 3).max(axis=0) + 0.5 - low)[:2] * per_mm)
    first = layer if first is None else first
    found, below, z, top = [], None, first / 2, t[:, :, 2].max()
    while z < top:
        # the outline at this height, then filled line by line: inside = an odd number of crossings
        level = z + 1.7e-5  # never exactly in a flat face
        above = t[:, :, 2] > level
        cut = (above.sum(axis=1) % 3) != 0
        crossings = np.zeros((h, w + 1), int)
        for tri, up in zip(t[cut], above[cut]):
            ends = []
            for i, j in ((0, 1), (1, 2), (2, 0)):
                if up[i] != up[j]:
                    s = (level - tri[i, 2]) / (tri[j, 2] - tri[i, 2])
                    ends.append(((tri[i] + s * (tri[j] - tri[i]))[:2] - low[:2]) * per_mm)
            (x0, y0), (x1, y1) = sorted(ends, key=lambda p: p[1])
            rows = np.arange(int(np.ceil(y0 - 0.5)), int(np.ceil(y1 - 0.5)))
            if len(rows):
                x = x0 + (rows + 0.5 - y0) / (y1 - y0) * (x1 - x0)
                np.add.at(crossings, (rows, np.clip(np.ceil(x - 0.5).astype(int), 0, w)), 1)
        now = (np.cumsum(crossings, axis=1) % 2 == 1)[:, :w]
        if below is not None:
            held = now & below  # grow from what lies on the layer below, until nothing changes
            while True:
                grown = held.copy()
                grown[1:] |= held[:-1]
                grown[:-1] |= held[1:]
                grown[:, 1:] |= held[:, :-1]
                grown[:, :-1] |= held[:, 1:]
                grown &= now
                if (grown == held).all():
                    break
                held = grown
            area = (now & ~held).sum() / per_mm**2
            if area > 0.01:
                found.append((round(float(z), 2), round(float(area), 2)))
        below, z = now, first + layer / 2 if z < first else z + layer
    return found


# %% Force: a rough estimate. Good for comparing two designs, NOT for the real number
def estimate(p: SnapParams, modulus: float = 2000.0, friction: float = 0.3) -> dict[str, float]:
    """Push-in and pull-out force (N), strain (%) at the arm's root. Defaults: PETG.

    The pin's and the tooth's profile are rigid, the arm is a beam fixed at its root. For every position
    of the pin: how far is the arm pushed out, and how steep is the contact there?
    Strain: the less, the longer the joint stays tight. The old Fusion M, with the same formula: 10 %
    (horizontal) and 4.5 % (vertical). A 3D calculation of 4 sockets gave the same stiffness (within 11 %)
    and about 2/3 of this strain. PETG starts to stay bent at roughly 4 % real strain.
    """
    q, step = p.profile(), 0.001
    z = np.arange(0, q.z_tip + 1, step)
    cx, cz = q.center
    pin = np.zeros_like(z)
    pin = np.where(z < q.cone_end[1], q.base_r - z * tan(q.cone_angle), pin)
    on_arc = (z >= q.cone_end[1]) & (z <= q.arc_end[1])
    pin = np.where(on_arc, cx - np.sqrt(np.clip(p.groove_r**2 - (z - cz) ** 2, 0, None)), pin)
    on_slope = (z > q.arc_end[1]) & (z < q.fillet_start[1])
    pin = np.where(on_slope, q.arc_end[0] + (z - q.arc_end[1]) * tan(q.alpha), pin)
    f = p.head_fillet
    on_fillet = (z >= q.fillet_start[1]) & (z > q.arc_end[1]) & (z <= q.fillet_z)
    pin = np.where(on_fillet, p.head_r - f + np.sqrt(np.clip(f**2 - (z - q.fillet_z) ** 2, 0, None)), pin)
    pin = np.where((z > q.fillet_z) & (z <= q.z_dome), p.head_r, pin)
    on_dome = (z > q.z_dome) & (z <= q.z_tip)
    round_edge = np.sqrt(np.clip(1 - ((z - q.z_dome) / (q.z_tip - q.z_dome)) ** 2, 0, None))
    pin = np.where(on_dome, p.tip_flat_r + (p.head_r - p.tip_flat_r) * round_edge, pin)

    r, dz = p.groove_r - p.tooth_gap, np.abs(z - p.tooth_z)
    tooth = np.where(
        dz <= r * sin(q.alpha),
        cx - np.sqrt(np.clip(r**2 - dz**2, 0, None)),
        cx - r * cos(q.alpha) + (dz - r * sin(q.alpha)) / tan(q.alpha) if q.alpha < radians(89) else 99.0,
    )
    # pull the pin out step by step: x = how far the arm is pushed out
    moves = range(0, int((q.z_tip - p.tooth_z + 1) / step), 5)
    x = np.array([max(0.0, float((np.append(pin[m:], np.zeros(m)) - tooth).max())) for m in moves])
    slope = np.gradient(x, 5 * step)
    stiffness = modulus * p.arm_h * p.arm_t**3 / (4 * p.arm_l**3)
    force = lambda s: 2 * stiffness * x * (s + friction) / np.clip(1 - friction * s, 0.05, None)
    return {
        "stiffness N/mm": stiffness,
        "rest bend mm": float(x[0]),
        "max bend mm": float(x.max()),
        "push in N": float(force(-slope).max()),
        "pull out N": float(force(slope).max()),
        "strain %": 150 * p.arm_t * float(x.max()) / p.arm_l**2,
    }


def print_estimates(rows: dict[str, SnapParams]) -> None:
    table = {name: estimate(p) for name, p in rows.items()}
    print("".ljust(16) + "".join(name.rjust(12) for name in table))
    for key in next(iter(table.values())):
        print(key.ljust(16) + "".join(f"{row[key]:.2f}".rjust(12) for row in table.values()))


# %% Random parameter sets
def random_params(rng: random.Random) -> SnapParams:
    """A random but allowed parameter set, good for every beta: tries until one is accepted."""
    while True:
        base = SIZES[rng.choice(list(SIZES))]
        scale = lambda name, lo=0.75, hi=1.3: round(getattr(base, name) * rng.uniform(lo, hi), 2)
        try:
            p = replace(
                base, opening_d=scale("opening_d"), neck_d=scale("neck_d"), to_neck=scale("to_neck", 0.9, 1.6), tip_l=scale("tip_l"), lead_in=scale("lead_in", 0.6, 2),
                front_t=scale("front_t"), groove_r=scale("groove_r", 0.6, 1.5), release_angle=rng.uniform(30, 90), head_fillet=scale("head_fillet", 0.3, 2),
                arm_t=scale("arm_t"), arm_h=scale("arm_h"), arm_l=scale("arm_l"), tooth_w=scale("tooth_w"), root_fillet=scale("root_fillet", 0.3, 2),
                overhang=rng.uniform(20, 50),
            )  # fmt: skip
            if sf._arm_h_needed(p, 90) <= p.arm_h and sf._arm_z(p, 90) - p.tooth_z <= 0.15:
                return p
        except ValueError:
            continue


# %% By hand: the sizes, and a joint of your own
if __name__ == "__main__":
    mine = replace(SIZES["M"], neck_d=3.1)
    print_estimates({**SIZES, "mine": mine})
    for beta in (0, 90):
        print(f"mine at beta {beta}:", check(mine, beta) or "ok")

# %%
