# SnapShroom

Snap-together joints for 3D-printed parts, made with [build123d](https://github.com/gumyr/build123d). Put a mushroom-shaped pin on one part and cut the socket into the other: push them together and they click shut. No screws, no glue, no inserts, and they come apart again when you pull hard or easier if you pry at an angle.

The socket prints without supports in any direction, so the joint can go on any face of your part, however the part lies on the build plate. One line of code places it. Pin also print regardless of orientation though some may require supports.

![A box and its lid with one corner cut away: pins on the lid over sockets in the box's corner posts, then pushed together and clicked shut, the joint magnified: the pin's head held by two teeth](docs/joining.png)

<!-- image: a printed box, open and clicked shut -->

> [!IMPORTANT]
> Most of this repository was written by AI: the code, its tests, the tools and much of the text, from the author's plan, ideas, sketches and decisions, then reviewed, checked in CAD and printed by the author. Every value in the tested joints comes from printed test plates.
>
> Do with that information as you will.

## What you can do with it

- **Close a box:** a lid on a case, a cover over electronics, a battery door.
- **Split a part** that is too big for the printer, or would need supports in one piece, and click the pieces together.
- **Hold parts that must come off again:** a panel you open for service, a holder you take out.
- **Join at any angle:** the socket can face up, sideways, down or anything between, whichever way the part with it is printed.

The pin sits tight: the socket's arms keep pressing on it, so it doesn't rattle or tilt after many clicks.

## What's tested (release 1.1)

| Size | Opening  | Click force | Printing angles `beta` | Material |
| --- | --- | --- | --- | --- |
| `"M"` | 4 mm | medium | every angle from -90 to 90 (printed at 0, ±45, 60, ±90; release 1.0's also at 75, -60) | PETG |
| `"L"` | 6 mm | medium | every angle from -90 to 90 (printed at 0, ±45, 60, 75, -60, ±90) | PETG |

- Printed with a 0.4 mm nozzle and 0.2 mm layers. Release 1.0's joints were clicked tens of times: they keep their force, and the pin doesn't tilt. 1.1 only changes what holds M's arms up while they print.
- **Several pins at once, pushed straight in** (new in 1.1): tested with two pins on a plate, M at 0, ±45, 60 and ±90, L at 90. No socket broke. At 60, two of eight M sockets came out a bit weaker, with one arm bent, but they hold.
- Use PETG, or a material about as stiff and tough. **Not PLA:** its arms broke at the first pushes.
- Between -60 and -90 the socket itself prints fine, but the face of your part around it hangs over by more than 30° and needs support. Every test print and what it showed: [docs/test_prints.md](docs/test_prints.md).

Everything else in the code is [experimental](#experimental).

## Try it first

Print the tested joints before you design with them: a block for M and one for L, each with a socket at 90, 45, 0, -45 and -90, and two pins beside each block. Click a pin into every socket, pull it out, pry it off.

![The test plate as printed: an M block and an L block with five sockets each, two pins beside each block](docs/try_plate.png)

```
git clone https://github.com/Ziemniaczenka/snapshroom
cd snapshroom
pip install -e .
python tools/try_plate.py
```

That writes `out/snapshroom_1.1_M_L.3mf` (and `.step`). Print it as it lies, without supports, in PETG with 0.2 mm layers. The blocks are marked with their size on the back, the pins on their underside.

**Without Python:** the [releases](https://github.com/Ziemniaczenka/snapshroom/releases) have the plate as 3MF and STEP, and a ZIP with every tested joint as STEP for any CAD program: M and L at 90, 45, 0, -45 and -90, each file with the pin, the socket negative and the socket.

## Use it in your project

Not on PyPI. Install it from git, or from a clone, into your project's virtual environment:

```
pip install git+https://github.com/Ziemniaczenka/snapshroom
pip install -e path/to/snapshroom
```

Then cut the socket into one part and add the pin to the other. `mate_location()` takes the point on the face where the two parts touch, the way the pin goes in, and which way is up when the socket's part is printed. It returns the place and the printing angle `beta`:

```python
from build123d import *
from snapshroom import SnapPin, SnapSocketNegative, mate_location

case = Pos(0, 0, 5) * Box(40, 30, 10)
lid = Pos(0, 0, 11) * Box(40, 30, 2)

# on top of the case: the pin goes down into it, and the case is printed as it stands
place, beta = mate_location((10, 0, 10), insert=(0, 0, -1), print_up=(0, 0, 1))
case -= place * SnapSocketNegative("M", beta=beta)
lid += place * SnapPin("M")
```

Print the case as you told `mate_location()`: the socket is only right for that direction. The pin is the same for every `beta`.

| | |
| --- | --- |
| `SnapPin("M")` | the pin: add it to a part |
| `SnapSocketNegative("M", beta)` | subtract it from a part: that makes the socket |
| `SnapSocket("M", beta)` | a block with the socket and the thinnest walls: is there enough material in your part? `missing = place * SnapSocket("M", beta).block() - part` shows what's missing |
| `snapfit("M", beta)` | all three |
| `mate_location(point, insert, print_up)` | where to put them, and the `beta` |
| `print_location(beta)` | turns a socket from the joint's frame to the way it's printed |

All bodies share one origin, the pin's axis on the face where the parts touch, and have a joint there, `"mate"`. Their Z axis is the way the pin goes in, X the way the arms bend.

### The room it needs

The socket goes this deep into your part, at most, over all angles from -90 to 90 (in mm, in the joint's frame). Leave 0.8 of wall around it, more if the part carries load. The pin sticks out of its part by its length.

| | Pin: Ø × length | Socket: depth | Socket: width (X) | Socket: Y |
| --- | --- | --- | --- | --- |
| M | 4.2 × 3.5 | 5.1 (3.8 at ±90, 4.1 at 0) | 7.1 | -3.5 to 3.7 |
| L | 6.2 × 3.6 | 5.9 (3.9 and 4.2 at ±90, 4.1 at 0) | 9.1 | -3.6 to 3.9 |

## How it works

![One joint cut open at the arms' layer: the pin's head has passed the two arms, and their teeth rest under it](docs/section.png)

- **Two arms hold the pin.** When you push the pin in, its head bends them out; behind the head they spring back, and their teeth rest on the steep slope (60°) under it. They still press a little (the preload): that pulls the pin in and keeps it from tilting or rattling. Where the arm is short (at `beta` 0), it presses harder, because it loses part of its press after the first click.
- **The arms always lie flat when printing,** so they bend within the layers and don't split between them. Only the opening and the teeth turn with `beta`, the printing angle: 90 = opening up, 0 = sideways, -90 = on the build plate.

![The socket printed at five angles, cut through the pin's axis (back) and at the arms' layer (front): the opening turns, the arms stay flat](docs/print_angles.png)

- **Each arm is built on a bridge,** two lines wide, that starts at its root. In L it goes on to the wall, in M it ends on a small post under the arm's free end. The first time you put the pin in, the arms break off the wall or the post: expect that push to be harder.
- **The side wall stops the arm** just behind its furthest position, so it can't be bent too far.
- **The ceiling over the arms starts with straight bridges,** with a few layers of air above the arms, so they don't stick to it.
- **Every value can be changed:** `SnapPin("M", neck_d=3.1)`. Give the pin and the socket the same changes. The table and what each value does are at the top of [src/snapshroom.py](src/snapshroom.py). A changed value is no longer the tested joint: print a test first.

<!-- image: a socket printed with windows over its arms (tools/test_bodies.py, window=True), the pin in it -->

## Experimental

In the code, but not finished: they work in some directions, or weren't printed enough. See [docs/plan.md](docs/plan.md).

| | Where it stands |
| --- | --- |
| `"S"` (3 mm opening) | works, but gets weaker at +45 and ±90 after many clicks |
| `"MF"`, `"LF"`: a stronger click, the same pins as M and L | LF worked at every angle tested. MF broke at +90 on the first push; less preload there fixes it, not yet in the table |
| `SnapSocketNegative("L", beta, post=0.4)` | M's post in L, instead of the bridge to the wall. Not printed yet: L's bridge hasn't caused trouble. `post=0` gives M its bridge from release 1.0 back |
| `SnapDoublePin("M")` | a loose pin for two sockets, when neither part can have a pin. Printed lying on its flat side, or with `flat=False` round and standing on a tip |
| `SnapPin("L", shaft_l=6)` | a dowel: a round shaft before the snap, in a close bore, carries bending. The socket needs the same `shaft_l`. Tested only at 0 |

## Used in

- [ReThink keyboard](https://github.com/Ziemniaczenka/ReThink_keyboard): older ThinkPad keyboards made into standalone Bluetooth and USB keyboards. Its 3D-printed case is generated in build123d, and its parts click together with SnapShroom joints.

Using it somewhere? Open an issue or a pull request to add your project here.

## Development

```
pip install -e ".[test,tools]"
pytest              about 4 minutes
pytest -m slow      every angle and 60 random parameter sets, about 8 minutes
```

`tests/test_frozen.py` holds the geometry of releases 1.0 and 1.1: the volume, area and bounding box of M and L at every 5°. A change to the code must keep them; a change to what prints is a new release.

| | |
| --- | --- |
| `tools/test_bodies.py` | pairs and blocks (all five angles in one) to print and pull apart, with a marking (version number, beta). Also with windows, to watch the arms. `TESTS` is the next test plate, `RELEASE` the one above |
| `tools/try_plate.py` | exports `RELEASE`: the plate in [Try it first](#try-it-first) |
| `tools/release.py` | the files for a GitHub release: the plate (3MF, STEP) and the joints as STEP in a ZIP, into `out/release_1.1/` |
| `tools/figures.py` | the pictures in this README, drawn from the code (`tools/render.py`) |
| `tests/checks.py` | geometry, overhangs, layers, and a rough estimate of the force |

## License

[Apache License 2.0](LICENSE), as build123d.
