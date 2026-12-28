"""Checks for snapshroom.py: geometry, printability, and a rough force estimate.

    check(p, beta)        all problems of one joint, as text
    hanging_edges(p, b)   the ceiling's first layer: its edges that hang over the arms
    hanging_loop(p, b)    the ceiling's second layer: does the hole's wall have something to lie on?
    broken_bridge(p, b)   does the arm's first layer really reach from its root to the wall?
    islands(body)         cuts a body into layers: does anything start in mid-air?
    estimate(p)           push-in and pull-out force, strain

pytest runs them (test_snapshroom.py). By hand, to try values: the last cell, or `python tests/checks.py`.
"""

# %% Setup
import importlib
import random
from dataclasses import replace
from math import atan, cos, degrees, radians, sin, tan

import numpy as np
import snapshroom as sf
from build123d import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check

if __name__ == "__main__":
    importlib.reload(sf)  # the console keeps the OLD module until you reload it
from snapshroom import SIZES, SnapParams, SnapPin, SnapSocket, SnapSocketNegative  # noqa: E402


# %% Geometry and printability
def flat_ceilings(socket: Part, p: SnapParams, beta: float) -> tuple[float, float, tuple]:
    """What the printer can't reach without support: total area (mm²), flattest slope (°), center.

    Looks at the mesh of the cut: every triangle that faces down and is flatter than p.overhang.
    The slots' own ceilings are left out: they are straight bridges (see hanging_edges).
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
    m = sf._room(p, beta)
    in_slot = np.abs(c[:, 0]) > min(m.slot_in, m.edge - 0.5) - 1e-3
    height = (c - np.array(tuple(m.plane.origin))) @ up
    steps = [m.ceiling] if m.flat else [m.ceiling + m.step + i * sf.LAYER for i in range(1, len(m.edges))]
    for z in steps:  # the hole's own flat end, or the straight steps that close it
        in_slot |= np.abs(height - z) < 1e-3
    bad = (slope < p.overhang - 1.5) & ~outside & ~in_slot
    if not bad.any():
        return 0.0, 90.0, (0.0, 0.0, 0.0)
    center = (c[bad] * area[bad, None]).sum(axis=0) / area[bad].sum()
    return float(area[bad].sum()), float(slope[bad].min()), tuple(round(float(v), 2) for v in center)


def hanging_edges(p: SnapParams, beta: float) -> list[tuple[float, float, float]]:
    """The edges of the ceiling's first layer that hang over a slot: (length, how far from straight, how far
    off the arm's direction in degrees). Straight and along the arm = a bridge that can be pulled tight."""
    m = sf._room(p, beta)
    front = p.shaft_l + p.front_t - m.step * max(0.0, sin(radians(beta))) + 0.02  # what's in front of it lies on the front wall
    inside = lambda q: m.slot_in + 0.02 < abs(q.X) < m.slot_x - 0.02 and m.y0 + 0.02 < q.Y < m.y1 - 0.02
    layer = (m.plane.location.inverse() * SnapSocket(p, beta)) & Plane.XY.offset(m.ceiling + m.step / 2) * Rectangle(50, 50)
    found = []
    for edge in layer.edges():
        points = [edge.position_at(t) for t in np.linspace(0, 1, 41)]
        points = [q for q in points if inside(q) and m.plane.from_local_coords(q).Z > front]
        if len(points) > 2 and (line := points[-1] - points[0]).length > 0.3:
            off = max((q - points[0]).cross(line).length / line.length for q in points)
            found.append((line.length, off, abs(Vector(0, 1, 0).get_signed_angle(line, Vector(0, 0, 1))) % 180))
    return found


def hanging_loop(p: SnapParams, beta: float) -> float:
    """How far the hole's walls in the ceiling's second layer hang over the edge of the first one (mm).
    The 30° slope is 0.35. More than one line (0.45) = a loose loop right over the pin."""
    m = sf._room(p, beta)
    socket = m.plane.location.inverse() * SnapSocket(p, beta)
    first, second = (socket & Plane.XY.offset(m.ceiling + (i + 0.5) * sf.LAYER) * Rectangle(50, 50) for i in (0, 1))
    points = [e.position_at(t) for e in second.edges() for t in np.linspace(0, 1, 21)]
    near = [q for q in points if abs(q.X) < m.slot_x and m.y0 < q.Y < m.y1]
    return max((first.distance_to(q - Vector(0, 0, sf.LAYER)) for q in near), default=0.0)


def broken_bridge(p: SnapParams, beta: float) -> bool:
    """Is there a gap anywhere between the arm's root and the wall at its free end, in the arm's first layer?
    Looks along the bridge at three heights: near ±45 the front wall's face is slanted. With a post or a stand: up to the arm's end."""
    m = sf._room(p, beta)
    socket, x = m.plane.location.inverse() * SnapSocket(p, beta), sum(m.bridge_x) / 2
    y0 = max(m.y0, (p.shaft_l + p.front_t - m.arm_z - m.h * sin(radians(beta))) / max(cos(radians(beta)), 1e-9))  # the slot's end, or the front wall
    if p.post or p.stand:
        y0 = -p.tooth_w / 2 + 0.2
    for part in (0.1, 0.5, 0.9):
        line = socket & sf._box((x - 0.01, x + 0.01), (y0 - 0.2, m.y1 + 0.2), (-m.h + part * p.bridge_t - 0.005, -m.h + part * p.bridge_t + 0.005))
        if len(line.solids()) != 1 or line.bounding_box().size.Y < m.y1 - y0 + 0.2:
            return True
    return False


def self_crossing(shape: Part) -> bool:
    """is_valid misses faces that cut through each other. This finds them."""
    return not BRepAlgoAPI_Check(shape.wrapped, True, True).IsValid()


def check(p: SnapParams, beta: float) -> list[str]:
    """All problems of one joint, as text. Empty = fine."""
    p, problems = p.at(beta), []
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
    m = sf._room(p, beta)
    free = m.plane * sf._box((-99, 99), (-99, m.y1 - p.gap_xy - p.root_fillet), (-99, 99))
    bridge_layer = m.plane * sf._box((-99, 99), (-99, 99), (-m.h, -m.h + p.bridge_t))
    arm = ((side.arm + side.tooth) & free) - bridge_layer
    need = min(p.gap_xy, p.gap_side, p.gap_bottom, p.gap_top, min(p.gap_front, p.gap_front_down) - sf.LAYER)
    if (d := arm.distance_to(solid_walls)) < need * 0.95:
        problems.append(f"arm: only {d:.3f} to the walls, {need:.3f} planned")
    if side.rib and (d := (side.arm + side.tooth + side.bridge).distance_to(side.rib)) < (p.stand or p.rib) * 0.95:
        problems.append(f"rib: only {d:.3f} to the arm, {p.stand or p.rib:.3f} planned")
    if broken_bridge(p, beta):
        problems.append("the bridge doesn't reach from the arm to the wall")
    if side.post:  # the post is all there, from the slot's floor up to the arm
        inside = side.post & side.slot
        if not inside.solids() or abs((socket & inside).volume - inside.volume) > 0.02 * inside.volume:
            problems.append("post: not all there")

    for length, off, angle in hanging_edges(p, beta):
        if off > 0.02 or min(angle, 180 - angle) > 1:
            problems.append(f"ceiling: an edge of {length:.1f} hangs over the arm, {off:.2f} off straight, {angle:.0f} deg off the arm")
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
def bending(x: np.ndarray, p: SnapParams, beta: float, modulus: float, limit: float) -> np.ndarray:
    """Force at the tooth when the arm is bent by x for the first time. Above `limit` (MPa) the plastic gives in."""
    h, t, length = p.arm_height(beta), p.arm_t, p.arm_length(beta)
    stiffness = modulus * h * t**3 / (4 * length**3)
    first = limit * h * t**2 / (6 * length)  # here the root's surface starts to give in
    f = np.linspace(1, 1.4999, 2000)
    beyond = np.interp(x * stiffness / first, (5 - (3 + f) * np.sqrt(3 - 2 * f)) / f**2, f)
    return np.where(x * stiffness <= first, x * stiffness, first * beyond)


def estimate(p: SnapParams, beta: float = 0, modulus: float = 2000.0, limit: float = 50.0, friction: float = 0.3) -> dict[str, float]:
    """Push-in and pull-out force (N), for arms that move freely. Defaults: PETG.

    The pin's and the tooth's profile are rigid, the arm is a beam fixed at its root. For every position
    of the pin: how far is the arm pushed out, and how steep is the contact there?
    "first": a new joint. "later": the arm stays bent a bit after the first click and works in what's left.
    A 3D calculation of 4 sockets gave the same stiffness (within about 20 %). Wear and printing errors are not in it.
    "stays bent" and "later" are far too pessimistic: 49 on plate 10 bent 0.70 and held the most.

    What sorted the printed versions at 0 (plates 9 and 10), within a size:
    "contact at rest": how steep the tooth sits on the pin, from its axis. Steep (60°) holds; on the head's round
        edge it's flatter, and the pin turns and pulls out easily.
    "click left": what's left of the click with the pin's layer steps (printed standing, each layer about the
        section at its middle), wherever the layers fall. Below about 0.15 the click got weak or went (travel).
    """
    p = p.at(beta)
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
        p.nose_r + r - np.sqrt(np.clip(r**2 - dz**2, 0, None)),
        p.nose_r + r - r * cos(q.alpha) + (dz - r * sin(q.alpha)) * tan(q.alpha) if q.alpha < radians(89) else 99.0,
    )
    # pull the pin out step by step: x = how far the arm is pushed out
    moves = range(0, int((q.z_tip - p.tooth_z + 1) / step), 5)
    x = np.array([max(0.0, float((np.append(pin[m:], np.zeros(m)) - tooth).max())) for m in moves])
    slope = np.gradient(x, 5 * step)

    def click_left(phase: float) -> float:
        stepped = np.interp(np.round((z - phase) / sf.LAYER) * sf.LAYER + phase, z, pin)
        bend = np.array([max(0.0, float((np.append(stepped[m:], np.zeros(m)) - tooth).max())) for m in moves])
        return float(bend.max() - bend[0])

    stiffness = modulus * p.arm_height(beta) * p.arm_t**3 / (4 * p.arm_length(beta) ** 3)
    most = float(bending(x.max(), p, beta, modulus, limit))
    stays = float(x.max()) - most / stiffness  # bent after the first click
    later = np.clip(x - stays, 0, None)
    axial = lambda side, s: float((2 * side * (s + friction) / np.clip(1 - friction * s, 0.05, None)).max())
    return {
        "stiffness N/mm": stiffness,
        "rest bend mm": float(x[0]),
        "contact at rest deg": degrees(atan((x[4] - x[0]) / (4 * 5 * step))),
        "click left mm": min(click_left(phase) for phase in (0.0, 0.05, 0.1, 0.15)),
        "max bend mm": float(x.max()),
        "stays bent mm": stays,
        "first push in N": axial(bending(x, p, beta, modulus, limit), -slope),
        "later push in N": axial(stiffness * later, -slope),
        "later pull out N": axial(stiffness * later, slope),
    }


def print_estimates(rows: dict[str, SnapParams], beta: float = 0) -> None:
    table = {name: estimate(p, beta) for name, p in rows.items()}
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
                arm_t=scale("arm_t"), arm_h=scale("arm_h"), arm_h90=scale("arm_h90"), arm_l=scale("arm_l"), arm_l90=scale("arm_l90", 0.75, 1.5), tooth_w=scale("tooth_w"),
                root_fillet=scale("root_fillet", 0.3, 2), preload=scale("preload", 0, 1.5), preload90=scale("preload90", 0, 1.5), gap_top=scale("gap_top", 0.6, 1.2),
                gap_bottom=scale("gap_bottom", 0.6, 1.2), gap_front=scale("gap_front", 0.7, 1.3), gap_front_down=scale("gap_front_down", 0.7, 1.3), gap_side=scale("gap_side", 0.7, 1.5),
                bridge_w=scale("bridge_w", 0.5, 1.2), beam=rng.choice([0, 0.5]), rib=rng.choice([0, 0.2]), overhang=rng.uniform(20, 50),
            )  # fmt: skip
            fits = lambda beta: sf._arm_h_needed(p, beta) <= p.arm_height(beta) and sf._first_touch(p, beta) >= p.first_touch
            if all(fits(beta) for beta in range(-90, 91, 5)):  # _room() raises if it doesn't fit
                return p
        except ValueError:
            continue


# %% By hand: the sizes, and a joint of your own
if __name__ == "__main__":
    mine = replace(SIZES["M"], arm_t=1.0)
    for beta in (0, 90):
        print(f"beta {beta}")
        print_estimates({**SIZES, "mine": mine}, beta)
        print(f"mine at beta {beta}:", check(mine, beta) or "ok")

# %%
