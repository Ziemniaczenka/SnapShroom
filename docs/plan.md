# Plan

Where we are (plate 8): 0, ±45 and -90 work in S, M and L, in the blocks and alone. 90 works 11 times in 12 with the table of plate 8 (plate 7's M on the same plate: in neither of two). The failure left is the old one: an arm turns at the first push. L at 0 turns freely and feels weaker. The first double dowel works, but pivots slightly and feels medium. Results and reasons: [test_prints.md](test_prints.md).

**Plate 9 is built (Dec 9, 2026), not printed yet.** The user agreed to the shallower groove, and added the bigger tooth radius. What's on it: [test_prints.md](test_prints.md).

## Now: keep the tooth pressing after the first click (plate 9)

After the first click the arm stays bent further than its preload, so the tooth no longer presses on the neck (estimated: 0.15 at 0, 0.10 at ±45, 0.03 at ±90). Plate 8 fits that: L turns freely at 0, M and S are slightly looser there than at the other angles. The cause is the groove: the head pushes the arm 0.35 beyond where it rests (S 0.30), and at 0 the arm springs back only about 0.2 of it; beyond that its root gives in. A deeper groove only adds to what stays bent: afterwards it holds the same (plate 7). So the other way round, in the table since Dec 9:

- **A groove 0.1 shallower:** `neck_d` 0.2 bigger (S 2.4, M 3.3, L 5.3).
  - The arm stays bent 0.1 less at every angle: at 0 then as at ±45 before, which didn't turn.
  - The first push gets 20–25 % lighter at every angle, also at 90: the lever that worked on plate 8.
  - The root is strained less at the first click (M and L at 0: 8.6 % instead of 10.6 %).
  - Alone, it would cost tooth: 0.1 shorter radially, and 0.1 shorter along the pin (at 90 about half a layer).
- **The tooth's radius 0.1 bigger** (the user's idea): `groove_r` S 0.5, M and L 0.65. The tooth is then as long along the pin as before: M overlaps the head by more than 0.2 over 0.98 mm, as on plate 8. It costs about 5 % of the force after the first click (S 8–14 %): the round nose meets the head's edge at a gentler slope.
- **Nothing gets bigger.** The depth stays the same (M at ±45: 0.01 more), and the pin stays as long. Its neck gets thicker, so the pin is stronger; its base 0.04 thinner (L 6.14). At 90 the pin first touches the tooth 0.38–0.40 below the arm's upper edge (plate 8: 0.40–0.42, worked). The checks pass for S, M and L at all five angles.

Estimated (clamp: how far the arm still presses after the first click; below 0 it doesn't touch):

| | Clamp 0 / 45 / 90 | First push 0 / 45 / 90 | Holds 0 / 45 / 90 |
| --- | --- | --- | --- |
| S, plate 8 | -0.16 / -0.08 / 0.00 | 10.2 / 7.9 / 6.1 N | 5.4 / 6.1 / 7.4 N |
| S, plate 9 | -0.06 / +0.01 / +0.09 | 7.7 / 5.9 / 4.4 N | 5.0 / 5.5 / 6.0 N |
| M, plate 8 | -0.15 / -0.10 / -0.03 | 15.3 / 11.9 / 9.3 N | 7.8 / 7.8 / 8.0 N |
| M, plate 9 | -0.06 / 0.00 / +0.07 | 12.0 / 9.2 / 7.1 N | 7.4 / 7.3 / 7.3 N |
| L, plate 8 | -0.15 / -0.10 / -0.03 | 17.5 / 13.6 / 10.6 N | 9.4 / 9.4 / 9.7 N |
| L, plate 9 | -0.06 / 0.00 / +0.07 | 13.8 / 10.6 / 8.2 N | 8.9 / 8.7 / 8.8 N |

**Plate 9:** blocks 39 (M), 40 (S), 41 (L) with 3 pins each; at 90 alone 39 four times, 40 and 41 twice each; the dowel 42 (below). No references: the user still has plate 8's bodies.

**If 90 still fails now and then,** look at the print: a socket without a rib, more air under the front wall (`gap_front=0.6`, with the neck as deep as X's), and the windows.

## Done: a gentler first push (plate 8, Dec 9, 2026)

In the table since Dec 9: a pointier tip (`tip_l` 0.4 longer), arms 0.7 longer at ±90 (`arm_l90`), two layers of air above the rib (`rib=0.4`), the neck 0.1 nearer the front wall (`to_neck`), and the check `first_touch` as a range (0.25, from 80° a warning above `first_touch_max=0.55`). The first push at 90 got about half as hard (M 20.1 → 9.3 N, estimated), the depth at ±45 grew by 0.14, at 90 the socket got 0.7 longer beside the hole. 90: 11 of 12 work. Why: [test_prints.md](test_prints.md), plate 7 and 8.

## The dowel (asked Dec 8, 2026; first test on plate 8, the second on plate 9)

The pins pull out easily when pried, because the head is short. A dowel carries bending: a round shaft between the mating face and the snap, in a bore that fits it closely. The snap behind it stays the same and only holds along the pin. Sketch: `out/dowel_L_sketch.png` (L, sections at 0 and 90; drawn before the decisions below).

- **In the code (Dec 9):** `shaft_l` in the PIN group (0 = no shaft), `shaft_gap` for the bore (0.1). The shaft is as thick as the pin's base (L: 6.22). `SnapPin`, `SnapSocketNegative`, `SnapSocket` and `SnapDoublePin` all take it. The snap is drawn as without a shaft and moved deeper, so all its checks stay the same.
- **Decided by the user (Dec 9):** 6 long for now. A pointed roof (teardrop) on the bore where it needs one, as on the pin's hole: its walls touch the shaft, so it can go up only 15 % further than sideways (my flat top is gone). The strong step's arms, not the medium ones. First a double dowel: one printed lying, one standing.
- **Play:** the shaft can tilt by about twice the gap over its length: 1.9° with 0.1 of air and 6 long. At the head that's 0.1 along the pin, far from what it takes to release the snap. So prying doesn't open it; something has to break first.
- **What breaks first** is the shaft at the mating face. Printed standing, the layers run across it and it breaks at a layer line: about 0.6 N·m with 25 MPa between layers (a guess for PETG), about 60 N at 10 mm. Printed lying, about 1 N·m. The lying double dowel gets a flat side only 0.3 deep (`DOWEL_FLAT`), so the bore still holds it: plugged in with the flat side up, into the roofs.
- **Printing:** a 0.6 chamfer at the bore's mouth (against the elephant's foot at -90, and easier to find), with its own roof: opening down, its upper side gets flat sooner (at -45 it's a ceiling). A 0.5 chamfer at the pin's root (stronger); a double dowel has none.
- **Finished marking** with the letter D: "L0D".
- **Plate 8 (38):** two L sockets at 0 with the strong arms (`arm_t=1.2`) and a 6 mm shaft, a double dowel lying and one standing. Result: both work, but the dowel pivots slightly, and it feels medium, not strong. Pressing the two sockets together, it still moves, a bit less; the standing dowel a bit more than the lying one. Prying and breaking: not tried yet.
- **Why it pivots:** the bore's 0.1 of air lets the shaft tilt, and the faces can open, because the snap no longer pulls them together: with 1.2 thick arms the arm stays bent 0.22 beyond its preload (estimated). Pressed together it still moves, so the bore counts too. Why it feels medium: thick arms strain their root more (15.8 % at the first click, medium 10.6 %), so more of them stays bent.
- **Strong from taller arms, not thicker** (estimated): the force grows with the arm's height, and the strain doesn't. At 0 that's free: the socket's height comes from the hole (L 6.83), not from the arms. L's arms can grow to 3.98 (they must stay inside the hole with `gap_top`). At ±45 taller arms cost depth (L with 3.8: 5.31 / 5.82 instead of 4.85 / 5.25), so only at 0 for now.

  | L at 0 | Holds | First push | Strain at the root | Clamp | Width |
  | --- | --- | --- | --- | --- | --- |
  | Medium, plate 8 | 9.4 N | 17.5 N | 10.6 % | -0.15 | 8.90 |
  | 38: plate 8's groove, `arm_t=1.2` | 18.1 N | 45.3 N | 15.8 % | -0.22 | 9.70 |
  | Medium, plate 9 | 8.9 N | 13.8 N | 8.6 % | -0.06 | 8.90 |
  | 42: plate 9's groove, `arm_h=3.8, arm_t=1.0` | 20.2 N | 37.1 N | 10.8 % | -0.10 | 9.30 |

  With `arm_t=0.8` instead it would hold about 14 N, strained 8.6 %, 8.9 wide.

- **Plate 9 (42), decided by the user:** taller arms and a smaller gap. Like 38, but with plate 9's groove, taller arms (`arm_h=3.8, arm_t=1.0`: estimated to hold 20 N, strained like plate 8's medium) and a closer bore (`shaft_gap=0.05`: tilts about 1°). Two sockets at 0, a double dowel lying and one standing.
- **Later:** the gap (0.0 / 0.05 / 0.10 side by side, one pin fits all), single dowels at -90 and 90, 9 long, a dowel for M.

## After that

- **Then 60 and 75** (and -60, -75), never printed: a block with other faces, or pairs.
- **The strong step in the code:** a simple way to ask for it (`strength="strong"` or similar), with the same pin. At 0 taller arms where the hole allows it (L up to 3.98: on plate 9 in the dowel), otherwise thicker ones (M's arms can't grow: 2.12 at most, 2.0 now; with `arm_t=1.0` M is strained about 10.8 %, as plate 8's medium, and holds about 1.4 times as much). At ±90 the medium arms are now 3.2 long, as 26's strong ones were: the strong step there needs taller arms (`arm_h90=2.6` and more) or longer ones, or `arm_t` must change with beta too (a new `arm_t90`). Then a strong block, all five angles. The user wants the strong step for the dowel.
- **The pin's wear** (24: after many cycles weaker, the head wears round). Plate 7: 33 (longer head) against 32, no difference yet; it needs many cycles. If the long head helps: `head_l` for every size (the pin gets longer, the socket only at 90). Not tried yet: pins printed lying (the head's edge is then made of lines, not of layer steps). Why it matters: after the first click the arm works only in its last 0.2 mm of bending, near the head's edge, so a worn edge takes a big part of it. The longer arms at ±90 give more of that range.
- **The pin turns freely after the first click** (32, 33, 36 at 0): the arm stays bent more than its preload. Plate 9 tries a shallower groove (above). Longer arms keep more preload, but at 0 they cost depth.
- **Then the clean-up for sharing,** see below.

## Cleaning up the code for sharing (asked Dec 8, 2026)

Worth it once the table stops changing: after plate 9, or after the strong step.

1. **First freeze the geometry:** a test that stores the volume, area and bounding box of the pin and the negative, for every size at every 5° and for some random parameter sets. The clean-up must give exactly the same. Then it needs no test print.
2. **What makes it easier to read:**
   - the part a user needs first (the bodies, `mate_location`, the table), the details after it
   - the test history out of the code comments: the code says what a value does, test_prints.md how we found it
   - names for the bare numbers in the geometry (0.93, 0.95, 0.13 ...)
   - small dataclasses instead of `SimpleNamespace` (`_room()`, `profile()`): then the editor shows the names
   - the values a user changes (size, beta, later the strength) apart from the ones for experts (gaps, bridge, overhang)
   - one file stays easy to copy into a project. Or a small package: table, pin, socket, placement
3. **It won't get much shorter:** most of the code is about printing (bridges, ceilings, whole layers), and that has to stay. It gets easier to find your way in it.
4. **Documentation with pictures:** section views of the pin and the socket (along the pin and across it, at 0 and at 90), with the values drawn in, so a user sees what each one changes. And the frame, beta and `mate_location` as a picture.
5. **A license** before sharing: none chosen yet.

## Markings (decided Dec 8, 2026)

- **Finished:** size, angle, an optional letter for the variant. Sizes S, M, L, H (huge). Variants with letters that aren't sizes, for example F (firm, the strong step) or D (the dowel version): "M90", "M-45F", "L0D".
- **Tests, from plate 6 on:** a version number of two decimal digits, then the angle: "22 90", "22-45". It starts with a digit, so it never looks like a finished one. The number stands for size and values together and is written down in test_prints.md. The numbers go on from the 21 letters of plates 1 to 5, so 22 is the first. A block carries only the number: its face tells the angle. Its pins too (three, from plate 7 on): they're all the same. Pins printed another way and windows keep the number.

## Later

- **Double pins:** back with the bigger pins. Printed standing they held well, lying they were weak.
- **Size H (huge).**
- **PLA:** the arms bend too far for it (about 10 % at the root, PLA breaks at a few %). Longer arms help, at ±90 for free (Z's 3.2). A PLA table may need a smaller bite.
- **Random parameter sets that fail** in `pytest -m slow`. Every change of what is drawn brings up others; each of these also fails with the code from before, none is a table row:
  - Dec 7, 2026, case 46 (-58.5°, tall arms, a short tip): the tooth's top corner comes 0.376 close to the hole's narrowing end, 0.4 planned. `_room()` checks the hole's width only at the tooth's deepest point. Checking `gap_xy` deeper fixes it, but moves the slot's inner wall of every size by 0.06–0.09: only together with other changes, with a test print.
  - Dec 7, case 56 (72.6°, `gap_front=0.7`, `release_angle=31`): the tooth's deep slope crosses its own end face after the Boolean. Fine with `gap_front` up to 0.6.
  - Dec 8, case 11 (-73.2°, `overhang=44`, opening 6.5): the hole's flat end (up to Ø2, allowed) and its rim make 3.3 mm² too flat, the check allows 3.2. The check's limit is too tight for a tilted Ø2 end, rather than the socket being wrong.
- README: how to place the sockets so a part can be pried off.
- Force numbers from a real measurement (a luggage scale) instead of the estimate.
