# Plan

Where we are (plate 5): 0, -45 and -90 work in all three sizes, and so does the strong step (Z). 90 works only where the pin first touches the tooth below the arm's last layer (X, L). M45 broke and L45 got light, probably because of the new two-line bridge. Results and reasons: [test_prints.md](test_prints.md).

## Plate 6 (proposal, needs the new markings)

**The fix for 90, in the code:**

- A new check for beta > 0. Today's check only asks for the tooth's middle to be 0.1 below the arm's upper edge. The new one asks for the pin's first touch on the tooth to be at least one layer + 0.05 (0.25) below that edge. It is computed from the pin's dome and the tooth. The error says how much longer `to_neck` must be.
- The air above the arm with the opening up gets its own value: 0.4 for every size (Y had 0.4 and worked). Below the arm at -90 it stays as it is (M and L 0.6, S 0.4), because -90 works.
- S: `to_neck=0.9` (the pin 0.1 longer, 2.8) and `arm_l=2.3`, so its socket stays 3.66 deep at 0.

| Size | First touch below the arm's upper edge at 90 | Depth at 90 |
| --- | --- | --- |
| M | 0.06 → 0.26 (as Y and X) | 3.60 → 3.40 |
| Z (strong) | 0.06 → 0.26 | 4.20 → 4.00 |
| L | 0.27 → 0.47 (more margin) | 4.00 → 3.80 |
| S | 0.19 → 0.29 | 3.00 → 3.10 |

**On the plate:**

| What | Angles | Why |
| --- | --- | --- |
| M, Z, L with the fix | 90 | the fix (M is Y's tooth with the new bridge) |
| S with the fix | 0, ±45, ±90 | new pin: everything again |
| M with a one-line bridge (`bridge_w=0.5`) | 45, twice | the bridge? |
| M with two lines (P again) | 45, twice | or chance? |
| L with one line, L with two | 45 | |
| Windows: M with one line, M with two | 45 | do the arms bend out, down, or twist? |

If one line is better at 45: two lines only near 0, where one line printed badly (plate 4). Then 60 and 75, never printed so far.

## Markings from plate 6 on (proposal)

Today a test marking ("M90P") looks like a finished one would: size, angle, and a letter for a variant ("M90" and "M90" + strong). Single letters run out after Z as well. Proposal:

- **Finished:** size, angle, an optional letter for the variant. Sizes S, M, L, H (huge). Variants with letters that aren't sizes, for example F (firm, the strong step) or D (the dowel version): "M90", "M-45F", "L0D".
- **Tests:** a number of two digits, then the angle: "21 90", "21-45". It starts with a digit, so it never looks like a finished one. The number stands for size and values together and is written down in test_prints.md, so the marking needs no size. Pins printed another way and windows keep the number, as now.
- Two decimal digits give 100 versions, about 15 plates. Hex (256) works too, but B and D look like 8 and 0 in small printed letters.

## Later

- **Strength in the code:** a simple way to ask for the strong step (`strength="strong"` or similar), with the same pin. At 0 thicker arms, at ±90 taller and longer ones (Z).
- **Double pins:** back with the bigger pins. Printed standing they held well, lying they were weak.
- **A dowel version of the bigger pins:** they pull out easily at an angle because the head is short. Good for most uses, but a pin that carries a load, also bending, needs a long round shaft that fits the hole closely, with the snap at its end.
- **Size H (huge).**
- **PLA:** the arms bend too far for it (about 10 % at the root, PLA breaks at a few %). Longer arms help, at ±90 for free (Z's 3.2). A PLA table may need a smaller bite.
- **Two random parameter sets fail** in `pytest -m slow` (found Dec 7, 2026, when plate 5 changed what is drawn at random; both fail with the old code too, none of them is a table row):
  - Case 46 (-58.5°, tall arms, a short tip): the tooth's top corner comes 0.376 close to the hole's narrowing end, 0.4 planned. `_room()` checks the hole's width only at the tooth's deepest point. Checking `gap_xy` deeper fixes it, but moves the slot's inner wall of every size by 0.06–0.09: only together with other changes, with a test print.
  - Case 56 (72.6°, `gap_front=0.7`, `release_angle=31`): the tooth's deep slope crosses its own end face after the Boolean. Fine with `gap_front` up to 0.6.
- README: how to place the sockets so a part can be pried off.
- Force numbers from a real measurement (a luggage scale) instead of the estimate.
