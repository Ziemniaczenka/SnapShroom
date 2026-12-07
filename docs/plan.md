# Plan

Where we are (plate 4): 0, ±45 and -90 work. At 0 the arms print badly, because the bridge isn't anchored. 90 works only with Y's lower tooth (PETG, not PLA). Pins printed lying hold less than standing ones. Results and causes: [test_prints.md](test_prints.md).

## Plate 5 (proposal, waits for the OK)

### 1. Bridges of two lines

`bridge_w` as wide as the arm (0.8). Then the slicer draws a wall line along each side of the bridge, and each one is part of the loop around the hole beside it: anchored on the wall, as in U (plate 4), where it printed fine at every angle. All checks pass with it. Before export: check every bridge in the slicer again, with its printing order.

Risk: two lines are harder to break than one. E (plate 2) had two lines and its arms moved at 0. At 90 they could hold the arm's lower edge even more; K worked at 90 with one line, so if P fails at 90, that's the first suspect.

### 2. 90: K's arrangement at Q's size

Y's front wall (0.4 instead of 0.6) and 0.6 of air between the arm and the front wall at ±90 (as K, instead of Q's 0.4). The arm and the tooth then sit like K's, but 0.2 closer to the face: the pin stays 3.0 long (Y's pin), and the socket is as deep as Q's. At 0 it's Y, which worked nicely there.

And one step further: the tooth another 0.2 lower on the arm, as in Y (`to_neck=1.2`). Its pin is 3.2 long, the socket at 0 is 0.2 deeper (4.16, like K; old Fusion 4.2), at 90 it's the same.

### 3. The strong step: taller and longer arms

Taller instead of thicker checks out in the estimate. Once the arm yields, its force grows with height × thickness², but the range it springs back over grows with length² / thickness. So thicker arms are stronger but spring over less (U: 0.13 mm). Taller and longer arms are stronger and spring over more:

| At 90 | Pull-out | Springs over | First push | Depth at 90 |
| --- | --- | --- | --- | --- |
| P | 7.8 N | 0.20 mm | 20 N | 3.6 |
| arms 1.2 thick (U) | 15 N | 0.13 mm | 53 N | 3.6 |
| arms 2.8 high, 3.2 long | 11 N | 0.32 mm | 17 N | 4.4 |

At ±90 the length costs no depth, only room beside the socket. It needs a new value, `arm_l90`, like `arm_h90`. At -90 the socket is 0.2 deeper than at 90, so `arm_h90=2.6` to stay at 4.4. At 0 the arm can't get taller (the opening limits it), so there the strong step stays thicker, like U. More than that at 0: a bigger size.

### 4. Pins that hold the same, however they're printed

Why lying pins are weaker, best guess: after the first click only the head's outermost 0.2 mm holds (the arm stays bent by the rest). On a standing pin that's a few layer edges across the pull. On a lying pin the layers run along it where the teeth touch, and the rim is as round as designed.

Ideas that keep one pin for every orientation:

- **Arms that spring over more** (section 3): a 0.05 mm difference at the rim then counts for less. That doesn't help against the friction of layer edges: in the estimate, friction alone can double the force (0.15 → 0.5: 6 → 11 N).
- **Tune the medium step with a lying pin.** Then no pin is weaker than medium, and standing ones are a bit stronger. Check that standing pins don't smear the teeth.
- **The README recommends standing pins,** and double pins standing on a tip (with a brim).

### What's on it

Only three single letters are left that don't look like a digit or a size: P, X, Z. After that, two letters.

| Version | What it is | Printed at |
| --- | --- | --- |
| P | the new M: sections 1 and 2 | 0, ±45, ±90. At 0 also with a lying pin, and the double pin standing |
| X | P with the tooth 0.2 lower, its own pin (3.2) | 90 |
| Z | the strong step: at ±90 arms 2.6 high and 3.2 long, at 0 1.2 thick | 0, ±90 |
| P, X windows | | 90 |

Socket depth at 0 / 45 / -45 / 90 / -90: P 3.96 / 4.43 / 4.72 / 3.60 / 3.80 (old Fusion 4.2 / – / – / 4.4 / 4.4).

## Later

- **Strength in the code:** a simple way to ask for the strong step (`strength="strong"` or similar), with the same pin.
- **A dowel version of the bigger pins:** they pull out easily at an angle because the head is short. Good for most uses, but a pin that carries a load, also bending, needs a long round shaft that fits the hole closely, with the snap at its end.
- **PLA:** the arms bend too far for it (about 10 % at the root, PLA breaks at a few %). Longer arms help, at ±90 for free. A PLA table may need a smaller bite.
- The sizes S and L: not printed yet. Only when M works at every angle.
- README: how to place the sockets so a part can be pried off.
- Force numbers from a real measurement (a luggage scale) instead of the estimate.
