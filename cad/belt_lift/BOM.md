# Belt-lift BOM (both units, 4 corners, 113.8 in screen on a 1x3 wrapped frame)

Prices are what the listings showed in Dec 2026 and change often. Check each listing before ordering. "EST" marks a dimension the CAD assumes but the listing does not state: measure the part and change `params.py`.

## Drive (per the corrected research doc: NEMA 17 direct on a 20T pulley, no gearbox)

| Qty | Part | Seller and listing | Approx. price | CAD notes |
|---|---|---|---|---|
| 4 | NEMA 17 stepper, 0.45 Nm, 2 A, 42 x 42 x 40, 5 mm shaft 23 mm long | StepperOnline [17HS16-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-64ozin-2a-42x40mm-4wires-w-1m-cable-and-connector-17hs16-2004s1) | $9.13 each | Shaft length from the listing. M3 holes on 31 mm square |
| 4 | GT2 20T pulley, 5 mm bore, 6 mm belt | ServoCity [GT2 pinion 20T 5 mm](https://www.servocity.com/2mm-pitch-gt2-pinion-timing-pulley-5mm-bore-20-tooth) or OpenBuilds [GT2 20 tooth](https://openbuildspartstore.com/gt2-2m-timing-pulley-20-tooth/) | ~$5 to $8 | Model is 16 OD x 16 long (Adafruit 1251 size). Slide it on the shaft until the belt lines up with the slot |
| 4 | GT2 20T toothed idler, 5 mm bore, 6 mm belt | Rat Rig [toothed idler 2GT 20T 5 mm](https://us.ratrig.com/3d-printers/v-minion-category/v-minion-parts-accessories/idler-pulley-toothed-for-2gt-20t-5mm-bore-multiple-sizes-and-types.html) | ~$3 to $5 | EST 18 OD x 9 wide; the block slot takes up to 10.2 wide |
| 1 | GT2 6 mm open belt, 5 m (rubber with fiberglass cords, not steel core) | ServoCity [GT2 6 mm, 5 m](https://www.servocity.com/2mm-pitch-gt2-timing-belt-6mm-width-5-meter-cut-length/) | ~$15 | 4 pieces cut to 876 mm (3.50 m total) |
| 4 | 2020 V-slot, **black anodized**, 400 mm precut (no cutting) | eBay [2020 V-slot 400 mm, 10 pack](https://www.ebay.com/itm/226473552904), or OpenBuilds [V-slot 20x20](https://openbuildspartstore.com/v-slot-20x20-linear-rail/) cut to 400 | ~$4 to $8 each | Black, so nothing shows past the trim edge |
| 1 spool (optional) | Slide shoe filament: igus [iglide I180-PF](https://igus.com/product/700), 1.75 mm, 700 g, black (part I180-BL-PF-0175-0700) | igus | check listing | Best wear life; needs an enclosed printer (P2S / H2S are). Black PETG works too, see the README wear table |
| 8 | Back shoe spring, 302 stainless, 10.5 mm long, 5.4 OD, 0.4 wire, 0.49 N/mm | McMaster [2006N203](https://www.mcmaster.com/products/springs/length~10-5-mm/), pack of 5 (buy 2) | check listing | 2 per carriage, squeezed to about 5 mm. Any spring close to this size and rate works |
| 1 | Dry PTFE spray lubricant for the slot lips | any hardware store | ~$8 | Light coat, wipe off excess |
| (wheel option only) 16 | Mini V wheel kit, **black** Delrin (wheel + bearings) | OpenBuilds [Delrin Mini V wheel kit](https://openbuildspartstore.com/delrin-mini-v-wheel-kit/) (black) or Rat Rig [Mini V wheel kit](https://ratrig.com/products/mini-v-wheel-kit) | ~$2 each | Only with `guide = "wheels"` |

## Mask (unchanged from the handoff tape-lift spec)

| Qty | Part | Seller and listing | Approx. price | CAD notes |
|---|---|---|---|---|
| 2 | Roller tube, Rollease 2 in, cut to 2559 mm | AV Outlet [Rollease RTEA5T14](https://www.avoutlet.com/window-treatments/shade-components/tubes/rollease-rtea5t14-2) | ~$5.40/ft | EST inside dia 47.6 (0.0625 in wall). Print one plug first and check the fit; it has an internal spline that may need a notch |
| 2 | Hem bar, 1 x 1.5 x 0.062 in 6063-T52 rectangle tube, 1.5 in tall, cut to 2637 mm (CAD 2639, cut 1 to 2 mm short) | OnlineMetals [aluminum rectangle tube](https://www.onlinemetals.com/en/buy/aluminum-rectangle-tube), part 23220, 144 in | $75.88 each (Dec 2026) | W + 120: the tracks sit 84 mm outside the image. Over 8 ft may ship oversize |
| 3 yd | 54 in black duvetyne 12 oz FR, railroaded | SK Theatrical [54 in duvetyne 12 oz FR](https://www.sktheatricaldraperies.com/shop/product/54-black-duvetyne-12-oz-fr-1604) | ~$9.10/yd | Sewn pocket for the bar, as in the handoff |
| 8 | Constant-force spring, 0.8 lb, 0.312 in wide, 0.005 in thick, ID 0.5 in, 24 in long, 13,000 cycles | McMaster [1845N4](https://www.mcmaster.com/products/constant-force-springs/) | check listing | 2 at every roller end, top and bottom. They are wound opposite ways, which sets the pull: see the README. Clip-on end: snip the clip and punch a 3 mm hole |
| 4 | 608 bearing, 8 x 22 x 7 | any (Amazon, VXB) | ~$1 each | In the corner block cheek |
| 4 | Dowel pin, 8 mm x 30 mm, steel | Zoro [8 x 30 mm dowel pin, 10 pack](https://www.zoro.com/zoro-select-standard-dowel-pin-8-mm-nominal-dia-30-mm-l-steel-10-pk-m390700800030/i/G3424009/) | ~$10 pack | Roller stub axle, slides in from outside; the M3 x 20 locks it |
| 1 | Matte black flocking sheet or paint for the bar ends | Protostar flock sheet or flat black paint | ~$15 | The fabric is W + 40; the last 40 mm of each bar end is bare |

## Velvet surround (hides the whole mechanism)

The surround reads as one black frame 87 mm wide top and bottom and 115 mm at the sides (the 1x3 wrapped screen has no border of its own). Its back face sits 36.5 mm in front of the screen face, just clear of the carriage arms and the block sockets, and its front face 55.5 mm in front. Its inner edges stay 5 mm outside the image, so the projector can't cast a shadow onto the image.

| Qty | Part | Seller and listing | Approx. price | Notes |
|---|---|---|---|---|
| 2 | 1 x 6 primed MDF, 16 ft (actual 19 x 140 mm): from each board one box front, ripped to 82 mm and cut to 2529 mm, and one side trim, ripped to 110 mm and cut to 1592 mm | Home Depot [1 in. x 6 in. x 16 ft. Primed MDF Board](https://homedepot.com/p/1-in-x-6-in-x-16-ft-Primed-MDF-E2E-Board-F36010616/206697946) | ~$25 each | One table saw rip per piece. 4877 mm board = 2529 + 1592 + kerf. At 135 in the box fronts grow to 3147 mm and need their own boards |
| 3 yd | Black velvet or the same 12 oz duvetyne, to wrap the boards (six 220 mm strips across the 54 in width, each long enough for a box front with no seam) | SK Theatrical [54 in duvetyne 12 oz FR](https://www.sktheatricaldraperies.com/shop/product/54-black-duvetyne-12-oz-fr-1604) | ~$9.10/yd | Staple on the back face. Velvet looks deepest beside the image |
| 2 (optional) | 1/8 in hardboard returns, 102 x 1592 mm | Home Depot, any 4 x 8 sheet, ripped | ~$15 | Close the outer sides against side views; wrap or paint flat black |
| 12 + 4 | Printed `box_bracket` (6 per box) and `trim_standoff` (2 per trim) | print | | |
| 48 + 8 | #6 x 3/4 in wood screws (brackets and standoffs into the MDF) | any | | |
| 48 + 8 | #8 x 3/4 in pan head screws (brackets and standoffs into the carrier) | any | | 1.25 in with anchors if you mount straight to a wall |

## Flip-up carrier (whole system swings up on top hinges)

| Qty | Part | Seller and listing | Approx. price | Notes |
|---|---|---|---|---|
| about 8.7 m | 1 x 6 poplar or pine (actual 19 x 140 mm): 2 rails cut to 2749 mm (W + 230) and 2 stiles cut to 1592 mm, half-lapped at the corners | Home Depot or any lumber yard | ~$4 to $6 per ft | Straight boards matter: sight down each one |
| about 8 m | 1 x 2 pine (actual 19 x 38 mm), on edge all the way round: 2 at 2513 mm and 2 at 1373 mm | Home Depot or any lumber yard, 1 in. x 2 in. | ~$1 per ft | Glued and screwed to the carrier. The screen frame sits on it |
| 1 | 1 x 4 poplar or pine (actual 19 x 89 mm), wall ledger, 2749 mm | Home Depot or any lumber yard | ~$3 to $5 per ft | |
| 1 | Steel continuous (piano) hinge, 1-1/2 in open width x 72 in | Home Depot [Everbilt 1-1/2 x 72 in](https://homedepot.com/p/Everbilt-1-1-2-in-x-72-in-Bright-Nickel-Continuous-Hinge-16115/202034032) | check listing | EST: knuckle radius 3 mm in the model. Spreads the strut load over the whole rail |
| 1 pair | Gas struts, 20 in open, 12 in closed, 120 lb, 10 mm ball sockets | RecPro [20 in 120 lb, pair](https://recpro.com/gas-strut-20-and-120lb-for-rv-automotive-and-agricultural-uses-2-or-4-pack/) | $31.95 | Ball studs and brackets not included. EST for a 40 kg swing: weigh the finished screen first |
| 2 | Latches or turn buttons at the bottom of the carrier, plus a chain stop | any | ~$10 | The struts push it open past a few degrees |
| 1 | Felt strip, self adhesive, between the carrier and the wall | any | ~$5 | Stops it buzzing on the wall |
| 40 + 26 | #8 x 1-1/2 in wood screws (carrier to rib, every 200 mm) and #8 x 2-1/2 in (through carrier and rib into the screen frame, every 300 mm, 6 mm counterbores) | any | ~$15 | All from behind. Don't go longer: 3 in would reach the screen fabric |
| 16 | #8 x 3/4 in wood screws + wood glue (half-lap corners) | any | | |
| 1 set | Lag screws for the ledger into studs | any | | |

## Hardware (all four corners)

| Qty | Part | Where |
|---|---|---|
| 8 | M5 drop-in T-nut for 2020 V-slot | Amazon or OpenBuilds (2 per motor block, in the back slot) |
| 8 | M5 x 10 socket head (T-nut screws, from behind through the motor wall) | any |
| 8 | M3 x 10 flat (countersunk) head, black oxide (front slide shoes) | any |
| 8 | M3 x 12 socket head (back slide shoes, under the springs) | any |
| 4 | M5 x 30 socket head + nylock (idler axle, head sunk flush) | any |
| 4 | M5 x 50 + 2 nuts + 2 washers each (spring spool post) | any |
| 16 | M3 x 8 (motor) | any |
| 8 | M3 x 12 + 8 M3 nuts (bar shoe to carriage) | any |
| 4 + 4 | M3 x 6 and M3 x 20 (spring ends to drums; the M3 x 20 also locks the dowel) | any |
| 28 | #8 x 3/4 in pan head (corner and motor blocks to the 19 mm carrier) | any; 4 per corner block, 3 per motor block. 1.25 in with anchors if you mount straight to a wall |

## Homing, soft stops and electronics

| Qty | Part | Seller and listing | Notes |
|---|---|---|---|
| 4 | Hall switch, A3144 or equivalent unipolar, TO-92 | Amazon or AliExpress kits | Silent home sensor at the 16:9 end, on the raised pad in the corner block shelf |
| 4 | Magnet, 6 x 3 mm N52 disc | Amazon or K&J Magnetics | Pocket in the carriage bottom face. Check polarity against the sensor before gluing |
| 8 | Printed TPU 95A bumpers (`bumper.stl`) | print | Soft stop under each carriage at park and over it at full travel |
| 1 | ESP32 DevKit | any | Per the handoff |
| 4 | TMC2209 driver (UART, StealthChop, StallGuard) | BigTreeTech TMC2209 v1.3 or similar | Per the handoff |
| 1 | 24 V fanless supply, about 100 W | Mean Well LRS-100-24 | Fanless keeps the room quiet |
| 1 | TVS diode across the 24 V rail, P6KE27A (23.1 V standoff) | Digikey or Mouser | Back-EMF clamp for a power-cut drop of the bottom bar (doc flag). Scope the rail on the bench |
| 1 | 1000 uF 35 V electrolytic on the driver rail | any | Bulk capacitance next to the drivers |

## Printed parts

See `out/parts_list.md` (generated). All black PETG except the TPU bumpers. About 2 kg of PETG for a full set including the surround brackets.
