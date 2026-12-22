# Belt-lift CAD model

Parametric CadQuery model of the belt-lift masking design, hidden behind a black velvet surround from the research doc (rev 27, corrected Dec 21, 2026): fabric roller mask, hem bar in a sewn pocket, and at each corner a GT2 belt running inside a 2020 V-slot track, driven by a NEMA 17 on a 20T pulley with no gearbox. No balance spring on the belt side; soft stops at both ends of every track.

![with the velvet surround](out/full_covered.png)

With the surround off:

![corner at park](out/corner_park.png)

| | |
|---|---|
| ![corner masked to 2.39](out/corner_scope.png) | ![whole screen](out/full_system.png) |

## What is in here

| Path | What |
|---|---|
| `params.py` | Every dimension and the engineering checks. Change things here |
| `parts.py` | The printed parts and simple stand-ins for bought parts |
| `build.py` | Writes all outputs and fails if parts collide, or if a screw, nut, axle or driver can't get to its place |
| `render.py`, `tools/` | Preview scenes (GLB) and the PNGs above |
| `viewer/` | Interactive 3D viewer page ([live copy](https://claude.ai/artifact/2qqYWkmpyqqwSdhTxkLf4n)). `python render.py --viewer` writes its model files |
| `out/stl/`, `out/3mf/` | Printable parts, already laid flat in print orientation |
| `out/step/` | Each printed part as STEP (opens in Fusion 360) |
| `out/belt_lift_assembly.step` | Both units, all four corners, frame and screen for reference |
| `out/design_check.md` | Generated check sheet |
| `out/parts_list.md` | Generated printed parts list with sizes |
| `BOM.md` | Bought parts with sellers |

Rebuild after any change: `pip install cadquery==2.8.0`, then `python build.py`.

## Layout in one paragraph

Each track has two printed wall brackets. The **corner block** at the outer end (below the image for the bottom unit) holds the toothed idler, the bottom 12 mm of a 400 mm 2020 V-slot track, the 608 bearing for the roller end, the spring spool, the park soft stop and the hall home sensor. The **motor block** at the inner end, beside the image and hidden by the side boards, holds the motor (shaft pointing at the audience, fitted from behind through a window), the top 30 mm of the track and the far soft stop. The **roller sits behind the parked hem bar**, partly behind the screen face, and the mask fabric runs up behind the bar (6 mm off the screen face) into the bar pocket. That stacking, plus a 1 x 1.5 in hem bar with the carriage riding 6.5 mm high on it, keeps the mechanism within 84 mm of the image edge. The **carriage** wraps the inboard, front and back faces of the track. It rides on four printed **slide shoes**, keys that run under the lips of the front and back slots, and grips both belt ends inside the inboard slot. The two front shoes screw tight to the front arm. The two back shoes hang on M3 screws with a small spring under each head, which pulls them against the slot lips, keeps the carriage snug and takes up wear by itself. (Set `guide = "wheels"` in `params.py` for the earlier Mini V wheel carriage; the surround then has to sit 10 mm deeper.) The **bar shoe** plugs into the hem bar end and bolts to the carriage with two screws just above the bar, where a hex key reaches them. The belt runs inside the two side slots (3.6 mm in, matching the 20T pitch diameter). The top unit is the bottom unit turned 180 deg, so the same parts serve all four corners (left and right hand versions).

## Stealth

- A black velvet surround (MDF boards and printed brackets, see `BOM.md`) covers the roller, motors, corner tracks and the parked bar. At 16:9 the bar sits 2 mm below the box edge, so nothing of the mechanism shows. When masking, only the mask fabric and its velvet-covered bar come out.
- The surround's inner edges stay 5 mm outside the image so the projector can't shadow the image (that holds while the lens sits no more than about 4.5 deg above the top image edge, for example 35 cm above it at a 4.5 m throw; raise `cover_edge_gap` if yours is steeper).
- Everything that can be seen past the trim edges at an angle is black: black anodized V-slot, black PETG parts and shoes, GT2 belt hidden inside the slots, and the bar ends flocked.
- The model is set up for Tyler's current screen: 113.8 in, fabric wrapped around a 1x3 frame laid flat, so there is no border and the image runs to the frame edge. The velvet boards start 5 mm outside the image and form the whole visible border: 87 mm top and bottom (1x6 ripped to 82 mm) and 115 mm at the sides (1x6 ripped to 110 mm). If you add a velvet border to the screen later, set `frame_border`.
- The mask fabric runs 6 mm in front of the screen face. The bottom bar is less stiff than the roller, so the fabric can go about 0.3 mm slack at mid width and bow up to 4.8 mm toward the screen (EST). Check on the first build that it doesn't brush the screen; raise `bar_back_gap` if it does.
- Side view: fit the optional hardboard returns if any seat looks at the screen from far off to the side.

## Key numbers (113.8 in, from `out/design_check.md`)

- Travel needed 192.2 mm (181.7 plus 3.5 mm overlap and a 7 mm park gap that tucks the bar under the box edge); available 293 mm on a 400 mm track, so this track covers screens to about 173 in. Tyler's planned 135 in screen needs 226 mm, so the same tracks, motors, belts, printed parts and springs carry over; only the width parts (hem bar, roller tube, mask fabric, velvet boards) get recut, and the screen has to sit 2 mm further back, because the fabric bows more (7.1 mm). Plane the rib down from 38 to 36 mm, set `diag_in = 135`, `bar_back_gap = 10` and `screen_standoff = 36.1`, and rebuild. That combination passes every check with exactly the same printed parts. For the 300 mm standard unit use 440 mm of extrusion and set `track_len`.
- Torque margin per bottom corner: 1.68x at 60% current, 1.96x at 70% (friction taken as 4.5 N per corner, EST). At 135 in it is about 1.56x and 1.8x, so run 70% there. Top corner 2.4x at 40%.
- Hem bar: 1 x 1.5 x 0.062 in 6063 tube, the same top and bottom, no ballast. Bottom bar sag at mid span (ends free to pivot, fabric pull spread evenly, worst case) 1.8 mm now and 3.4 mm at 135 in, inside the 3.5 mm image overlap.
- Fabric tension: top 20.6 N, bottom 6.8 N, from the same springs wound two different ways. See "Roller springs" below.
- Mechanism: 84 mm below the image edge at the corners, 110 mm outside it at the sides, about 34 mm in front of the screen face (carriage arms, bar front 33 mm). The surround around it: 87 mm top and bottom, 115 mm at the sides, 55.5 mm deep from the screen face.
- Wall depth: the roller needs its mounting face at least 52 mm behind the screen face (the motors need 42). A 1x3 laid flat gives only 19 mm, so the model spaces the frame 38 mm forward on a 1x2 on edge (57 mm total; `screen_standoff`).
- Hem bar 2639 mm, roller tube 2559 mm, belt 876 mm per corner.

## Roller springs: the winding direction sets the pull

A constant-force spring's catalog load is for pulling the strip out straight. Wound onto a drum it pulls differently, because the strip ends up bent to the drum instead of flat:

- **Same way as its own coil** (strip leaves the spool on the same side it meets the drum): load x (1 - Rcoil/Rdrum)^2. Light.
- **Backward, an S path** (strip crosses over between spool and drum): load x (1 + Rcoil/Rdrum)^2. Strong.

This is the strain energy of a bent strip. The same formula gives McMaster's listed straight-pull loads to within about 10%. The handoff formula (load x drum / roll) leaves the factor out. With the springs it picked, the top would have pulled either 12 N, so the top bar falls on a power cut, or 50 N, which nearly stalls the top motors at 40% current. The bottom would have pulled 1.8 N, under the 3 N minimum, or 6.5 N.

The model now uses the same part everywhere: two 1845N4 springs on a 47 mm drum at every roller end.

| Roller | Path from spool to drum | Fabric tension | Quick test: luggage scale on the middle of the bar, belts off |
|---|---|---|---|
| Bottom | straight across, same way as the coil | 6.8 N | the fabric pulls about 0.7 kg |
| Top | crossed (S), backward | 20.6 N | the fabric pulls about 2.1 kg |

If the two readings are swapped, take the coils off the spool and turn them over. The top springs bend harder than their rating assumes, so expect fewer than the listed 13,000 cycles (EST a few thousand). They come out without unscrewing a corner block.

## Flip-up carrier (Tyler's screen swings up for access)

The screen, both masking units and the velvet surround all mount on one light wooden **carrier** that hangs on top hinges, so the whole system flips up together and nothing has to be realigned afterward.

- **Carrier:** a perimeter frame only, no cross members. 1x6 rails and 1x6 stiles (19 x 140 mm), laid flat. The carrier's front face is the "wall" in the rest of the model: the corner blocks, motor blocks, box brackets and trim standoffs screw into it.
- **Rib:** a 1x2 on edge, glued and screwed to the carrier all the way round, 3 mm inside the image edge. The screen's 1x3 frame then screws on from behind, through carrier and rib, every 300 mm or so: #8 x 2-1/2 in screws in 6 mm deep counterbores, which leaves them 12 mm into the 19 mm frame (3 in screws would reach the screen fabric). Flat boards alone are far too bendy to swing: a beam model of the old carrier (1x4 stiles, six spacers) droops about 90 mm at the bottom edge when it is held open at 60 deg; with 1x6 stiles and the rib it is about 12 mm (EST).
- **Corners:** half-lap the four carrier corners (9.5 mm deep, 140 x 140 mm), glue and screw. No gussets behind: they would hold the carrier 6 mm off the wall.
- **Hinge:** a 1-1/2 x 72 in steel piano hinge, one leaf on the top edge of the carrier, the other under a 1x4 wall ledger, knuckle in front. Strap hinges don't fit: an 8 in one is longer than the ledger and its straps sit behind the roller. Screw the ledger into studs.
- **Struts:** two 20 in, 120 lb gas struts (12 in closed), behind the screen just inside the stiles, so they don't show. Wall pivot 262 mm below the hinge line, stile pivot 577 mm below it (EST: check the closed length before drilling). They balance the weight at 60 deg. Below that they push the screen open, up to about 80 N m near 30 deg, so it needs **two latches at the bottom** and a chain stop at 60 deg. Put felt between the carrier and the wall so it can't buzz during a move.
- **Swing:** `build.py` turns everything about the hinge line to 90 deg and checks it against the ledger and the wall: no contact. At 60 deg the highest point is 94 mm above the hinge line, so leave about 100 mm below the ceiling. At 60 deg the bottom reaches 1.46 m out from the wall.
- **Weight (EST):** about 40 kg swings (about 11 kg of it is the MDF boards and 11 kg the carrier and rib), with its center about 0.79 m below the hinge. Holding torque is about 268 N m at 60 deg. Thinner surround boards (6 mm hardboard on a light frame) would cut about 7 kg.
- **Screws:** everything that screws into the carrier from the front has to be 3/4 in long. The 1-1/4 in screws for a wall mount would come out the back of a 19 mm board.
- **Wiring:** mount the ESP32, drivers and supply on the carrier; only the mains or 24 V lead loops across the hinge.
- **Depth:** the carrier adds 19 mm. The screen face sits 76 mm off the wall (19 carrier + 38 rib + 19 frame).
- Set `flip = False` in `params.py` to go back to blocks screwed straight to the wall.

## Slide shoe wear life (estimate)

The back shoe springs pull about 2.7 N each, so the shoes run at roughly 0.05 to 0.1 MPa on the slot lips, at or under the igus test pressure. One move (16:9 to scope or back) slides them about 0.2 m. The springs take up the first 0.8 mm of wear, 0.4 mm on each side, with nothing to adjust.

| Shoe material | Wear rate (igus test, anodized Al) | Moves the springs take up | With a 5x real-world penalty | At 3 moves a night |
|---|---|---|---|---|
| PETG (ABS-class data) | about 13 um/km | about 154,000 | about 31,000 | about 28 years |
| iglidur i180 filament | about 0.8 um/km | about 2.5 million | about 500,000 | longer than the rest of the system |

The first version set the preload with the screws alone. That could not work: the shoe neck met the arm after 0.1 mm, and before that one degree of screw turn changed the preload by about 0.3 N. The springs fix both. The design check prints the PETG number (`wear_um_km`, `wear_allow`, `move_len` in `params.py`).

## Read before printing

1. **Print `slot_fit_test` and one `slide_shoe` first.** Slide the shoe into the front slot of your extrusion: it should run freely with no rock before the screw is fitted. The head that grips the belt sits inside the V-slot cavity, and the cavity shape in the model is an estimate from public drawings. Slide the test piece into the end of your extrusion with a belt end in its tunnel (teeth toward the core). It should slide with light drag and the belt should not pull out. It prints standing on its end, like the carriage, so it tests the real fit. If it binds, lower `slot_cavity_w` or `slot_neck_w` in `params.py` and rebuild. This is the main unproven detail of the design (the handoff also flagged it).
2. **Measure and check** before printing the rest: the roller tube inside diameter (`tube_wall`), the screen diagonal (`diag_in`, 113.8), the frame board thickness (`frame_depth`, 19 mm for a 1x3 laid flat) and how far your hangers or cleats hold the frame off the wall (`screen_standoff`, assumed 38 mm).
3. **Springs:** the drum is sized for McMaster 1845N4, 2 at every roller end. If you buy others, set `spring_*` and `coil_*` in `params.py` and check that the design check still passes. Then do the luggage scale test above before you trust the masks on a power cut.

## Print settings (Bambu P2S / H2S)

- Black PETG, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40% gyroid. Bumpers in TPU 95A, 100% infill.
- Parts are exported in print orientation. The carriage stands on its end, so its arms, head and slot surfaces print as one outline with no overhangs. The slide shoe prints core side down, so the face that rubs is a clean top surface. The box bracket lies on its gusset side.
- **Supports:** the motor block needs them (build plate only) under the motor wall and the bumper tab. The motor bolts to the underside of that wall, so clean it up flat; the window in the back lets you pull the supports out. The corner block bridges about 20 mm over the idler slot. Nothing else needs supports.
- Check the tooth comb in the carriage belt tunnel is clean before fitting the belt.
- About 2 kg of PETG for a full set including the surround brackets (solid volume about 1,900 cm3, less with infill).

## Assembly (bottom-right corner as seen from the room; the others match)

Left and right always mean as seen from the seats. `_L` parts go bottom-left and top-right, `_R` parts bottom-right and top-left. Build each corner as one module on the bench, then screw it to the carrier: the back shoe screws, the T-nut screws and the motor can't be reached once it is up.

**On the bench, each corner**

1. Press a 608 bearing into the cheek of the corner block, and the TPU bumpers into the corner block shelf and the motor block tab. Lay the hall sensor flat side up in the raised pad next to the bumper, leads out the back, with a drop of glue.
2. Drop two M5 T-nuts into the track's back slot at the inner end, slide that end into the motor block socket, and fasten from behind through the two driver holes (2 x M5 x 10).
3. Put the motor in from behind through the window, shaft toward the room, and fasten from the front with 4 x M3 x 8. The two lower heads sit in the grooves beside the socket. Fit the 20T pulley, hub toward the motor, set screws loose.
4. Carriage: glue the 6 x 3 mm magnet into the bottom face (check its polarity against the sensor first). Feed one belt end into each end of the head tunnel, teeth toward the core, about 18 mm each. Screw the two front shoes tight with M3 x 10 countersunk. Hang the two back shoes on M3 x 12 cap screws with a spring under each head, only a few turns in.
5. Slide the carriage onto the outer end of the track, head in the inboard slot, shoes in the front and back slots. Turn the back screws in until each spring is about 5 mm long. It should have no play and slide with one finger. A dry PTFE spray on the slot lips helps.
6. Push the outer end of the track into the corner block socket (a slide fit, no screw). Run the belt over the pulley and down the outboard slot, slip the idler into the corner block inside the loop, and fit its axle: M5 x 30 from the front, head sunk flush, nylock pushed up into the trap from the block's outer end.

**On the carrier**

7. Screw the corner block to the carrier (4 x #8 x 3/4 in) with a level and the image edge as the reference: the cheek's inner face sits 53 mm outside the image edge and the socket top 48.5 mm below it. Move the carriage out of the way to reach the inner screws. Fit the motor block's three screws finger tight in their slots, pull the block up to tension the belt (about 15 to 20 N, a luggage scale works) and tighten. Line the pulley up with the belt and tighten its set screws on the D flat.
8. Roller: push a plug into each end of the tube. Fit each spool with its two coils on an M5 x 50 post below the bearing. Snip off each spring's clip, punch a 3 mm hole near the end, and screw it to the drum: M3 x 6 at the inner hole, M3 x 20 at the outer one. **Bottom roller: straight path. Top roller: crossed path** (see "Roller springs"). Hold the roller up between the two cheeks and slide an 8 x 30 dowel in from outside each cheek, through the bearing and 20 mm into the plug, then run the M3 x 20 down onto it to lock it. Wind the springs about one turn with the fabric fully rolled. The fabric leaves the front of the roll.
9. Hem bar: push a bar shoe into each end, slide the bar into the fabric pocket (fabric coming up behind the bar), lift it in from the front between the two carriages, and bolt each shoe to its carriage above the bar (2 x M3 x 12, nuts in the carriage pockets). The bar is captured end to end, so cut it 1 to 2 mm short.
10. Do the luggage scale test on both masks. Cover the bare bar ends (flock sheet or flat black paint), then fit the velvet boards. Keep staples off the back of the side boards between 60 and 100 mm from the image edge, where the carriage passes 2.3 mm behind them.

To change springs or fabric later: loosen the M3 x 20 screws, slide the dowels out, and the roller comes down. The corner blocks stay put.

## Electrical and firmware notes (from the doc, not new decisions)

- One TMC2209 per motor in StealthChop, 24 V, S-curve moves. Bottom motors at 60 to 70% current for moves. They hold the mask up through the film, so set the hold current to about 35 to 40%: that still holds about 2.3 times the load and keeps each motor near 1.5 W, which matters inside a PETG block behind velvet.
- Home each corner slowly on its hall sensor at the 16:9 end (it switches near the park position, before the soft stop), then square the bar by moving each side to its own offset. StallGuard as backup and pinch stop.
- Power cut: the top bar stays up (at least 3 N to spare) and the bottom bar drops onto its TPU bumpers, both safe. The bottom only has about 4 N left over after slide friction and motor drag (EST), so check on the bench that it does drop. Fit the P6KE27A TVS and bulk capacitor on the 24 V rail and scope the rail on the bench during a drop.
- Bench test one corner first, per the doc: 11 N on the end shoe (13 N at 135 in), 60% current, A-weighted level at 1 m and 3 m, add 6 dB for four motors.

## Known gaps and estimates

- Slot cavity shape (see fit test), idler size, pulley belt offset, screen standoff from the wall, tube inside diameter: all marked EST in `params.py`.
- Roller spring pull is calculated, not measured. Do the luggage scale test. The clip-on springs come with a clip instead of a hole, so punch your own.
- No rubber motor mounts: the 23 mm shaft is used up by the pulley. If the bench test is too loud, try a thin cork or TPU gasket between each block and the carrier first.
- Slide shoe wear rates are from igus lab tests (linear stroke on hard anodized aluminum), not from this part. Check the shoes for play after the first month.
- The stand-ins for the extrusion, belt and wheels are simplified, so the clearance check skips those contacts on purpose (listed in `build.py`).
