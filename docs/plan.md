# Plan

Where we are (plate 10): 90 works with the gentler first push (plates 8 to 10: 27 times in 28). ±45 and -90 work in S, M and L. **0 is the weak angle:** with the table's preload the arms stop pressing there after the first click, the pin turns and holds the least. Plate 10 showed what helps there: more preload (49: a strong click) or long arms (48, 52: medium). What doesn't: any change that moves the tooth off the steep part of the slope under the head (plate 9's groove, plate 10's higher tooth). The double dowel with taller arms (42) works. Results and reasons: [test_prints.md](test_prints.md).

**Plate 11 is proposed (Dec 10, 2026), not built:** it needs the user's yes. Until then the table still has plate 10's `travel`, which made 0 worse.

## Now: more preload at 0 (plate 11, proposed)

The tooth has to rest on the steep part of the slope (60°), and only the whole groove puts it there. What's left to fix at 0 is the short arm losing its press, and 49 shows that more preload makes up for it. The estimate said it wouldn't last: its "stays bent" was far too pessimistic (plate 10).

- **Back to plate 8's socket everywhere:** the whole groove, arms at 0 2.5 long (M, L) and 2.15 (S), as 34–36. `travel` and `travel90` come out of the code: all they can do is move the tooth onto the head's rounder, flatter edge.
- **More preload at 0 only.** `preload` becomes the value at 0, and a new `preload90` the value at ±90, with a mix between, as for `arm_l`. `at(beta)` mixes the preload instead of the travel. At ±90 the table's 0.2 (S 0.15) stays: 90 works with it, and more would make its first push harder.
- **The slot widens only where the bite needs it.** `gap_side` must be at least the bite (preload + groove). With more preload at 0, the slot there gets that much wider by itself, and stays as it is at ±45 and ±90. That check also needs a small tolerance: M with preload 0.25 fails it today, by a rounding error.
- **Estimated** (plate 8's socket; the first push, the root's strain and the width at 0):

  | Preload at 0 (±45) | M | L | S |
  | --- | --- | --- | --- |
  | Now: 0.2, S 0.15 | 15.3 N, 10.6 %, 6.90 | 17.5 N, 10.6 %, 8.90 | 10.2 N, 11.7 %, 5.90 |
  | 0.25 (0.225), S 0.20 (0.175) | 17.0 N, 11.5 %, 6.90 | 19.3 N, 11.5 %, 8.90 | 11.4 N, 13.0 %, 5.90 |
  | 0.30 (0.25), S 0.25 (0.20) | 18.8 N, 12.5 %, 7.00 | 21.4 N, 12.5 %, 9.00 | 12.7 N, 14.3 %, 5.90 |
  | 0.35 (0.275), as 49 | 20.9 N, 13.4 %, 7.10 | 23.6 N, 13.4 %, 9.10 | |

  The depth stays plate 8's: 4.06 at 0 (M, L), S 3.61, below the old Fusion socket's 4.2 and 3.73. The old Fusion socket is 6.8 (M) and 8.8 (L) wide. Plate 7 had a first push of 20 N at every angle, and 0 was fine with it.
- **Plate 11** (numbers from 53). 49 (M with 0.35) is the reference; the user has it.

  | Version | Preload at 0 | Bodies |
  | --- | --- | --- |
  | 53 (M), 55 (L) | 0.30 | block, and 0 once more alone |
  | 54 (S) | 0.25 | block, and 0 once more alone |
  | 56 (M) | 0.25: no wider than now | 0 alone, twice |
  | 57 (L), 58 (L) | 0.25, 0.35: L at 0 was always the weakest | 0 alone, twice each |
  | 59 (S) | 0.20 | 0 alone, twice |

- **Before printing, with plate 10's bodies:** click 49 about 30 times, and try it again the next day. Is it still strong, and does the pin turn? Do the pins in 48 and 52 turn? That shows whether the extra preload lasts.
- **The estimate needs fixing too.** It should show how steep the contact is at rest, and how much of the click is left with the pin's layer steps: those two sorted plates 9 and 10. Its "stays bent" and "after the first click" numbers are wrong.

What follows from plate 11:

- **More preload keeps pressing, also after many clicks:** the smallest value that's strong enough goes into the table, for every size.
- **It fades:** then at 0 the arm needs another shape (longer within the same depth, or thinner), to be worked out.

## Tried: the tooth higher at 0 (`travel`, plate 10, Dec 9–10, 2026)

The idea: at 0 the tooth sits higher on the slope under the head, so the short arm bends less (travel 0.15 instead of the whole groove, 0.35) and stays bent less. Result: worse, and the higher, the worse (travel 0.11: L loose, M almost nothing). The tooth then rests on the head's round edge, where the contact is flatter (48° instead of 60°). And the pin's printed layer steps leave only 0.05–0.15 of the travel. Long arms (48, 52) and more preload (49) worked. Details: [test_prints.md](test_prints.md), plate 10.

## Tried: a shallower groove with a rounder tooth (plate 9, Dec 9, 2026)

In the table on Dec 9 only: `neck_d` 0.2 bigger (S 2.4, M 3.3, L 5.3) and `groove_r` 0.1 bigger (S 0.5, M and L 0.65). Estimated: the gap at 0 from 0.15 down to 0.06, the first push 20–25 % lighter. Result: 90 11 in 11, but at 0 the arms still didn't press (M now too). Why it held less (found with plate 10): the tooth rested at 47° on the head's round edge instead of 60°. Details: [test_prints.md](test_prints.md), plate 9.

## Done: a gentler first push (plate 8, Dec 9, 2026)

In the table since Dec 9: a pointier tip (`tip_l` 0.4 longer), arms 0.7 longer at ±90 (`arm_l90`), two layers of air above the rib (`rib=0.4`), the neck 0.1 nearer the front wall (`to_neck`), and the check `first_touch` as a range (0.25, from 80° a warning above `first_touch_max=0.55`). The first push at 90 got about half as hard (M 20.1 → 9.3 N, estimated), the depth at ±45 grew by 0.14, at 90 the socket got 0.7 longer beside the hole. 90: 11 of 12 work, on plate 9 11 of 11. Why: [test_prints.md](test_prints.md), plate 7 and 8. If 90 fails again, look at the print: a socket without a rib, more air under the front wall (`gap_front=0.6`, with the neck as deep as X's), and the windows.

## The dowel (asked Dec 8, 2026; tested on plates 8 and 9; waits since Dec 9)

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

- **Plate 9 (42), decided by the user:** taller arms and a smaller gap. Like 38, but with plate 9's groove, taller arms (`arm_h=3.8, arm_t=1.0`: estimated to hold 20 N, strained like plate 8's medium) and a closer bore (`shaft_gap=0.05`: tilts about 1°). Two sockets at 0, a double dowel lying and one standing. **Result: works as meant.** The lying dowel doesn't pivot, the standing one slightly; the force is nice. So the closer bore and the taller arms are right, at least at 0.
- **In the table since Dec 9:** `shaft_gap` 0.05 by default (the user).
- **Later** (the user, Dec 9: dowels wait): the bore without air for the standing dowel (`shaft_gap=0`, with 42's dowels), single dowels at -90 and 90, 9 long, a dowel for M. Prying and breaking: not tried yet.

## After that

- **Then 60 and 75** (and -60, -75), never printed: a block with other faces, or pairs.
- **The strong step in the code:** a simple way to ask for it (`strength="strong"` or similar), with the same pin. More preload is a step towards strong too (49 on plate 10). So is a steeper slope under the head (`release_angle`): more hold for the same bend, but a new pin. At 0 taller arms where the hole allows it (L up to 3.98: the dowel 42 on plate 9 felt nice), otherwise thicker ones (M's arms can't grow: 2.12 at most, 2.0 now; with `arm_t=1.0` M is strained about 10.8 %, as plate 8's medium, and holds about 1.4 times as much). At ±90 the medium arms are now 3.2 long, as 26's strong ones were: the strong step there needs taller arms (`arm_h90=2.6` and more) or longer ones, or `arm_t` must change with beta too (a new `arm_t90`). Then a strong block, all five angles. The user wants the strong step for the dowel.
- **The pin's wear** (24: after many cycles weaker, the head wears round). Plate 7: 33 (longer head) against 32, no difference yet; it needs many cycles. If the long head helps: `head_l` for every size (the pin gets longer, the socket only at 90). Not tried yet: pins printed lying (the head's edge is then made of lines, not of layer steps). Why it matters: after the first click the arm works only in its last 0.2 mm of bending, near the head's edge, so a worn edge takes a big part of it. The longer arms at ±90 give more of that range.
- **The pin turns freely after the first click** (32, 33, 36, 39, 41, 43, 50 at 0). Neither the shallower groove (plate 9) nor the higher tooth (plate 10) stopped it; more preload did (49). Plate 11 (above).
- **The biggest room over all angles** (asked Dec 9, 2026). The socket's size changes with beta. A design whose angle changes (a parametric part, the same socket in several places) has to keep room for the biggest one. The plan:
  - **A function** that gives the box holding the negative at every angle, or at every angle in a range (`betas=(-90, 90)`). The box is in the mating frame (X the way the arms bend, Z along the pin), so its sides line up from angle to angle. It also gives the same box with `wall` around it, for a block.
  - **Sampling:** the biggest isn't at 0 or ±90. Plate 8's M is deepest at -45 (4.99; 4.06 at 0, 3.80 at 90), and its height changes too. So sample every 1° (cached), take the furthest point on each side, and round up a little.
  - **A test** that the negative at every 5° and at random angles lies inside the box.
  - The pin is the same at every angle, so only the socket needs this.
- **Then the clean-up for sharing,** see below.

## Cleaning up the code for sharing (asked Dec 8, 2026)

Worth it once the table stops changing: after 0 is solved, or after the strong step.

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
