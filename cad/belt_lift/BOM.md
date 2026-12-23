# Belt-lift BOM (both units, 4 corners, 113.8 in screen on a 1x3 wrapped frame)

Prices are what the listings showed in Dec 2026 and change often. Check each listing before ordering. "EST" marks a dimension the CAD assumes but the listing does not state: measure the part and change `params.py`.

## Drive (per the corrected research doc: NEMA 17 direct on a 20T pulley, no gearbox)

| Qty | Part | Seller and listing | Approx. price | CAD notes |
|---|---|---|---|---|
| 4 | NEMA 17 stepper, 0.45 Nm, 2 A, 42 x 42 x 40, 5 mm shaft 23 mm long | StepperOnline [17HS16-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-64ozin-2a-42x40mm-4wires-w-1m-cable-and-connector-17hs16-2004s1) | $9.13 each | Shaft length from the listing. M3 holes on 31 mm square |
| 4 | GT2 20T pulley, 5 mm bore, 6 mm belt | ServoCity [GT2 pinion 20T 5 mm](https://www.servocity.com/2mm-pitch-gt2-pinion-timing-pulley-5mm-bore-20-tooth) or OpenBuilds [GT2 20 tooth](https://openbuildspartstore.com/gt2-2m-timing-pulley-20-tooth/) | ~$5 to $8 | Model is 16 OD x 16 long (Adafruit 1251 size). Slide it on the shaft until the belt lines up with the slot |
| 4 | GT2 20T toothed idler, 5 mm bore, 6 mm belt | Rat Rig [toothed idler 2GT 20T 5 mm](https://us.ratrig.com/3d-printers/v-minion-category/v-minion-parts-accessories/idler-pulley-toothed-for-2gt-20t-5mm-bore-multiple-sizes-and-types.html) | ~$3 to $5 | EST 18 OD x 9 wide; the block slot takes up to 10.2 wide |
| 1 | GT2 6 mm open belt, 5 m (rubber with fiberglass cords, not steel core) | ServoCity [GT2 6 mm, 5 m](https://www.servocity.com/2mm-pitch-gt2-timing-belt-6mm-width-5-meter-cut-length/) | ~$15 | 4 pieces cut to 876 mm (3.50 m total) |
| 4 | 2020 V-slot, **black anodized**, 400 mm precut (no cutting) | eBay [2020 V-slot 400 mm, 10 pack](https://www.ebay.com/itm/226473552904), or OpenBuilds [V-slot 20x20](https://openbuildspartstore.com/v-slot-20x20-linear-rail/) cut to 400 | ~$4 to $8 each | Black, so nothing shows past the lid edge |
| 1 spool (optional) | Slide shoe filament: igus [iglide I180-PF](https://igus.com/product/700), 1.75 mm, 700 g, black (part I180-BL-PF-0175-0700) | igus | check listing | Best wear life; needs an enclosed printer (P2S / H2S are). Black PETG works too, see the README wear table |
| 8 | Back shoe spring, 302 stainless, 10.5 mm long, 5.4 OD, 0.4 wire, 0.49 N/mm | McMaster [2006N203](https://www.mcmaster.com/products/springs/length~10-5-mm/), pack of 5 (buy 2) | check listing | 2 per carriage, squeezed to about 5 mm. Any spring close to this size and rate works |
| 1 | Dry PTFE spray lubricant for the slot lips | any hardware store | ~$8 | Light coat, wipe off excess |

## Rollers, bars and fabric

| Qty | Part | Seller and listing | Approx. price | CAD notes |
|---|---|---|---|---|
| 2 | Roller tube, Rollease 2 in with double-sided tape on it, cut to 2558 mm (100-11/16 in; CAD 2559) | AV Outlet [Rollease RTEA5T14](https://www.avoutlet.com/window-treatments/shade-components/tubes/rollease-rtea5t14-2), cut to size for free | ~$5.40/ft | Listing: 47.6 mm inside, not counting 4 pairs of ribs. The end plugs and the axle ring leave a gap for each pair, 18 mm wide and 4.5 mm deep; the rib size is not listed. Try a printed plug in their [3 in sample](https://www.avoutlet.com/window-treatments/shade-components/tubes/rollease-rtea5t14-3s/) before you print the rest |
| 2 | Roller spring: compression spring stock, 36 in long, 0.75 in OD, 0.08 in wire, 1.3 lb/in, open ends | McMaster [9662K44](https://www.mcmaster.com/products/continuous-length-springs) | check listing | One per roller, used whole, as a torsion spring. The listing doesn't say which way it is wound: see the README for which end it goes in |
| 2 | Threaded rod, M8 x 1.25, 1 m | Zoro [G3652801](https://www.zoro.com/zoro-select-fully-threaded-rod-m8-125mm-1-m-steel-grade-2-zinc-plated-finish-2373/i/G3652801/) | $10.15 each | The axle inside the spring. It stands still. Used whole |
| 2 | Heat shrink tube, 3/8 in, 4 ft | Zoro [NSI TWHS-375-48](https://www.zoro.com/nsi-industries-thinwall-shrink-48-38-twhs-375-48/i/G1646668/) | check listing | Sleeve on the axle, so a coil can never tick on the thread |
| 6 | 608-2RS bearing, 8 x 22 x 7 | Walmart [Uxcell 10 pack](https://www.walmart.com/ip/Uxcell-608-2RS-Deep-Groove-Ball-Bearings-8x22x7mm-Chrome-Steel-ABEC3-Z3-10-Pack/5051430194) | check listing | One in every end plug, one in each axle ring |
| 10 | Small washer, 8 mm hole, 12 to 12.5 mm outside, 1 mm thick (skateboard speed washer) | Walmart [Uxcell skateboard kit](https://www.walmart.com/ip/1903955500), 16 washers of 8.5 x 12 x 1 mm | $9.49 | Between the nuts and the bearings. Normal M8 washers are too wide: they rub on the bearing seals and don't fit the slots |
| 12 + 2 | M8 nut, and M8 x 40 hex bolt | any | | Axles. 13 mm across the flats |
| 2 | Hem bar, 1 x 1.5 x 0.062 in 6063-T52 rectangle tube, 1.5 in tall, cut to 2561 mm (CAD 2563, cut 1 to 2 mm short) | OnlineMetals [aluminum rectangle tube](https://www.onlinemetals.com/en/buy/aluminum-rectangle-tube), part 23220, 144 in | $75.88 each (Dec 2026) | W + 44: the tracks sit 46 mm outside the image. Over 8 ft may ship oversize |
| 5.1 m (17 ft) | Wire in the bars: 1/16 in 7x7 steel cable, vinyl coated to 3/32 in, 480 lb breaking strength | Home Depot [Everbilt 1/16 in x 50 ft](https://homedepot.com/p/Everbilt-1-16-in-x-50-ft-Galvanized-Vinyl-Coated-Steel-Wire-Rope-811062/300019543), or Lawson [1439135](https://www.lawsonproducts.com/products/wire-rope-steel-vinyl-coated-7x7-1-16-480-lbs-breaking-strength-1439135) | $30.34 | One length of about 2.55 m per bar with its loops (3.0 m at 135 in). It is pulled to about 95 lb at most |
| 4 | Oval aluminum sleeve for 1/16 in cable | Home Depot [Everbilt 10 pack](https://www.homedepot.com/p/Everbilt-1-16-in-Aluminum-Ferrules-10-Pack-42574/205887624) | $5.98 | One per loop. Crimp with a swaging tool such as [Prime-Line GD 52215](https://zoro.com/primeline-tools-116-in-x-18-in-cable-swage-it-tool-single-pack-gd-52215/i/G0574688) ($35.19) |
| 4 | Dowel pin, 5 mm x 16 mm, hardened steel | Zoro [50 pack](https://www.zoro.com/zoro-select-standard-dowel-pin-5-mm-nominal-dia-16-mm-l-hardened-steel-50-pk-dp5005016-050p1/i/G3133855/) | $10.45 | Holds a cable loop in its wire block. The listing says 16 mm in one place and 17 in another; either fits |
| 0.5 m | Closed cell foam backer rod, 1-1/4 in | McMaster [backer rods](https://www.mcmaster.com/products/backer-rods/diameter~1-1-4/) or a hardware store | ~$10 | 8 pieces of 1 in per bar, squeezed in beside the cable so it can't hum |
| 3 yd | 54 in black duvetyne 12 oz FR, railroaded | SK Theatrical [54 in duvetyne 12 oz FR](https://www.sktheatricaldraperies.com/shop/product/54-black-duvetyne-12-oz-fr-1604) | ~$9.10/yd | Two pieces of 2559 x 560 mm. No sewing: it sticks to the tube and to the bar |
| 1 roll | Double-sided cloth tape, 1 in | any | ~$10 | Fabric to the bars |

## Printed box, tube ring and lids (replaces the wood backing and the MDF fronts)

The box and lids read as one black frame 65 mm wide top and bottom and 77 mm at the sides, 39.5 mm deep in front of the screen face and 102 mm off the wall. Exact cut lengths and fastener counts for the current settings are in `out/parts_list.md`.

| Qty | Part | Seller and listing | Approx. price | Notes |
|---|---|---|---|---|
| 11 kg | Black PETG: 9 kg for 30 box sections and 36 lid pieces, the rest for the mechanism | GigaParts [Bambu PETG HF black, 1 kg](https://www.gigaparts.com/bambu-lab-petg-hf-black-3d-printer-filament-1-75mm-1kg-spool.html), or any black PETG | ~$22 per kg (out of stock in Dec 2026) | EST at 100% infill. Use one brand and color for the whole box, so it all shrinks the same |
| 3 | Aluminum rectangle tube, 1 x 1.5 x 0.062 in 6063-T52, 144 in: 2 cut to 2513 mm, and 2 at 1361 mm from the third | OnlineMetals [aluminum rectangle tube](https://www.onlinemetals.com/en/buy/aluminum-rectangle-tube), part 23220 | $75.88 each (Dec 2026) | Same stock as the hem bars, so 5 lengths in one order. 1/8 in wall cuts the droop from about 20 to 14 mm and adds about 3.6 kg |
| 4 (2 packs) | 4 in steel corner brace | Home Depot [Everbilt 4 in heavy duty corner brace, 2-pack](https://www.homedepot.com/p/Everbilt-2-Pack-4-in-Zinc-Plated-Heavy-Duty-Corner-Brace-24376/327600345) | check listing | Inside corners of the ring |
| 16 | #10 x 3/4 in self-drilling screw, hex washer or pan head | any | | Corner braces to the ring |
| 64 | #8 x 1/2 in flat head self-drilling screw | any | | Box sections to the ring, from behind. The heads sink into the back |
| 30 | #8 x 2 in pan head wood screw | any | | Through the ring into the screen's 1x3. Don't go longer: 2-1/2 in would reach the fabric |
| 88 | M4 x 16 socket head, nut and 2 washers | any | | Section to section. Buy a few extra washers as shims |
| 32 | M3 x 10 socket head and nut | any | | Lid piece to lid piece |
| 60 | M3 x 8 flat head, black | any | | Lids, from the outer edge. Drill 2.5 mm into the lid flange |
| 12 | Squares of reclosable fastener, about 10 mm | any | | Hold the inner edge of the side lids on their rests |
| 3 yd | Black velvet or the same 12 oz duvetyne, to wrap the lids (four strips along the length: two 90 mm wide for top and bottom, two 100 mm for the sides) | SK Theatrical [54 in duvetyne 12 oz FR](https://www.sktheatricaldraperies.com/shop/product/54-black-duvetyne-12-oz-fr-1604) | ~$9.10/yd | No seams. Glue it on with spray adhesive. Velvet looks deepest beside the image |
| 1 | Superglue for the lid butt joints | any | | |

## Hinge and struts (whole system swings up)

| Qty | Part | Seller and listing | Approx. price | Notes |
|---|---|---|---|---|
| 3 | Steel flat bar, 1/8 x 1-1/2 x 36 in | Home Depot [Everbilt 1-1/2 in x 3 ft x 1/8 in](https://homedepot.com/p/Everbilt-1-1-2-in-x-3-ft-1-8-in-Thick-Plain-Steel-Flat-Bar-0713/332734034) | check listing | One makes the 6 hinge arms: about 109 mm each, bent 90 deg into 97 and 17 mm legs (outside sizes), 4 countersunk #10 holes and 2 holes of 4.4 mm (`out/step/hinge_arm.step`). The other two are the wall plates for the struts |
| 2 | Steel continuous (piano) hinge, 1-1/2 in open width x 30 in | Home Depot [Everbilt 1-1/2 x 30 in](https://www.homedepot.com/p/Everbilt-1-1-2-in-x-30-in-Bright-Nickel-Continuous-Hinge-15175/202034057) | check listing | EST: knuckle radius 3 mm in the model |
| 24 | #10 x 3/4 in flat head self-drilling screw | any | | Hinge arms to the top tube |
| 12 | M4 x 12 flat head and nut | any | | Hinge leaf, arm and box, from outside into nuts trapped in the box |
| 1 | 1 x 4 poplar or pine (actual 19 x 89 mm), wall ledger, 2673 mm | Home Depot or any lumber yard | ~$3 to $5 per ft | The only wood left. It shows above the screen: paint it black or the wall color |
| 1 set | 1/4 x 2-1/2 in lag screws and washers: ledger and strut wall plates into every stud they cross | any | | |
| 1 pair | Gas struts, 20 in open, 12 in closed, 120 lb, 10 mm ball sockets | RecPro [20 in 120 lb, pair](https://recpro.com/gas-strut-20-and-120lb-for-rv-automotive-and-agricultural-uses-2-or-4-pack/) | $31.95 | EST for a 32 kg swing: weigh the finished screen first. At 135 in about 155 lb |
| 2 | Flat bracket with 10 mm ball stud, 1.45 x 2.25 in plate | McMaster [9512K91](https://www.mcmaster.com/product/9512K91/) | check listing | On the inside face of each side tube, with #10-32 x 1-1/2 in screws and nuts |
| 2 | 90 deg bracket with 10 mm ball stud, 1.5 x 2 in | McMaster [9512K92](https://www.mcmaster.com/products/90-gas-spring-mounts) | check listing | On the wall plates |
| 2 | Latches or turn buttons at the bottom edge, plus a chain stop at 60 deg | any | ~$10 | The struts push it open past a few degrees |
| 1 | Felt pads, 2 mm, self adhesive | any | ~$5 | On the back of the box, so it can't buzz on the wall |

## Hardware (all four corners)

| Qty | Part | Where |
|---|---|---|
| 8 | M5 drop-in T-nut for 2020 V-slot | Amazon or OpenBuilds (2 per motor block, in the back slot) |
| 8 | M5 x 10 socket head (T-nut screws, from behind through the motor wall) | any |
| 8 | M3 x 10 flat (countersunk) head, black oxide (front slide shoes) | any |
| 8 | M3 x 12 socket head (back slide shoes, under the springs) | any |
| 4 | M5 x 30 socket head + nylock (idler axle, head sunk flush) | any |
| 16 | M3 x 8 (motor) | any |
| 8 | M3 x 12 + 8 M3 nuts (bar shoe to carriage) | any |
| 4 | M4 x 30 socket head + nut (keeps the roller's axle in its slot) | any |
| 4 | M4 x 40 hex head, fully threaded, 7 mm head, + nut and washer (tightens the wire in the bar) | Zoro [DIN 933, 100 pack](https://zoro.com/zoro-select-class-88-m4-070-hex-head-cap-screw-zinc-plated-steel-40-mm-l-100-pk-m012100400040/i/G0873257), $9.55 |
| 4 | M3 x 8 flat head (end plugs, through the roller tube) | any |
| 16 | M4 x 10 flat head + nut (corner blocks to the box, nuts trapped in the block) | any |
| 12 | M4 x 16 flat head + washer + nut (motor blocks to the box) | any |

## Homing, soft stops and electronics

| Qty | Part | Seller and listing | Notes |
|---|---|---|---|
| 4 | Hall switch, A3144 or equivalent unipolar, TO-92 | Amazon or AliExpress kits | Silent home sensor at the 16:9 end, in the front of the corner block, above the axle slot |
| 4 | Magnet, 6 x 3 mm N52 disc | Amazon or K&J Magnetics | Pocket near the lower end of the carriage's back face. Check polarity against the sensor before gluing |
| 8 | Printed TPU 95A bumpers (`bumper.stl`) | print | Soft stop under each carriage at park and over it at full travel |
| 1 | ESP32 DevKit | any | Per the handoff |
| 4 | TMC2209 driver (UART, StealthChop, StallGuard) | BigTreeTech TMC2209 v1.3 or similar | Per the handoff |
| 1 | 24 V fanless supply, about 100 W | Mean Well LRS-100-24 | Fanless keeps the room quiet |
| 1 | TVS diode across the 24 V rail, P6KE27A (23.1 V standoff) | Digikey or Mouser | Back-EMF clamp for a power-cut drop of the bottom bar (doc flag). Scope the rail on the bench |
| 1 | 1000 uF 35 V electrolytic on the driver rail | any | Bulk capacitance next to the drivers |

## Printed parts

See `out/parts_list.md` (generated). All black PETG except the TPU bumpers. The 297 mm box sections need an H2S size bed; everything else fits a P2S.
