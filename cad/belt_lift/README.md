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

Each track has two printed wall brackets. The **corner block** at the outer end (below the image for the bottom unit) holds the toothed idler, the bottom 12 mm of a 400 mm 2020 V-slot track, the 608 bearing for the roller end, the spring spool, the park soft stop and the hall home sensor. The **motor block** at the inner end, beside the image and hidden by the side boards, holds the motor (shaft pointing at the audience), the top 30 mm of the track and the far soft stop. The **roller sits behind the parked hem bar**, partly behind the screen face, and the mask fabric runs up behind the bar (4 mm off the screen face) into the bar pocket. That stacking, plus a 1 x 1.5 in hem bar with the carriage riding 6.5 mm high on it, keeps the mechanism within 84 mm of the image edge. The **carriage** rides the track on four Mini V wheels (front and back faces) and grips both belt ends inside the inboard slot. The **bar shoe** plugs into the hem bar end and bolts to the carriage. The belt runs inside the two side slots (3.6 mm in, matching the 20T pitch diameter). The top unit is the bottom unit turned 180 deg, so the same parts serve all four corners (left and right hand versions).

## Stealth

- A black velvet surround (MDF boards and printed brackets, see `BOM.md`) covers the roller, motors, corner tracks and the parked bar. At 16:9 the bar sits 2 mm below the box edge, so nothing of the mechanism shows. When masking, only the mask fabric and its velvet-covered bar come out.
- The surround's inner edges stay 5 mm outside the image so the projector can't shadow the image (that holds while the lens sits no more than about 4.5 deg above the top image edge, for example 35 cm above it at a 4.5 m throw; raise `cover_edge_gap` if yours is steeper).
- Everything that can be seen past the trim edges at an angle is black: black anodized V-slot, black Delrin wheels, black PETG parts, GT2 belt hidden inside the slots, and the bar ends flocked.
- The model is set up for Tyler's current screen: 113.8 in, fabric wrapped around a 1x3 frame laid flat, so there is no border and the image runs to the frame edge. The velvet boards start 5 mm outside the image and form the whole visible border: 87 mm top and bottom (1x6 ripped to 82 mm) and 115 mm at the sides (1x6 ripped to 110 mm). If you add a velvet border to the screen later, set `frame_border`.
- The mask fabric runs 4 mm in front of the screen face where it leaves the roller, so keep the bottom roller springs at their design tension (3.8 N) or above to stop it brushing the screen.
- Side view: fit the optional hardboard returns if any seat looks at the screen from far off to the side.

## Key numbers (113.8 in, from `out/design_check.md`)

- Travel needed 191.7 mm (181.7 plus 3 mm overlap and a 7 mm park gap that tucks the bar under the box edge); available 292 mm on a 400 mm track, so this track covers screens to about 174 in. Tyler's planned 135 in screen needs 225.5 mm, so the same tracks, motors, belts, printed parts and springs carry over; only the width parts (hem bar, roller tube, mask fabric, velvet boards) get recut, and you set `diag_in = 135` and rebuild. For the 300 mm standard unit use 440 mm of extrusion and set `track_len`.
- Torque margin per bottom corner with no spring: 2.07x at 60% current, 2.42x at 70%. Top corner 4.5x at 40%.
- Hem bar: 1 x 1.5 x 0.062 in 6063 tube. Bottom bar sag at mid span (ends free to pivot, worst case) 1.6 mm now and 2.9 mm at 135 in, inside the 3 mm image overlap. The top bar carries a 1/4 in steel rod (7.6 N) so its net load stays as before.
- Fabric tension top 27.9 N, bottom 3.8 N (handoff: 27.4 and 3.7).
- Mechanism: 84 mm below the image edge at the corners, 110 mm outside it at the sides, about 42 mm in front of the screen face (front wheels). The surround around it: 87 mm top and bottom, 115 mm at the sides, 64 mm deep from the screen face.
- Wall depth: the roller needs the wall at least 54 mm behind the screen face (the motors need 44). A 1x3 laid flat gives only 19 mm, so the model spaces the frame 38 mm off the wall on 1x2 cleats on edge (57 mm total; `screen_standoff`). If your hangers already hold the frame 35 mm or more off the wall, set `screen_standoff` to that and skip the cleats.
- Hem bar 2639 mm, roller tube 2559 mm, belt 876 mm per corner.

## Read before printing

1. **Print `slot_fit_test` first.** The head that grips the belt sits inside the V-slot cavity, and the cavity shape in the model is an estimate from public drawings. Slide the test piece into the end of your extrusion with a belt end in its tunnel (teeth toward the core). It should slide with light drag and the belt should not pull out. If it binds, lower `slot_cavity_w` or `slot_neck_w` in `params.py` and rebuild. This is the main unproven detail of the design (the handoff also flagged it).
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
3. Bolt the motor to the motor block (M3 x 8), shaft toward the room. Fit the 20T pulley, hub toward the motor, and do not tighten yet.
4. Drop three M5 T-nuts into the track's front slot: one at the bottom end, two at the top. Slide the top end into the motor block socket and fasten (2 x M5 x 10). Set the bottom end in the corner block socket (1 x M5 x 10, left loose) and screw the motor block to the wall through its slotted holes, finger tight.
5. Build the carriage: four Mini V wheels on M5 x 30 (fixed holes at the front, slotted holes at the back). Glue the 5 x 2 mm magnet in the bottom face pocket. Feed one belt end into each end of the head tunnel, teeth toward the core, about 18 mm each. Slide the carriage onto the track from the bottom with the head in the inboard slot, then set the back wheels snug (no wobble, wheel still turns by finger) and tighten.
6. Run the belt up the inboard slot, over the pulley, down the outboard slot and round the idler, then fit the idler on its M5 x 35 axle through the corner block. Pull the motor block up in its slots to tension the belt (about 15 to 20 N, a luggage scale works) and tighten its three wall screws and the bottom T-nut. Line the pulley up with the belt and tighten its set screws on the D flat.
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
- The stand-ins for the extrusion, belt and wheels are simplified, so the clearance check skips those contacts on purpose (listed in `build.py`).
