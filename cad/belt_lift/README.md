# Belt-lift CAD model

Parametric CadQuery model of the belt-lift masking design from the research doc (rev 27, corrected Dec 21, 2026): fabric roller masks with their springs inside the rollers, mask bars kept straight by a wire inside them, and at each corner a GT2 belt running inside a 2020 V-slot track, driven by a NEMA 17 on a printed 20T pulley with no gearbox. No balance spring on the belt side; soft stops at both ends of every track.

The whole mechanism sits in a **3D printed box** that wraps the back, the outer edge and the front of the border, on a ring of aluminum tube. The front is a velvet-wrapped lid that screws off. The border is 65 mm wide at the top and bottom and 77 mm at the sides.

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
| `drawings.py`, `drawing_kit.py` | Assembly drawings, 11 sheets at 11 x 17 in: `python drawings.py` (also needs `pip install reportlab scipy pillow`) |
| `out/belt_lift_drawings.pdf` | The drawings: general arrangement, sections, exploded corner, roller, bar, hinge and a numbered parts list |
| `render.py`, `tools/` | Preview scenes (GLB), the section drawing and the PNGs in this file |
| `viewer/` | Interactive 3D viewer page ([live copy](https://claude.ai/artifact/2qqYWkmpyqqwSdhTxkLf4n)). `python render.py --viewer` writes its model files |
| `out/stl/`, `out/3mf/` | Printable parts, already laid flat in print orientation |
| `out/step/` | Each printed part as STEP (opens in Fusion 360), and the steel hinge arm |
| `out/belt_lift_assembly.step` | Everything: both units, box, lids, tube ring, hinge, frame and screen for reference. The roller springs are green (drawn as plain sleeves) and the wires in the bars are orange. The Front view in Fusion is the view from the seats |
| `out/design_check.md` | Generated check sheet |
| `out/parts_list.md` | Generated: printed parts with sizes, tube cut list and box fasteners |
| `BOM.md` | Everything to buy: quantities, part numbers, links and prices, and all screws |

Rebuild after any change: `pip install cadquery==2.8.0`, then `python build.py`.

## Layout in one paragraph

Each track has two printed blocks that bolt to the back of the box. The **corner block** at the outer end (below the image for the bottom unit) holds the printed idler, the bottom 12 mm of a 400 mm 2020 V-slot track, the end of the roller's axle, the park soft stop and the hall home sensor. The **motor block** at the inner end, beside the image and hidden by the side lids, holds the motor (shaft pointing at the audience, fitted from behind through a window), the top 30 mm of the track and the far soft stop. The **roller sits behind the parked hem bar**, partly behind the screen face, and turns on an axle that stands still. The mask fabric runs up behind the bar (6 mm off the screen face) and wraps around it. That stacking, with nothing beside the roller and the carriage riding 29 mm high on the bar, keeps the mechanism within 61 mm of the image edge. The **carriage** wraps the inboard, front and back faces of the track. It rides on four printed **slide shoes**, keys that run under the lips of the front and back slots, and grips both belt ends inside the inboard slot. The two front shoes screw tight to the front arm. The two back shoes hang on M3 screws with a small spring under each head, which pulls them against the slot lips, keeps the carriage snug and takes up wear by itself. The **bar shoe** plugs into the hem bar end and bolts to the carriage with two screws just above the bar, where a hex key reaches them. The belt runs inside the two side slots (3.6 mm in, matching the 20T pitch diameter). The top unit is the bottom unit turned 180 deg, so the same parts serve all four corners (left and right hand versions).

## Stealth

- The velvet lids cover the roller, motors, corner tracks and the parked bar. At 16:9 the bar sits 2 mm below the lid edge, so nothing of the mechanism shows. When masking, only the mask fabric and its velvet-covered bar come out.
- The lids' inner edges stay 5 mm outside the image so the projector can't shadow the image. That holds while the lens sits no more than about 6 deg above the top image edge, for example 45 cm above it at a 4.5 m throw; raise `cover_edge_gap` if yours is steeper.
- Everything that can be seen past the lid edges at an angle is black: black anodized V-slot, black PETG box, parts and shoes, and GT2 belt hidden inside the slots. No bare metal shows at 1.78, 2.00 or 2.39 from 18 seats checked in the model (3 to 4 m back, up to 1.2 m off center). The box closes the outer sides, and the side sections have no openings you could see from a side seat.
- The model is set up for Tyler's current screen: 113.8 in, fabric wrapped around a 1x3 frame laid flat, so there is no border and the image runs to the frame edge. The lids start 5 mm outside the image and form the whole visible border: 65 mm top and bottom and 77 mm at the sides. If you add a velvet border to the screen later, set `frame_border`.
- The mask fabric runs 6 mm in front of the screen face. As the pull changes over the travel, the bar and the roller bend a little, so the fabric can go about 0.4 mm slack at mid width and bow up to 5.3 mm toward the screen (EST). Check on the first build that it doesn't brush the screen; raise `bar_back_gap` if it does.

## Key numbers (113.8 in, from `out/design_check.md`)

- Travel needed 192.2 mm (181.7 plus 3.5 mm overlap and a 7 mm park gap that tucks the bar under the box edge); available 293 mm on a 400 mm track, so this track covers screens to about 173 in.
- **135 in screen:** set `diag_in = 135, bar_back_gap = 11, module_pad = 3, park_gap = 8, roller_gap = 6, box_h = 61, turns_top = 5, current_bot = 0.7` and rebuild. That passes every check, and every mechanism print comes out identical, so the tracks, motors, belts, springs, axles and mechanism prints carry over. Only the hem bar, wire, roller tube, fabric, box, lids and tube ring are new. The border is 66 mm top and bottom, 77 mm at the sides, and the front is 105 mm off the wall. It weighs about 37 kg and needs gas struts of about 155 lb each instead of 120 (EST). For the 300 mm standard unit use 440 mm of extrusion and set `track_len`.
- Torque margin: bottom corners 1.60x at 65% current, top corners 1.75x at 40% (friction taken as 4.5 N per corner, EST). At 135 in the bottom needs 70% for 1.57x.
- Hem bar: 1 x 1.5 x 0.062 in 6063 tube, the same top and bottom, no ballast. Without its wire it would bend 1.7 mm (bottom) and 0.9 mm (top) in the middle; with it, about 0.3 mm either way at worst.
- Fabric tension: top 21 N parked and 27 N masked in, bottom 5 and 10 N, from the same spring wound a different number of turns.
- Mechanism: 61 mm below the image edge at the corners, 72 mm outside it at the sides, about 34 mm in front of the screen face (carriage arms, bar front 33 mm). The border around it: 65 mm top and bottom, 77 mm at the sides, its front 39.5 mm ahead of the screen face.
- Depth: the front of the lids is 102 mm off the wall, including 2 mm of felt. The roller needs its mounting face at least 52 mm behind the screen face (the motors need 42). A 1x3 laid flat gives only 19 mm, and the 1-1/2 in deep tube ring adds the other 38 (57 mm total; `screen_standoff`).
- Hem bar 2563 mm, roller tube 2559 mm, belt 876 mm per corner. The whole frame is 2673 x 1548 mm.

## Inside the rollers and the bars

![cutaway of the spring in the roller and the wire in the bar](out/springs.png)

**Spring.** Each roller has one long torsion spring inside, like a classic roller shade: McMaster 9662K44, 3/4 in wide, 36 in long, used whole. One end grips a cone on the tube's end plug and turns with the roller. The other grips a cone locked to an M8 threaded rod that stands still, because the nut at its end sits in a slot in the corner block. Unrolling the fabric winds the spring up, which also makes the coils grip harder. The coils are open, so they never touch each other, and the axle has a plastic sleeve. The other end of each roller turns on an M8 bolt in the same kind of slot, in the same plug.

The pull is set by how many turns are wound in, about 4.7 N (0.48 kg) for each turn, so the top and bottom use the same parts:

| Roller | Turns wound in when parked | Fabric pull, parked to masked in |
|---|---|---|
| Top (has to hold the bar up when the power is off) | 4.5 (5 at 135 in) | 21 to 27 N |
| Bottom (only has to keep the fabric tight) | 1 | 5 to 10 N |

About one of those turns comes by itself, when you pull the fabric off the roll and up to the bar. So with the fabric still rolled up you wind in 3.5 turns at the top (4 at 135 in) and none at the bottom.

The number of coils (152), and with it the pull per turn, is worked out from the listed straight-pull rate, so it is an estimate. Set the top roller with a luggage scale, not by the count (step 26).

**Which end the spring goes in.** It has to wind up, not open, when the fabric unrolls. A spring wound like a normal screw thread (right-hand) goes in the **bottom-left and top-right** roller ends as seen from the seats. If yours is wound the other way, use the other two ends. The parts are the same.

**Wire.** The bar's own weight and the fabric pull bend it toward its roller. A 1/16 in steel cable is stretched between the bar's ends, 13 mm off center on the roller side. Pulling the ends together off center bends the bar the other way and cancels the sag. An M4 bolt through each bar shoe sets the pull: about 420 N (95 lb) at the bottom and 230 N (52 lb) at the top, 20% of what the cable can take. One turn moves the middle about 0.12 mm. Small pieces of foam press the cable against the bar, so it can't hum. Nothing crosses the screen, so it can't touch the picture or the sound.

**The fabric has to be stuck to the bar in place**, with everything hanging, not sewn into a pocket of even length. The roller sags a little too (the top one 1.9 mm). With even fabric the pull then moves to the ends, and the middle of the top bar just follows its roller down about 1 mm, whatever the wire does (EST). Steps 27 and 28 allow for that.

## Printed belt pulleys

![the printed pulley and idler, cut open](out/pulleys.png)

- **Drive pulley** (`pulley_20T`, 4): sits on the motor shaft with its flat side toward the room. The bore has a flat like the shaft, and an M3 x 6 set screw in a trapped M3 nut takes out the play. With the bottom motor stalled at 65% current the teeth see about 14 N/mm2 and the bore 21. PETG yields near 45.
- **Idler** (`idler_20T`, 4): the same teeth on two 693ZZ ball bearings, on an M3 x 20. The screw's head and a small boss in the corner block touch only the inner rings, so nothing rubs. Running it on the bare screw would save the bearings, but adds about 2 N of drag (EST) and can squeak.
- **Teeth:** the normal GT2 shape with 0.1 mm more room all round (`tooth_gap`). In a test slice with 0.42 mm lines they come out at full height, with about 0.07 mm free on each side of the belt's tooth. That needs the Arachne wall setting, see the print settings below.
- **If they turn out noisy:** a bought 20T pulley with a 5 mm bore fits in the same place (up to 17 mm across), and so does a 20T idler with a 3 mm bore (up to 9 mm wide and 19 mm across).

## The printed box and the tube ring

**The box** wraps the mechanism on three sides. Back and outer edge are one L-shaped section, 3 mm thick; the front is a separate lid, because the roller has to come out the front. It prints as 30 sections and 36 lid pieces: 18 top and bottom sections of 297 mm (H2S), 12 side sections of 227 mm and all the lids (P2S or H2S). The corner sections place the corner blocks, the motor sections place the motor blocks, and cables run through a 12 mm hole in every side joint. The end flanges of the top and bottom sections keep to the back corners, because the roller fills the rest of the box.

**The ring** is the same 1 x 1.5 x 0.062 in aluminum tube as the hem bars, 3 mm inside the image edge. The box, the screen frame, the hinge arms and the gas struts all fasten to the tube, so nothing heavy hangs on a joint between printed sections. That matters: PETG is about 40 times less stiff than aluminum, and it creeps.

How far the bottom edge droops when the screen is held open at 60 deg (frame model, EST):

| Structure | Droop |
|---|---|
| **Printed box on the 0.062 in tube ring** | about 20 mm |
| Printed box on 1/8 in wall tube, same outside size | about 14 mm |
| Printed box with no tube | about 95 mm |

It is elastic and goes away when the screen hangs down. The printed joints hardly change it (18 to 21 mm from perfect joints to none), and the tube sees about 30 MPa, roughly a quarter of its yield.

- **Hinge:** six steel arms (1/8 x 1-1/2 in flat bar, one bend) lie flush in slots in the back of the top sections and screw to the top tube. Their short legs carry two 1-1/2 x 30 in piano hinges, one near each end. The other leaves go under a 1x4 wall ledger, knuckle in front. One long hinge in the middle droops half again as much.
- **Struts:** two 20 in, 120 lb gas struts (12 in closed), behind the screen just inside the side tubes, so they don't show. Wall pivot 205 mm below the hinge line, tube pivot 525 mm below it: 320 mm long closed, 458 mm at 60 deg (EST: check your struts before drilling). They about balance the weight for the first 5 deg, push it open with up to 53 N m near 30 deg, and hold it at 60 deg with about 16 N m to spare. So it needs **two latches at the bottom** and a chain stop at 60 deg. Each strut pushes with up to about 660 N, so its wall bracket has to be tied to studs.
- **Swing:** `build.py` turns everything about the hinge line to 90 deg and checks it against the ledger and the wall: no contact. At 60 deg the highest point is 67 mm above the hinge line, below the top of the ledger. The bottom reaches 1.41 m out from the wall.
- **Weight (EST):** about 32 kg swings, with its center about 0.76 m below the hinge. Holding torque is about 206 N m at 60 deg.
- **Wiring:** cables cross from the box to the space behind the screen through a 12 mm hole in each side tube, one box joint past each motor, clear of the struts. There is 43 mm between the wall and the screen frame: the controller board goes on the left side tube (from the seats), halfway up, and the 24 V supply is a brick outside the screen. Then only the 24 V lead loops across the hinge. See `firmware/wiring/README.md`.
- **Other versions:** `shell_max = 250` prints the whole box on a P2S (34 sections). `flip = False` leaves out the hinge arms, their slots and the ledger; screw the top tube to the studs before the screen goes on. The older wood backing and the Mini V wheel carriage don't fit in the narrower border, so the model no longer builds them; they are in commit 4c11f8d.

## Slide shoe wear life (estimate)

The back shoe springs pull about 2.7 N each, so the shoes run at roughly 0.05 to 0.1 MPa on the slot lips, at or under the igus test pressure. One move (16:9 to scope or back) slides them about 0.2 m. The springs take up the first 0.8 mm of wear, 0.4 mm on each side, with nothing to adjust.

| Shoe material | Wear rate (igus test, anodized Al) | Moves the springs take up | With a 5x real-world penalty | At 3 moves a night |
|---|---|---|---|---|
| PETG (ABS-class data) | about 13 um/km | about 154,000 | about 31,000 | about 28 years |
| iglidur i180 filament | about 0.8 um/km | about 2.5 million | about 500,000 | longer than the rest of the system |

The first version set the preload with the screws alone. That could not work: the shoe neck met the arm after 0.1 mm, and before that one degree of screw turn changed the preload by about 0.3 N. The springs fix both. The design check prints the PETG number (`wear_um_km`, `wear_allow`, `move_len` in `params.py`).

## Read before printing

1. **Print `slot_fit_test` and one `slide_shoe` first.** Slide the shoe into the front slot of your extrusion: it should run freely with no rock before the screw is fitted. The head that grips the belt sits inside the V-slot cavity, and the cavity shape in the model is an estimate from public drawings. Slide the test piece into the end of your extrusion with a belt end in its tunnel (teeth toward the core). It should slide with light drag and the belt should not pull out. It prints standing on its end, like the carriage, so it tests the real fit. If it binds, lower `slot_cavity_w` or `slot_neck_w` in `params.py` and rebuild. This is the main unproven detail of the design (the handoff also flagged it).
2. **Print one `shell_rail` and measure its length.** It should be 297.0 mm. PETG comes out a little short, and nine sections in a row add it up: 0.3% is 8 mm over the top. Work out the percentage and enter it as Shrinkage in the filament settings in Bambu Studio ([how](https://wiki.bambulab.com/en/knowledge-sharing/3d-prints-shrinkage)), then print the rest.
3. **Measure and check** before printing the rest: the roller tube (inside diameter 47.6 mm, `tube_wall`; its ribs have to fit gaps 18 mm wide and 4.5 mm deep, `tube_rib_gap` and `tube_rib_h`; AV Outlet sells a 3 in sample), the screen diagonal (`diag_in`, 113.8) and the frame board thickness (`frame_depth`, 19 mm for a 1x3 laid flat).
4. **Roller springs:** the cones are sized for McMaster 9662K44 (0.59 in inside diameter). Print one `roller_plug` and one `spring_anchor`, check that the spring twists on by hand, and see which way it is wound: held upright next to a normal screw, the same slope means right-hand.
5. **Print one `pulley_20T` and one `idler_20T`** and try them. The belt should drop into the teeth all the way round without rocking or riding up. If it doesn't, raise `tooth_gap` by 0.05. The pulley should push onto the motor shaft by hand (`shaft_fit`; the model assumes 4.5 mm across the shaft's flat, EST) and a bearing should press in with a thumb (`brg_fit`).

## Print settings (Bambu P2S / H2S)

- Black PETG, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40% gyroid. Bumpers in TPU 95A, 100% infill.
- **Box and lids:** same settings but 100% infill (they are only 3 mm thick). Sections print back down, lids face down, both without supports. Use a 5 mm brim on the long sections and keep the printer closed so the corners stay flat.
- **Pulleys and idlers:** 0.12 mm layers, 100% infill, and under Quality set the wall generator to **Arachne**. The teeth are about one line of plastic wide (0.5 mm), and in the test slice Classic left them up to 0.09 mm short and uneven. Print all eight together, so each layer has time to cool: 2 to 3 hours (EST).
- Parts are exported in print orientation. The carriage stands on its end, so its arms, head and slot surfaces print as one outline with no overhangs. The slide shoe prints core side down, so the face that rubs is a clean top surface.
- **Supports:** the motor block needs them (build plate only) under the motor wall and the bumper tab. The motor bolts to the underside of that wall, so clean it up flat; the window in the back lets you pull the supports out. The corner block bridges about 20 mm over the idler slot, and the hinge sections bridge 39 mm over the slot for the steel arm (scrape that bridge flat if it sags). Nothing else needs supports.
- Check the tooth comb in the carriage belt tunnel is clean before fitting the belt.
- **Filament and time (EST):** about 9 kg for the box and lids and 1.2 kg for the mechanism, 11 spools with some spare. About 180 hours at an average 12 mm3/s, so about 4 days with both printers running.

## Assembly

Left and right always mean as seen from the seats. `_L` parts go bottom-left and top-right, `_R` parts bottom-right and top-left. Build the structure first, then the corners, rollers and bars on the bench, then drop them into the box. The springs, the fabric and the wires are set last, with the screen hanging. The full fastener count is in `BOM.md`.

**Structure**

1. **Ring:** cut the tube to 2 x 2513 mm (top and bottom) and 2 x 1361 mm (sides, between the other two). Drill two 12 mm cable holes through the 1-1/2 in faces of each side tube, 514 mm from both ends. Lay it out on a flat floor, get both diagonals equal, and screw a 4 in steel brace into each inside corner.
2. **Strips:** bolt the box sections into four strips with M4 x 16, a washer on each side. Bottom: corner, 7 plain, corner. Top: corner, 3 hinge, 1 plain, 3 hinge, corner. Each side: plain, motor, 2 with a lid rest, motor, plain. The top and bottom strips should be 2673 mm long and drop over the ring; if one is short, put M4 washers between the flanges.
3. Set the ring on blocks at least 60 mm high, because the box edge hangs that far past it. Lay the strips on from behind, top and bottom first, and screw them to the tube with the #8 x 1/2 in flat heads. In the middle of each 10 mm hole in the back, drill 4.5 mm through both walls of the tube.
4. Drop the six hinge arms into their slots and screw each to the top tube with 4 x #10 x 3/4 in flat heads. Push two M4 nuts into the traps behind each arm, with a drop of glue: the roller covers them later.
5. **Screen:** lay the screen face down on padded 2x4s (the box edge hangs 37 mm past the screen face). Set the structure on its back, 3 mm inside the edge all round, and drive #8 x 2 in pan heads through the tube into the screen frame. They reach 13 mm into the 19 mm board. Longer ones would reach the fabric.

**On the bench, each corner** (bottom-right described, the others match)

6. Press a TPU bumper into the top of the corner block, behind the track socket, and one into the tab on the motor block. Push the hall sensor into the pocket in the front of the cheek (the wall with the axle slot), above the slot, flat side toward the room, leads up and back, with a drop of glue. Push four M4 nuts into the back plate and one into the trap below the axle slot.
7. Drop two M5 T-nuts into the track's back slot at the inner end, slide that end into the motor block socket, and fasten from behind through the two driver holes (2 x M5 x 10).
8. Put the motor in from behind through the window, shaft toward the room, and fasten from the front with 4 x M3 x 8. The two lower heads sit in the grooves beside the socket. Slide an M3 nut to the bottom of the slot in the printed pulley, start an M3 x 6 set screw in it, and push the pulley onto the shaft, hub first, until about 1 mm of the shaft sticks out of its flat side.
9. Carriage: glue the 6 x 3 mm magnet into the pocket near the lower end of the back face (check its polarity against the sensor first). Feed one belt end into each end of the head tunnel, teeth toward the core, about 18 mm each. Screw the two front shoes tight with M3 x 8 flat heads (not longer: a 10 mm one hits the track's core). Hang the two back shoes on M3 x 12 cap screws with a spring under each head, only a few turns in.
10. Slide the carriage onto the outer end of the track, head in the inboard slot, shoes in the front and back slots. Turn the back screws in until each spring is about 5 mm long. It should have no play and slide with one finger. A dry PTFE spray on the slot lips helps.
11. Push the outer end of the track into the corner block socket (a slide fit, no screw). Press two 693ZZ bearings into the idler from its cone side, the first one down to the lip (a drop of superglue if one is loose). Run the belt over the pulley and down the outboard slot. Slip the idler into the corner block from the side, inside the loop, flat side toward the room, and fit its axle: M3 x 20 from the front, lock nut pushed up into the trap from the block's outer end. Tighten it just until the idler stops wobbling. It has to spin freely.

**On the bench, each roller**

12. **Axle:** shrink a 3/8 in heat shrink sleeve onto the M8 rod, from 60 to 920 mm from its outer end. Slide the spring anchor on from the inner end, cone first, then thread on an M8 nut until 39 mm of rod sticks out past it. Pull the anchor over the nut, so the nut sits flush in the hex, and lock it with a second nut. Then a small washer, the printed ring with a 608 pressed in (bearing side away from the spring), another small washer and a nut, just snug.
13. **Spring:** slide it over the rod and twist it 4 coils onto the anchor's cone, turning the way that opens the coils. Press a 608 into the outside of an end plug, slide the plug on, and twist the other end of the spring 4 coils onto its cone. Add a small washer and two nuts, the last one flush with the end of the rod, and lock them against each other. The spring should sit at its natural length, not pulled or squeezed.
14. **Tube:** cut it to 2558 mm. It has 4 pairs of ribs inside, and the plugs and the ring have a gap for each pair, so nothing can spin in it. Slide the axle in, ring first, until the plug's flange meets the tube. The ring should be snug: wrap tape around its four pads if it isn't, so it can't rattle. In the other plug goes an M8 x 40 bolt, threaded all the way to the head: small washer, nut tight against the head, small washer, 608. It only sits loose in the bearing until the roller is in its slots. 10 mm from each end, between two pairs of ribs, drill 2.5 mm through the tube into the plug, open the hole in the tube to 3.2 mm, countersink it and drive an M3 x 8 flat head flush, so the plugs can't slide out.
15. **Fabric:** cut it 2559 x 560 mm. Stick one long edge along the tube (it comes with double-sided tape on it), roll it up tight and tape the roll shut.

**On the bench, each bar**

16. **Wire:** strip the vinyl off the last 40 mm at both ends of the cable. Make a loop around a 5 mm dowel pin at each end and crimp it with a 1/16 in oval sleeve. With the cable pulled straight, the pins should be 2450 mm apart, give or take 10.
17. Cut the bar 1 to 2 mm short of 2563 mm. Push an M4 nut and one pin with its loop into a wire block, pull the cable through the bar with a string and slide the block in after it. Cut eight 1 in pieces of 1-1/4 in foam backer rod and push them in with a stick, one about every 300 mm. They squeeze in beside the cable and press it against the narrow wall of the bar that will face the roller. Fit the second block the same way (push the first one further in to get the loop out).
18. Push a bar shoe into each end, open side toward the cable, and run an M4 x 40 hex bolt with a washer through it into the block's nut. Finger tight for now. Blacken the cut ends of the bar with a marker.

**Into the box**

19. Turn the frame face up onto sawhorses, so the modules lie in place while you drive the screws from below. Bolt the four joints where the side strips meet the corners.
20. Drop each corner module in from the front. Corner block: 4 x M4 x 10 flat head from behind into its trapped nuts. The holes set the position, so there is nothing to measure. Motor block: 3 x M4 x 16 flat head from behind, washer and nut in front, finger tight. Pull the block toward the middle of the screen to tension the belt (about 15 to 20 N, a luggage scale works) and tighten. Line the pulley up with the belt and tighten its set screw on the flat of the shaft (1.5 mm key, snug: its nut pulls on a 2 mm printed wall). Run the cables through the holes in the joints and the side tubes to the space behind the screen.
21. Roller: slide the carriages about 100 mm toward the middle of the screen. Drop the roller into the slots of the two corner blocks from the front, nuts flat side up, with the fabric leaving the front of the roll toward the middle of the screen. A right-hand wound spring goes in the bottom-left and top-right end. Lock each end with an M4 x 30 driven from the screen side of the block: it also ties the slot together.
22. Bar: lift it in from the front between the two carriages, cable side toward the roller, and bolt each shoe to its carriage above the bar (2 x M3 x 12, nuts in the carriage pockets). Tape the carriages to their tracks for the lift.

**Hang it**

23. Screw one leaf of each hinge to the bottom edge of the ledger, knuckle at the front. Lay the other leaf on the hinge arms, drill it through from the arms (4.5 mm), countersink it, and bolt it with M4 x 12 flat heads from outside into the trapped nuts. The heads have to sit flush: the leaves close to 0.6 mm apart.
24. With two people, lift it all together (about 31 kg with the ledger, before the lids) and lag the ledger to every stud, 1/4 x 2-1/2 in. Start two lags in the ledger first.
25. Struts, one at each side behind the screen, thick end up. At the wall, lag a 36 in piece of the 1-1/2 in flat bar flat across two studs with a 90 deg ball bracket on it (three #10-32 x 1/4 in screws into tapped holes; longer ones would touch the wall): ball 135 mm below the top image edge and about 55 mm in from the side image edge, so the strut clears the screws of the corner brace. On the side tube, a flat ball bracket on the inside face, 455 mm below the top image edge, with #10-32 x 1-1/2 in screws right through the tube. Fit the chain stop, the latches and felt pads on the back.

**Set the springs, fabric and wires** (screen hanging, lids off, masks about 100 mm in with the motors holding)

26. **Wind the top spring.** With the fabric still taped shut, turn the whole top roll 3.5 turns the way it unrolls (its front moves toward the middle of the screen). Then check the pull: wind a cord around the roll and pull it the same way with a luggage scale until the roll moves. Add or take off turns until it reads **1.7 kg** (one turn is about 0.5 kg). Hold on to it: it spins back if you let go. The bottom roll gets no turns. To check its spring, give it one turn, read about 0.5 kg, and let it back.
27. **Bottom fabric and wire.** Stretch a fishing line along the bar and turn the M4 x 40 at either end (7 mm wrench, from the front) until the middle of the bar lines up, about 10 turns past snug, both ends together (EST). Open the roll, pull off about 270 mm (that winds in the spring) and tape the roll to the box so it can't turn. Put double-sided tape along the bar, bring the fabric up behind it and stick it on from the middle outward, just taut everywhere, then wrap it over the front and around. Free the roll and turn the bolts until the middle is back on the line, up to about 14 turns in all.
28. **Top fabric and wire.** The same, but start with the wire loose. It sits on the upper side of this bar, so it can't lift it, and the bare bar hangs about 1 mm low in the middle. Prop the middle up from the floor until it stands 1 mm **above** the line (1.8 mm at 135 in): the roller gives that much when it starts to pull. Stick the fabric on, free the roll and take the prop away. The middle should now stand a little above the line. Bring it down to the line with the bolts, about 8 turns (EST). If it hangs below the line, the fabric is too long there: stick the middle again, a little tighter.

    Run both masks over the full travel. The middle should stay within about 0.3 mm of the line (EST). Check again after a month, because the cable and the prints settle a little.

**Lids**

29. Bolt the pieces into four strips (11 each for top and bottom, 7 for each side, M3 x 10), superglue the butt joints and sand them flush. Glue the velvet on the face, wrap it round the inner edge and about 15 mm onto the back, and trim it flush at the outer edge. Keep the back of the side lids clear between 22 and 57 mm from the image edge: the carriage passes 2.3 mm behind them.
30. Set the lids on, side lids first, with a piece of thin reclosable fastener (at most 2.5 mm when joined) on each of the 12 lid rests (one on each corner block, four on each side of the box). Through the holes in the outer edge, drill 2.5 mm into the lid flange and drive the M3 x 8 flat heads.

To change the fabric or a spring later: take off that lid (16 screws), move the mask about 100 mm in, hold the roll, peel the fabric off the bar and let the roll turn back slowly. Take out the two M4 x 30 screws and the roller comes out the front. For a motor: take off the side lid, flip the screen up, pull the pulley, and the motor comes out through the window in the back. The corner blocks stay put.

## Electrical and firmware notes (from the doc, not new decisions)

The program and the wiring are in [`firmware/`](../../firmware/README.md).

- One TMC2209 per motor in StealthChop, 24 V, S-curve moves. Bottom motors at 65% current for moves (70% at 135 in), top motors at 40%. The bottom ones hold the mask up through the film, so set the hold current to about 40%: that still holds about twice the load and keeps each motor near 1.5 W, which matters inside a closed PETG box.
- Home each corner slowly on its hall sensor at the 16:9 end (it switches near the park position, before the soft stop), then square the bar by moving each side to its own offset. StallGuard as backup and pinch stop.
- Power cut: the top bar stays up (at least 3 N to spare) and the bottom bar drops onto its TPU bumpers, both safe. The bottom has about 6 N left over after slide friction and motor drag (EST), so check that it does drop. Fit the P6KE27A TVS and bulk capacitor on the 24 V rail and scope the rail on the bench during a drop.
- Bench test one corner first, per the doc: 13 N on the end shoe (15 N at 135 in), 65% current, A-weighted level at 1 m and 3 m, add 6 dB for four motors.

## Known gaps and estimates

- Slot cavity shape (see fit test), the depth of the flat on the motor shaft, the ribs inside the roller tube: all marked EST in `params.py`.
- Printed pulleys: the strength is calculated and the teeth are test sliced, but none has been printed or run yet. Listen for them in the bench noise test.
- Roller springs: the pull per turn and the number of coils are worked out from the listed straight-pull rate. The listing doesn't give a torsion rate or the winding direction, so check both when it arrives. Nobody has tested the grip of the coils on the printed cones yet: wind one on the bench to 6 turns first and see if it slips.
- Wire in the bar: the pull, the turns and the 0.3 mm that is left over are calculated. The fabric's stretch and how evenly it is stuck on matter as much as the wire.
- The box is checked for fit, clashes, screw access and swing, but nothing of it has been printed yet. Its droop, weight, strut size, filament and print time are estimates. Weigh the finished screen before you order struts.
- No rubber motor mounts: the 23 mm shaft is used up by the pulley. If the bench test is too loud, try a thin cork or TPU gasket between each block and the box first. A thin-walled box can ring more than wood did, so put felt strips on the inside of the back too if you hear it.
- Slide shoe wear rates are from igus lab tests (linear stroke on hard anodized aluminum), not from this part. Check the shoes for play after the first month.
- The stand-ins for the extrusion and belt are simplified, so the clearance check skips those contacts on purpose (listed in `build.py`).
