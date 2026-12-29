# Test prints

One row per version. The bodies come from `TESTS` in [tools/test_bodies.py](../tools/test_bodies.py). Marking up to plate 5: size, beta, version letter (`M-45A`). From plate 6 on: a version number of two digits that stands for size and values, then beta (`22-45`, `22 90`). A test block with all five angles only carries the number.

**What to note for each pair:** Is the click weak, good or too strong? After about 30 cycles: how much force is left, is there a gap, does it pivot, are the teeth worn or sheared? Only then the arms with tweezers, gently: do they move and spring back? (Not before the first click: nobody does that in normal use.)

## Plate A–D (Dec 3, 2026)

Bambu Lab H2D, 0.4 mm nozzle, Bambu PETG Basic, 0.2 mm layers, Arachne, 2 walls, no supports.

Made from the table's M on that day: `opening_d=4, neck_d=3.3, to_neck=0.8, tip_l=1.6, arm_t=0.8, arm_h=1.4, arm_l=2.5, preload=0.08`. The bite is how far the arm bends when the head passes.

| Version | Different from the table | Bite | Pull-out, estimated | Result |
| --- | --- | --- | --- | --- |
| A | – | 0.25 mm | 9 N | 0: no click, holds only by friction. ±90: clicks, tight, but weak after 8–20 cycles, teeth slightly sheared. ±45: clicked about once, then weak, 0.5 mm gap and pivots |
| B | `preload=0`: the teeth don't press on the pin | 0.25 mm | 9 N | 0: no click, falls out. 90: nice click, medium force at first, gap and pivot, gets weak like A |
| C | `neck_d=3.1` | 0.35 mm | 19 N | 0: very little force, a lot of play. 90: like B |
| D | `neck_d=3.1, arm_h=2.0` (only beta 0) | 0.35 mm | 27 N | 0: like C |

**Overall:** all much weaker than the old Fusion version. The old one also loses force in the first clicks, but then stays at a decent level.

**Cause, checked with tweezers: the arms are fused to the case in all versions.** They only move with high force and then stay bent or stuck. Most likely the ceiling sagged onto them: there are only 1–2 layers of air above the arms, and the first layer of the ceiling has curved walls that hang in the air, which can't be pulled tight like a straight bridge. So these results say nothing about bite, preload or arm height, and the estimates (made for free arms) don't apply.

In 0.2 mm layers every bridge is exactly one layer. Also one layer only: the gap over the arms of the 90 bodies, and under the arms of A-90. If arms stick, look there first.

## Plate E–R (results from Dec 4, 2026)

What changed in E, F, G and N: more air (0.6–1.0 mm above the arms, 0.4–0.6 mm below), a ceiling that starts with straight bridges, teeth that fit the pin's head over their whole width, and a much bigger bite: 0.55 mm, like the old version. The hole is 0.6–1 mm wider than the old one (F at 90: 1.8 mm), but not deeper than the old one at 0 and ±90.

| Version | What it is | Printed at |
| --- | --- | --- |
| E | the table's M on that day: `opening_d=4, neck_d=3.1, to_neck=0.8, tip_l=1.6, arm_t=0.8, arm_h=2.0, arm_h90=1.4, arm_l=2.5, preload=0.2` | 0, ±45, ±90 |
| F | stronger arms: 1.0 thick at 0, 1.2 thick and 3.4 long at 90. The other ceiling: a beam beside the hole, then planks across the arms (`beam=0.5`) | 0, 90 |
| G | `neck_d=3.3, preload=0.3`: pulls harder when closed, smaller click. Its pin is different | 0, 90 |
| N | like E, but nothing above the arms. Socket only, with the pin of M0E | 0 |
| R | the old Fusion M in the new test body, to compare | 0, 90 |

| Body | Result |
| --- | --- |
| M0E | Clicks nicely, medium force. The arms move. Pushed with tweezers they stayed bent (pushed further than the pin does), bent back it works with less force. So no long test |
| M0N | Works fine after a few tens of cycles. The arms can be watched: they use **less than half** of the gap to the side wall (0.85 mm, at the other angles 1.03). They bend, but also turn around their lower edge. The teeth sit close to the tip side of the groove and don't fill it: good, no gap and no pivot |
| M0F | Like E and N, the ceiling is slightly cleaner. A few tens of cycles without a problem |
| M0G | Slightly stronger than F and N at first, weaker than F after about 30 cycles. The arms move |
| **M45E** | **The best one so far.** Nice medium click, over 50 cycles with only a slight drop, no gap |
| M-45E | Loose, no click. One arm has blobs instead of a tooth, the other one springs a little |
| M90E | No click, the teeth are shredded. But the arms move easily and spring back |
| M90F | The opening didn't print cleanly. No click, the teeth got squished. The arms don't move |
| M90G | Like M90E |
| M-90E | Very light click, much too weak, but almost constant over many cycles. The teeth hardly stick out, the arms can't be seen |
| M0R (old) | Much stronger first click, then one tooth sheared off: loose |
| M90R (old) | Medium to high force. After a few uses a light pull opens a 0.5 mm gap and it pivots. After a few tens of cycles looser and weaker |

**For all of them:** pulling straight is harder than prying, over a wing or over the long edge. That's part of the design, and useful: many snap fits hold a part firmly, and it still comes off when they're pried open one by one (if the part bends a bit).

**What we learned**

- **The air and the straight ceilings work.** The arms move in M0E, M0N, M0G, M90E and M90G. Only M90F's don't: there the planks lie on beams of a single line, 5 mm long. At 90 the ceiling without a beam (E) is better.
- **M-45E was a mistake in the model.** Between about -30 and -75 the bridge ended 0.2–0.4 mm before the arm, so the arm's first layer stopped in mid-air. The check only looked at the bridge's other end. (New on this plate: M-45A didn't have it.)
- **At ±90 there's hardly any tooth.** The tooth follows the pin's groove, and at ±90 the groove is only a few layers high. Layers in which the tooth sticks out more than 0.5 mm: 8 at 0, 4 at 45, **3 at 90, 2 at -90**.
- **At ±90 the arms give way along the pin.** There the pin pushes them up or down instead of towards their root. In a 3D calculation that's 3 times softer than at 0: the tooth is dragged along and tilts, instead of moving aside. (Calculated, not seen.)
- **"Turning around the lower edge" is the bridge.** As long as it holds, the calculated arm is 4 times stiffer and tilts around it.
- **More preload doesn't last** (G), and arms that are bent too far stay bent (M0E with tweezers). A wall close to the arm can prevent that.
- **The force estimate is useless at ±90:** it knows nothing about layers, or arms that give way along the pin.

## Plate H–V (results from Dec 6, 2026)

Two files in `out/`: `test_plate_HJKD` with the pairs, and `test_plate_WV` with the sockets that have windows. Print the second one in a bright color, for macro photos. The double pins get a brim from the slicer: cut it off.

New in all of them, compared to E:

- **The bridge is complete again** at -30 to -75.
- **The bridge is a single line** (0.5 mm wide) from the root to the wall, and the arm's two lines are printed on top of it. It's the arm's lowest layer, so the socket isn't deeper. It should break sooner than the two lines of E, and then the arm bends instead of turning around it.
- **The side wall is closer:** 0.6 mm instead of 0.85–1.03, to stop the arm before it stays bent. The hole is 6.9 mm wide at every angle.
- **At ±90 the arms are as high as at 0** (2.0 instead of 1.4 mm): half as soft along the pin. The socket is 3.8 mm deep there (old: 4.4).
- **At 0 the ceiling is the one from F** (a beam, then planks across).

| Version | What it is | Printed at | Pin |
| --- | --- | --- | --- |
| H | the table's M: `opening_d=4, neck_d=3.1, to_neck=0.8, tip_l=1.6, arm_t=0.8, arm_h=2.0, arm_h90=2.0, arm_l=2.5, preload=0.2, gap_side=0.6, bridge_w=0.5, beam=0.5` | 0, ±45, ±90 | same as E |
| J | H with a rib under the arm's free end, one layer below it (`rib=0.2`): the pin can't push the arm down. That happens when plugging in at 90, and when pulling out at -90 | ±90 | same as E |
| K | J with a bigger groove and tooth: `groove_r=0.55, to_neck=1.0, tip_l=1.7`. Layers with a strong tooth: 4 instead of 3 at 90, 3 instead of 2 at -90. No rib at 0 | 0, ±90 | **its own,** 0.3 longer |
| D | two sockets like M0H, connected by a loose double pin (`SnapDoublePin`). One pin is a spare | 0 | double |
| W | H with windows: look at the arms from above, at 45 and 90 from below | 0, ±45, ±90 | use H's |
| V | K with windows. At 90 the rib is the bar that crosses the windows | 0, ±90 | use K's |

**What to look at**

- H at -45: does it work now?
- ±90: H, J or K? In the windows: do the arms move aside, or down? Is the arm stuck to the rib?
- All windows: does the arm touch the side wall when the head passes? Is the bridge broken after the first click, and where?
- D: is it looser than M0H? Which socket keeps the pin? Plug the pin in with its flat side towards the top or the bottom of the print, not towards the wings: the arms would only touch the flat side. Does it turn by itself?

| Body | Result |
| --- | --- |
| M0H | Medium force at first, then light, the teeth slightly damaged. After that consistent over many cycles |
| M45H | Like M0H, slightly stronger at first and after use |
| M-45H | Like M45H |
| **M90H** | **Destroyed at the first push:** one tooth smeared, maybe the whole arm bent |
| M-90H | Medium+ at first, stays slightly stronger than the 45 ones |
| **M90J** | **Like M90H** |
| M-90J | Works, slightly weaker than M-90H (maybe just scatter) |
| **M0K** | **Medium+ at first, drops only very slightly. Great** |
| **M90K** | **Works great,** medium force |
| **M-90K** | **Works,** slightly weaker: medium- |
| M0D | Works, but light |
| M90W, M90V | One arm turns and bends aside, out of the way: doesn't work |
| M-90W, M-90V | Don't have that problem |
| M0W, M45W, M-45W, M0V | Not noted yet |

All H except M90H work over many cycles. All windows were tried with M0H's pin: right for W, but V needs K's longer pin.

**What we learned**

- **-45 works now** (M-45H like M45H): it really was the bridge.
- **-90 works in every version,** E didn't. The difference: arms 2.0 high instead of 1.4, the closer side wall, the bridge of one line.
- **At 90 only K works.** The rib alone (J) doesn't help; K has the rib and a bigger tooth that sits 0.2 deeper.
- **Why 90 is different from -90** (from the windows and the geometry; not proven yet): the bridge is always the arm's lowest layer. At -90 the tooth is at the arm's lower edge, next to the bridge, so the pin pushes the arm aside. At 90 the tooth is at the upper edge, 1.7 mm away from the bridge, and the pin pushes it down. Then the arm twists around its lower edge instead of bending: what M90W and M90V show. In H the tooth is even cut flat by the arm's upper edge. K's tooth is lower and rounder.
- **M90W fails like M90H,** and the window shows how: one arm turns aside. **V says nothing,** it was tried with H's pin, which is shorter and has a smaller groove than K's.
- **Even K at 90 doesn't have enough margin** for other printers and filaments. 90 needs more than "works on this printer".
- **The bigger tooth lasts longer** at 0 too: M0K keeps its force, M0H gets light and its teeth wear.
- **The double pin is light.** Its sockets are H's, and M0H gets light as well. The pin is printed lying: is that weaker? Plate 4 tests both.
- **Pulling at an angle is much easier than straight,** because the head is short. Good for most uses (a part comes off when you pry it). Where it shouldn't, a bigger pin could get a dowel version that also carries bending: see [plan.md](plan.md).

## Plate 4: Q, T, U, Y (results from Dec 7, 2026)

Two files in `out/`: `test_plate_QTUY` with the pairs, and `test_plate_QY_windows` with the sockets that have windows (no pins: use the Q pins, and the M90Y window takes the Y pin). Print the windows in a bright color. The double pin printed standing stands on its tip (2.8 mm²): give it a brim. Printed in black PETG, and a few bodies again in PLA (the gaps are made for PETG).

New in all of them, compared to H:

- **K's tooth with H's pin length** (the table's M now): `groove_r=0.55`, `to_neck=0.8`, `tip_l=1.6`. Every Q, T and U socket fits every Q pin.
- **0.4 mm of air to the front wall at ±90** (was 0.6 at 90). At 90 the tooth then sits 0.2 lower on the arm, away from its upper edge, as in K. The socket is 0.2 shallower there.
- **The rib under the arm's free end at ±90** by default (`rib=0.2`), as in K.

| Version | What it is | Printed at | Pull-out, estimated |
| --- | --- | --- | --- |
| Q | the table's M | 0, ±45, ±90. At 0 also: the pin printed lying (its plate stands on an edge, the pin has a flat side), and tilted by 45 (the plate's edge is cut at an angle) | 8 N |
| T | Q with arms 1.0 thick: the "strong" step? Same pin | 0, ±90 | 11 N |
| U | Q with arms 1.2 thick, a bridge of two lines: the "strong" step? Same pin | 0, ±90 | 15 N |
| Y | Q with a 0.4 front wall instead of 0.6, and the pin's neck 0.2 deeper: at 90 the tooth sits another 0.2 lower on the arm. Socket as deep as Q at 0, 0.2 shallower at ±45 and ±90. **Its own pin** (the head is the same, the cone differs a little) | 0, ±90 | 8 N |
| Q double | two Q sockets and two double pins, one row lying on their flat side, one row standing on a tip | 0 | |
| Q windows | Q with windows | 0, ±45, ±90 | |
| Y window | Y with windows, with the Y pin | 90 | |

Socket depth at 0 / 45 / -45 / 90 / -90: Q, T, U 3.96 / 4.49 / 4.78 / 3.60 / 3.80, Y 3.96 / 4.36 / 4.65 / 3.40 / 3.60 (H: 3.96 / 4.63 / 4.78 / 3.80 / 3.80, old Fusion 4.2 / – / – / 4.4 / 4.4).

The three M0Q pins have the same marking: the standing one has a normal plate, the lying one a flat side, the tilted one a slanted edge. All four Q sockets at 0 are the same.

| Body | PETG (black) | PLA |
| --- | --- | --- |
| M0Q (3 sockets) | Arms and teeth print ugly in all three, but they work (one started failing after many cycles). Medium with the standing pin, slightly less with the tilted one, less with the lying one | Strong at first, medium after many cycles. Works well |
| M45Q | Medium to strong click at first, then medium. Prints nicely | **One arm broke** at the first click |
| M-45Q | Like M45Q | Works, medium |
| **M90Q** | **The arms smear at the first push: no click** | **An arm turns aside: no click** |
| M-90Q | Works, medium | Strong at first, then medium. Works |
| M0T | One tooth printed very badly, hardly any force: says nothing | |
| **M90T, M-90T** | **One tooth smeared at the first push: no click** | |
| M0U | Works, medium to strong. For a strong step it could be stronger | |
| M-90U | No click the first time, then fine. Drops quickly from strong to medium | |
| **M90U** | **A tooth smeared and an arm bent: destroyed** | |
| M0Y | One arm printed slightly badly. Works: nice medium, also after many cycles | |
| **M90Y** | **Works, nice medium** | **An arm turns aside: no click** |
| M-90Y | Works, but drops quickly from medium to low | |
| Double pin | Lying: very weak. Standing: nice medium | |
| Windows M0Q | The arms printed fine, but one bridge fell down: it hangs on one end only | |
| Windows M90Q | One arm turned aside: no click | |
| Windows M90Y | Works | |

**What we learned**

- **The bridge isn't anchored.** In the slicer a bridge of one line is a path of its own: it starts right at the edge of the wall, nothing is printed on the wall before it (OrcaSlicer with plate 4's bodies, and the slicer the plate was printed with). At 0 its front end also lands where the opening's cone starts. U's bridge (0.7 wide) became two lines, and each one is part of the loop around a hole (11–74 mm long, a run on the wall before or after it): M0U printed fine. At ±45 and ±90 the single line ends on a solid wall and printed fine. The window that fell is the same problem.
- **90 still fails,** also with thicker arms and in PLA. Only Y works (PETG, also with a window): its tooth sits 0.66 below the arm's upper edge, Q's 0.46. K (plate 3) worked with Q's tooth position, but had 0.6 of air between the arm and the front wall instead of 0.4. At 90 the front wall starts with a bridge layer over the arms, which can sag onto them over 2 layers of air. So probably both matter: where the tooth sits on the arm, and the air above it.
- **-90 works** in every version, in PETG and PLA. Y drops quickly there. **±45 work** in PETG.
- **The arms yield.** Estimated: at the first click the arm bends 0.55 mm and stays bent 0.35 (U: 0.42). After that only about 0.2 mm springs (U: 0.13). That's why the force drops after the first clicks, and why 0.1 mm at the head's rim makes a big difference. In PLA it's too much: the strain at the root is about 10 % at the first click, and PLA breaks at a few % (M45Q).
- **Thicker arms aren't the strong step:** at 90 T and U fail like Q. At 0 U works, medium to strong, but springs over only 0.13 mm.
- **Pins: standing > tilted > lying,** the double pin too. A standing pin's head is a few layer edges across the pull. A lying pin is touched where its layers run along the pin, and its rim is round as designed. The double pin standing on its tip has one head printed upside down and still held well: so it's probably the layer edges, not the overhang under the head. (Best guess.)

## Plate 5: P, X, Z, and the first S and L (results from Dec 7, 2026)

Two files in `out/`: `test_plate_PXZ` with the pairs, and `test_plate_PX_windows` with the sockets that have windows (no pins: use the M90P and M90X pins). The pin printed lying has its own row, with its own socket.

New in all of them, compared to plate 4 (the table now):

- **Bridges two lines wide** (`bridge_w=0.8`, as wide as the arm). The slicer makes each line part of the loop around the hole beside it, so it starts on the wall, not in mid-air. Plate 4's U printed fine that way.
- **0.6 mm of air to the front wall at ±90,** as in K (plate 4 had 0.4). S keeps 0.4: with 0.6 its tooth only fits at -90 with a longer pin, and then the socket would be deeper than the old one.
- **M has Y's front wall and pin:** front wall 0.4, neck 0.2 deeper. The pin is 3.0 long as before. **P pins and Y pins are the same.**

| Version | What it is | Printed at | Pull-out, estimated |
| --- | --- | --- | --- |
| P | the table's M. At 90 the tooth sits as in Q, 0.46 below the arm's upper edge, but with 0.6 of air above the arm, as K. At 0 it's Y with the new bridge | 0, ±45, ±90. At 0 also with the pin printed lying (flat side) | 8 N |
| X | P with the neck 0.2 deeper (`to_neck=1.2`): at 90 the tooth sits 0.66 below the arm's upper edge, as in Y, with 0.6 of air. **Its own pin,** 3.2 long | 90 | 8 N |
| Z | the strong step, with P's pin. At 0 arms 1.2 thick (as U), at ±90 arms 2.6 high and 3.2 long (`arm_h90=2.6, arm_l90=3.2`): springs back over 0.32 mm instead of 0.20 | 0, ±90 | 15 N at 0, 10 N at ±90 |
| P in S | the table's S, opening 3: first print. Pin 2.7 long | 0, ±45, ±90 | 5–6 N |
| P in L | the table's L, opening 6: first print. M's tooth (`groove_r=0.55`), front wall 0.4, at 90 the tooth as in X. Pin 3.3 long | 0, ±45, ±90 | 9 N |
| P, X windows | with windows | 90 | |

Socket depth at 0 / 45 / -45 / 90 / -90 (old Fusion: M and L 4.2 / – / – / 4.4 / 4.4, S 3.73 at 0, no S at 90):

| | 0 | 45 | -45 | 90 | -90 |
| --- | --- | --- | --- | --- | --- |
| P | 3.96 | 4.43 | 4.72 | 3.60 | 3.80 |
| X | 4.16 | 4.56 | 4.85 | 3.60 | 3.80 |
| Z | 3.96 | | | 4.20 | 4.40 |
| S | 3.66 | 3.84 | 4.06 | 3.00 | 3.00 |
| L | 4.16 | 4.71 | 5.00 | 4.00 | 4.20 |

**What to look at:** at 0, do the arms and teeth print clean now? Does a bridge still break off at the first click, or does the arm stay stuck? At 90: P or X, or both? Z: strong, and does it stay strong? The lying M0P pin: how much weaker than the standing one? S and L: do they work at all, and at which angles?

| Body | Result (PETG) |
| --- | --- |
| M0P, M-45P, M-90P | Nice medium click |
| **M45P** | **One arm bent at the first push: destroyed** |
| **M90P** | **Destroyed at the first push. The window shows how: both arms turn aside (the teeth don't smear)** |
| M90X | Works great, medium click |
| M0Z, M-90Z | Work, strong. Weaker after 20+ cycles, because the pin's edge wears round: fine |
| **M90Z** | **Both teeth smeared: dead** |
| S0P, S45P, S-45P, S-90P | Work, medium. Slightly weaker after many cycles (the pin wears round): fine |
| **S90P** | **Both arms smeared at the first push: destroyed** |
| L0P, L-45P, L90P, L-90P | Nice medium |
| **L45P** | **Strong at first, then quickly light: the pin turns freely, like in a bearing. The teeth still stick into the hole, one is slightly squashed** |
| M0P with the lying pin | Works, about as strong as with the standing pin |

**What we learned**

- **At 90 it's where the pin first touches the tooth.** Computed for every version printed at 90 since plate 3 (the tooth's code hasn't changed since then): the head's dome first touches the tooth 0.06 below the arm's upper edge in Q, P and Z, and 0.19 in S. All of them failed: in M90P's window both arms turn aside. In H and J the touch was even closer to the edge. In Y, X and L the first touch is 0.26–0.27 below the edge, and all of them work. The arm's upper edge is its last layer, with nothing above it: where the pin touches it first, the arm turns instead of bending. One layer lower, it works. Why exactly is a guess, the rule fits every M, S, L and Z printed at 90. Only K (0.07) worked once anyway.
- **The air above the arm doesn't decide it:** Y worked with 0.4, P failed with 0.6. The 0.6 of plate 5 was a wrong conclusion from Q and K. What 0.6 really did: it moved the arm 0.2 further from the front wall, and so its upper edge came 0.2 closer to the tooth (the pin decides where the tooth is). The height above the bridge doesn't decide it either: L works with its first touch 2.13 above it, P fails at 1.94.
- **At 45 the two-line bridge is the suspect.** M45 worked on plates 2 to 4 (E, H, Q). For the pin, P at 45 is the same as Q: it first touches the tooth at the same spot (1.31 above the bridge and 0.69 below the upper edge; Q: 1.33 and 0.67). What changed is the bridge: two anchored lines instead of one loose one. At +45 the first touch is in the arm's upper half, at -45 in its lower half, close to the bridge (0.7 above it), and -45 works everywhere. S's arms are low (first touch 0.85 above the bridge): S45 works. One body each, so it may also be chance.
- **The strong step works** (Z at 0 and -90), with P's pin. At 90 it fails for the same reason as P, not because of its arms.
- **S and L work** at 0, -45 and -90, S also at 45. L at 90 works because its pin's neck is deeper, which puts the tooth lower on the arm.
- **L45P lost its preload:** the teeth still reach into the hole, so the arms didn't stay open, but bent enough that they don't press on the pin any more (the pin turns freely).
- **Wear:** after 20+ cycles the force drops a bit because the pin's edge wears round, not because of the arms.
- **The lying pin is as good as the standing one now** (M0P). On plate 4 (M0Q) it was clearly weaker.

## Plate 6: blocks 22–24, and 25–27 (results from Dec 8, 2026)

Two files in `out/`: `test_plate_22-27` with the blocks and pairs, and `test_plate_22-25_windows` with two sockets that have windows (no pins: use a 22 or 25 pin). Print as it lies, without supports.

**New: test blocks.** One block per version with all five sockets: 90 on top, 45 on the upper chamfer, 0 in front, -45 on the lower chamfer, -90 underneath. The marking on the back is only the number; the face tells the angle. Each socket is moved a bit along its face, so its arms start on a whole layer. Five pins beside it, marked with number and angle (`22-45`): they're all the same pin, but keep each one with its socket to see the wear. M's block is 9 × 14 × 20 mm.

**New markings:** a number of two digits for the version (it stands for size and values), then the angle: `22 90`, `22-45`. The numbers go on from the 21 letters before.

New in the table, from plate 5:

- **0.4 mm of air between the arm and the front wall with the opening up** (`gap_front`; Y had 0.4 and worked). With the opening down it stays 0.6 (`gap_front_down`, S 0.4): -90 works.
- **A check:** with the opening up, the pin must first touch the tooth at least 0.25 below the arm's upper edge (`first_touch`). The table now has 0.26 (M), 0.29 (S), 0.47 (L) at 90.
- **S: the pin's neck 0.1 deeper** (`to_neck=0.9`, pin 2.8 long) and the arms 0.1 shorter at 0 (`arm_l=2.3`): the socket stays 3.66 deep at 0. With the deeper tooth, the arms at ±90 must be 0.1 higher (`arm_h90=1.5`), or the slope under the tooth reaches the face that holds the pin between 55 and 63.

| Version | What it is | Printed at |
| --- | --- | --- |
| 22 | the table's M. At 90 it's Y's socket with the two-line bridge. At 45 the arm sits 0.1 closer to the front wall than in P | block, and 45 once more |
| 23 | the table's S, with its new pin | block |
| 24 | the table's L. At 90 the first touch is 0.47 below the arm's upper edge (P: 0.27), the socket 0.2 shallower | block |
| 25 | 22 with the bridge of plates 2 to 4: one line (`bridge_w=0.5`) | 45, twice |
| 26 | 22 with the strong step's arms at ±90 (as Z: `arm_h90=2.6, arm_l90=3.2`) | 90 |
| 27 | 24 with one line | 45 |
| 22, 25 windows | with windows | 45 |

Socket depth at 0 / 45 / -45 / 90 / -90 (old Fusion: M and L 4.2 / – / – / 4.4 / 4.4, S 3.73 at 0):

| | 0 | 45 | -45 | 90 | -90 |
| --- | --- | --- | --- | --- | --- |
| 22, 25 (M) | 3.96 | 4.36 | 4.72 | 3.40 | 3.80 |
| 23 (S) | 3.66 | 3.92 | 4.10 | 3.10 | 3.20 |
| 24, 27 (L) | 4.16 | 4.70 | 5.00 | 3.80 | 4.20 |
| 26 (M strong) | | | | 4.00 | |

**What to look at:**

- 90: do 22, 23, 24 and 26 click now, and keep working?
- 45: two lines (22 twice, 24) against one line (25 twice, 27). In the windows: do the arms bend out, down, or turn?
- S with its new pin: does it work at every angle again?
- The blocks: do they print well (the -45 face, the marking), and are they easy to test?

| Body | Result (PETG) |
| --- | --- |
| Block 22 (M) at 0, 45, -45, -90 | Work great |
| **Block 22 at 90 (on top)** | **One arm squashed and broken** |
| Block 23 (S) at 0, 45, -45, -90 | Work great |
| **Block 23 at 90** | **Broken at the first push, probably the teeth squashed** |
| Block 24 (L), all five | Work great. After many cycles a little weaker, because the pin's head wears round. Fine for the medium step; for a strong step with the same pin it may be too little |
| **25 (M45, one line)** | **In one of them one arm printed very badly.** It works, sort of: not a solution |
| 26 (M90, the strong step's arms) | Works fine |

**What we learned**

- **The bridge stays two lines wide.** Block 22 at 45 works with two lines, and one line printed badly again (25). Why P broke at 45 on plate 5 stays open: chance, or its 0.6 of air above the arm (22 has 0.4).
- **The block works:** all five angles in one body, easy to test. The chamfers for ±45 print fine.
- **At 90, 0.26 below the arm's upper edge isn't enough.** 22 (first touch 0.26) and 23 (0.29) failed. Y (plate 4), X and L (plate 5) and 26 worked with 0.26–0.27, and 24 (L) works with 0.47. So between 0.26 and 0.29 it failed twice in six: chance decides.
- **Maybe short layers make it harder:** both failures were on top of a block, everything that worked at about 0.26 was a socket alone. Higher than about 5 mm only the blocks are left, and the slicer slows down to its least time per layer for PETG, 12 s. Sliced in OrcaSlicer, the arms at 90 printed in about 12 s per layer on top of the blocks, 26's arms in 13–25 s, X's and L's on plate 5 in 26–63 s, Y's on plate 4 in 36–108 s. But the 45 sockets also print in 12 s layers, and they work.
- **26 works at 0.26:** its arms are longer, so the pin pushes less hard. That alone isn't enough: Z had the same arms and failed at 0.06.
- **Only a deeper neck moves the first touch** (computed): 0.1 deeper neck, 0.1 lower first touch. The tip's shape hardly matters: a tip 0.3 longer moves it by 0.03, a wider round edge by -0.005.

## Plate 7: blocks 28 and 29, three margins at 90, L's head (results from Dec 8, 2026)

Two files in `out/`: `test_plate_28-33` with the blocks, their pins and the other sockets, and `test_plate_28-29_windows` (no pins: use those of the same number). Print as it lies, without supports.

New in the table, from plate 6:

- **M and S: the neck 0.2 deeper,** so at 90 the pin first touches the tooth 0.46 (M) and 0.48 (S) below the arm's upper edge, like L (0.47). M's pin is now 3.2 long (`to_neck=1.2`, the same pin as X on plate 5), S's 3.0 (`to_neck=1.1`).
- **S: the arms at 0 are 0.15 shorter** (`arm_l=2.15`), or the deeper tooth would make the socket deeper than the old one: 3.71 deep, the old one 3.73. Estimated: the first push 13.5 N instead of 12, after the first click the same 5.4 N.
- **S: 0.6 of air under the arm at -90,** as M and L (it was 0.4: with the old neck the tooth didn't fit with 0.6).
- **The check: `first_touch=0.45`** (it was 0.25).
- **The block has 3 pins, marked only with the number.** They are all the same.
- **New value `head_l`:** the length of the head's straight part at full radius. It was always 0.1 (and stays that in the table).

**Does the margin do anything?** So far it's a rule that fits the plates, not a proof: the sockets were on different plates, and the two that failed at 0.26–0.29 were on top of a block. So M at 90 now comes with three margins on the same plate, all as sockets alone: 0.26 (30, plate 6's M), 0.46 (28) and 0.60 (31). If only 30 fails, the margin does something. If all work, the margin wasn't it (then rather the top of the block, or chance). If all fail, it isn't the margin either.

**L's head wears round** (24, after many cycles). 33 has 0.3 more of the head at full radius (`head_l=0.4`, `tip_l=2.0`: the round edge stays the same, the pin gets 0.3 longer). Standing, that's 2–3 layers at full radius instead of one. The socket gets deeper only at 90 (3.90 instead of 3.80). 32 is 24 again, new, to compare. A deeper groove (thinner neck) doesn't help by the estimate: the arm bends 0.1 further at the first click and stays bent that much more, so afterwards it holds the same (9.4 N), and the first push gets harder (29.5 N instead of 22.3). It would also need a wider socket.

Every socket at 90 prints in short layers on this small plate (the slicer's 12 s per layer). Every bridge line is part of a longer wall path (checked in the sliced plate, as on plate 6).

| Version | What it is | Printed at |
| --- | --- | --- |
| 28 | the table's M, neck 0.2 deeper: first touch at 90 0.46 | block, 90 twice alone (no pin: use the block's), 90 with windows |
| 29 | the table's S, neck 0.2 deeper, arms at 0 shorter: 0.48 | block, 90 twice alone, 90 with windows |
| 30 | 22 again (plate 6's M, `to_neck=1.0`): 0.26 | 90 twice alone, one pin |
| 31 | M with the neck 0.4 deeper (`to_neck=1.4`, pin 3.4 long): 0.60 | 90 twice alone, one pin |
| 32 | 24 again (the table's L) | 0 |
| 33 | L with the longer head (`head_l=0.4, tip_l=2.0`, pin 3.6 long) | 0 |

Socket depth at 0 / 45 / -45 / 90 / -90 (old Fusion: M and L 4.2 / – / – / 4.4 / 4.4, S 3.73 at 0):

| | 0 | 45 | -45 | 90 | -90 |
| --- | --- | --- | --- | --- | --- |
| 28 (M) | 4.16 | 4.56 | 4.85 | 3.50 | 3.80 |
| 29 (S) | 3.71 | 4.07 | 4.25 | 3.30 | 3.40 |
| 30, 31 | | | | 3.40, 3.70 | |
| 32 (L) | 4.16 | 4.70 | 5.00 | 3.80 | 4.20 |
| 33 | 4.16 | 4.70 | 5.00 | 3.90 | 4.20 |

**What to look at:**

- 90: which of 30, 28, 31 click and keep working? And 28 and 29 in the block too?
- The other angles with the new pins: still as good as 22 and 23? S at 0 pushes in a bit harder now.
- 32 against 33: count the cycles until it gets weaker. Does the long head keep its edge longer?
- If 90 fails: the windows show how (the arms turn aside, or the teeth get squashed).

| Body | Result (PETG) |
| --- | --- |
| Block 28 (M), all five | Work. 45 weaker than the others |
| 28 at 90 alone, twice | One works well. **In the other the arms got squashed or turned at the first push** |
| 28 at 90 with windows | Works nicely |
| Block 29 (S), all five | Work. 45 weaker than the others |
| 29 at 90 alone, twice | One quite weak, one nice |
| 29 at 90 with windows | Nice |
| 30 at 90 (0.26), twice | Both work great. One got slightly squashed at the first push |
| **31 at 90 (0.60), twice** | **One or two arms destroyed at the first push, in both** |
| 32, 33 (L at 0) | Alike: a nice medium click. The pin turns easily in both |

**What we learned**

- **More margin isn't better.** 30 (0.26) worked twice, 28 (0.46) four times in five, 31 (0.60) failed twice. With 0.06 to 0.19 everything failed (plates 3 to 5). So there's a range from about 0.25 to 0.5, and inside it 90 works by chance: since plate 4, 15 of 18 sockets at 90 in PETG worked, one of them weakly. Not enough for other printers.
- **Every failure at 90 happens at the first push.** What gets through it works afterwards (30: slightly squashed, then great).
- **45 (opening up) is the weaker of the two 45s,** in both blocks. It has been all along: P broke on plate 5, L45P lost its preload, -45 never had a problem once the bridge was fixed.
- **Why L turns easily** (32, 33): the arms don't press on the pin any more. Estimated: the first click bends the arm 0.55 and it stays bent 0.35, more than the 0.2 of preload. So afterwards the teeth only catch the head; nothing clamps the pin. For holding that's no problem. It would be one if the part must not turn (then two pins), or if there's play along the pin (estimated about 0.1: worth a look). Longer arms stay bent less.
- **32 against 33:** no difference yet. That needs many cycles.

**Why 90, and what helps** (computed after plate 7, not printed yet):

- **The pin pushes the tooth along itself as hard as outwards:** 1.7 times as hard at the first touch, 0.8 times at the peak of the push, because the dome is short and round. At 0 that force runs along the arm, which is stiff that way. At ±90 it runs across the arm's height and twists it, and at +90 it pushes towards the bridge and the rib.
- **A 3D calculation (FEM)** of M at the first push:
  - Once the bridge is broken, the arm at +90 behaves almost exactly like at -90: 15.4 against 15.2 N for the whole bite, the same strain.
  - At every angle the bridge is strained 1.4 to 2.7 times as much as the arm, so it breaks before the arm gives in.
  - In 30, 28 and 31 the bridge breaks at the same force: the calculation doesn't explain why 31 failed.
  
  So a perfect print works at +90 as at -90. What makes +90 fail now and then is in the print. At +90 the tooth is the arm's last layers: it overhangs, and its holding face is at the 30° limit. The front wall's first layer bridges 0.4 above it. The arm's first layer bridges 0.2 (one layer of air) above the rib, and the pin presses the arm down onto it. A bridge fused to the rib makes the first push 2.4 times harder in the calculation.
- **The lever we have: a gentler first push,** without losing holding force (estimated, M):

  | | First push at 0 / 45 / 90 | Stays bent at 90 | Holds afterwards at 90 |
  | --- | --- | --- | --- |
  | Now | 20.1 / 20.1 / 20.1 N | 0.35 | 7.8 N |
  | Tip 0.4 longer (`tip_l=2.0`): a pointier dome | 15.3 / 15.3 / 15.3 N | 0.35 | 7.8 N |
  | Arms 0.7 longer at ±90 (`arm_l90=3.2`) | 20.1 / 15.4 / 11.8 N | 0.23 | 8.0 N |
  | Both | 15.3 / 11.9 / 9.3 N | 0.23 | 8.0 N |

  The pointier tip pushes the tooth along the pin 20 % less. The longer arms also bend less for good, so they keep more of their spring. 26 (the strong step's arms at 90, 2.6 x 3.2) works on the same principle: in the calculation its first push is the gentlest of all.

## Plate 8: blocks 34–36, 90 alone, the double dowel 38 (results from Dec 9, 2026)

Two files in `out/`: `test_plate_34-38` with the blocks, their pins and the other sockets, and `test_plate_34_windows` (no pins: use the 34 pins). Print as it lies, without supports. The standing double dowel stands on its tip: give it a brim.

New in the table, from plate 7 (the reasons: "Why 90, and what helps" above):

- **A pointier tip:** `tip_l` 0.4 longer. The pins are 3.3 / 3.5 / 3.6 long (S / M / L; the old Fusion ones 3.5 / 4.0 / 4.0).
- **Arms 0.7 longer at ±90** (`arm_l90`: S 3.1, M and L 3.2). In between it's mixed: at ±45 they're 0.35 longer, and the socket 0.14 deeper.
- **The neck 0.1 shallower** (`to_neck`: M and L 1.1, S 1.0). At 90 the pin first touches the tooth 0.40 (M), 0.42 (S) and 0.41 (L) below the arm's upper edge. On plate 7 it was 0.46–0.48.
- **Two layers of air above the rib** (`rib=0.4`): one layer can fuse.
- **The check is a range:** the first touch at least 0.25 (`first_touch`), and from 80° on a warning beyond 0.55 (`first_touch_max`). Towards 0 the first touch gets deeper by itself (M: 0.74 at 45), and that works.

Estimated for M: the first push at 0 / 45 / 90 is 15.3 / 11.9 / 9.3 N (plate 7: 20.1 at every angle). After the first click it holds 7.8 / 7.8 / 8.0 N, as before. S: 10.2 / 7.9 / 6.1 N, holds 5.4 / 6.1 / 7.4 N. L: 17.5 / 13.6 / 10.6 N, holds 9.4 / 9.4 / 9.7 N.

**New: the dowel** (`shaft_l`). A round shaft between the mating face and the snap, as thick as the pin's base (L: 6.22), in a bore 0.1 wider all around (`shaft_gap`). The snap behind it is the normal one, moved deeper. Near 0 the bore gets a pointed roof (teardrop), like the pin's hole. Its walls touch the shaft, so the shaft can go up only 0.115 instead of 0.1. The bore's mouth has a 0.6 chamfer, and the pin's root a 0.5 one (a double dowel has none: it's straight through the middle).

38 is a double dowel in L, with a 6 mm shaft on each side, 19.2 long in all (sections: `out/dowel_38.png`). It goes between two sockets at 0, each 10.1 deep, with the strong step's arms (`arm_t=1.2`, as Z on plate 5). There are two double dowels:

- **One lying on a flat side, 0.3 deep.** Its layers run along it. Plug it in with the flat side up, into the bores' pointed roofs; then it can move up only 0.13.
- **One standing on its tip.** Its layers run across it, so it should break more easily at the mating face.

Estimated:

- **Strong L at 0:** the first push takes 45 N (medium: 17.5) and it holds 18 N (medium: 9.4).
- **Bending:** the standing dowel breaks at about 0.6 N·m, the lying one at about 1 N·m. Both are rough guesses.

| Version | What it is | Printed at |
| --- | --- | --- |
| 34 | the new table's M | block, 90 four times alone (no pin: use the block's), 90 and 45 with windows |
| 35 | the new table's S | block, 90 twice alone |
| 36 | the new table's L | block, 90 twice alone |
| 37 | 28 again (plate 7's M: `to_neck=1.2, tip_l=1.6, arm_l90=2.5, rib=0.2`): the reference on the same plate | 90 twice, one pin |
| 38 | L double dowel, `shaft_l=6`, strong arms (`arm_t=1.2`) | two sockets at 0, two double dowels: one lying, one standing |

Socket depth at 0 / 45 / -45 / 90 / -90 (old Fusion: M and L 4.2 / – / – / 4.4 / 4.4, S 3.73 at 0):

| | 0 | 45 | -45 | 90 | -90 |
| --- | --- | --- | --- | --- | --- |
| 34 (M) | 4.06 | 4.70 | 4.99 | 3.80 | 3.80 |
| 35 (S) | 3.61 | 4.22 | 4.40 | 3.60 | 3.60 |
| 36 (L) | 4.06 | 4.85 | 5.25 | 3.90 | 4.20 |
| 37 | | | | 3.50 | |
| 38 (dowel) | 10.06 | | | | |

At 90 the socket is 0.7 longer beside the hole: M 5.4 instead of 4.7 (old Fusion 6.19).

**What to look at:**

- 90: does it work every time now? 34 six times in all (block, alone, window), 35 and 36 three times each, 37 twice as the reference.
- 45 against -45 in the blocks: is 45 still the weaker one?
- The first push: lighter than with the plate 7 pins? Does the pointier pin find the hole as easily?
- 38: does the shaft slide in without wobble, or is 0.1 too tight or too loose? How strong is the click? Pry the two sockets apart: how does it feel, and where does it break when overloaded? The lying dowel against the standing one.

| Body | Result (PETG) |
| --- | --- |
| Block 34 (M), all five | Work great |
| 34 at 90 alone, four times | Three work fine. **In one an arm turned at the first push** |
| 34 windows, 90 and 45 | Fine |
| Block 35 (S), all five | Work. 90 and -45 slightly weaker |
| 35 at 90 alone, twice | Both work: one medium and nice, one weaker |
| Block 36 (L), all five | Work. **0 much weaker than the others: the pin turns freely there, at the other angles it doesn't** |
| 36 at 90 alone, twice | Both fine |
| **37 (plate 7's M) at 90, twice** | **One: both teeth destroyed and the arms bent at the first push. The other clicked with damaged teeth, and soon lost force** |
| 38, both double dowels | Work. The dowel can pivot slightly. About medium force |

**What we learned**

- **The gentler first push works at 90.** On the same plate the new table worked 11 times in 12 at 90 (34 five in six, 35 and 36 three in three), plate 7's M (37) in neither of its two. That M over plates 7 and 8: 3 in 6. One failure is left, and it's the old one: an arm turns at the first push. Better, but not yet "every time".
- **45 is no longer the weaker one.** On plate 7 it was, in both blocks. Its arms are now 0.35 longer. In 35 it's -45 and 90 that are a bit weaker: one body each.
- **Why L turns freely at 0, and only there** (estimated): after the first click the arm stays bent further than its preload, so the tooth no longer presses on the neck. How far depends on the arm's length: 0.15 at 0 (2.5 long), 0.10 at ±45 (2.85), 0.03 at ±90 (3.2). Only 0 turns, so the order fits. The reason: the head pushes the arm 0.35 beyond where it rests, but at 0 it springs back only about 0.2 of that; for the rest the root gives in. That part only adds to what stays bent. The estimate says the same for M and S at 0. Checked afterwards: not as loose as L, but slightly looser than at the other angles.
- **"Much weaker"** isn't in the estimate: it holds about the same at every angle (L: 9.4 / 9.4 / 9.7 N). A tooth that doesn't touch the neck leaves play along the pin, and that feels looser. One body.
- **The dowel pivots, for two reasons.** With 0.1 of air in the bore the shaft can tilt by about 1.9°, but only as far as the two faces can open. And nothing pulls the faces together: with arms 1.2 thick the snap's arm stays bent 0.22 beyond its preload (estimated, more than anywhere else). Checked afterwards: with the two sockets pressed together it still moves, a bit less. So both count. The standing dowel moves a bit more than the lying one.
- **The strong arms felt medium** (38). Estimated 18 N against 9.4 for medium L. At the first click the root of a 1.2 thick arm is strained 15.8 % (medium 10.6 %), so more of it stays bent. On plate 5, Z (M with the same arms) felt strong. One pair each.

## Plate 9: blocks 39–41 with a shallower groove, 90 alone, the double dowel 42 (results from Dec 9, 2026)

One file in `out/`: `test_plate_39-42` (24 bodies, 140 × 82 mm), no windows this time. Print as it lies, without supports. The standing double dowel stands on its tip: give it a brim. Every bridge line is part of a longer wall path, also under the dowel's taller arms (checked in the sliced plate, OrcaSlicer, 0.2 mm).

New in the table, from plate 8 (the reasons: plate 8's "What we learned", and [plan.md](plan.md)):

- **The groove 0.1 shallower** (`neck_d` 0.2 bigger: S 2.4, M 3.3, L 5.3). The head pushes the arm less far beyond its rest (M and L 0.25 instead of 0.35, S 0.20), so less of it stays bent. Estimated: at 0 the tooth then misses the neck by only 0.06 (plate 8: 0.15), at ±45 and ±90 it keeps pressing. The first push gets 20–25 % lighter at every angle.
- **The tooth's radius 0.1 bigger** (`groove_r`: S 0.5, M and L 0.65; the user's idea). With the shallower groove alone the tooth would get shorter along the pin; this makes it as long as on plate 8. It costs about 5 % of the holding force (S 8–14 %).
- The depth and the pin's length stay the same. At 90 the pin first touches the tooth 0.38 (M), 0.40 (S) and 0.39 (L) below the arm's upper edge (plate 8: 0.40–0.42).

Estimated, first push at 0 / 45 / 90 and what it holds after the first click:

| | First push | Holds | Plate 8: first push | Plate 8: holds |
| --- | --- | --- | --- | --- |
| S | 7.7 / 5.9 / 4.4 N | 5.0 / 5.5 / 6.0 N | 10.2 / 7.9 / 6.1 N | 5.4 / 6.1 / 7.4 N |
| M | 12.0 / 9.2 / 7.1 N | 7.4 / 7.3 / 7.3 N | 15.3 / 11.9 / 9.3 N | 7.8 / 7.8 / 8.0 N |
| L | 13.8 / 10.6 / 8.2 N | 8.9 / 8.7 / 8.8 N | 17.5 / 13.6 / 10.6 N | 9.4 / 9.4 / 9.7 N |

**The dowel 42** is 38 with three changes:

- plate 9's groove;
- taller arms instead of thicker ones (`arm_h=3.8, arm_t=1.0`; 38: 2.4 and 1.2). The force grows with the height without straining the root more. At 0 that costs no room: the socket's height comes from the hole;
- a closer bore (`shaft_gap=0.05`, 38: 0.1), so it can tilt about 1° instead of 1.9°.

The shaft is 6.14 thick (38: 6.22; the pin's base got thinner with the groove). Estimated: it holds 20 N (38: 18 by the estimate, it felt medium; medium L 8.9), the first push takes 37 N (38: 45), the root is strained 10.8 % as plate 8's medium (38: 15.8 %). The socket is 9.3 wide (38: 9.7). Again one double dowel lying (flat side up, into the roofs) and one standing.

| Version | What it is | Printed at |
| --- | --- | --- |
| 39 | the new table's M | block, 90 four times alone (no pin: use the block's) |
| 40 | the new table's S | block, 90 twice alone |
| 41 | the new table's L | block, 90 twice alone |
| 42 | L double dowel, `shaft_l=6, shaft_gap=0.05`, taller arms (`arm_h=3.8, arm_t=1.0`) | two sockets at 0, two double dowels: one lying, one standing |

Socket depth at 0 / 45 / -45 / 90 / -90 (old Fusion: M and L 4.2 / – / – / 4.4 / 4.4, S 3.73 at 0):

| | 0 | 45 | -45 | 90 | -90 |
| --- | --- | --- | --- | --- | --- |
| 39 (M) | 4.06 | 4.71 | 5.00 | 3.80 | 3.80 |
| 40 (S) | 3.61 | 4.22 | 4.40 | 3.60 | 3.60 |
| 41 (L) | 4.06 | 4.85 | 5.25 | 3.90 | 4.20 |
| 42 (dowel) | 10.06 | | | | |

**What to look at:**

- 0: does the pin still turn, compared with plate 8's blocks (34, 35, 36)? Is there play along the pin?
- Force, against plate 8's blocks: about the same (estimated 5 % less), or weaker? Is the click still clear?
- 90: does it work every time? 39 five times (block and alone), 40 and 41 three times each.
- 42: does it still pivot, pressed together and not? Is it stronger than 38? Does the shaft slide in, or is 0.05 too tight (the standing one and the lying one)?

| Body | Result (PETG) |
| --- | --- |
| Block 39 (M), all five | 45, -45, 90 and -90 work great. **0: the pin turns freely and holds lightly, less than 34 at 0** |
| 39 at 90 alone, four times | Work great |
| Block 40 (S), all five | Work. 45 and -45 weaker than the others |
| 40 at 90 alone, twice | Both work, one weaker |
| Block 41 (L), all five | Work. **0 much weaker than the others** |
| 41 at 90 alone, twice | Work |
| 42, both double dowels | Work. The lying one doesn't pivot, the standing one slightly. The force is nice |

**What we learned**

- **90 works every time:** 11 times in 11 (39 five, 40 and 41 three each). With plate 8: 22 in 23 since the gentler first push. 90 is no longer the problem.
- **The shallower groove didn't stop the turning at 0.** M turns there now too, and holds less than plate 8's 34. L at 0 is again much weaker. The estimate had promised less: the gap at 0 smaller (0.06 instead of 0.15), but still a gap, and only about 5 % less force.
- **The arms at 0 don't press at all** (the user): 39 and 41 turn easily there, so there's no tension on the pin. The weaker force follows from that; the rounder tooth isn't the cause. S at ±45 and one S at 90 were a bit weaker: S's estimate drops most with the rounder tooth (8–19 %), one body each.
- **Why 0, still open.** On every plate since 7 the pin turns at 0 first (32, 33, 36, now 39 and 41). The estimate explains the order of the angles: the arm is shortest at 0 (2.5, at ±90 3.2), so it stays bent the most. But it doesn't sort the versions: by its clamp, 39 should press more than 34, and 36 as much as 24. Also not with the head's printed layer steps (0.2) in it. Suspects:
  - **The arm's strain at 0.** If more of the first bend stays than the estimate says, 0 loses its press first, and its force with it.
  - **The printing direction.** At 0 the tooth's nose is drawn within the layer: smooth along the pin. At ±90 the tooth is made of layers across the pin, as the pin's head is (printed standing), and step against step catches.
- **The user's worry:** a shallower groove may take strength from the strong step. By the estimate it does where the arm springs back far (long arms at ±90), not where it yields anyway.
- **The dowel 42 works as meant.** The closer bore (0.05) stopped the lying one's pivot. The standing one still moves slightly (on plate 8 it also moved more than the lying one). The force is nice: the taller arms give it (estimated 20 N, root strained as medium). The strong step without thicker arms works, at least at 0.

## Plate 10: blocks 43–45 with the tooth higher at 0, five ideas at 0 side by side (results from Dec 10, 2026)

One file in `out/`: `test_plate_43-52` (33 bodies, 140 × 84 mm). Print as it lies, without supports. No dowels this time. Every bridge line is part of a longer wall path (checked in the sliced plate, OrcaSlicer, 0.2 mm).

After plate 9 the user said: at 0 the arms don't press at all, and a shallower groove may take strength from the strong step. So the pin goes back to plate 8's, and the socket changes at 0 instead. New in the table, from plate 9:

- **Plate 8's pin again** (`neck_d` S 2.2, M 3.1, L 5.1; `groove_r` S 0.4, M and L 0.55). The pins are the same as 34–36.
- **New: `travel`, the tooth sits higher at 0.** It rests on the slope under the head, so the arm moves only 0.15 from the closed joint until the head passes (plate 8: 0.35, S 0.30). Only the socket changes: the pin keeps its groove. At ±45 the arm moves 0.25 (S 0.22). At ±90 it uses the whole groove as on plate 8: a higher tooth there would make the pin first touch it 0.60 below the arm's upper edge, and that failed on plate 7.
- **Why** (estimated): at 0 the arm is short and springs back only about 0.2. Bent 0.35 + 0.2 at the first click, it stays bent beyond its preload, and the tooth stops pressing. Bent 0.15 + 0.2, its root is strained 7.2 % instead of 10.6 %, and it keeps pressing a little. The tooth then rests on the steep part of the slope, so it also holds more, and the first push gets lighter.
- **The arms at 0 are shorter.** The higher tooth sits 0.23 deeper, so `arm_l` is 2.41 (M, L; plate 8: 2.5) and 2.09 (S; 2.15): the socket at 0 stays as deep as the old Fusion one, 4.20 (S 3.72). At ±45 it's 0.06–0.09 deeper than on plate 8.
- `shaft_gap` is 0.05 by default now (the user, after 42).

Estimated at 0 / 45 / 90 (clamp: how far the arm still presses after the first click; below 0 it doesn't touch):

| | Clamp | First push | Holds |
| --- | --- | --- | --- |
| S, plate 8 | -0.16 / -0.08 / 0.00 | 10.2 / 7.9 / 6.1 N | 5.4 / 6.1 / 7.4 N |
| S, plate 10 | -0.02 / -0.01 / 0.00 | 7.6 / 6.8 / 6.1 N | 6.4 / 6.7 / 7.4 N |
| M, plate 8 | -0.15 / -0.10 / -0.03 | 15.3 / 11.9 / 9.3 N | 7.8 / 7.8 / 8.0 N |
| M, plate 10 | +0.02 / -0.01 / -0.03 | 10.9 / 10.1 / 9.3 N | 9.4 / 8.6 / 8.0 N |
| L, plate 8 | -0.15 / -0.10 / -0.03 | 17.5 / 13.6 / 10.6 N | 9.4 / 9.4 / 9.7 N |
| L, plate 10 | +0.02 / -0.01 / -0.03 | 12.5 / 11.6 / 10.6 N | 11.3 / 10.3 / 9.7 N |

The estimate's clamp didn't sort the earlier plates (plate 9), so this is a guess to test, not a promise. That's why five ideas at 0 sit side by side, all with plate 8's pin, each socket with its own pin (all the same as the blocks'):

| Version | At 0 | Depth | Estimated for M: clamp, first push, holds | Question |
| --- | --- | --- | --- | --- |
| 43 (M), 45 (L) | the table: travel 0.15, arms 2.41 | 4.20 | +0.02, 10.9 N, 9.4 N | block, and once more alone |
| 46 (M), 50 (L) | travel 0.20, arms 2.46 | 4.19 | -0.02, 11.8 N, 8.9 N | how far may the arm travel? |
| 47 (M), 51 (L) | travel 0.11, arms 2.36 | 4.19 | +0.04, 10.3 N, 9.9 N | |
| 48 (M), 52 (L) | plate 8's socket (travel 0.35), arms 3.2 long as at ±90 | 4.76: a test only | -0.03, 9.3 N, 8.0 N | does a less strained arm keep pressing? Then it's the strain |
| 49 (M) | plate 8's socket with preload 0.35 instead of 0.2 | 4.06 | -0.15, 20.9 N, 7.8 N | does pressing harder help? The estimate says it only stays bent |

Also on the plate: 44 (S) at 45 alone (S at ±45 was weaker on plate 9), 43 (M) at 90 twice alone (90 as on plate 8). The references are the user's: 34–36 (plate 8: the same pins, travel 0.35 at 0) and 39–41 (plate 9).

Socket depth at 0 / 45 / -45 / 90 / -90 (old Fusion: M and L 4.2 / – / – / 4.4 / 4.4, S 3.73 at 0):

| | 0 | 45 | -45 | 90 | -90 |
| --- | --- | --- | --- | --- | --- |
| 43 (M) | 4.20 | 4.79 | 5.08 | 3.80 | 3.80 |
| 44 (S) | 3.72 | 4.28 | 4.46 | 3.60 | 3.60 |
| 45 (L) | 4.20 | 4.93 | 5.22 | 3.90 | 4.20 |

**What to look at:**

- 0, every socket: after a few clicks, does the pin turn freely, turn against some resistance, or not at all? Is there play along the pin? Which travel is the last one that still presses?
- The force at 0, against the same block's other angles, and against 34 and 36 at 0.
- 47 and 51 (travel 0.11): is the click still clear, or does the pin slip out?
- 48 and 52 against 34 and 36 at 0: does the long arm keep pressing? 49: does more preload?
- The blocks' other angles: as good as plate 8's? At ±45 the tooth sits a bit higher now.

| Body | Result (PETG) |
| --- | --- |
| Block 43 (M), 43 alone (0 once, 90 twice) | **0: very weak, the pin turns.** The rest okay |
| Block 44 (S), 44 at 45 alone | **0 and 45 weak.** The rest fine |
| Block 45 (L), 45 at 0 alone | **0: loose from the first push on.** Both printed fine, but no force at all: the pin falls out by its own weight. The rest fine |
| 46 (M, travel 0.20) | A nice click, light to medium force |
| 47 (M, travel 0.11) | Little to no force, even less than 43 at 0 |
| 48 (M, arms 3.2 long) | A nice medium click |
| 49 (M, preload 0.35) | **A nice strong click** |
| 50 (L, travel 0.20) | Very weak, light, turns |
| 51 (L, travel 0.11) | No force and no click at all, loose |
| 52 (L, arms 3.2 long) | A nice medium click |

Checked again afterwards (Dec 10): **49 is still fine after 30 clicks.** In 48 the pin turns; in 52 it turns slightly, against a bit more force.

**What we learned**

- **The higher tooth is worse, and the higher, the worse.** At 0, M: travel 0.20 light to medium, 0.15 very weak, 0.11 almost nothing. L: 0.20 very weak, 0.15 and 0.11 loose. The estimate had said the opposite. S at 45 was weak too, and there the tooth also sat a bit higher (travel 0.22 instead of 0.30). `travel` is out.
- **Why** (worked out afterwards; the estimate missed both):
  - **The contact gets flatter near the head's edge.** The 60° slope under the head is short (M: 0.05 across). Above it, the tooth's round nose rolls over the head's round edge, and the contact flattens down to 0°. With the whole groove the tooth rests at the end of the 60° slope. With travel 0.20 it rests at 52°, with 0.15 at 48°, with 0.11 at 45°. The flatter the contact, the less pull it takes to push the arm aside (tan 60° = 1.7, tan 45° = 1.0), and the less the arm's press pulls the pin in. Plate 9's shallower groove did the same (47°): that's why 39 held less than 34.
  - **The pin's layer steps eat a small travel.** The pin is printed standing, so its head is made of 0.2 layers, each about the section at its middle. Near the head's edge the steps stand out on the slope, and the widest layer comes out a bit narrower than drawn. How much of the drawn travel is left (it depends on where the layers fall): whole groove 0.22–0.27, travel 0.20 0.10–0.19, 0.15 0.07–0.15, 0.11 0.05–0.12. With a few hundredths of printing error on top, 45 and 51 have no click left, and the pin is loose from its first push.
- **More preload works** (49: strong). So the arm keeps much less of its first bend than the estimate says: 49 bends 0.70 at the first click (root strain 13.4 %, estimated), more than any other, and holds the most. The estimate's "stays bent" (everything beyond what springs back elastically) is far too pessimistic, so its numbers for "after the first click" don't count.
- **Long arms click nicely** (48, 52: medium), but the pin still turns in them, and they cost depth (4.76 instead of 4.2). Every arm at 0 loses part of its press, only much less than the estimate said, and more preload makes up for it: 49 still held after 30 clicks.
- **Both measures against what was printed at 0** (the tooth's contact at rest, from the drawn pin; the click left with the layer steps):

  | Version at 0 | Contact at rest | Click left | Result |
  | --- | --- | --- | --- |
  | 49 (M, preload 0.35) | 60° | 0.22–0.27 | strong |
  | 48 (M), 52 (L): arms 3.2 | 60° | 0.22–0.27 | medium, medium |
  | 34 (M), 36 (L): plate 8 | 60° | 0.22–0.27 | great but a bit loose; much weaker, turns |
  | 46 (M), 50 (L): travel 0.20 | 52° | 0.10–0.19 | light to medium; very weak |
  | 39 (M), 41 (L): plate 9 | 47° | 0.16–0.19 | light, turns; much weaker |
  | 43 (M), 45 (L): travel 0.15 | 48° | 0.07–0.15 | very weak; loose |
  | 47 (M), 51 (L): travel 0.11 | 45° | 0.05–0.12 | almost nothing; loose |

  Within a size this sorts every version that changed where the tooth sits. It doesn't say why L at 0 is weaker than M with the same socket (36 against 34): more preload is the lever for that.
- **The other angles stay good:** 90 okay or fine in every block and alone, ±45 and -90 too, except S at 45 (above).

## Plate 11: blocks 53–55 with more preload at 0, other preloads at 0 side by side (results from Dec 10, 2026)

One file in `out/`: `test_plate_53-59` (34 bodies, 141 × 98 mm). Print as it lies, without supports. Every bridge line under an arm is part of a longer wall path (checked in the sliced plate, OrcaSlicer, 0.2 mm).

After plate 10 the user agreed to the proposal (49 was still fine after 30 clicks). New in the table, from plate 10:

- **Plate 8's socket again.** The tooth rests on the steep slope under the head (`travel` is gone from the code), and the arms at 0 are 2.5 long (M, L) and 2.15 (S). The pins are the same as on plates 8 and 10: those fit too.
- **New: more preload at 0, `preload90` at ±90.** `preload` is now the value at 0: M and L 0.3 (49 had 0.35), S 0.25. `preload90` is the value at ±90: the old 0.2 (S 0.15), with which 90 works. Between them a mix, as for the arm's length (M 0.25 at ±45).
- **The slot widens by itself** where the arm bends further. It keeps 0.05 of air beyond the arm's furthest bend (`SIDE_AIR`), as every printed M and L had (49 too). M and L at 0 are 0.2 wider than on plate 8 (7.10, 9.10), at ±45 0.1 wider, at ±90 the same. S stays as it was: it had more air. `gap_side` is now the least air.
- **The estimate shows two new values:** how steep the tooth rests on the pin, and how much of the click is left with the pin's layer steps. These two sorted plates 9 and 10. A test checks them for the table: at least 55° and 0.15.

Estimated at 0 / 45 / 90. Every one rests at 60°, and the click left with the layer steps is 0.22 (M, L) or 0.16 (S):

| | Preload | First push | Strain at the root |
| --- | --- | --- | --- |
| S | 0.25 / 0.20 / 0.15 | 12.7 / 8.9 / 6.1 N | 14.3 / 8.7 / 5.6 % |
| M | 0.30 / 0.25 / 0.20 | 18.8 / 13.2 / 9.3 N | 12.5 / 8.9 / 6.4 % |
| L | 0.30 / 0.25 / 0.20 | 21.4 / 15.0 / 10.6 N | 12.5 / 8.9 / 6.4 % |

For comparison, at 0: plate 8's M 15.3 N and 10.6 %, 49 20.9 N and 13.4 %. S's arm at 0 is the shortest, so it's strained the most; with 0.15 it worked at 0 (35, 40).

| Version | Preload at 0 | Width at 0 | Bodies |
| --- | --- | --- | --- |
| 53 (M) | 0.30, the table | 7.10 | block, and 0 once more alone |
| 54 (S) | 0.25, the table | 5.90 | block, and 0 once more alone |
| 55 (L) | 0.30, the table | 9.10 | block, and 0 once more alone |
| 56 (M) | 0.25 | 7.00 | 0 alone, twice |
| 57 (L) | 0.25 | 9.00 | 0 alone, twice |
| 58 (L) | 0.35: L at 0 was always the weakest | 9.20 | 0 alone, twice |
| 59 (S) | 0.20 | 5.90 | 0 alone, twice |

Every socket alone has its own pin, all the same as the blocks'. References you have: 49 (M with 0.35, plate 10) and 34–36 (plate 8: 0.2, S 0.15).

Socket depth at 0 / 45 / -45 / 90 / -90, the same as plate 8's (old Fusion: M and L 4.2 / – / – / 4.4 / 4.4, S 3.73 at 0):

| | 0 | 45 | -45 | 90 | -90 |
| --- | --- | --- | --- | --- | --- |
| 53 (M) | 4.06 | 4.70 | 4.99 | 3.80 | 3.80 |
| 54 (S) | 3.61 | 4.22 | 4.40 | 3.60 | 3.60 |
| 55 (L) | 4.06 | 4.85 | 5.25 | 3.90 | 4.20 |

At 90 the pin first touches the tooth 0.40 (M), 0.42 (S) and 0.41 (L) below the arm's upper edge, as on plate 8.

**What to look at:**

- 0, every socket, after 30 clicks or more: does the pin turn? Is the click strong, medium or light? Per size: the smallest preload that still holds without turning.
- The force at 0 against 49 (0.35) and 34–36 (0.2).
- L: does 58 (0.35) hold where 55 (0.30) and 57 (0.25) turn?
- The blocks' ±45 (preload 0.25, S 0.20): as good as plate 8's?
- The first push at 0 is heavier now: do the bridges still break cleanly?
- 49 a day after its 30 clicks: still strong?

| Body | Result (PETG) |
| --- | --- |
| Block 53 (M), 53 at 0 alone | 0 and -45 fine, medium. 45: one arm looks bad, but it works. **90 and -90 weaker, and at 90 the pin turns** |
| Block 54 (S), 54 at 0 alone | All work, most of them medium. **The block's 0 gets weaker after more clicks**; the one alone at 0 stays fine |
| Block 55 (L), 55 at 0 alone | All fine, medium. 0 and 45 turn slightly, but the force is nice: no change needed |
| 56 (M, 0.25), twice | Both fine, a nice medium force |
| 57 (L, 0.25), twice | Both fine, a nice medium force |
| 58 (L, 0.35), twice | Both fine, **a nice high force** |
| 59 (S, 0.20), twice | Medium. After many clicks one of them gets weaker |

**What we learned**

- **0 works now in M and L.** With 0.25 or 0.30 of preload at 0, every M and L socket holds with a medium force (53, 55, 56, 57), with 0.35 a strong one (49, 58). So at 0 the preload sets the strength. A small step does a lot, as if about 0.2 of every preload gets lost: what's left of 0.35 is half again as much as what's left of 0.30.
- **S at 0 needs more.** 0.20 and 0.25 start medium, but one of each got weaker after many clicks (59, 54's block). S's arm at 0 is the shortest (2.15), and the most strained.
- **M at ±90 got weaker, and at 90 the pin turns** (53). That's plate 8's socket at 90 (preload 0.2), which worked great on plates 8 and 9. It's the first time anyone looked for turning at 90. Maybe 90 loses part of its preload too, only less than 0.
- **±45 with the mix work** (0.25, S 0.20). One arm at 45 in 53 looks bad but works: a printing defect of that body.
- **The user's next steps** (Dec 10): release candidates of the three sizes in two strengths, and the post under the arm instead of the bridge (the user's idea). If the candidates pass: PLA, and more angles (60, 75). If those pass: the clean-up and release 1.0. H, the double pin and the dowel come in later releases.

## Plate 12: the release candidates 60–65, the post 66 and 67 (results from Dec 15, 2026)

Two files in `out/`: `test_plate_60-67` (35 bodies, 129 × 97 mm) and `test_plate_61-67_windows` (3 windows). Print as they lie, without supports. Checked in the sliced plate (OrcaSlicer, 0.2 mm): every bridge line under an arm is part of a longer wall path. The posts print three layers from the slot's floor up to the arm: 0.8 as a small closed loop, 0.4 as one short line (0.38 wide, 0.4 long).

The release candidates are the table as it is now. Medium is S, M and L; strong is new: SF, MF and LF (F for "firm"). Strong and medium take the same pins, so a pin from 60 fits 63, 61's fits 64, 62's fits 65. New, from plate 11:

- **Medium:**
  - S: preload 0.30 at 0 (0.25 and 0.20 got weaker after many clicks: 54's block, 59). Its arms at 0 are 1.5 tall (were 1.2), as at ±90: more force for the same strain. And 0.1 longer (2.25): the socket is now as deep as the old Fusion one at 0 (3.71, Fusion 3.73).
  - M: preload 0.25 at ±90 (was 0.2): 53 got weaker there, and the pin turned at 90.
  - L: as 55 (all fine).
- **Strong:** 0.35 at 0, as 49 and 58 (strong after 30 clicks). At ±90 more preload (M and L 0.3, S 0.2) and taller arms: M and L 2.6 (26 on plate 6 had that and worked at 90), S 1.8. At ±45 the mix of both. Not thicker arms: those strain their root more (38 on plate 8 felt only medium).
- **`post`, the user's idea:** instead of the bridge across to the wall, a post under the arm's free end carries the arm's first layer. It stands on the slot's floor and is 0.8 long along the arm. The bridge then only runs from the arm's root to its free end, and no rib at ±90 (the post stands there). The first push shears the arm off the post's top. `post=0.8` is as wide as the arm (two lines), `post=0.4` only under its inner line, which the arm bends away from. `post=0` is the bridge, as before.

Estimated at 0 / 45 / 90. Every one rests at 60° on the pin, and the click left with the layer steps is 0.22 (S 0.16), as on plate 11:

| | Preload | First push | Strain at the root |
| --- | --- | --- | --- |
| S (60) | 0.30 / 0.225 / 0.15 | 16.5 / 10.1 / 6.1 N | 14.2 / 8.8 / 5.6 % |
| M (61) | 0.30 / 0.275 / 0.25 | 18.8 / 13.9 / 10.3 N | 12.5 / 9.2 / 7.0 % |
| L (62) | 0.30 / 0.25 / 0.20 | 21.4 / 15.0 / 10.6 N | 12.5 / 8.9 / 6.4 % |
| SF (63) | 0.35 / 0.275 / 0.20 | 18.5 / 12.4 / 8.3 N | 15.4 / 9.6 / 6.2 % |
| MF (64) | 0.35 / 0.325 / 0.30 | 20.9 / 17.7 / 14.9 N | 13.4 / 10.0 / 7.6 % |
| LF (65) | 0.35 / 0.325 / 0.30 | 23.6 / 18.2 / 14.1 N | 13.4 / 10.0 / 7.6 % |

For comparison: plate 11's S at 0 12.7 N, 49 (M with 0.35) 20.9 N. The first push at 90 broke things on plate 7 (20 N, with shorter arms); MF and LF stay below 15.

| Version | What | Bodies |
| --- | --- | --- |
| 60 (S) | medium | block and 3 pins |
| 61 (M) | medium | block and 3 pins; a window at 90 |
| 62 (L) | medium | block and 3 pins |
| 63 (SF) | strong | block and 3 pins (60's pin) |
| 64 (MF) | strong | block and 3 pins (61's pin); 90 alone, twice more |
| 65 (LF) | strong | block and 3 pins (62's pin); 90 alone once more |
| 66 (M) | post 0.8, as wide as the arm | 0 and 90, each with a pin; a window at 90 |
| 67 (M) | post 0.4, under the arm's inner line | 0 and 90, each with a pin; a window at 90 |

Socket depth at 0 / 45 / -45 / 90 / -90, and the width at 0 (old Fusion: M and L 4.2 / – / – / 4.4 / 4.4, S 3.73 at 0):

| | 0 | 45 | -45 | 90 | -90 | Width at 0 |
| --- | --- | --- | --- | --- | --- | --- |
| 60 (S) | 3.71 | 4.30 | 4.52 | 3.60 | 3.60 | 6.00 |
| 61 (M) | 4.06 | 4.70 | 4.99 | 3.80 | 3.80 | 7.10 |
| 62 (L) | 4.06 | 4.85 | 5.25 | 3.90 | 4.20 | 9.10 |
| 63 (SF) | 3.71 | 4.36 | 4.61 | 3.60 | 3.60 | 6.10 |
| 64 (MF) | 4.06 | 4.81 | 5.25 | 4.00 | 4.40 | 7.20 |
| 65 (LF) | 4.06 | 4.89 | 5.39 | 4.00 | 4.40 | 9.20 |

At 90 the pin first touches the tooth 0.38–0.42 below the arm's upper edge, as before.

**What to look at:**

- Every block, every angle, after 30 clicks or more: medium or strong? Does the pin turn? Does it get weaker?
- S (60, 63): does 0 hold now, also after many clicks?
- M at ±90 (61): better than 53?
- Strong against medium: a clear step at every angle? The strong first push at 90 (64, 65, and the two 64 alone): do the bridges break cleanly, does an arm turn aside or break?
- The post (66, 67) against the bridge (61 at 0 and 90): is the first push easier? Does the arm come off the post cleanly, and does it drag over the post's broken top on later clicks (a scratching feel, or a weaker click)? The windows show the post at 90 from the side (61 the bridge, 66 and 67 the posts).

| Body | Result (PETG) |
| --- | --- |
| Block 60 (S) | All work. 0 a nice force, ±45 slightly less, **±90 too weak** (light instead of medium) |
| Block 61 (M) | **All work great** |
| Block 62 (L) | **All work great** |
| Block 63 (SF) | **0 loses its force quickly**; the rest fine, but not much stronger than medium |
| Block 64 (MF), 64 at 90 alone twice | 0, ±45, -90 strong. **+90 broke at the first push in 2 of 3**; the third works, weaker, its teeth badly damaged |
| Block 65 (LF), 65 at 90 alone | **All work great**, strong |
| 66 (M, post 0.8), 0 and 90 | Nice. 0 quite strong, a clear click; 90 medium |
| 67 (M, post 0.4), 0 and 90 | Both nice, medium |

**What we learned**

- **M and L medium are done:** every angle works on 61 and 62, after plate 11's 53 and 55. These go into release 1.0.
- **S at ±90 needs more preload.** 0.15 is too little; SF's 0.2 at ±90 was fine (63). At 0, 0.30 is right (60), 0.35 is too much (63 loses it quickly): S's arm at 0 is the shortest and the most strained (15.4 % at 0.35).
- **MF at +90 is too hard on the first push.** 14.9 N estimated, preload 0.3, arms 2.6 tall. LF with about the same numbers (14.1 N) works, so the limit lies close; -90 works (the first push there doesn't fight the bridge the same way). M's +90 with 0.25 (61) works.
- **Strong works where the arm is long and the push gentle:** LF everywhere, MF and SF away from +90. S strong is barely stronger than medium.
- **The post works as well as the bridge** (66, 67), at 0 with 0.8 even a stronger click. No dragging reported. It stays an option (`post`), the bridge stays the default.

## Plate 13: the release check 68–71, experiments 72 and 73 (results from Dec 15, 2026)

Two files in `out/`: `test_plate_68-73` (PETG, 20 bodies, 128 × 60 mm) and `test_plate_70-71_PLA` (PLA, 8 bodies, 107 × 22 mm). Print as they lie, without supports. Checked in the sliced plate (OrcaSlicer, 0.2 mm, the H2D settings of the saved project `plate_A-D_printed`): at 60, 75 and -60 the arm's first layer is an overhang wall inside a longer wall path (11–81 mm), no bridge line of its own. 70–73 are plate 12's geometry.

Release 1.0 is M and L medium. This plate checks them where they weren't printed yet, the table unchanged:

- **Other angles (68 M, 69 L):** 60, 75 and -60, a pair each. -60 is the flattest face that prints opening down (`overhang` 30°): from -60 to -90 the part's own face would need support, so -75 can't be a test body; -90 lies on the bed. 60 and 75 have the rib under the arm's free end (from ±60 on), as at 90, and no beam (only up to ±30).
- **PLA (70 M, 71 L):** blocks 61 and 62 again, in PLA. PLA is stiffer (about 3500 MPa against 2000) and more brittle: the first push is harder, and the root at 0 is strained 12.5 % as in PETG.
- **Experimental, on the side:**
  - 72: S with `preload90` 0.2 (60 was too weak at ±90 with 0.15; SF had 0.2 there and was fine). 0 unchanged (0.30), ±45 0.25.
  - 73: MF with `preload90` 0.25 at +90, as M medium (64 broke at the first push in 2 of 3 with 0.3). A pair and two sockets alone: three first pushes.
- **SF is out of the table:** barely stronger than S, and it lost its force at 0 (63).

Estimated (PETG unless said). Click left with the layer steps 0.22 (S 0.16), resting at 60° on the pin everywhere:

| | Preload | First push | Strain at the root | Depth | Width |
| --- | --- | --- | --- | --- | --- |
| M at 60 / 75 / -60 (68) | 0.263 / 0.253 / 0.263 | 12.0 / 10.7 / 12.0 N | 8.0 / 7.3 / 8.0 % | 4.51 / 4.11 / 5.04 | 7.03 / 7.01 / 7.03 |
| L at 60 / 75 / -60 (69) | 0.225 / 0.207 / 0.225 | 12.6 / 11.1 / 12.6 N | 7.5 / 6.7 / 7.5 % | 4.86 / 4.50 / 5.39 | 8.95 / 8.91 / 8.95 |
| M PLA at 0 / 90 (70) | 0.30 / 0.25 | 25.9 / 15.2 N | 12.5 / 7.0 % | as 61 | |
| L PLA at 0 / 90 (71) | 0.30 / 0.20 | 29.3 / 15.6 N | 12.5 / 6.4 % | as 62 | |
| S at 90 / 45 / 0 (72) | 0.20 / 0.25 / 0.30 | 6.9 / 10.6 / 16.5 N | 6.2 / 9.2 / 14.2 % | 3.60 / 4.30 / 3.71 | |
| MF at 90 (73) | 0.25 | 13.4 N | 7.0 % | 4.00 | 7.00 |

For comparison, plate 12: M at 45 / 90 13.9 / 10.3 N, S at 90 6.1 N (too weak), MF at 90 14.9 N (broke), LF at 90 14.1 N (fine). The PLA numbers take PLA's stiffness (3500 MPa) and 60 MPa where the root starts to give in: a rough guess. At 60 and 75 the pin first touches the tooth 0.62 / 0.45 (M) and 0.69 / 0.48 (L) below the arm's upper edge (at 90: 0.38).

| Version | What | Bodies |
| --- | --- | --- |
| 68 (M) | 60, 75, -60 | 3 pairs |
| 69 (L) | 60, 75, -60 | 3 pairs |
| 70 (M) | PLA, as 61 | block and 3 pins |
| 71 (L) | PLA, as 62 | block and 3 pins |
| 72 (S) | experimental: `preload90` 0.2 | block and 3 pins |
| 73 (MF) | experimental: `preload90` 0.25 at 90 | pair, and 2 sockets alone |

**What to look at:**

- 68 and 69: medium like 61 and 62 at every angle, after 30 clicks or more? Does the pin turn, does it get weaker?
- 70 and 71 (PLA): does the first push at 0 crack an arm or a tooth? Weaker after many clicks than PETG (61, 62)? Arms that stay bent open?
- 72 (S): ±90 now medium? 0 and ±45 as 60?
- 73 (MF at 90): do all three survive the first push? Strong, or only medium now?

| Body | Result |
| --- | --- |
| 68 (M) at 60, 75, -60, PETG | **All work great** |
| 69 (L) at 60, 75, -60, PETG | **All work great** |
| Block 70 (M), PLA | Works, but **an arm broke at 0 and at -45**. +90 not tested: the print ended early |
| Block 71 (L), PLA | Works, but **an arm at 0 cracked after about 15 clicks**. +90 and +45 not tested: the print ended early |
| Block 72 (S, `preload90` 0.2), PETG | All work, but **+90 and +45 get weaker than the others** after a few tens of clicks |
| 73 (MF, `preload90` 0.25 at +90), PETG | **Works nicely, also after many clicks** |

**What we learned**

- **M and L medium are tested over the whole range** that prints without support: 0, ±45, 60, 75, -60, ±90 (61, 62, 68, 69). Between -60 and -90 the socket works too, but the part's own face around it needs support (`overhang` 30°).
- **PLA isn't supported in 1.0** (the user): the arms at 0 are strained about 12.5 % at the root on the first push, and PLA breaks there (70, 71), as feared. 1.0 is for PETG and materials about as stiff and tough. A PLA table needs a smaller bend (longer arms or less bite) and a print of its own.
- **S stays experimental:** 0.2 at ±90 isn't enough over many clicks, and +45 (0.25) gets weaker too. Plate 12's S at ±45 (0.225) was "slightly less" already. S's arms are the shortest: more preload there strains them more, so taller or longer arms are the next thing to try.
- **MF at +90 works with 0.25** (73): the first push no longer breaks it. Not tested: whether it still feels strong, and -90 with 0.25 (it worked with 0.3 on 64). MF stays experimental in 1.0; `preload90` 0.25 in its row waits for the user's yes.

## Plate 14: M at 90 again, held off its middle, 74–77 (exported Dec 23, 2026; results after it)

One file in `out/`: `test_plate_74-77` (PETG, 20 bodies, 74 × 107 mm, 18 cm³). Print as it lies, without supports, in 0.2 mm layers. Checked in the sliced plate (OrcaSlicer, 0.2 mm, the user's process with supports off, PETG HF: about 20 g, 1 h 50 min): in all 32 sockets the arm prints in the same ten layers, and its first layer is an overhang wall inside a path of 12 mm or more, no bridge line of its own. 77's printed face lies at 5.0 like the others'; only its tooth's layers are cut at other heights.

Why: in the first full print of the ReThink T420 case (release 1.0, PETG, 0.2 layers) three of seven M sockets at 90 failed at the first push (one arm crushed down, no click), and most of the E480's hooks in their crop. On plates 12 and 13 M at 90 worked. Two things were different there:

- **The pin is held.** A bar's other pin or its pocket keeps it from finding the socket's middle. The arm bends 0.60 (click 0.35, `preload90` 0.25) and the slot is 0.65 wide: a pin 0.1 off asks one arm for 0.70. The arm's free end is 1 mm past the tooth's middle and swings further than the tooth (0.8 to 0.9, estimated as a beam), so the wall may stop it even with the pin centred.
- **The height.** Every test plate's sockets start on a whole layer, the case's don't. All that failed lie a quarter layer off (their face at x.25 or x.75 layers: control board bar right, adapter board bar right, top panel, the hooks). Of the four that held, one does too (adapter board bar left), three are half a layer off (control board bar left, both of the battery bar). At x.25 the layers put the first touch about 0.20 below the arm's upper edge instead of 0.40 (estimated), and plates 3 to 8 failed with 0.06 and 0.19. At x.75 (the top panel) it stays 0.40, so this doesn't explain that one.

Kept simple (the user): only sockets and the normal pins. A strip has eight sockets, 9.0 apart, their arms bending along the strip. For every two sockets there's a plate with two pins, and the pins are further apart than the sockets: by 0.2 for "1" (each pin 0.1 off, outwards), by 0.4 for "2". The number on the plate is the offset in tenths of a millimetre. All pins are the released M.

| Version | Socket at 90 | `preload90` / slot | Pin plates |
| --- | --- | --- | --- |
| 74 | the table (1.0) | 0.25 / 0.65 | 0, 1, 1, 2 |
| 75 | only the slot wider | 0.25 / 0.85 | 0, 1, 1, 2 |
| 76 | as the ReThink case has it now (`SOCKET_UP`) | 0.20 / 0.85 | 0, 1, 1, 2 |
| 77 | the table, a quarter layer up (the strip 5.05 high, not 5.00) | 0.25 / 0.65 | 0, 0, 1, 1 |

Estimated, for the arm on the side the pin is off to (0 / 0.1 / 0.2 off): it bends 0.60 / 0.70 / 0.80 and takes 5.2 / 6.3 / 7.8 N with `preload90` 0.25; 0.55 / 0.65 / 0.75 and 4.6 / 5.7 / 7.0 N with 0.20. MF's arms at 90 broke at about 7.5 N (64). The head has only 0.05 of air in the opening, so a pin 0.1 off already rubs on the front wall, and "2" tests that wall as much as the arms.

**How to test:** the first push counts, so use every pair of sockets once with its own plate, at any place on its strip. Press the plate down straight and evenly, both pins at once: pressed in one after the other, the second is off by all of it (0.2 or 0.4). Don't touch the arms before.

**What to look at:**

- Per socket: did it click at the first push? If not, which arm: the outer one (the side its pin is off to) or the inner one, and was it crushed down or turned aside?
- 74 against 75 and 76, plates 1 and 2: does the wider slot save the arm?
- 77 against 74, plate 0: does the quarter layer fail with the pins in the middle?
- 75 against 76, the ones that work: which holds better, and still after 30 clicks? M got 0.25 because it was weaker at 90 with 0.20.
- Plate 2: if it fails in every strip, does the pin even get through the opening?

**How to read it:**

| Result | Then |
| --- | --- |
| 74 fails with 1 or 2, 75 and 76 hold | the slot: 75 or 76, whichever holds better. A new value in the table needs the user's yes |
| 77 fails with 0, 74 holds | the height: a socket's face on a whole layer (ReThink's bars and panels), or a tooth with more margin |
| 77 fails with 1, 74 with 1 holds | both together |
| All hold | not these values: the case's own print (cooling, supports), or bars pushed in tilted, one pin after the other |

| Body | Result |
| --- | --- |
| 74, plate 0 | Both work (first one pushed in, then both) |
| 74, plate 1 | Both at once: **one broke**, the other works |
| 74, plate 1 | One after the other: both work |
| 74, plate 2 | Both work (probably one was pushed in before: not a clean test) |
| 75, plate 0 | **Both destroyed** |
| 75, plate 1 | **Both destroyed** |
| 75, plate 1 | One works, **one destroyed** |
| 75, plate 2 | One works, **one destroyed** |
| 76, plate 0 | Both work |
| 76, plate 1 | Both work |
| 76, plate 1 | **One destroyed**, one works |
| 76, plate 2 | Both work, weakened |
| 77, plate 0 | Both work |
| 77, plate 0 | **One destroyed**, one works |
| 77, plate 1 | **Both destroyed** |
| 77, plate 1 | Both work, slightly weakened |

From 75 on both pins were pushed in at the same time.

**Corrected by plate 15:** the two comparisons below (slot, preload) didn't repeat. Read "All plates together" below instead.

Destroyed: 74 1 of 8, 75 6 of 8, 76 1 of 8, 77 3 of 8. By the pin's offset, all strips together: 3 of 10 at 0, 7 of 16 at 0.1, 1 of 6 at 0.2.

**What we learned**

- **It isn't the slot being too narrow. The wider slot is worse** (75 against 74: only the slot differs; by chance about 1 in 25). Probably the wall holds the arm: when the pin presses the tooth down, the arm tips and its lower edge swings out, against the wall if that is close.
- **The pin's offset doesn't matter much:** it fails on the middle too, and least at 0.2. So a held pin isn't the cause either.
- **Less preload helps** (76 against 75: only `preload90` differs, 1 of 8 against 6; also about 1 in 25). Plates 8 to 11 had 0.20 with the slot 0.60 as well: of the M's at 90 noted there one failed (34).
- **The quarter layer isn't settled:** 77 lost 3, 74 lost 1. That much is easily chance.
- **M at 90 in release 1.0 has too little margin:** on plates 12 and 13 there were only a few of them. 74 itself lost one of eight, and three of its pairs weren't clean first pushes (one pin at a time, or pushed in before). Pushed in one at a time seems easier.
- **Where it probably goes wrong** (estimated, not proven): in the first tenth of a millimetre. There the pin's round tip touches the tooth about 45° flat, so with friction it presses the arm down about twice as hard as aside, and the bridge still holds the arm's lower edge at the wall. If the bridge takes 3 N to let go (a guess), the tipping about doubles. A cone of about 30° from the axis presses down as much as aside, and the bridge then adds nothing to the worst moment.

## Plate 15: M at 90, the first push: a pointier pin, the post, 78–82 (exported Dec 23, 2026; results from Dec 24)

One file in `out/`: `test_plate_78-82` (PETG, 25 bodies, 74 × 134 mm, 23 cm³). Print as it lies, **without supports**, in 0.2 mm layers. Checked in the sliced plate (OrcaSlicer, the user's process with supports off, PETG HF: about 25 g, 2 h 15 min): every arm's first layer is part of a wall path of 10 mm or more. 82's posts print as one short line (0.4 long) in each of the three layers under the arm, all 16 of them.

Strips as on plate 14, all on whole layers, all pins on the socket's middle (the offset didn't matter): eight sockets each, a plate with two pins for every two. Two ideas, tried on 75's socket, because there 6 of 8 failed: what helps shows at once. And two sockets that could become the table's.

- **A pointier pin** (79, 81): a straight cone from the head down to radius 1.2 instead of the round edge (`cone=1.2`, only in `tools/test_bodies.py`). It only takes material off the tip, so it fits every socket already printed, and the released pins still fit too. Same length, same head and groove: the hold doesn't change.
- **The post** (82): under the arm's inner edge, instead of the bridge to the wall (`post=0.4`, the user's idea from plate 12; 67 worked at 90). Nothing holds the arm's lower edge at the wall, and the post stands under the side that's pressed down.

| Version | Socket: `preload90` / slot | Pin | Question |
| --- | --- | --- | --- |
| 78 | 0.20 / 0.60, as on plates 8 to 11 | released | is less preload alone enough? |
| 79 | 0.20 / 0.60 | pointier | the best guess for a new table |
| 80 | 0.25 / 0.85, as 75 | released | the reference: does it fail as often again? |
| 81 | 0.25 / 0.85 | pointier | does the pin alone save the worst socket? |
| 82 | 0.25 / 0.85, post 0.4 | released | does the post alone save it? |

**How to test:** the same for every pair, or the strips can't be compared: a fresh pin plate, **both pins at once**, straight down, never one before. Then pull it out and push it in about 30 times, only the ones that worked.

**What to look at:**

- How many of eight fail in each strip, and how: crushed down, or turned aside?
- 80 must fail often again (4 or more). If it doesn't, this print came out better, and 81 and 82 say little.
- 81 and 82 against 80: 0 or 1 failed is a clear yes, 4 or more a no.
- 78 against 79: which has none? After 30 clicks: does the pin turn, is it weak? (0.20 got weaker on plate 11.)
- 82: does it scratch over the post's rest?

| Strip | Destroyed | Notes |
| --- | --- | --- |
| 78 (0.20 / 0.60) | **5 of 8** | |
| 79 (0.20 / 0.60, pointier pin) | **5 of 8** | the other three barely work |
| 80 (as 75) | 2 of 8 | 75 itself: 6 of 8 |
| 81 (as 75, pointier pin) | **7 of 8** | |
| 82 (as 75, post 0.4) | 1 of 8 | |

**What we learned**

- **Slot and preload don't decide it; plate 14's two conclusions were chance.** 75 and 80 are the same part and lost 6 and 2 of 8. Released pin and bridge, both plates together: 18 of 48 destroyed. By slot: 9 of 24 at 0.85 (75, 76, 80), 9 of 24 at the table's (74, 77, 78). By preload: 6 of 16 with 0.20, 12 of 32 with 0.25. The same rate each time, 3 in 8.
- **Eight sockets a strip are too few** for differences like these, and a whole strip can come out good or bad: the six strips spread a bit more than one common rate would (about 1 in 20 by chance). What's compared must sit on the same strip.
- **The pointier pin is no help, probably worse:** 12 of 16 against 7 of 16 with the released pin on the same sockets (1 in 7 by chance; against all 48, 1 in 50). Dropped. The idea behind it (the round tip presses down at the start) predicted the opposite.
- **The post is the only idea still standing, and not proven:** 1 of 8 here, and 66 and 67 worked at 90 on plate 12: 1 of 10 against 18 of 48 (about 1 in 7 by chance). Its reference 80 failed only twice, so this plate alone says nothing about it.
- **Why did M at 90 work before?** Not because of single pins, as first written here: the slicer changed. See the next section.

## All plates together: sockets at 90 (Dec 24, 2026)

**Corrected by plate 17 (Dec 28):** the slicer isn't the cause. The good plates were pushed with loose single pins held by hand, the bad ones with pins that can't turn or tilt. Read plate 17's "What we learned".

Every socket pushed at 90 in PETG, plates 3 to 15 and the ReThink prints, against what could explain it. "Destroyed" = at the first push.

| Group | Destroyed |
| --- | --- |
| Plates 3 to 5, the pin first touches the tooth 0.19 or less below the arm's upper edge | nearly all (only K worked) |
| Plates 4 to 8, first touch 0.26 to 0.60, the old hard first push (20 N) | 6 of 22 |
| Plates 8 to 13, the gentler first push (S, M, L medium, bridge) | **1 of 35** |
| ReThink's control board crop, Dec 15 (the CB bar's two pins, the top panel) | **0 of 3** |
| ReThink's T420 case, Dec 22 (two of its three failures are the joints of that crop) | **3 of 7** |
| ReThink's E480 hooks, Dec 23, one pin each | "most" |
| Plates 14 and 15, released pin and bridge | **18 of 48** |

At 0, ±45 and -90 no PETG socket has been destroyed since plate 8.

**What changed between the good and the bad prints is the slicer.** Read from the saved projects: plates 1 to 13 and the Dec 15 crop were sliced with the usual slicer, the T420 case, the hooks and plates 14 and 15 with the wave-overhangs fork (2.4.0-dev). 1 of 38 against 21 of 55 (by chance less than 1 in 10 000; only M: 1 of 19 against 21 of 55, 1 in 130). The fork's preset for Bambu PETG Basic on the H2D is older: **overhang fan 90 %, the usual slicer's 50 %** (Bambu changed it later). Its process also has "slow down for curled perimeters" on.

The same socket (strip 74) sliced with both: the same paths, widths and layer times. The fan in the arm's layers (average over the outer walls, strip 5.0 high, the arm from 2.2 to 4.2):

| Layer | Usual slicer | Fork, as printed | Fork with fan 50 and curled off |
| --- | --- | --- | --- |
| 2.4 (the bridge) | 50 % | 90 % | 50 % |
| 2.8 | 21 % | 40 % | 21 % |
| 3.0 | 29 % | 46 % | 29 % |
| 3.2 | 29 % | 64 % | 29 % |
| 3.4 | 29 % | 72 % | 29 % |
| 3.6 | 20 % | 66 % | 20 % |
| 3.8 | 20 % | 43 % | 20 % |
| 4.0, 4.2 | 20 % | 21 % | 20 % |

Both settings count: with only "slow down for curled perimeters" off, layers 3.0 to 3.4 still get 40 % and the bridge 90 %. With it on, the slicer takes more of the wall for an overhang and gives it the overhang fan. Waves on or off: the arms' paths, speeds and fan stay the same (only the plates' lowest five layers change). Speeds in the arm are alike in both slicers: the bridge 10 mm/s, the walls 130 to 200.

**Why it would hit 90 alone** (fits, not proven): more fan, less bond between PETG's layers. The layers with the most extra fan are those where the tooth grows out of the arm. At 90 the pin pushes across the layers there; at 0 it pushes along them, and the hooks at 0 from the same fork work.

**The other explanations, checked against all of it:**

| Explanation | Fits? |
| --- | --- |
| Where the pin first touches the tooth | yes, plates 3 to 7; solved since plate 8 |
| How hard the first push is | yes, plates 7 and 8 (6 of 22 against 1 of 35); solved |
| Slot, `preload90`, the pin's offset | no: the same 3 in 8 whatever the value |
| Pointier pin | no |
| Two pins at once | no: the crop's bar went in with two, the E480's hooks failed with one |
| A quarter layer off | open, not needed: 74 to 76 and 78 to 80 are on whole layers and fail too |
| The post | open, not needed if the fan is it |
| The slicer's fan | yes, everything since Dec 15; **no since plate 16** (Dec 27): 5 of 10 destroyed with the fan at 50 % |

**What isn't known:** nothing was printed with only the fan changed. The filament is unlikely: the same spool, kept at 5 to 10 % humidity in the AMS 2 Pro (the user, Dec 24). Left: something else in the printer since Dec 15 (the nozzle's wear, the fork's older start G-code). And it's the settings as saved in the projects.

## Plate 16: is it the fan? 83–87 and the two-ended tool (exported Dec 24, 2026; plate 1's results from Dec 27)

**Open `out/test_plate_83-87_orca.3mf` in the wave fork:** a project with two plates, the settings already in it. (`test_plate_83-87.3mf` and `.step` are the bare bodies.) PETG, 0.2 mm layers, no supports.

| Plate | On it | Settings | Sliced |
| --- | --- | --- | --- |
| 1 | strips 83 and 84 with their pins, the tool | the user's new ones: overhang fan 50 %, "slow down for curled perimeters" off | 55 min, 12 g |
| 2 | strips 85, 86, 87, marked BAD, with their pins | as plates 14 and 15 were printed: 90 %, on | 1 h 15 min, 15 g |

| Strip | Socket at 90: `preload90` / slot | How to test |
| --- | --- | --- |
| 83, 85 BAD | 0.25 / 0.85, as 75 and 80 | a fresh pin plate, both pins at once |
| 84, 86 BAD | 0.20 / 0.60, as 78 | the same |
| 87 BAD | as 85 | the tool first: end 1 in and out, end 2 in and out, in all eight. Then the pin plates, both pins at once |

75 and 78 lost the most on plates 14 and 15 (11 of 16). Good and bad are the same bodies, so only the slicer's settings differ. Fan in the arm's layers from 2.8 to 3.8, as sliced: 20 to 32 % on plate 1, 29 to 73 % on plate 2. The same nozzle for both.

**Two plates, not one with two filaments:** after a filament change the fork gives the new filament the *old* one's fan speed until its next overhang. On one plate the 90 % reached parts of the good strip 84, some pins and the tool. And its automatic choice put the two filaments on different nozzles.

**The tool** (the user's idea: like a set of taps). `SnapTestTool` in `tools/test_bodies.py`, 61 x 14 x 4.6, printed lying. End 1 is a slim wedge without a head: it bends the arms 0.30, half of the 0.60 of the first click, and rises only 18° from the axis (the pin's round tip touches the tooth at about 45°), so it should press the arms down much less. It frees them from their bridges and comes out by itself. End 2 is the released pin. Both go in up to the shoulder. **Hold it with its wide side along the strip** (the way the arms bend): the flat side it was printed on must not face an arm.

**How to read it:**

| Result | Then |
| --- | --- |
| 83 and 84: 0 or 1 of 16 destroyed; 85 and 86: 4 or more of 16 | it was the slicer's settings. 1.0 stays; a line in the README: overhang fan at most 50 % for PETG |
| All four strips good | this print doesn't show it: something else changed since plates 14 and 15 |
| 83 and 84: 4 or more | not the settings. The printer (nozzle, start G-code), then the post |
| 87: 0 or 1 of 8, while 85 and 86 fail | the tool saves even bad prints: useful for the case's sockets, and an idea for 2.0 |

Also note at which end of the tool an arm fails, if one does.

**Results (Dec 27, 2026), plate 1 only.** Printed on the E480 case's plate from the wave fork; its saved project has the good settings (overhang fan 50 %, "slow down for curled perimeters" off). Strips 85 to 87 (BAD) are not printed.

| Strip | Pushed straight in: destroyed | Tool first (end 1, end 2): destroyed | Notes |
| --- | --- | --- | --- |
| 83 (0.25 / 0.85) | **5 of 6** | 0 of 2 | |
| 84 (0.20 / 0.60) | 0 of 4 | 0 of 4 | pushed: weaker than the rest; with the tool: a nice strength |
| Together | **5 of 10** | **0 of 6** | |

**What we learned**

- **It isn't the fan, or not the fan alone.** 5 of 10 destroyed with the good settings, as many as with the bad ones (18 of 48), far from the usual slicer's 1 of 38. No line about the fan in the README.
- **Still open:** what else differs between the fork and the usual slicer, or what changed in the printer since Dec 15 (the nozzle's wear, start G-code).
- **The tool looks good, not proven:** 0 of 6 against 5 of 10 (about 1 in 11 by chance). 84's sockets also hold better opened with the tool than pushed straight in.
- **83 against 84 says little:** about 1 in 20 by chance, and 84's socket lost 5 of 8 on plate 15 (78). Every print with these two sockets together: 13 of 22 (75, 80, 83) against 5 of 12 (78, 84), which is easily chance.
- **The release's own socket (0.25 / 0.65) wasn't on this plate.**

## Plate 17: is it the overhang walls' flow? 88–91 (exported Dec 27, 2026; results from Dec 28)

**Found by comparing every setting of the saved projects:** the user's 0.2 mm process presets have `overhang_flow_ratio` 1.1 (with `set_other_flow_ratios` on), the preset of the good plates 1.0. Every project with destroyed sockets has 1.1, also the one with plate 16's strips (fan 50 %). In the G-code (strip 83, the fork, 1.1 against 1.0) one layer of the arm changes: its first one, at 2.4, whose walls are also the bridges to the wall. 0.0821 mm³ per mm instead of 0.0746: exactly 10 % more.

**Why it could break arms at 90** (fits, not proven): thicker bridges hold the arm's lower edge harder at the first push. It would explain why the tool helps (it breaks them gently) and why the post did better (82: 1 of 8, no bridge). Against it, weakly: ReThink's crop of Dec 15 lost 0 of 3, and its project (`T420_test.3mf`, saved Dec 17) has 1.1.

`out/plate_2026-12-27_orca.3mf`: a project for the **usual OrcaSlicer** (2.5.2), with the settings of plates 12 and 13. 3 h 33 min, 53 g, PETG only. Also on it: Kumicase's keys, pegs and hook, four of ReThink's folding legs, two molds. (`test_plate_88-91.3mf` and `.step`: the bare strips, without settings.)

| Strip | Socket at 90: `preload90` / slot | Overhang walls' flow |
| --- | --- | --- |
| 88 | 0.25 / 0.85, as 83 | 1.0 |
| 89 BAD | the same | 1.1 |
| 90 | the release's, 0.25 / 0.65 | 1.0 |
| 91 BAD | the same | 1.1 |

**How to test:** a fresh pin plate for every pair, both pins at once, straight down, **no tool**.

| Result | Then |
| --- | --- |
| 88 and 90: 0 or 1 of 16 destroyed; 89 and 91: 4 or more | it's the flow. Overhang flow 1.0 in the presets, a line in the README |
| All good | not the flow alone: something else in the fork |
| All bad | the printer changed since Dec 15 (nozzle, start G-code) |

**The setting must be on the object:** given to a part inside it, or in the project without the slicer's own list of changed settings, OrcaSlicer 2.5.2 ignores it without a word. Checked in the G-code of this plate.

**Results (the user, Dec 28, 2026).** Both pins at once, straight down, no tool. "Weak" = it works, but one arm stayed bent.

| Strip | Slot | Overhang flow | Work | Weak | Destroyed |
| --- | --- | --- | --- | --- | --- |
| 88 | 0.85 | 1.0 | 5 | 3 (very weak) | 0 |
| 89 BAD | 0.85 | 1.1 | 4 | 2 | 2 |
| 90 (the release) | 0.65 | 1.0 | 2 | 2 | **4** |
| 91 BAD (the release) | 0.65 | 1.1 | 2 | 2 | **4** |

**What we learned**

- **It isn't the flow:** 4 of 16 destroyed with 1.0, 6 of 16 with 1.1; damaged (weak or destroyed) 9 against 10.
- **It isn't the slicer either.** Usual OrcaSlicer, the settings of plates 12 and 13, and the release's socket still lost 4 of 8.
- **The release was never tested for this (the user, Dec 28).** On plates 8 to 13 every pin was a loose single one, pushed in by hand: it could turn and tilt during the first push. Pins on a plate, a bar or a hook can't. That also explains the tool (a single pin held by hand), plate 14's pairs that went in one pin at a time, and the hooks that failed with one pin. Against it, weakly: ReThink's crop of Dec 15, 0 of 3, two of them on one bar.
- **Pushed straight in, both pins at once, released pin and bridge, plates 14 to 17: 33 of 90 destroyed.** That's the number to beat.
- **The slot isn't settled:** 0.65 lost 8 of 16, 0.85 2 of 16 (about 1 in 20 by chance), but on plate 14 it was the other way round.
- **Count the weak ones too.** 19 of 32 were damaged. With 12 of 16 damaged for the release's socket, a strip of eight without any damage is a clear result.

**Why a straight push breaks it: the bridge** (calculated Dec 28, one arm in 3D, linear, not proven by a print). The bridge holds the arm's lower edge at the wall, and the pin pushes on the tooth's inner side. Pushed down, the arm turns around that edge, and the tooth moves down and *towards* the pin. Pushed aside, it moves away. The pin first touches the tooth at about 45°, so friction decides which one wins:

| The arm's end | Jams above a friction of |
| --- | --- |
| The bridge, as released | **0.20** |
| Post 0.4 (82) | 0.33 |
| The bridge 1.5 long instead of 0.5 | 0.45 |
| The bridge 2.5 long | 0.64 |
| Bridge already broken | 0.93 |

PETG on PETG is probably around 0.3 to 0.5 (a guess). So the released socket jams until something gives: the bridge (it works) or the arm ("smashed down"). A pin that turns has its friction around its axis, not along it, so it hardly jams; a tilted one meets one arm less steeply. Once the bridge is broken a straight push is fine, and that is what the tool's end 1 does.

- It fits 0, ±45 and -90, which don't fail: at 90 the pin pushes the arm down, straight across its bridge; at -90 it pushes it up.
- **It doesn't fit the pointier pin** (79, 81: 12 of 16): calculated a little better than the round tip, printed not better.
- **The weak ones** may be a second problem: even with the bridge gone, the arm is strained about 6.5 % at the root, more than PETG springs back from. Arms 4.5 to 5.5 long instead of 3.2 would halve that, at 90 without any depth.

## Plate 18: is it the bridge? 92–96, two pins straight in (exported Dec 28, 2026; results from Dec 29)

**Open `out/test_plate_92-96_orca.3mf` in the usual OrcaSlicer** (2.5.2): plate 17's settings, overhang flow 1.0, PETG, 0.2 layers, no supports. 2 h 16 min, 27 g. (`test_plate_92-96.3mf` and `.step`: the bare bodies.) Five strips of eight, everything the release's except the arm's end:

| Strip | The arm's end | Jams above a friction of (calculated) | Socket's length |
| --- | --- | --- | --- |
| 92 | the release's bridge, 0.5 long | 0.20 | 5.4 |
| 93 | the same, **opened with the tool's end 1 first** | 0.93 once the bridge is broken | 5.4 |
| 94 | the bridge 2.5 long (`bridge_l=2.5`) | 0.64 | 6.7, only beyond the arm's end |
| 95 | no bridge: a stand in the slot's corner under the arm's end, one layer of air between (`stand=0.2`) | 0.93, if the arm comes off easily | 5.4 |
| 96 | 82's post again, under the arm's inner line (`post=0.4`; 1 of 8 on plate 15) | 0.33 | 5.4 |

Width and depth are the same for all (7.0 and 3.8). `bridge_l` and `stand` are new, 0 in the table: the release's geometry is unchanged (the frozen test).

**Checked in the sliced plate:** 94's bridges are part of one wall path over the whole span. 95's first arm layer (2.4) goes out from the root, turns around over the stand and comes back; the layer at 2.2 is empty there. 96's post is one short line in each layer, as on 82.

**A long bridge at other angles** (the user asked): the front wall ends it. M, opening up: 2.5 fits from 90 to 60, at 45 it gets 1.4 to 1.6 (now 0.5), at 30 0.8, at 0 0.4 as now. The jam comes from pushing the arm down onto its bridge, which is worst at 90 and gone at 0. Whether 45 needs it is open: no 45 has failed, but only loose single pins were tried there too.

**How to test:** a fresh pin plate for every pair, both pins at once, straight down, not turned. 93: first the tool's **end 1 only**, straight in and out of all eight without turning it (its wide side along the strip), then the pin plates. The tool is plate 16's.

**What to look at:**

- Before pushing: 95's arms from above. Do they hang down at the end, or lie on the stand?
- Per socket: works, weak (an arm stayed bent), or destroyed. Count weak and destroyed together as damaged.
- Destroyed ones: is the arm's end still held by its bridge, stand or post?
- The good ones after about 30 clicks: how strong?

| Result | Then |
| --- | --- |
| 92: 4 or more damaged, 93: 0 or 1 | it's the bridge. 94, 95, 96: the one with the least damage goes on |
| 93 as bad as 92 | not the bridge: the calculation is wrong, and the pin's freedom matters in another way |
| 92: 0 or 1 damaged | this print came out better: the others say little |
| 93 to 96: no arm destroyed, but several weak | the bridge is solved; next are longer arms (`arm_l90`) against arms that stay bent |

**Results (the user, Dec 29, 2026).** Two pins at once, straight down.

| Strip | Work | Weak | Destroyed |
| --- | --- | --- | --- |
| 92, the release's | 4 | not reported | **4** |
| 93, the same: **the tool was forgotten**, so a second reference | 6 | not reported | **2** |
| 94, the bridge 2.5 long | 5 | not reported | **3** |
| 95, the stand, no bridge | 7 | 1 | 0 |
| 96, post 0.4, no bridge | 8 | 0 | 0 |

**What we learned**

- **An arm that isn't tied to the wall survives:** 0 of 16 destroyed without the bridge (95, 96), 9 of 24 with it (92 to 94). About 1 in 200 by chance. The release's socket alone (92, 93): 6 of 16, about 1 in 110.
- **The post wins:** 96 has no damage at all. With 82 (plate 15) the post lost 1 of 16 pushed straight in, the release's socket 39 of 106 on plates 14 to 18 (about 1 in 90 by chance).
- **How good the post really is, isn't settled:** after 1 of 16, a true rate of up to about 1 in 4 is still possible. It needs more sockets at 90.
- **A longer bridge isn't enough** (94). The calculation ranked it (0.64) well above the post (0.33), and the print says the opposite. So the bridge is the cause, but the friction limits in the table above don't predict which fix is better: don't choose by them.
- **Still open:** whether the tool's end 1 alone would have saved the release's socket (93 wasn't tested), and how strong 96 is after about 30 clicks.
- **Geometry checked** (Dec 29, `tests/checks.py`): `post=0.4` passes for M and L at 90, 75, 60, 45, 30, 0, -30, -45, -60 and -90. The cutout's bounding box and the pin are the same as the release's. Printed so far: only M, at 90 (67, 82, 96) and 0 (67).

## Plate 19: the release check for 1.1.0, M with the post at every angle (97), L as released at 90 (99) (exported and printed Dec 29, 2026)

**Open `out/test_plate_97-99_orca.3mf` in the usual OrcaSlicer** (2.5.2): exactly plate 18's settings, PETG, 0.2 layers, no supports. 2 h 42 min, 36 g. (`test_plate_97-99.3mf` and `.step`: the bare bodies.) **Printed from `out/test_plate_97-99_left.3mf`** (started Dec 29): the same, sliced for the left nozzle, black PETG Basic.

**Not `test_plate_97-98`:** the first version, with L at every angle too (98, never printed). Its 4 h 47 min were too long, and L isn't changed unless it's broken (the user, Dec 29).

| Strips | The arm's end | Sockets each |
| --- | --- | --- |
| "97 90", "97 60", "97 45" (M) | `post=0.4` | 8 |
| "97 0", "97-45", "97-90" (M) | `post=0.4` | 4 |
| "99" (L, 90) | the bridge, as released | 8 |

22 pin plates, two pins each: the 18 marked 97 fit every M strip, either way round, the 4 marked 99 are L's.

**How to test:** a fresh pin plate for every pair, both pins at once, straight in, not turned, no tool.

- 90, 45, 0, -45, -90: lay the strip on its back, the side parallel to its openings (at 45 and -45 the long slope). The openings then face up: push straight down.
- 60: its back would hang over too flat to print. Leave it standing as printed, hold it from behind, and push along the pins, 30° off straight down.

**What to look at:** per socket works, weak (an arm stayed bent) or destroyed. Then about 30 clicks with one pair of each strip: how strong, does it scratch over the post's rest?

**It passes** with none destroyed and at most one weak per strip.

| Result | Then |
| --- | --- |
| 97 passes | M gets the post in 1.1.0 |
| 97 fails at some angles | the post where it passed, the bridge elsewhere |
| 99 passes | L stays as released. If it failed as often as M with the bridge (3 in 8), none of eight would be luck, about 1 in 40 |
| 99 fails | L has M's problem: a plate with L and the post |

**Where the post really is a post** (found Dec 29 in the geometry and the sliced plate): only where the arm's free end is clear of the front wall. Air between the end of the arm's first layer and the nearest wall, with `post=0.4`:

| beta | 90 to 30 | 15 | 0 | -15 to -45 | -60 | -75 | -90 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M | 0.50 | 0.40 | 0.16 | 0 | 0.02 | 0.32 | 0.50 |
| L | 0.50 | 0.26 | 0 | 0 | 0 | 0.27 | 0.50 |

From 0 to -60 the slanted or near front wall runs up under the arm's end: its first layer stays joined to the wall, as with the bridge, and little or nothing is left of the post (L at -45: one layer, 0.008 mm³, which the slicer leaves out). So the strips at 0 and -45 mostly test the *bridge* with a straight push. That's no fault of the plate, but a pass there says little about the post.

**Checked in the sliced plate:** at 90, 60, 45, 0 and -90 every post prints in all three layers, under all arms; at -45 in the two it has. Every arm's first layer passes over its post as part of a longer path (6.5 mm or more), and all of 99's bridges are part of one (27 mm or more).

**New in `tools/test_bodies.py`:** `SnapTestStrip(beta=...)` and `SnapTestPins(reach=...)`.

**Results (the user, Dec 29, 2026).**

| Strip | Sockets | Work | Weak | Destroyed |
| --- | --- | --- | --- | --- |
| 97 90 | 8 | 8 | 0 | 0 |
| 97 60 | 8 | 6 | 2, slightly: a quieter click, one arm bent, they still hold | 0 |
| 97 45 | 8 | 8 | 0 | 0 |
| 97 0 | 4 | 4 | 0 | 0 |
| 97-45 | 4 | 4 | 0 | 0 |
| 97-90 | 4 | 4 | 0 | 0 |
| 99 (L, 90) | 8 | 8 | 0 | 0 |

**What we learned**

- **The post holds at 90:** with 96, 0 of 16 destroyed or weak with this socket, where the release's lost 6 of 16 on plate 18. With 82 (plate 15, a wider slot) 1 of 24 in all.
- **60 is the weakest angle now:** 2 of 8 slightly weak, one more than the bar set above. None is destroyed, so M gets the post at every angle (1.1.0, the user). Whether the bridge would do better at 60 isn't known: it was only tried there with loose single pins.
- **L stays as released:** 0 of 8. If its bridge failed as often as M's (3 in 8), that would be luck about 1 time in 40.
- **Still open:** how strong 97 is after about 30 clicks (not reported).
- **Checked for the release** (Dec 29): the try plate's M block sliced with this plate's settings: at 90, 45, 0 and -90 every post prints in all three layers, at -45 in the two it has, and every arm's first layer passes over its post as part of a path of 10 mm or more. The try plate takes about 45 min.

## Old Fusion 360 version

Most of the old prototypes have fused arms too (0.2 mm of air above and below), in a few one or both arms move.

What went wrong with it in use: teeth shear off (probably when the arms are too stiff), arms stay bent or get stuck open, and after many uses a gap of 0.5–1 mm along the pin.

**Size, old and new** (Dec 8, 2026, the table of plate 7). The room the socket takes in your part: the negative's bounding box, x (the way the arms bend) × y × depth along the pin, in mm. A block around it adds the same walls to both. The old "vertical" was one socket for 90 and -90.

| | Old Fusion | New | Box volume |
| --- | --- | --- | --- |
| S at 0 | 5.80 × 4.40 × 3.73 | 5.90 × 3.63 × 3.71 | -17 % |
| S at 90 / -90 | – | 5.90 × 4.09 × 3.30 / 3.40 | |
| M at 0 | 6.80 × 6.01 × 4.20 | 6.90 × 4.73 × 4.16 | -21 % |
| M at 90 / -90 | 6.60 × 6.19 × 4.40 | 6.90 × 4.70 × 3.50 / 3.80 | -37 % / -31 % |
| L at 0 | 8.80 × 8.16 × 4.20 | 8.90 × 6.88 × 4.16 | -16 % |
| L at 90 / -90 | 8.80 × 7.69 × 4.40 | 8.90 × 6.39 × 3.80 / 4.20 | -27 % / -20 % |
| New only, 45 / -45 | | S 5.90 × 4.51 × 4.07 / 4.25, M 6.90 × 5.4 × 4.56 / 4.85, L 8.90 × 6.5–6.9 × 4.70 / 5.00 | |

The new one is 0.1 wider, 0.8–1.5 lower, and as deep or less. Pins: old 3.5 / 4.0 / 4.0 long (S / M / L), new 3.0 / 3.2 / 3.3.
