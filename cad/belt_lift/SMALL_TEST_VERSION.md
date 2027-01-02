# Small test version: a working belt lift at 28.9 inches

A complete, motorized masking for a 640 x 360 mm picture, to build and debug before buying the material for the 113.8 in one. All structure is 3D printed. The four motors, the controller, the sensors, the power supply and the program are the full-size ones.

![front](out_mini/front.png)

| | |
|---|---|
| ![lids off](out_mini/lids_off.png) | ![swung open on its props](out_mini/open.png) |
| Lids off, both masks out | Swung open, held by the two props |
| ![one corner](out_mini/corner.png) | ![from behind](out_mini/back.png) |
| One corner. Every part of it is full size | From behind: printed frame, controller, stand |

**The corners are not scaled.** A motor, a belt and a fabric roll have the same size on any screen, so a shrunken corner would test nothing. Only the spans between the corners are short. That way each corner part you print, adjust and learn from here is the one for the big screen, and it can move over to it.

It uses the printed joints (keys and lids that click on), because nobody has tried those yet and they need the fewest screws.

| | Small | Full size |
|---|---|---|
| Picture | 640 x 360 mm | 2519 x 1417 mm |
| Outside | 794 x 492 mm, 98 mm deep | 2673 x 1550 mm, 98 mm deep |
| Travel of a mask to 2.39 | 57.6 mm (61 is the most) | 193 mm |
| Weight that swings (EST) | 7.5 kg | 31 kg |
| Fabric pull, parked and masked (EST) | 12 and 17 N, both rollers | 6 to 27 N |
| Printed | 42 parts, 125 pieces, 6.9 kg, about 130 hours (EST) | 9.9 kg |
| Black border | 66 mm top and bottom, 77 mm at the sides, so it looks heavy here | the same |

640 x 360 is about the smallest 16:9 picture that leaves room for two motor blocks above each other at each side.

## What it can and can't show

**It shows:** whether the parts print and fit; the corner module with motor, belt, carriage, slide shoes and sensors; homing and squaring with the real program; noise of a real corner; both rollers with real springs; the box keys and the clicking lids; the order of assembly; cable routes; what happens on a power cut; a roller, a motor or a lid coming out again.

**It can't show:**
- How a 2.5 m mask bar hangs, and the bow that is glued into it. The printed bar bends about 1.4 mm here (EST), and that says nothing about the aluminum one.
- The glue joints in the aluminum bars, ring and rollers.
- Friction and noise on a real aluminum V-slot, as long as the printed track is in. A 168 mm piece of the real one drops in the same place.
- The gas struts, and hinges with 31 kg on them.
- The top spring wound 4 to 6 turns. Here it gets about 1.4. Bench test: wind one of the short springs 2.7 turns on its cones. That is the same torque as the full-size top one at full travel (EST), so it shows if the coils slip.
- The pinch stop level: it depends on speed and load, so it has to be set again.

## What to buy

Everything is from the full-size list ([BOM.md](BOM.md), prices from December 2026, before tax and shipping), in the same packs. About **$440**, and about **$300 of it moves on to the big screen**.

| Part | For the small one | Buy | Price | Moves on? |
|---|---|---|---|---|
| [NEMA 17 motor, 17HS16-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-64ozin-2a-42x40mm-4wires-w-1m-cable-and-connector-17hs16-2004s1) | 4 | 4 at $9.13 | $36.52 | yes |
| [Controller, FYSETC E4](https://www.fysetc.com/products/e4-board-built-in-wi-fi-bluetooth-4-pcs-tmc2209-240mhz-16m-flash) | 1 | 1 | $28.80 | yes |
| [24 V supply, SGA40U24-P1J](https://www.trcelectronics.com/products/mean-well-sga40u24-p1j) | 1 | 1 | $17.63 | yes |
| [DC jack, Pololu 2449](https://www.pololu.com/product/2449) | 1 | 1 | $2.95 | yes |
| [Network cable, 50 ft](https://www.ebay.com/itm/361515587851) | 4 x 0.9 m | 1 | $5.99 | yes, two of the four pieces are the left sensor cables |
| JST-XH plugs, 2.54 mm | 1 kit | 1 | EST $10 | yes |
| [Hall switch A3144](https://www.ebay.com/itm/396682475142) | 4 | pack of 10 | $7.65 | yes |
| [Magnet 6 x 3 mm, N48](https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets) | 4 | pack of 50 | $10.99 | yes |
| [TVS diode P6KE27A](https://www.digikey.ca/en/products/detail/stmicroelectronics/P6KE27A/1038950), [capacitor 1000 uF 35 V](https://www.digikey.com/en/products/detail/panasonic-electronic-components/ECA-1VM102/184363) | 1 each | 2 and 1 | EST $3.20 | yes |
| [GT2 belt, 6 mm](https://www.servocity.com/2mm-pitch-gt2-timing-belt-6mm-width-5-meter-cut-length/) | 4 x 412 mm | 5 m | $14.99 | 3 of the 4 big belts fit in the rest. The big one needs a second roll |
| [693ZZ bearing](https://www.walmart.com/ip/Uxcell-10-Pack-693ZZ-Deep-Groove-Ball-Bearings-3-x-8-x-4mm-Silent-Chrome-Steel-Double-Shield-Bearing-Electric-Motor-Home-Appliances-Industrial-Machin/20102303656) | 8 | pack of 10 | $7.99 | yes |
| [Slide shoe spring](https://www.walmart.com/ip/Compression-Spring-5-mm-OD-0-4-mm-Wire-20-mm-Free-Length-Extension-Spring-for-DIY-Projects-Silver-Tone-Pack-of-10/16536902792) | 4, cut in half | pack of 10 | $7.99 | yes |
| [Dry PTFE spray](https://www.homedepot.com/p/Blaster-9-3-oz-Advanced-Dry-Lube-Spray-Lubricant-16-TDL/202532762) | a little | 1 can | $7.98 | yes |
| [Roller spring, McMaster 9662K44](https://www.mcmaster.com/products/continuous-length-springs) | 2 x 390 mm | 1 length of 36 in | EST $15 | **no**, cut in two |
| [M8 threaded rod, 1 m](https://www.zoro.com/zoro-select-fully-threaded-rod-m8-125mm-1-m-steel-grade-2-zinc-plated-finish-2373/i/G3652801/) | 2 x 499 mm | 1 | $10.15 | **no**, sawn in half |
| [Heat shrink, 3/8 in](https://www.ebay.com/itm/222710969663) | 2 x 385 mm | 10 ft | $9.25 | yes |
| [608-2RS bearing](https://ebay.com/itm/204366987316) | 6 | pack of 10 | $6.97 | yes |
| [Small washer, 8.5 x 12 x 1](https://www.walmart.com/ip/1903955500) | 10 | 16 | $9.49 | yes |
| [Black duvetyne](https://www.sktheatricaldraperies.com/shop/product/54-black-duvetyne-12-oz-fr-1604) | 2 x 680 x 400 mm | 5 yd, their minimum | $44.50 | yes: the big one takes 3 yd |
| Double-sided cloth tape, 1 in | about 4 m | 1 small roll | EST $8 | no, the big roll just covers the big one |
| [Epoxy, BSI-205](https://www.walmart.com/ip/Bob-Smith-Industries-bsi-205-Slow-Cure-30-Min-Epoxy-4-5-oz/291984163) | about 20 ml | 4.5 oz | $15.90 | yes |
| Superglue | a little | 1 | EST $5 | yes |
| White poster board, 22 x 28 in | 640 x 360 mm | 1 | EST $2 | no |
| [PETG, black](https://us.store.bambulab.com/pages/bambu-filament) | 6.9 kg | 8 rolls at $13.99 | $111.92 | 0.85 kg of parts and the last roll |
| TPU 95A | 5 g | any you have | | yes |
| Screws, nuts and T-nuts, below | | | $36.99 | yes |

Not needed yet: any aluminum, steel bar, hinges, struts, ball brackets, corner braces, the 1x4, velvet, lag screws. The printed track replaces the V-slot. If you would rather test on the real one, buy the [10 pack](https://www.ebay.com/itm/226473552904) ($42.99) now: the big screen uses 4, and two of the 6 spares give the four 168 mm pieces.

| Screws ([Bolt Depot](https://boltdepot.com/), part numbers in BOM.md) | Needed | Buy | For |
|---|---|---|---|
| M3 x 8 socket head | 16 | 20 | motors |
| M3 x 12 socket head | 20 | 25 | 8 back slide shoes, 8 bars to carriages, 4 controller board |
| M3 x 20 socket head, M3 lock nut | 4 each | 5 each | idlers |
| M3 x 6 set screw | 4 | 5 | pulleys |
| M3 x 8 flat head | 20 | 25 | 8 front slide shoes, 8 lids, 4 roller plugs |
| M3 nut | 16 | 20 | 8 carriages, 4 pulleys, 4 controller board |
| M4 x 10 flat head | 16 | 20 | corner blocks |
| M4 x 16 flat head, M4 washer | 12 each | 15, bag of 100 | motor blocks |
| M4 x 12 flat head | 4 | 5 | hinge arms |
| M4 x 30 socket head | 10 | 12 | 4 roller axles, 2 hinge pins, 4 posts |
| M4 nut | 42 | bag of 100 | |
| M5 x 12 socket head, [M5 T-nut](https://3dprintingusa.com/a/p/products/m5-drop-in-t-nuts-for-v-slot-20-series-10-pack) | 8 each | 10 each | tracks to motor blocks |
| M8 nut | 12 | 15 | roller axles |
| M8 x 40 hex bolt, full thread | 2 | 2 | plain ends of the rollers |
| #8 x 1/2 in flat head, self-drilling | 42 | bag of 100 | box, hinge and stand |

## Print

[out_mini/parts_list.md](out_mini/parts_list.md) lists all pieces with their settings. `python build_mini.py --zip` packs them into one folder for each setting. Corner parts, box sections and lids take the full-size settings, so they sound and click the same. The foot, post, ledger and prop need the H2S; everything else fits a P2S.

In this order, so a bad fit costs one small part:

1. `slot_fit_test`, one `mini_track`, one `slide_shoe`. The shoe runs freely in the front slot with no rock, and the test piece slides into the slot with a belt end in it. Try them in a piece of real V-slot too, if you have one.
2. One `mini_shell_rail` and one `mini_lid_rail_snap`. The section is 198.5 mm long without its keys (203.5 with them): set the filament shrinkage from it. The lid clicks on by hand and comes off at its inner edge.
3. One `roller_plug`, one `mini_tube_piece` and one `mini_tube_coupler`, then one `pulley_20T` and one `idler_20T` with the belt, a motor and the bearings.
4. All parts of one corner. Build it on the bench (steps 5 to 9) and run it before you print the other three.
5. The rest.

Brims: 8 mm on the tracks, which stand on their ends, and 5 mm on box sections and frame pieces. Supports only under the motor wall of the motor blocks, from the plate.

## Build

Left and right are as seen from the seats. `_R` parts go bottom right and top left, `_L` parts bottom left and top right.

**Frame and box**

1. **Frame.** It is the screen frame and the aluminum ring in one, glued from eight pieces face down on a flat table. The keys run through the whole depth, so each piece goes in from above: epoxy in the slots, then lower it until its face touches the table. First the bottom (`_R` rail, middle, `_L` rail) and the top, then the two sides between them. Both diagonals over the outer corners are 734 mm. Leave it overnight.
2. **Screen.** Cut the poster board to 640 x 360 mm and stick it on the front with double-sided tape.
3. **Box.** Lay the sections back down and lower the keys of each into the slots of the one before: bottom (corner, 2 plain, corner), top (corner, 2 with a hinge slot, corner), sides (2 motor sections each). Lay the strips on the frame from behind, top and bottom first. Drive one #8 x 1/2 in into each countersunk hole (22 in the box). The printed frame has pilot holes, so turn the screws in by hand and stop when they are snug.
4. **Hinge arms.** Into the slots of the two top sections, 4 x #8 x 1/2 in each. Two M4 nuts in the traps behind each arm with a drop of glue, and 2 x M4 x 12 flat heads.

**Each corner, on the bench** (the same as steps 6 to 11 of the full-size [README](README.md#assembly), which has the details)

5. Bumpers into the corner block and the motor block. Hall sensor into its pocket, flat side to the room, with a drop of glue. Four M4 nuts into the back of the corner block, one into the trap below the axle slot.
6. Two T-nuts into the back slot of the track, track into the motor block, 2 x M5 x 12 from behind. Motor in from behind, 4 x M3 x 8 from the front. M3 nut and M3 x 6 set screw in the pulley, pulley on the shaft, hub first.
7. Carriage: magnet (check its polarity against the sensor first), both belt ends into the head, front shoes with M3 x 8 flat heads, back shoes with M3 x 12 and a 10 mm spring under each head.
8. Slide the carriage on the track and turn the back screws in until each spring is about 5 mm long. No play, and it moves with one finger.
9. Track into the corner block. Two 693ZZ in the idler, belt around pulley and idler, idler in with its M3 x 20 and lock nut.

   **Stop here with the first corner.** Wire it up, run it, listen to it at 1 m and 3 m, and change what needs changing before you build the others.

**Each roller, on the bench**

10. **Tube.** Glue three `mini_tube_piece` together with the two couplers, 25 mm into each piece: the plain one at the spring end, the one with the bearing seat at the other joint, its seat toward the spring. Two pieces point the same way and the last one is turned round, so there is a screw hole near both ends. Press a 608 into the seat first.
11. **Axle.** Saw the M8 rod into two of 499 mm and the spring into two of 390 mm. Shrink a 385 mm sleeve onto each rod, starting 27 mm from its outer end. Slide the spring anchor on from the inner end, cone first. Thread on a nut until 63 mm of rod sticks out past it, pull the anchor over it and lock it with a second nut. Add a small washer.
12. **Spring.** Twist it 4 coils onto the anchor and 4 coils onto the cone of an end plug with a 608 in it. Small washer and two nuts at the outer end, the last one flush with the rod, locked against each other.
13. Slide the axle into the tube until its end passes the inner bearing and the plug meets the tube. From the other end, with a 13 mm socket on a 250 mm extension: small washer and nut, just snug. They hold the bearing, so the rod can't rattle in it. The other plug gets a 608, a small washer, an M8 nut and the M8 x 40 bolt. One M3 x 8 flat head through the tube into each plug.
14. **Fabric.** 680 x 400 mm. Tape one long edge along the tube, roll it up and tape the roll shut.

**Bars and final assembly**

15. **Bars.** Glue three `mini_bar_piece` with two pegs, flat on the table against a straight edge. Push a bar shoe into each end **without glue**: the shoes move on to the big one.
16. Corner modules into the box: corner block with 4 x M4 x 10 flat heads from behind, motor block with 3 x M4 x 16, washer and nut, finger tight. Pull the block toward the middle to tension the belt, 15 to 20 N, and tighten. Cables go through the 14 mm hole in the middle of each side of the frame.
17. Masks about 30 mm in. Rollers in from the front, lock each end with an M4 x 30 and its nut. The spring end goes bottom left and top right (for a right-hand wound spring). Bars between the carriages, 2 x M3 x 12 at each end.
18. **Stand.** Screw the two hinge leaves to the ledger from below. Join the post halves with two M4 x 30 each, post into foot (one #8 from the side), ledger onto the posts (four #8 from behind). Or leave the stand away and screw the ledger to a wall through its two big holes.
19. Hang the screen: hinge arms beside the leaves, one M4 x 30 through each pair as the pin, nut on the end.
20. **Controller.** Measure the hole places of your E4 first. The plate has four slots at 45 degrees that fit any hole between 3 and 10 mm in from both edges (EST). Plate onto the bottom frame piece with two #8. The motors' own 1 m cables reach (EST), so **don't cut them**. Only the sensors need a piece of network cable, 0.9 m each. Wiring: [firmware/wiring](../../firmware/wiring/README.md).

**Program, springs, lids**

21. Upload `firmware/small-test.yaml` instead of `automask.yaml`. It is the same program with the small screen size and a travel limit of 59 mm. Check each corner as in [firmware/README.md](../../firmware/README.md), step 6.
22. **Fabric to the bars.** Move the masks 30 mm in and let the motors hold. No roller needs winding by hand here: pull off about 200 mm, tape the roll to the box, stick the fabric to the bar from the middle outward, up behind it and over the front, cut off what is left, and free the roll. That puts one turn in the spring. Pulling on the bar by hand should read about 1.2 kg when parked and 1.7 kg at 2.39 (EST).
23. **Lids.** Superglue the key joints into four strips, `_L` end first, as in [the printed joints section](README.md#second-version-printed-joints). Press the strips on, sides first, until all fingers click. One M3 x 8 flat head at each end of a strip.
24. Run it. To work behind it, swing it up, set a prop in the groove of each foot and hook its lip under the back edge of the box. It stands at 60 degrees. At 90 it only just balances (25 mm to spare, EST), so clamp the feet to the table first.

## What to try, and write down

- **Noise** at 1 m and 3 m: one corner, then four. Printed track against a real piece of V-slot.
- **Fit:** every part that had to be filed, and by how much. Keys (`key_gap`), lids (`clip_bite`, `clip_pull`), shoes, pulley teeth, bearing seats.
- **Order:** every step where a tool or a hand didn't fit.
- **Power cut** at 2.39: the bottom mask drops onto its bumpers, the top one stays up. Look at the 24 V rail with a scope during the drop.
- **Homing** ten times in a row: do both ends of a bar come back to the same place?
- **Pinch stop:** set the speed to 60 mm/s for this. At 100 mm/s the short travel is over almost before the check starts.
- **Springs:** do the coils slip on the cones, also at 2.7 turns on the bench?
- **Service:** take out a roller, a motor and a lid strip, and put them back.
- **A hundred moves** in a row, then check the shoes, the belt tension and the set screws.

Fixes go into `params.py` and `parts.py`, which both versions share, so a fix here is a fix for the big one.

## Moving on to the big screen

Take over: corner blocks, motor blocks, carriages with shoes and springs, bar shoes, bumpers, pulleys, idlers, roller end plugs, spring anchors, motors, bearings, sensors, magnets, controller, supply and all screws. New: box sections (the length differs), lids, tracks (400 mm V-slot), belts, springs, axles, bars, rollers, ring, hinge. Then upload `automask.yaml` and set the ratios from the screen again.

## Files

| Path | What |
|---|---|
| `mini_params.py` | The sizes that differ from `params.py`, and the engineering checks |
| `mini_parts.py` | The printed parts that replace aluminum, steel and wood |
| `build_mini.py` | Writes `out_mini/` and runs all clash, screw, swing and assembly checks. `--check` only checks |
| `render_mini.py` | The pictures |
| `out_mini/` | STL, 3MF, STEP, parts list and design check |

Nothing of this has been printed yet. The checks say that 132 parts clear each other at any travel, swung open and while going together. They don't say how it feels, sounds or wears. That is what the build is for.
