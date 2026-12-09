# snapfit

A parametric snap fit for 3D printing, made with [build123d](https://github.com/gumyr/build123d): a round pin, and a socket with two flexing arms that you cut into your part. The socket prints without supports in any direction you choose.

![The socket and the pin at five printing angles](docs/overview.png)

```python
from build123d import *
from snapfit import SnapPin, SnapSocketNegative, mate_location

case = Pos(0, 0, 5) * Box(40, 30, 10)
lid = Pos(0, 0, 11) * Box(40, 30, 2)

# on top of the case, the pin goes down into it, the case is printed as it stands
place, beta = mate_location((10, 0, 10), insert=(0, 0, -1), print_up=(0, 0, 1))
case -= place * SnapSocketNegative("M", beta=beta)
lid += place * SnapPin("M")
```

**Status:** with the table of plate 8 (a gentler first push: a pointier pin, longer arms at ±90), S, M and L work at 0, ±45 and -90 (PETG), **and at 90 11 times in 12** (plate 7's table: about 4 in 5). After the first click the pin could turn in the socket, most of all at 0. The first dowel, which carries bending, works but can pivot slightly. The table now has a shallower groove with a rounder tooth, so the teeth keep pressing: test plate 9, not printed yet. See [docs/test_prints.md](docs/test_prints.md) and [docs/plan.md](docs/plan.md).

## How it works

- **The arms always lie flat when printing,** so they bend within the layers. Only the opening and the teeth turn with `beta`, the printing angle: 90 = opening up, 0 = sideways, -90 = on the build plate.
- **The teeth rest on the slope under the pin's head** and press a little. That pulls the pin in.
- **Each arm is built on a bridge,** two lines wide, from its root to the wall. The bridges should break the first time you put the pin in.
- **The side wall stops the arm** just behind its furthest position, so it can't be bent too far.
- **The ceiling over the arms starts with straight bridges.** Curved lines in the air sag, and then the arms stick to the ceiling. There are 3–5 layers of air as well.
- **The pin is the same for every `beta`.** Printed standing, or lying with a flat side cut on it, it held about the same (plate 5).

## What you get

| | |
| --- | --- |
| `SnapPin("M")` | the pin: add it to a part |
| `SnapDoublePin("M")` | a loose pin for two sockets, when neither part can have a pin. Printed lying on its flat side, or with `flat=False` round and standing on a tip (holds much better; give it a brim) |
| `SnapPin("L", shaft_l=6)` | a dowel (first test on plate 8: works, can pivot slightly): a round shaft before the snap, in a close bore, carries bending. The socket needs the same `shaft_l`, and gets that much deeper. `SnapDoublePin` too |
| `SnapSocketNegative("M", beta)` | subtract it from a part: that makes the socket |
| `SnapSocket("M", beta)` | a block with the socket and the thinnest walls: is there enough room in your part? |
| `snapfit("M", beta)` | all three |
| `mate_location(point, insert, print_up)` | where to put them, and the `beta` |

All bodies have the same origin (the pin's axis on the face where the parts touch) and a joint there, `"mate"`.

Sizes `"S"`, `"M"` and `"L"` have an opening of 3, 4 and 6 mm. Any value can be changed: `SnapPin("M", neck_d=3.1)`. The table and what each value does are at the top of [src/snapfit.py](src/snapfit.py). Give the pin and the socket the same changes.

## Install

Not published yet. From a clone, into the virtual environment of your project:

```
pip install -e path/to/snapfit
```

## Development

```
pip install -e ".[test,tools]"
pytest              about 4 minutes
pytest -m slow      every angle and 60 random parameter sets, about 8 minutes
```

| | |
| --- | --- |
| `tools/test_bodies.py` | pairs and blocks (all five angles in one) to print and pull apart, with a marking (version number, beta). Also with windows, to watch the arms |
| `tools/compare_old.py` | the new sockets next to the old Fusion 360 ones (needs `reference/`, not in git) |
| `tests/checks.py` | geometry, overhangs, layers, and a rough estimate of the force |
