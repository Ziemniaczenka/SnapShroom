# Plan

Where we are (plate 6): 0, ±45 and -90 work in S, M and L, and so does the test block with all five angles. At 90 L works (the pin first touches the tooth 0.47 below the arm's upper edge), and so do the strong step's arms (26), but not M and S (0.26 and 0.29). Plate 7 tests M and S with the neck 0.2 deeper: built, not printed yet. Results and reasons: [test_prints.md](test_prints.md).

## After plate 7

- **90:** if 28 and 29 work in the block and alone, 90 is done, and with it the medium step. If they work only alone, the top of a block is harder for another reason than the short layers (all of plate 7 prints in 12 s layers): 90 needs even more margin, and its next test is on a block again. If they fail everywhere, the first touch isn't the whole story: the windows show more.
- **Then 60 and 75** (and -60, -75), never printed: a block with other faces, or pairs.
- **The strong step in the code:** a simple way to ask for it (`strength="strong"` or similar), with the same pin. At 0 thicker arms (`arm_t=1.2`), at ±90 taller and longer ones (`arm_h90=2.6, arm_l90=3.2`: 26 works at 90). Then a strong block, all five angles.
- **The pin's wear** (24: after many cycles weaker, the head wears round). Fine for the medium step, maybe too much for the strong one with the same pin. To try: pins printed lying (the head's edge is then made of lines, not of layer steps), or a blunter edge (bigger `head_fillet`), which wears less but holds a bit less. Count the cycles.
- **Then the clean-up for sharing,** see below.

## Cleaning up the code for sharing (asked Dec 8, 2026)

Worth it once the table stops changing: after plate 7, or after the strong step.

1. **First freeze the geometry:** a test that stores the volume, area and bounding box of the pin and the negative, for every size at every 5° and for some random parameter sets. The clean-up must give exactly the same. Then it needs no test print.
2. **What makes it easier to read:**
   - the part a user needs first (the bodies, `mate_location`, the table), the details after it
   - the test history out of the code comments: the code says what a value does, test_prints.md how we found it
   - names for the bare numbers in the geometry (0.93, 0.95, 0.13 ...)
   - small dataclasses instead of `SimpleNamespace` (`_room()`, `profile()`): then the editor shows the names
   - the values a user changes (size, beta, later the strength) apart from the ones for experts (gaps, bridge, overhang)
   - one file stays easy to copy into a project. Or a small package: table, pin, socket, placement
3. **It won't get much shorter:** most of the code is about printing (bridges, ceilings, whole layers), and that has to stay. It gets easier to find your way in it.
4. **A license** before sharing: none chosen yet.

## Markings (decided Dec 8, 2026)

- **Finished:** size, angle, an optional letter for the variant. Sizes S, M, L, H (huge). Variants with letters that aren't sizes, for example F (firm, the strong step) or D (the dowel version): "M90", "M-45F", "L0D".
- **Tests, from plate 6 on:** a version number of two decimal digits, then the angle: "22 90", "22-45". It starts with a digit, so it never looks like a finished one. The number stands for size and values together and is written down in test_prints.md. The numbers go on from the 21 letters of plates 1 to 5, so 22 is the first. A block carries only the number: its face tells the angle. Its pins too (three, from plate 7 on): they're all the same. Pins printed another way and windows keep the number.

## Later

- **Double pins:** back with the bigger pins. Printed standing they held well, lying they were weak.
- **A dowel version of the bigger pins:** they pull out easily at an angle because the head is short. Good for most uses, but a pin that carries a load, also bending, needs a long round shaft that fits the hole closely, with the snap at its end.
- **Size H (huge).**
- **PLA:** the arms bend too far for it (about 10 % at the root, PLA breaks at a few %). Longer arms help, at ±90 for free (Z's 3.2). A PLA table may need a smaller bite.
- **Random parameter sets that fail** in `pytest -m slow`. Every change of what is drawn brings up others; each of these also fails with the code from before, none is a table row:
  - Dec 7, 2026, case 46 (-58.5°, tall arms, a short tip): the tooth's top corner comes 0.376 close to the hole's narrowing end, 0.4 planned. `_room()` checks the hole's width only at the tooth's deepest point. Checking `gap_xy` deeper fixes it, but moves the slot's inner wall of every size by 0.06–0.09: only together with other changes, with a test print.
  - Dec 7, case 56 (72.6°, `gap_front=0.7`, `release_angle=31`): the tooth's deep slope crosses its own end face after the Boolean. Fine with `gap_front` up to 0.6.
  - Dec 8, case 11 (-73.2°, `overhang=44`, opening 6.5): the hole's flat end (up to Ø2, allowed) and its rim make 3.3 mm² too flat, the check allows 3.2. The check's limit is too tight for a tilted Ø2 end, rather than the socket being wrong.
- README: how to place the sockets so a part can be pried off.
- Force numbers from a real measurement (a luggage scale) instead of the estimate.
