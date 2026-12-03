# Test prints

One row per version letter. The bodies come from `TESTS` in [tools/test_bodies.py](../tools/test_bodies.py). Marking: size, beta, version (`M-45A`).

**What to note for each pair:** Do the arms move freely after the first click? Is the hold weak, good or too strong? After about 30 cycles: is there a gap, are the teeth worn or sheared, are the arms bent or stuck open?

## Plate A–D (Dec 3, 2026)

Bambu Lab H2D, 0.4 mm nozzle, Bambu PETG Basic, 0.16 mm layers (first 0.2), Arachne, 2 walls, no supports.

Made from the table's M on that day: `opening_d=4, neck_d=3.3, to_neck=0.8, tip_l=1.6, arm_t=0.8, arm_h=1.4, arm_l=2.5, preload=0.08`. The bite is how far the arm bends when the head passes.

| Version | Different from the table | Bite | Pull-out, estimated | Result |
| --- | --- | --- | --- | --- |
| A | – | 0.25 mm | 9 N | |
| B | `preload=0`: the teeth don't press on the pin | 0.25 mm | 9 N | |
| C | `neck_d=3.1` | 0.35 mm | 19 N | |
| D | `neck_d=3.1, arm_h=2.0` (only beta 0) | 0.35 mm | 27 N | |

The estimates are only good for comparing the versions.

**The bridges are not all the same here.** They are 0.2 mm thick, and in 0.16 mm layers that becomes one or two layers, depending on the height:

| Bridge | Bodies |
| --- | --- |
| 1 layer | A-90, A45, A-45, B90, C0, D0 |
| 2 layers (harder to break) | A0, A90, B0, C90 |

Also one layer only: the gap over the arms of A90 and C90, and under the arms of A-90. If arms stick, look there first.

## Old Fusion 360 version

What went wrong with it in use: teeth shear off (probably when the arms are too stiff), arms stay bent or get stuck open, and after many uses a gap of 0.5–1 mm along the pin.
