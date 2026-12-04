# Plan

Where we are: at 0 and 45 the snap fit works (M45E: over 50 cycles, no gap). At -45 and ±90 it doesn't yet. The results and causes are in [test_prints.md](test_prints.md).

## 1. Fix the model

- [ ] **The bridge at -30 to -75:** let it reach the arm, and check it at both ends, at every angle.
- [ ] **The side wall as a stop:** the gap between arm and side wall gets its own value, 0.6 mm (now 0.85 at 0, 1.03 at the other angles). In M0N the arms used less than 0.45. The wall then stops them before they stay bent, and the hole gets 0.5–0.9 mm narrower: 6.9 mm at every angle (old: 6.8). Risk: too tight, and the teeth shear instead. We'll see it in the windows (step 2), and then maybe go lower.
- [ ] **A bridge that breaks cleanly:** one line wide (0.4 instead of 0.8 mm), so it breaks at half the force and the arm bends instead of turning around it.
- [ ] **Arms as high as at 0 (2.0 mm) at ±90 too.** They give way along the pin half as much. At 90 also 0.4 mm of air to the front wall instead of 0.6, as at -90: the arms were free, and the tooth gets closer to the arm's middle. Depth: 3.6 mm at 90 (now 3.3) and 3.8 at -90 (now 3.4). The old one: 4.4.
- [ ] **The ceiling:** with the beam (like F) from -45 to 45, without it (like E) at ±90.

## 2. Test bodies

- [ ] **Windows at every angle** (`window=True`): a shaft over each arm, on the side away from the opening. At 0, -45 and -90 you look from above, at 45 and 90 from below: the arms don't need a floor, they start on their bridges. The hole for the pin stays complete, unlike in M0N.
- [ ] **A double pin:** see step 4.

## 3. Plate 3

| Version | What it is | Printed at |
| --- | --- | --- |
| H | the table's M with everything from step 1 | 0, ±45, ±90 |
| W | H with windows: sockets only, with the pins of H. Best in a bright color, for macro photos | 0, ±45, ±90 |
| J | H with a small rib under the arm, one layer below it. It stops the arm from giving way along the pin: when plugging in at 90, when pulling out at -90 | 90, -90 |
| K | J with a bigger groove and tooth: 4 strong layers instead of 3 at 90, 3 instead of 2 at -90. Its pin is different and 0.3 mm longer (3.3). Same depth at ±90, 4.2 mm at 0 (now 4.0): as deep as the old one | 0, 90, -90 |
| D | two sockets and a double pin | 0 |

What it should tell us:

- H at -45: was it only the bridge?
- H, J, K at ±90: are higher arms enough, or do they need the rib, or the bigger tooth? If K wins, every angle gets the bigger pin, so K is also tested at 0.
- W: how far do the arms really move? Is the stop too tight?
- Prying: over the wings, and over the long edge. Does the direction matter? Then the README has to say how to turn the socket.

## 4. Double pin

Sockets in both parts, and a loose pin that connects them. Useful when neither part can have a pin sticking out, or when the pin shouldn't be printed standing.

- **Shape:** two pins, base to base, 6 mm long for M. Both sockets stay as they are.
- **Printed lying down,** with one flat side to lie on. The layers then run along the pin, so it can't snap off at the neck like a standing one.
- **Open questions:** Is it loose, with two joints in a row? Does the flat side cost hold? It may turn in the hole, does that matter? When the parts come off, the pin stays in one of them, at random: if that's a problem, one end needs a stronger groove.

## Later

- The sizes S and L: not printed yet. Only when M works at every angle.
- README: how to place the sockets so a part can be pried off.
- Force numbers from a real measurement (a luggage scale) instead of the estimate.
