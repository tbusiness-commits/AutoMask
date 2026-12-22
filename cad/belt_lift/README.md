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
| `build.py` | Writes all outputs and runs a clearance check (fails if parts collide) |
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

Each track has two printed wall brackets. The **corner block** at the outer end (below the image for the bottom unit) holds the toothed idler, the bottom 12 mm of a 400 mm 2020 V-slot track, the 608 bearing for the roller end, the spring spool, the park soft stop and the hall home sensor. The **motor block** at the inner end, beside the image and hidden by the side boards, holds the motor (shaft pointing at the audience), the top 30 mm of the track and the far soft stop. The **roller sits behind the parked hem bar**, partly behind the screen face, and the mask fabric runs up behind the bar (4 mm off the screen face) into the bar pocket. That stacking, plus a 1 x 1.5 in hem bar with the carriage riding 6.5 mm high on it, keeps the mechanism within 84 mm of the image edge. The **carriage** wraps the inboard, front and back faces of the track. It rides on four printed **slide shoes**, keys that run under the lips of the front and back slots, and grips both belt ends inside the inboard slot. An M3 countersunk screw through the carriage arm pulls each shoe out against the slot lips; that screw sets the preload and takes up wear. (Set `guide = "wheels"` in `params.py` for the earlier Mini V wheel carriage; the surround then has to sit 10 mm deeper.) The **bar shoe** plugs into the hem bar end and bolts to the carriage. The belt runs inside the two side slots (3.6 mm in, matching the 20T pitch diameter). The top unit is the bottom unit turned 180 deg, so the same parts serve all four corners (left and right hand versions).

## Stealth

- A black velvet surround (MDF boards and printed brackets, see `BOM.md`) covers the roller, motors, corner tracks and the parked bar. At 16:9 the bar sits 2 mm below the box edge, so nothing of the mechanism shows. When masking, only the mask fabric and its velvet-covered bar come out.
- The surround's inner edges stay 5 mm outside the image so the projector can't shadow the image (that holds while the lens sits no more than about 4.5 deg above the top image edge, for example 35 cm above it at a 4.5 m throw; raise `cover_edge_gap` if yours is steeper).
- Everything that can be seen past the trim edges at an angle is black: black anodized V-slot, black PETG parts and shoes, GT2 belt hidden inside the slots, and the bar ends flocked.
- The model is set up for Tyler's current screen: 113.8 in, fabric wrapped around a 1x3 frame laid flat, so there is no border and the image runs to the frame edge. The velvet boards start 5 mm outside the image and form the whole visible border: 87 mm top and bottom (1x6 ripped to 82 mm) and 115 mm at the sides (1x6 ripped to 110 mm). If you add a velvet border to the screen later, set `frame_border`.
- The mask fabric runs 4 mm in front of the screen face where it leaves the roller, so keep the bottom roller springs at their design tension (3.8 N) or above to stop it brushing the screen.
- Side view: fit the optional hardboard returns if any seat looks at the screen from far off to the side.

## Key numbers (113.8 in, from `out/design_check.md`)

- Travel needed 191.7 mm (181.7 plus 3 mm overlap and a 7 mm park gap that tucks the bar under the box edge); available 292 mm on a 400 mm track, so this track covers screens to about 174 in. Tyler's planned 135 in screen needs 225.5 mm, so the same tracks, motors, belts, printed parts and springs carry over; only the width parts (hem bar, roller tube, mask fabric, velvet boards) get recut, and you set `diag_in = 135` and rebuild. For the 300 mm standard unit use 440 mm of extrusion and set `track_len`.
- Torque margin per bottom corner with no spring: 2.07x at 60% current, 2.42x at 70%. Top corner 4.5x at 40%.
- Hem bar: 1 x 1.5 x 0.062 in 6063 tube. Bottom bar sag at mid span (ends free to pivot, worst case) 1.6 mm now and 2.9 mm at 135 in, inside the 3 mm image overlap. The top bar carries a 1/4 in steel rod (7.6 N) so its net load stays as before.
- Fabric tension top 27.9 N, bottom 3.8 N (handoff: 27.4 and 3.7).
- Mechanism: 84 mm below the image edge at the corners, 110 mm outside it at the sides, about 32 mm in front of the screen face (carriage arms, bar front 31 mm). The surround around it: 87 mm top and bottom, 115 mm at the sides, 53.5 mm deep from the screen face (64 mm with the wheel carriage).
- Slide shoes: friction taken as 3.5 N per corner (EST, wheels 2 N), so the bottom torque margin is 1.85x at 60% current. Wear life below.
- Wall depth: the roller needs the wall at least 54 mm behind the screen face (the motors need 44). A 1x3 laid flat gives only 19 mm, so the model spaces the frame 38 mm off the wall on 1x2 cleats on edge (57 mm total; `screen_standoff`). If your hangers already hold the frame 35 mm or more off the wall, set `screen_standoff` to that and skip the cleats.
- Hem bar 2639 mm, roller tube 2559 mm, belt 876 mm per corner.

## Flip-up carrier (Tyler's screen swings up for access)

The screen, both masking units and the velvet surround all mount on one light wooden **carrier** that hangs on top hinges, so the whole system flips up together and nothing has to be realigned afterward.

- **Carrier:** a perimeter frame only, no cross members. 1x6 top and bottom rails (19 x 140 mm) and 1x4 stiles (19 x 89 mm), laid flat. The carrier's front face is the "wall" in the rest of the model: the corner blocks, motor blocks, box brackets and trim standoffs screw into it. The rails reach 53 mm behind the screen frame's top and bottom boards, and the 1x3 frame sits on six 1x2 spacers (on edge, 38 mm, three per rail).
- **Corners:** with no cross members the carrier gets its squareness from the four corner joints and the screen frame bolted across it. Glue and screw each corner (two #8 x 2.5 in) and add a 1/4 in plywood gusset on the back of each corner, about 150 mm on a side; it sits against the wall and doesn't show.
- **Hinge line:** the top edge of the carrier, level with the top of the velvet box (87 mm above the image), with the knuckles 5 mm in front of the carrier face. A 1x4 ledger on the wall above takes the other hinge leaves; screw it into studs. The model uses three strap hinges placed between the box brackets.
- **Swing:** `build.py` turns everything about the hinge line to 90 deg and checks it against the ledger and the wall: no contact. At 60 deg the highest point is 92 mm above the hinge line, so leave about 100 mm (plus the ledger) below the ceiling. At 60 deg the bottom reaches 1.46 m out from the wall.
- **Weight and struts (EST):** about 37 kg swings (about 11 kg of it is the MDF boards and 8 kg the carrier), with its center about 0.78 m below the hinge. Holding torque is about 246 N m at 60 deg and 284 N m at 90 deg. Two gas struts sized for that, plus a chain or strap stop at about 60 deg. Thinner surround boards (6 mm hardboard on a light frame) would cut about 7 kg.
- **Wiring:** mount the ESP32, drivers and supply on the carrier; only the mains or 24 V lead loops across the hinge.
- **Depth:** the carrier adds 19 mm. The screen face sits 76 mm off the wall (19 carrier + 38 spacers + 19 frame).
- Set `flip = False` in `params.py` to go back to blocks screwed straight to the wall.

## Slide shoe wear life (estimate)

The shoes see light loads: about 5 to 8 N each from the bar's offset and the fabric pull, which is roughly 0.1 MPa on the lip contact, about the igus test pressure. One move (16:9 to scope or back) slides them about 0.2 m. After 0.3 mm of wear, give the shoe screws a quarter turn to restore the preload; a shoe can lose about 1 mm before it needs replacing.

| Shoe material | Wear rate (igus test, anodized Al) | Moves before a re-preload | With a 5x real-world penalty | Uses at 3 moves a night |
|---|---|---|---|---|
| PETG (ABS-class data) | about 13 um/km | about 115,000 | about 23,000 | about 7,700 nights before the first quarter turn, 3 adjustments before replacing |
| iglidur i180 filament | about 0.8 um/km | about 1.9 million | about 375,000 | longer than the rest of the system |

So PETG shoes need a quarter turn after roughly 20 years of nightly use, even with a 5x penalty for dust and the rougher slot surface. Print them in iglidur i180 if you have a spool, since it is designed for sliding wear. The design check prints the PETG number (`wear_um_km`, `wear_allow`, `move_len` in `params.py`).

## Read before printing

1. **Print `slot_fit_test` and one `slide_shoe` first.** Slide the shoe into the front slot of your extrusion: it should run freely with no rock before the screw is fitted. The head that grips the belt sits inside the V-slot cavity, and the cavity shape in the model is an estimate from public drawings. Slide the test piece into the end of your extrusion with a belt end in its tunnel (teeth toward the core). It should slide with light drag and the belt should not pull out. If it binds, lower `slot_cavity_w` or `slot_neck_w` in `params.py` and rebuild. This is the main unproven detail of the design (the handoff also flagged it).
2. **Measure and check** before printing the rest: the roller tube inside diameter (`tube_wall`), the screen diagonal (`diag_in`, 113.8), the frame board thickness (`frame_depth`, 19 mm for a 1x3 laid flat) and how far your hangers or cleats hold the frame off the wall (`screen_standoff`, assumed 38 mm).
3. **Springs:** the drums are sized for McMaster 1845N8 (top, 2 per end) and 1845N3 (bottom, 1 per end). If you buy others, set `drum_d_*`, `spring_*` and `coil_id_*` so the design check still shows about 27 N top and 3.7 N bottom.

## Print settings (Bambu P2S / H2S)

- Black PETG, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40% gyroid. Bumpers in TPU 95A, 100% infill.
- Parts are exported in print orientation. The corner and motor blocks print wall side down; give the motor block tree supports (build plate only) under the bumper tab. Everything else prints without supports. 
- The carriage belt tunnel and its tooth comb print as short bridges; check the comb is clean before fitting the belt.
- About 2 kg of PETG for a full set including the surround brackets (solid volume about 1,900 cm3, less with infill).

## Assembly, one corner (bottom-right as seen from the room; the others match)

Left and right always mean as seen from the seats. `_L` parts go bottom-left and top-right, `_R` parts bottom-right and top-left.

1. Press a 608 bearing into the cheek of the corner block. Press or glue an 8 x 30 dowel pin into each roller plug.
2. Screw the corner block to the wall (4 screws) with a level and the image edge as the reference: the cheek's inner face sits 53 mm outside the image edge and the block top 16 mm below it.
3. After step 4: bolt the motor to the motor block (M3 x 8), shaft toward the room. Fit the 20T pulley, hub toward the motor, and do not tighten yet.
4. Drop two M5 T-nuts into the track's back slot at the top end. Slide the top end into the motor block socket and fasten from behind, through the motor wall (2 x M5 x 10), before fitting the motor. Set the bottom end in the corner block socket (a slide fit, no screw) and screw the motor block to the wall through its slotted holes, finger tight.
5. Build the carriage: glue the 5 x 2 mm magnet in the bottom face pocket and feed one belt end into each end of the head tunnel, teeth toward the core, about 18 mm each. Slide the carriage onto the track from the bottom with the head in the inboard slot, sliding the four shoes into the front and back slots at the same time. Fit the four M3 x 10 countersunk screws through the arms into the shoes and turn each until the carriage has no play but still slides by hand with one finger. A dry PTFE spray on the slot lips helps.
6. Run the belt up the inboard slot, over the pulley, down the outboard slot and round the idler, then fit the idler on its M5 x 35 axle through the corner block. Pull the motor block up in its slots to tension the belt (about 15 to 20 N, a luggage scale works) and tighten its three wall screws. Line the pulley up with the belt and tighten its set screws on the D flat.
7. Press TPU bumpers into the corner block shelf (park end) and the motor block tab (far end). Press the hall sensor into its pocket with the leads in the channel.
8. Roller: plug both ends of the tube, screw the spring ends to the drums, slip the coils on the spools, and mount each spool on its M5 x 50 post below the bearing. Wind the springs about one turn of preload with the fabric fully rolled. Lift the roller in so both dowels enter the bearings. The fabric leaves the front of the roll.
9. Hem bar: slide a bar shoe into each end, slide the bar into the fabric pocket (fabric coming up behind the bar), and bolt each shoe to its carriage (2 x M3 x 12, nuts in the carriage pockets). The bar is captured end to end, so cut it 1 to 2 mm short.
10. Cover the bare bar ends (flock sheet or flat black paint).

## Electrical and firmware notes (from the doc, not new decisions)

- One TMC2209 per motor in StealthChop, 24 V, S-curve moves. Bottom motors at 60 to 70% current; they hold current through the film unless the optional 5 to 8 N spring is added later.
- Home each corner on its hall sensor at the 16:9 end, then square the bar by moving each side to its own offset. StallGuard as backup and pinch stop.
- Power cut: the bottom bar drops onto its TPU bumpers (safe direction). Fit the P6KE27A TVS and bulk capacitor on the 24 V rail and scope the rail on the bench during a drop.
- Bench test one corner first, per the doc: 13 N on the end shoe, 60% current, A-weighted level at 1 m and 3 m, add 6 dB for four motors.

## Known gaps and estimates

- Slot cavity shape (see fit test), idler size, pulley belt offset, screen standoff from the wall, tube inside diameter: all marked EST in `params.py`.
- Spring attachment to the drum assumes a screw through the spring end. Adjust once the springs are in hand.
- Slide shoe wear rates are from igus lab tests (linear stroke on hard anodized aluminum), not from this part. Check the shoes for play after the first month.
- The stand-ins for the extrusion, belt and wheels are simplified, so the clearance check skips those contacts on purpose (listed in `build.py`).
