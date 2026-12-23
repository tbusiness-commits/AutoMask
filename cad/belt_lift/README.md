# Belt-lift CAD model

Parametric CadQuery model of the belt-lift masking design from the research doc (rev 27, corrected Dec 21, 2026): fabric roller mask, hem bar in a sewn pocket, and at each corner a GT2 belt running inside a 2020 V-slot track, driven by a NEMA 17 on a 20T pulley with no gearbox. No balance spring on the belt side; soft stops at both ends of every track.

The whole mechanism sits in a **3D printed box** that wraps the back, the outer edge and the front of the border, on a ring of aluminum tube. The front is a velvet-wrapped lid that screws off. There is no wood backing and no MDF.

![with the velvet lids on](out/full_covered.png)

![section through the box](out/section.png)

| | |
|---|---|
| ![bottom corner with the lids off](out/corner_box.png) | ![the structure from behind](out/shell_back.png) |
| Bottom corner, lids off | The structure alone, seen from behind |
| ![corner at park](out/corner_park.png) | ![corner masked to 2.39](out/corner_scope.png) |
| One corner module, parked | Masked to 2.39 |

## What is in here

| Path | What |
|---|---|
| `params.py` | Every dimension and the engineering checks. Change things here |
| `parts.py` | The printed parts and simple stand-ins for bought parts |
| `build.py` | Writes all outputs and fails if parts collide, or if a screw, nut, axle or driver can't get to its place |
| `render.py`, `tools/` | Preview scenes (GLB), the section drawing and the PNGs in this file |
| `viewer/` | Interactive 3D viewer page ([live copy](https://claude.ai/artifact/2qqYWkmpyqqwSdhTxkLf4n)). `python render.py --viewer` writes its model files |
| `out/stl/`, `out/3mf/` | Printable parts, already laid flat in print orientation |
| `out/step/` | Each printed part as STEP (opens in Fusion 360), and the steel hinge arm |
| `out/belt_lift_assembly.step` | Everything: both units, box, lids, tube ring, hinge, frame and screen for reference. The roller springs are green. The Front view in Fusion is the view from the seats |
| `out/design_check.md` | Generated check sheet |
| `out/parts_list.md` | Generated: printed parts with sizes, tube cut list and box fasteners |
| `BOM.md` | Bought parts with sellers |

Rebuild after any change: `pip install cadquery==2.8.0`, then `python build.py`.

## Layout in one paragraph

Each track has two printed blocks that bolt to the back of the box. The **corner block** at the outer end (below the image for the bottom unit) holds the toothed idler, the bottom 12 mm of a 400 mm 2020 V-slot track, the 608 bearing for the roller end, the spring spool, the park soft stop and the hall home sensor. The **motor block** at the inner end, beside the image and hidden by the side lids, holds the motor (shaft pointing at the audience, fitted from behind through a window), the top 30 mm of the track and the far soft stop. The **roller sits behind the parked hem bar**, partly behind the screen face, and the mask fabric runs up behind the bar (6 mm off the screen face) into the bar pocket. That stacking, plus a 1 x 1.5 in hem bar with the carriage riding 6.5 mm high on it, keeps the mechanism within 84 mm of the image edge. The **carriage** wraps the inboard, front and back faces of the track. It rides on four printed **slide shoes**, keys that run under the lips of the front and back slots, and grips both belt ends inside the inboard slot. The two front shoes screw tight to the front arm. The two back shoes hang on M3 screws with a small spring under each head, which pulls them against the slot lips, keeps the carriage snug and takes up wear by itself. (Set `guide = "wheels"` in `params.py` for the earlier Mini V wheel carriage; the surround then has to sit 10 mm deeper.) The **bar shoe** plugs into the hem bar end and bolts to the carriage with two screws just above the bar, where a hex key reaches them. The belt runs inside the two side slots (3.6 mm in, matching the 20T pitch diameter). The top unit is the bottom unit turned 180 deg, so the same parts serve all four corners (left and right hand versions).

## Stealth

- The velvet lids cover the roller, motors, corner tracks and the parked bar. At 16:9 the bar sits 2 mm below the lid edge, so nothing of the mechanism shows. When masking, only the mask fabric and its velvet-covered bar come out.
- The lids' inner edges stay 5 mm outside the image so the projector can't shadow the image. That holds while the lens sits no more than about 6 deg above the top image edge, for example 45 cm above it at a 4.5 m throw; raise `cover_edge_gap` if yours is steeper.
- Everything that can be seen past the lid edges at an angle is black: black anodized V-slot, black PETG box, parts and shoes, GT2 belt hidden inside the slots, and the bar ends flocked. The box closes the outer sides, and the side sections have no openings you could see from a side seat.
- The model is set up for Tyler's current screen: 113.8 in, fabric wrapped around a 1x3 frame laid flat, so there is no border and the image runs to the frame edge. The lids start 5 mm outside the image and form the whole visible border: 88 mm top and bottom and 115 mm at the sides. If you add a velvet border to the screen later, set `frame_border`.
- The mask fabric runs 6 mm in front of the screen face. The bottom bar is less stiff than the roller, so the fabric can go about 0.3 mm slack at mid width and bow up to 4.8 mm toward the screen (EST). Check on the first build that it doesn't brush the screen; raise `bar_back_gap` if it does.

## Key numbers (113.8 in, from `out/design_check.md`)

- Travel needed 192.2 mm (181.7 plus 3.5 mm overlap and a 7 mm park gap that tucks the bar under the box edge); available 293 mm on a 400 mm track, so this track covers screens to about 173 in. Tyler's planned 135 in screen needs 226 mm, so the same tracks, motors, belts, printed parts and springs carry over; only the hem bar, roller tube, mask fabric, box, lids and tube ring are new, and the mechanism has to sit 2 mm further forward, because the fabric bows more (7.1 mm). Set `diag_in = 135`, `bar_back_gap = 10` and `module_pad = 2` and rebuild. That combination passes every check, and the corner blocks, motor blocks, carriages and every other mechanism part come out identical. It weighs about 38 kg and needs gas struts of about 155 lb each instead of 120 (EST). For the 300 mm standard unit use 440 mm of extrusion and set `track_len`.
- Torque margin per bottom corner: 1.68x at 60% current, 1.96x at 70% (friction taken as 4.5 N per corner, EST). At 135 in it is about 1.56x and 1.8x, so run 70% there. Top corner 2.4x at 40%.
- Hem bar: 1 x 1.5 x 0.062 in 6063 tube, the same top and bottom, no ballast. Bottom bar sag at mid span (ends free to pivot, fabric pull spread evenly, worst case) 1.8 mm now and 3.4 mm at 135 in, inside the 3.5 mm image overlap.
- Fabric tension: top 20.6 N, bottom 6.8 N, from the same springs wound two different ways. See "Roller springs" below.
- Mechanism: 84 mm below the image edge at the corners, 110 mm outside it at the sides, about 34 mm in front of the screen face (carriage arms, bar front 33 mm). The border around it: 88 mm top and bottom, 115 mm at the sides, its front 39.5 mm ahead of the screen face.
- Depth: the front of the lids is 102 mm off the wall, including 2 mm of felt. The roller needs its mounting face at least 52 mm behind the screen face (the motors need 42). A 1x3 laid flat gives only 19 mm, and the 1-1/2 in deep tube ring adds the other 38 (57 mm total; `screen_standoff`).
- Hem bar 2639 mm, roller tube 2559 mm, belt 876 mm per corner.

## Roller springs: the winding direction sets the pull

A constant-force spring's catalog load is for pulling the strip out straight. Wound onto a drum it pulls differently, because the strip ends up bent to the drum instead of flat:

- **Same way as its own coil** (strip leaves the spool on the same side it meets the drum): load x (1 - Rcoil/Rdrum)^2. Light.
- **Backward, an S path** (strip crosses over between spool and drum): load x (1 + Rcoil/Rdrum)^2. Strong.

This is the strain energy of a bent strip. The same formula gives McMaster's listed straight-pull loads to within about 10%. The handoff formula (load x drum / roll) leaves the factor out. With the springs it picked, the top would have pulled either 12 N, so the top bar falls on a power cut, or 50 N, which nearly stalls the top motors at 40% current. The bottom would have pulled 1.8 N, under the 3 N minimum, or 6.5 N.

The model now uses the same part everywhere: two 1845N4 springs on a 47 mm drum at every roller end. They sit behind the front lids, side by side on a small spool next to the roller, and are drawn in green (the strip thicker than its real 0.13 mm):

![where the roller springs are, top and bottom](out/springs.png)

| Roller | Path from spool to drum | Fabric tension | Quick test: frame lying flat, bar not yet bolted to the carriages, luggage scale on the middle of the bar |
|---|---|---|---|
| Bottom | straight across, same way as the coil | 6.8 N | the fabric pulls about 0.7 kg |
| Top | crossed (S), backward | 20.6 N | the fabric pulls about 2.1 kg |

If the two readings are swapped, take the coils off the spool and turn them over. The top springs bend harder than their rating assumes, so expect fewer than the listed 13,000 cycles (EST a few thousand). They come out from the front without unscrewing a corner block.

## The printed box and the tube ring

**The box** wraps the mechanism on three sides. Back and outer edge are one L-shaped section, 3 mm thick; the front is a separate lid, because the roller has to come out the front. It prints as 30 sections and 36 lid pieces: 18 top and bottom sections of 305 mm (H2S), 12 side sections of 227 mm and all the lids (P2S or H2S). The corner sections place the corner blocks, the motor sections place the motor blocks, and cables run through 14 mm holes in every joint.

**The ring** is the same 1 x 1.5 x 0.062 in aluminum tube as the hem bars, 3 mm inside the image edge, where the wood version had its rib. The box, the screen frame, the hinge arms and the gas struts all fasten to the tube, so nothing heavy hangs on a joint between printed sections. That matters: PETG is about 40 times less stiff than aluminum, and it creeps.

How far the bottom edge droops when the screen is held open at 60 deg (frame model, EST):

| Structure | Droop |
|---|---|
| Wood backing (`structure = "wood"`) | 12 to 14 mm |
| **Printed box on the 0.062 in tube ring** | about 20 mm |
| Printed box on 1/8 in wall tube, same outside size | about 14 mm |
| Printed box with no tube | about 95 mm |

It is elastic and goes away when the screen hangs down. The printed joints hardly change it (18 to 21 mm from perfect joints to none), and the tube sees about 30 MPa, roughly a quarter of its yield.

- **Hinge:** six steel arms (1/8 x 1-1/2 in flat bar, one bend) lie flush in slots in the back of the top sections and screw to the top tube. Their short legs carry two 1-1/2 x 30 in piano hinges, one near each end. The other leaves go under a 1x4 wall ledger, knuckle in front. One long hinge in the middle droops half again as much.
- **Struts:** two 20 in, 120 lb gas struts (12 in closed), behind the screen just inside the side tubes, so they don't show. Wall pivot 205 mm below the hinge line, tube pivot 525 mm below it: 320 mm long closed, 458 mm at 60 deg (EST: check your struts before drilling). They about balance the weight for the first 5 deg, push it open with up to 50 N m near 30 deg, and hold it at 60 deg with about 9 N m to spare. So it needs **two latches at the bottom** and a chain stop at 60 deg. Each strut pushes with up to about 660 N, so its wall bracket has to be tied to studs.
- **Swing:** `build.py` turns everything about the hinge line to 90 deg and checks it against the ledger and the wall: no contact. At 60 deg the highest point is 67 mm above the hinge line, below the top of the ledger. The bottom reaches 1.45 m out from the wall.
- **Weight (EST):** about 32 kg swings, 8 kg less than the wood version, with its center about 0.77 m below the hinge. Holding torque is about 213 N m at 60 deg.
- **Wiring:** cables cross from the box to the space behind the screen through a 12 mm hole in each side tube, one box joint past each motor, clear of the struts. There is 43 mm between the wall and the screen frame: put the 24 V supply on the wall inside the ring (it is 30 mm deep) and the ESP32 and drivers on a plate screwed to a tube. Then only the 24 V lead loops across the hinge.
- **Other versions:** `shell_max = 250` prints the whole box on a P2S (34 sections). `flip = False` leaves out the hinge arms, their slots and the ledger; screw the top tube to the studs before the screen goes on. `structure = "wood"` builds the earlier 1x6 backing with MDF fronts (132 mm off the wall, about 40 kg); its parts list and steps are in the README and BOM of commit 4279905.

## Slide shoe wear life (estimate)

The back shoe springs pull about 2.7 N each, so the shoes run at roughly 0.05 to 0.1 MPa on the slot lips, at or under the igus test pressure. One move (16:9 to scope or back) slides them about 0.2 m. The springs take up the first 0.8 mm of wear, 0.4 mm on each side, with nothing to adjust.

| Shoe material | Wear rate (igus test, anodized Al) | Moves the springs take up | With a 5x real-world penalty | At 3 moves a night |
|---|---|---|---|---|
| PETG (ABS-class data) | about 13 um/km | about 154,000 | about 31,000 | about 28 years |
| iglidur i180 filament | about 0.8 um/km | about 2.5 million | about 500,000 | longer than the rest of the system |

The first version set the preload with the screws alone. That could not work: the shoe neck met the arm after 0.1 mm, and before that one degree of screw turn changed the preload by about 0.3 N. The springs fix both. The design check prints the PETG number (`wear_um_km`, `wear_allow`, `move_len` in `params.py`).

## Read before printing

1. **Print `slot_fit_test` and one `slide_shoe` first.** Slide the shoe into the front slot of your extrusion: it should run freely with no rock before the screw is fitted. The head that grips the belt sits inside the V-slot cavity, and the cavity shape in the model is an estimate from public drawings. Slide the test piece into the end of your extrusion with a belt end in its tunnel (teeth toward the core). It should slide with light drag and the belt should not pull out. It prints standing on its end, like the carriage, so it tests the real fit. If it binds, lower `slot_cavity_w` or `slot_neck_w` in `params.py` and rebuild. This is the main unproven detail of the design (the handoff also flagged it).
2. **Print one `shell_rail` and measure its length.** It should be 305.5 mm. PETG comes out a little short, and nine sections in a row add it up: 0.3% is 8 mm over the top. Work out the percentage and enter it as Shrinkage in the filament settings in Bambu Studio ([how](https://wiki.bambulab.com/en/knowledge-sharing/3d-prints-shrinkage)), then print the rest.
3. **Measure and check** before printing the rest: the roller tube inside diameter (`tube_wall`), the screen diagonal (`diag_in`, 113.8) and the frame board thickness (`frame_depth`, 19 mm for a 1x3 laid flat).
4. **Springs:** the drum is sized for McMaster 1845N4, 2 at every roller end. If you buy others, set `spring_*` and `coil_*` in `params.py` and check that the design check still passes. Then do the luggage scale test above before you trust the masks on a power cut.

## Print settings (Bambu P2S / H2S)

- Black PETG, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40% gyroid. Bumpers in TPU 95A, 100% infill.
- **Box and lids:** same settings but 100% infill (they are only 3 mm thick). Sections print back down, lids face down, both without supports. Use a 5 mm brim on the long sections and keep the printer closed so the corners stay flat.
- Parts are exported in print orientation. The carriage stands on its end, so its arms, head and slot surfaces print as one outline with no overhangs. The slide shoe prints core side down, so the face that rubs is a clean top surface.
- **Supports:** the motor block needs them (build plate only) under the motor wall and the bumper tab. The motor bolts to the underside of that wall, so clean it up flat; the window in the back lets you pull the supports out. The corner block bridges about 20 mm over the idler slot. Nothing else needs supports.
- Check the tooth comb in the carriage belt tunnel is clean before fitting the belt.
- **Filament and time (EST):** about 11 kg for the box and lids and 1.2 kg for the mechanism, 12 to 13 spools. About 220 hours at an average 12 mm3/s, so 4 to 5 days with both printers running.

## Assembly

Left and right always mean as seen from the seats. `_L` parts go bottom-left and top-right, `_R` parts bottom-right and top-left. Build the structure first, then each corner as one module on the bench, then drop the modules into the box. The full fastener count is in `out/parts_list.md`.

**Structure**

1. **Ring:** cut the tube to 2 x 2513 mm (top and bottom) and 2 x 1361 mm (sides, between the other two). Drill two 12 mm cable holes through the 1-1/2 in faces of each side tube, 514 mm from both ends. Lay it out on a flat floor, get both diagonals equal, and screw a 4 in steel brace into each inside corner.
2. **Strips:** bolt the box sections into four strips with M4 x 16, a washer on each side. Bottom: corner, 7 plain, corner. Top: corner, 3 hinge, 1 plain, 3 hinge, corner. Each side: plain, motor, 2 with a lid rest, motor, plain. The top and bottom strips should be 2749 mm long and drop over the ring; if one is short, put M4 washers between the flanges.
3. Set the ring on blocks at least 60 mm high, because the box edge hangs that far past it. Lay the strips on from behind, top and bottom first, and screw them to the tube with the #8 x 1/2 in flat heads. In the middle of each 10 mm hole in the back, drill 4.5 mm through both walls of the tube.
4. Drop the six hinge arms into their slots and screw each to the top tube with 4 x #10 x 3/4 in flat heads.
5. **Screen:** lay the screen face down on padded 2x4s (the box edge hangs 37 mm past the screen face). Set the structure on its back, 3 mm inside the edge all round, and drive #8 x 2 in pan heads through the tube into the screen frame. They reach 13 mm into the 19 mm board. Longer ones would reach the fabric.

**On the bench, each corner** (bottom-right described, the others match)

6. Press a 608 bearing into the cheek of the corner block, and the TPU bumpers into the corner block shelf and the motor block tab. Lay the hall sensor flat side up in the raised pad next to the bumper, leads out the back, with a drop of glue. Push the four M4 nuts into their traps in the corner block.
7. Drop two M5 T-nuts into the track's back slot at the inner end, slide that end into the motor block socket, and fasten from behind through the two driver holes (2 x M5 x 10).
8. Put the motor in from behind through the window, shaft toward the room, and fasten from the front with 4 x M3 x 8. The two lower heads sit in the grooves beside the socket. Fit the 20T pulley, hub toward the motor, set screws loose.
9. Carriage: glue the 6 x 3 mm magnet into the bottom face (check its polarity against the sensor first). Feed one belt end into each end of the head tunnel, teeth toward the core, about 18 mm each. Screw the two front shoes tight with M3 x 10 countersunk. Hang the two back shoes on M3 x 12 cap screws with a spring under each head, only a few turns in.
10. Slide the carriage onto the outer end of the track, head in the inboard slot, shoes in the front and back slots. Turn the back screws in until each spring is about 5 mm long. It should have no play and slide with one finger. A dry PTFE spray on the slot lips helps.
11. Push the outer end of the track into the corner block socket (a slide fit, no screw). Run the belt over the pulley and down the outboard slot, slip the idler into the corner block inside the loop, and fit its axle: M5 x 30 from the front, head sunk flush, nylock pushed up into the trap from the block's outer end.

**Into the box**

12. Turn the frame face up onto sawhorses, so the modules lie in place while you drive the screws from below. Bolt the four joints where the side strips meet the corners.
13. Drop each corner module in from the front. Corner block: 4 x M4 x 10 flat head from behind into its trapped nuts. The holes set the position, so there is nothing to measure. Motor block: 3 x M4 x 16 flat head from behind, washer and nut in front, finger tight. Pull the block toward the middle of the screen to tension the belt (about 15 to 20 N, a luggage scale works) and tighten. Line the pulley up with the belt and tighten its set screws on the D flat.
14. Roller: push a plug into each end of the tube. Snip off each spring's clip, start the strip on the spool's core and let it wind itself on, two coils per spool. Fit the spool on an M5 x 50 post below the bearing, **cone end against the corner block**: the other way round, the cone pushes the inner coil 3 mm out of line with the drum. Punch a 3 mm hole near the free end of each strip and screw it to the drum: M3 x 6 at the inner hole, M3 x 20 at the outer one. **Bottom roller: straight path. Top roller: crossed path** (see "Roller springs"). Color the outside of the strips with a flat black paint marker: from seats off to the side, a patch of bare steel up to about 1 cm across shows past the lids at the far corners (how long the marker lasts is untested). Hold the roller up between the two cheeks and slide an 8 x 30 dowel in from outside each cheek, through the bearing and 20 mm into the plug, then run the M3 x 20 down onto it to lock it. Wind the springs about one turn with the fabric fully rolled. The fabric leaves the front of the roll.
15. Hem bar: push a bar shoe into each end and slide the bar into the fabric pocket (fabric coming up behind the bar). **Do the luggage scale test now**, before the bar is bolted on: pull along the screen, about 0.7 kg at the bottom mask and 2.1 kg at the top. Then lift the bar in from the front between the two carriages and bolt each shoe to its carriage above the bar (2 x M3 x 12, nuts in the carriage pockets). The bar is captured end to end, so cut it 1 to 2 mm short. Cover its bare ends (flock sheet or flat black paint).
16. Run the cables through the holes in the joints and the side tubes to the space behind the screen.

**Hang it**

17. Screw one leaf of each hinge to the bottom edge of the ledger, knuckle at the front. Lay the other leaf on the hinge arms, drill it through from the arms (4.5 mm), countersink it, and bolt it with M4 x 16 flat heads and lock nuts inside the box. The heads have to sit flush: the leaves close to 0.6 mm apart.
18. With two people, lift it all together (about 30 kg with the ledger, before the lids) and lag the ledger to every stud, 1/4 x 2-1/2 in. Start two lags in the ledger first.
19. Struts, one at each side behind the screen, thick end up. At the wall, lag a 36 in piece of the 1-1/2 in flat bar flat across two studs with a 90 deg ball bracket on it: ball 112 mm below the top image edge and about 55 mm in from the side image edge, so the strut clears the screws of the corner brace. On the side tube, a flat ball bracket on the inside face, 432 mm below the top image edge, with #10-32 x 1-1/2 in screws right through the tube. Fit the chain stop, the latches and felt pads on the back.
20. Lids: bolt the pieces into four strips (11 each for top and bottom, 7 for each side, M3 x 10), superglue the butt joints and sand them flush. Glue the velvet on the face, wrap it round the inner edge and about 15 mm onto the back, and trim it flush at the outer edge. Keep the back of the side lids clear between 60 and 100 mm from the image edge: the carriage passes 2.3 mm behind them.
21. Set the lids on, side lids first, with a square of reclosable fastener on each of the 12 lid rests. Through the holes in the outer edge, drill 2.5 mm into the lid flange and drive the M3 x 8 flat heads.

To change springs or fabric later: take off that lid (16 screws), loosen the M3 x 20 screws, slide the dowels out, and the roller comes out the front. For a motor: take off the side lid, flip the screen up, pull the pulley, and the motor comes out through the window in the back. The corner blocks stay put.

## Electrical and firmware notes (from the doc, not new decisions)

- One TMC2209 per motor in StealthChop, 24 V, S-curve moves. Bottom motors at 60 to 70% current for moves. They hold the mask up through the film, so set the hold current to about 35 to 40%: that still holds about 2.3 times the load and keeps each motor near 1.5 W, which matters inside a closed PETG box.
- Home each corner slowly on its hall sensor at the 16:9 end (it switches near the park position, before the soft stop), then square the bar by moving each side to its own offset. StallGuard as backup and pinch stop.
- Power cut: the top bar stays up (at least 3 N to spare) and the bottom bar drops onto its TPU bumpers, both safe. The bottom only has about 4 N left over after slide friction and motor drag (EST), so check on the bench that it does drop. Fit the P6KE27A TVS and bulk capacitor on the 24 V rail and scope the rail on the bench during a drop.
- Bench test one corner first, per the doc: 11 N on the end shoe (13 N at 135 in), 60% current, A-weighted level at 1 m and 3 m, add 6 dB for four motors.

## Known gaps and estimates

- Slot cavity shape (see fit test), idler size, pulley belt offset, tube inside diameter: all marked EST in `params.py`.
- Roller spring pull is calculated, not measured. Do the luggage scale test. The clip-on springs come with a clip instead of a hole, so punch your own.
- The box is checked for fit, clashes, screw access and swing, but nothing of it has been printed yet. Its droop, weight, strut size, filament and print time are estimates. Weigh the finished screen before you order struts.
- No rubber motor mounts: the 23 mm shaft is used up by the pulley. If the bench test is too loud, try a thin cork or TPU gasket between each block and the box first. A thin-walled box can ring more than wood did, so put felt strips on the inside of the back too if you hear it.
- Slide shoe wear rates are from igus lab tests (linear stroke on hard anodized aluminum), not from this part. Check the shoes for play after the first month.
- The stand-ins for the extrusion, belt and wheels are simplified, so the clearance check skips those contacts on purpose (listed in `build.py`).
