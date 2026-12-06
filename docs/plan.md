# Plan

Where we are: K works at every angle (plate 3), H everywhere except 90. Results and causes: [test_prints.md](test_prints.md).

K's drawbacks: its pin is 0.3 longer (3.3), and at beta 0 the socket is 0.2 deeper (4.16, like the old one). Plate 4 tries to get K's advantages at H's size, adds strength variants with the same pin, and pins printed lying or tilted.

## 1. The model

- [ ] **The table's M gets K's tooth with H's pin length:** `groove_r=0.55` (H: 0.4), `to_neck=0.8` and `tip_l=1.6` as H. A new pin, 3.0 long like H's.
- [ ] **0.4 mm of air to the front wall at ±90** (now 0.6 at 90, 0.4 at -90). At 90 the tooth then sits on the arm exactly where K's does, and the socket gets 0.2 shallower: 3.6. At -90 nothing changes. Risk: the arms stick to the front wall above them. But at -90 they're printed on 0.4 of air on every plate, and nothing stuck.
- [ ] **The rib under the arm (`rib=0.2`) at ±90 by default,** as in K. J says it isn't enough on its own, but K has it, so it stays until we know more.

| | Pin | Depth at 0 / 45 / -45 / 90 / -90 | Tooth at 90: from the arm's middle |
| --- | --- | --- | --- |
| H | 3.0 | 3.96 / 4.63 / 4.78 / 3.80 / 3.80 | 0.74 |
| K | 3.3 | 4.16 / 4.63 / 4.85 / 3.80 / 3.80 | 0.54 |
| **new M** | **3.0** | **3.96 / 4.63 / 4.78 / 3.60 / 3.80** | **0.54** |
| old Fusion | 4.0 | 4.2 / – / – / 4.4 / 4.4 | |

## 2. Test bodies

- [ ] **Pins printed another way:** lying on a flat side (as the double pin), and tilted by 45°. The plate with the wings then stands on its edge.
- [ ] **Windows at 90 only over the arm's outer half,** so the floor under the tooth stays. You see the arm's outer face and the gap to the side wall.

## 3. Plate 4

All with the new M's pin, so every socket fits every pin. Letters that are new, so no body has the marking of an older one.

| Version | What it is | Printed at |
| --- | --- | --- |
| Q | the new M | 0, ±45, ±90 |
| T | Q with thin arms (`arm_t=0.7`): softer. Estimated at 0: 6 N to pull out instead of 8 | 0, 90 |
| U | Q with thick arms (`arm_t=1.0`): firmer, 11 N | 0, 90 |
| Y | Q at 0, its pin printed lying | 0 |
| Z | Q at 0, its pin printed at 45° | 0 |
| P | two Q sockets and the double pin (one spare) | 0 |
| X | Q with windows: own file, bright color | 0, ±45, ±90 |

What it should tell:

- Q at 90: is K's tooth enough without K's longer pin? Q at 0: does it last like M0K?
- T and U: is that a useful range for "easy to remove" and "firm"? Do the thick arms shear their teeth or stay bent?
- Y and Z against Q at 0: is a pin weaker when printed lying or tilted? Then the pin needs its own values for that.
- P against Y: does the double pin cost more than lying?
- X: do the arms reach the side wall? Do the bridges break?

## Later

- **Strength variants in the code:** after T and U, a simple way to ask for them, with the same pin.
- If Q fails at 90: the arms may stick to the front wall (0.4 of air). Then back to 0.6, and K's deeper tooth.
- The sizes S and L: not printed yet. Only when M works at every angle.
- README: how to place the sockets so a part can be pried off.
- Force numbers from a real measurement (a luggage scale) instead of the estimate.
