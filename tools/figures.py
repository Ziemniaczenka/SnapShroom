"""The README's figures, drawn from the code: they change when the joint does.

    joining.png       a box and its lid, a corner cut away: the pins over their sockets, and clicked shut
    try_plate.png     the release to try out, as printed: M and L, each a block with five angles and two pins
    section.png       one joint, cut at the arms' layer, with names for its parts
    print_angles.png  the socket printed at five angles: the arms always lie flat in the layers

Run it as a script, or cell by cell: each cell writes its picture into docs/. About a minute in all.
Needs Pillow (pip install -e ".[tools]").

Cells: Setup → Joining → Section → Print angles → Try plate.
"""

# %% Setup
import importlib
import sys
from pathlib import Path

from build123d import *
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:  # the folder with render.py
    sys.path.insert(0, str(HERE))
import render  # noqa: E402
import snapshroom  # noqa: E402

importlib.reload(snapshroom)  # the console keeps the OLD module until you reload it
importlib.reload(render)
from render import View, annotate, arrow, fit, text  # noqa: E402
from snapshroom import SnapPin, SnapSocketNegative, mate_location, print_location, snapfit  # noqa: E402

DOCS = HERE.parent / "docs"
SIZE = "M"
CASE, CASE_CUT = (170, 190, 210), (95, 130, 170)  # the part with the socket: outside, cut faces
ARM, ARM_CUT = (120, 175, 225), (45, 120, 200)  # its arms
PIN, PIN_CUT = (245, 185, 110), (225, 130, 55)  # the part with the pin
BED = (200, 200, 200)


def _plane_cut(plane: Plane) -> tuple:
    o, n = plane.origin, plane.z_dir
    return (o.X, o.Y, o.Z), (n.X, n.Y, n.Z)


# %% Joining: a box and its lid, a post in each corner. The box is printed standing (beta 90). The front right
# corner is cut away through the pin's axis, across the arms: the clicked joint is magnified in the circle
if __name__ == "__main__":
    LENGTH, WIDTH, HEIGHT, WALL, RADIUS, POST, LID = 46.0, 32.0, 15.0, 1.8, 4.0, 10.0, 2.4
    posts = [(sx * (LENGTH / 2 - WALL - POST / 2), sy * (WIDTH / 2 - WALL - POST / 2)) for sx in (-1, 1) for sy in (-1, 1)]
    inside = RectangleRounded(LENGTH - 2 * WALL, WIDTH - 2 * WALL, RADIUS - WALL)
    for x, y in posts:  # each post fills its corner
        inside -= Pos(x + 2 * (1 if x > 0 else -1), y + 2 * (1 if y > 0 else -1)) * Rectangle(POST + 4, POST + 4)
    inside = fillet(inside.vertices(), 1.5)
    box = extrude(RectangleRounded(LENGTH, WIDTH, RADIUS), amount=HEIGHT) - Pos(0, 0, WALL) * extrude(inside, amount=HEIGHT)
    lid = Pos(0, 0, HEIGHT) * extrude(RectangleRounded(LENGTH, WIDTH, RADIUS), amount=LID)
    lid = fillet(lid.edges().group_by(Axis.Z)[-1], 1.0)
    for x, y in posts:
        place, beta = mate_location((x, y, HEIGHT), insert=(0, 0, -1), print_up=(0, 0, 1), arm_dir=(0, 1, 0))
        box -= place * SnapSocketNegative(SIZE, beta=beta)
        lid += place * SnapPin(SIZE)

    x0, y0 = max(x for x, _ in posts), min(y for _, y in posts)  # the front right post
    side = x0 - 4.6  # the notch's other side, beside the socket
    notch = Pos(side, y0, 0) * Box(100, 100, 100, align=(Align.MIN, Align.MAX, Align.CENTER))
    lift = 12.0
    cut = [((side, y0, z), (1, 0, 0)) for z in (0, lift)] + [((x0, y0, z), (0, 1, 0)) for z in (0, lift)]
    opened = [(box - notch, CASE, CASE_CUT), (Pos(0, 0, lift) * (lid - notch), PIN, PIN_CUT)]
    clicked = [(box - notch, CASE, CASE_CUT), (lid - notch, PIN, PIN_CUT)]
    look = (-0.5, 1.0, -0.32)  # low (16°): a pin whole under the lid's front edge, beside the cut one
    picture = Image.new("RGB", (1600, 640), "white")
    view = fit(View(direction=look, size=(800, 640)), [s for s, _, _ in opened], margin=0.05, pad=(0, 0, 0, 50))
    picture.paste(render.render(opened, view, cut=cut, smooth=False), (0, 0))
    small = fit(View(direction=look, size=(800, 640)), [s for s, _, _ in clicked], margin=0.05, pad=(0, 230, 260, 50))
    picture.paste(render.render(clicked, small, cut=cut, smooth=False), (800, 0))
    R, at, centre = 170, (x0, y0, HEIGHT - 2.0), (1400, 205)  # the circle: radius (px), the point it shows, where
    detail = render.render(clicked, View(direction=look, size=(2 * R, 2 * R), center=at, scale=34.0), cut=cut, smooth=False)
    round_ = Image.new("L", detail.size, 0)
    ImageDraw.Draw(round_).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    draw, (cx, cy), grey = ImageDraw.Draw(picture), small.px(at), (90, 90, 90)
    draw.line([(800 + cx, cy), centre], fill=grey, width=2)
    draw.ellipse((800 + cx - 14, cy - 14, 800 + cx + 14, cy + 14), outline=grey, width=2)
    picture.paste(detail, (centre[0] - R, centre[1] - R), round_)
    draw.ellipse((centre[0] - R, centre[1] - R, centre[0] + R, centre[1] + R), outline=grey, width=3)
    text(picture, (400, 620), "pins on the lid, sockets in the box", anchor="ms")
    text(picture, (1200, 620), "pushed together: clicked shut", anchor="ms")
    arrow(picture, (770, 330), (830, 330))
    picture.save(DOCS / "joining.png")
    print("joining.png")


# %% Section: one joint at beta 0, cut at the arms' layer and seen from above, as it's printed
if __name__ == "__main__":
    beta = 0
    joint = snapfit(SIZE, beta)
    p = joint.socket.p.at(beta)
    room = snapshroom._room(p, beta)
    layer = room.plane  # local x: outwards (one arm), y: towards its root, z: print-up
    bb = joint.socket.bounding_box()
    base = snapshroom._box((bb.min.X - 1.5, bb.max.X + 1.5), (bb.min.Y, bb.max.Y), (-2.0, 0))  # the part with the pin
    wall = snapshroom._box((bb.min.X - 1.5, bb.max.X + 1.5), (bb.min.Y, bb.max.Y), (0, bb.max.Z + 1.0)) - joint.socket_negative
    side = snapshroom._arm_parts(p, beta)
    arm = (side.arm + side.tooth) & layer * snapshroom._box((-99, 99), (-99, p.arm_length(beta)), (-99, 99))  # up to its root
    arms = arm + mirror(arm, Plane.YZ)
    below = layer * snapshroom._box((-99, 99), (-99, 99), (-99, 0))
    scene = [((wall - arms) & below, CASE, CASE_CUT), (wall & arms & below, ARM, ARM_CUT), ((joint.pin + base) & below, PIN, PIN_CUT)]

    d = -layer.z_dir
    view = fit(View(direction=(d.X, d.Y, d.Z), size=(1200, 600)), [s for s, _, _ in scene], pad=(250, 20, 330, 20))
    picture = render.render(scene, view, cut=[_plane_cut(layer)])
    q = p.profile()
    at = lambda x, y: tuple(layer.from_local_coords((x, y, 0)))  # noqa: E731  in the arms' layer
    left = lambda pt: (-pt[0], pt[1], pt[2])  # noqa: E731  the same on the other side
    annotate(picture, view, [
        ("head", (-1.2, 0, (q.fillet_z + q.z_tip) / 2 + 0.3)),
        ("neck", (p.neck_d / 2 - 0.05, 0, p.neck_z + 0.1)),
        ("tooth: rests on the slope\nunder the head", at(p.nose_r + 0.25, 0)),
        ("arm: bends out\nto let the head by", at(p.arm_x + p.arm_t / 2, p.arm_length(beta) * 0.55)),
        ("its root", left(at(p.arm_x + p.arm_t / 2, p.arm_length(beta) - 0.3))),
        ("side wall: stops the arm", at(room.slot_x + 0.25, p.arm_length(beta) * 0.2)),
        ("front wall", (p.opening_d / 2 + 0.9, 0, p.front_t / 2)),
        ("the part with the socket", (bb.max.X + 0.6, 0, bb.max.Z + 0.3)),
        ("the part with the pin", (bb.min.X - 0.6, 0, -1.0)),
    ])  # fmt: skip
    picture.save(DOCS / "section.png")
    print("section.png")


# %% Print angles: five sockets with their pins, as printed. Back row cut through the pin's axis: the opening turns.
# Front row cut at the arms' layer: the arms are the same at every angle
if __name__ == "__main__":
    BETAS = {90: "90: opening up", 45: "45", 0: "0: sideways", -45: "-45", -90: "-90: on the bed"}
    STEP, ROW = 14.0, 14.0
    AXIS = Plane((0, 0, 0), x_dir=(0, 1, 0), z_dir=(-1, 0, 0))  # through the pin's axis and print-up, in the joint's frame
    scene, cut, shown = [], [], []
    for i, beta in enumerate(BETAS):
        joint = snapfit(SIZE, beta)
        turn = Rot(Z=-90) * print_location(beta)  # the joint's frame -> as printed, z up, turned so the axis cut faces us
        for row, plane in enumerate((AXIS, snapshroom._room(joint.socket.p, beta).plane)):
            place = Pos(i * STEP, -row * ROW, -(turn * joint.socket).bounding_box().min.Z) * turn  # on the bed, z = 0
            # the part around the socket: flat on the bed, its mating face at beta
            bb = (place * joint.socket).bounding_box()
            part = Pos(bb.center().X, bb.center().Y, 0) * Box(bb.size.X + 1.6, bb.size.Y + 1.6, bb.max.Z + 0.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
            part = part & place * snapshroom._box((-99, 99), (-99, 99), (0, 99)) - place * joint.socket_negative
            half = place * (plane * snapshroom._box((-99, 99), (-99, 99), (-99, 0)))
            scene += [(part & half, CASE, CASE_CUT), (place * joint.pin & half, PIN, PIN_CUT)]
            cut.append(_plane_cut(Plane(place * plane.location)))
            shown.append(part)
    bed = Pos(2 * STEP, -ROW / 2, 0) * Box(5 * STEP + 2, 2 * ROW + 6, 0.6, align=(Align.CENTER, Align.CENTER, Align.MAX))
    scene.append((bed, BED, BED))
    view = fit(View(direction=(-0.35, 1.0, -0.7), size=(1600, 640)), [bed, *shown], margin=0.02, pad=(110, 10, 10, 40))
    picture = render.render(scene, view, cut=cut)
    for i, caption in enumerate(BETAS.values()):
        x, _ = view.px((i * STEP, -ROW - 4, 0))
        text(picture, (x, 625), "beta " + caption, anchor="ms")
    for row, caption in enumerate(("cut through\nthe pin's axis", "cut at the\narms' layer")):
        x, y = view.px((-0.5 * STEP, -row * ROW, 2))
        text(picture, (16, y), caption, size=20, anchor="lm")
    arrow(picture, (1560, 260), (1560, 140))
    text(picture, (1545, 130), "up when\nprinting", size=20, anchor="rd")
    picture.save(DOCS / "print_angles.png")
    print("print_angles.png")


# %% Try plate: what tools/try_plate.py exports, as it lies on the build plate
if __name__ == "__main__":
    import test_bodies  # noqa: E402

    importlib.reload(test_bodies)
    plate = test_bodies.test_plate(test_bodies.RELEASE)
    bodies = list(plate.children)
    blocks = [b for b in bodies if b.label.startswith("block")]
    scene = [(b, CASE, CASE) if b in blocks else (b, PIN, PIN) for b in bodies]
    bb = plate.bounding_box()
    bed = Pos(bb.center().X, bb.center().Y, 0) * Box(bb.size.X + 8, bb.size.Y + 8, 0.6, align=(Align.CENTER, Align.CENTER, Align.MAX))
    view = fit(View(direction=(0.4, 1.0, -0.6), size=(1200, 560)), [bed, *bodies], margin=0.02, pad=(0, 0, 0, 70))
    picture = render.render([*scene, (bed, BED, BED)], view)
    for block, size in zip(blocks, ("M", "L")):
        b = block.bounding_box()
        x, _ = view.px((b.center().X, b.min.Y - 3, 0))
        text(picture, (x, 505), size, anchor="ms")
    text(picture, (600, 545), "each block: opening up (90) on top, 45, 0 and -45 down the front, -90 underneath. Two pins beside it", size=20, anchor="ms")
    picture.save(DOCS / "try_plate.png")
    print("try_plate.png")
