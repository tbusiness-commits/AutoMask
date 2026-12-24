# Belt-lift BOM (both units, 4 corners, 113.8 in screen on a 1x3 wrapped frame)

The bought parts come to about $1,490 before tax and shipping. About $170 of that is estimated, because the listing showed no price. Prices are from December 2026 and change often, so check each listing before ordering. "EST" marks a price or a size that is not from a listing: measure the part and change `params.py` if it differs. Cut lengths and screw counts of the box for other settings are in `out/parts_list.md` (generated).

## Drive

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 4 | NEMA 17 stepper motor | [StepperOnline 17HS16-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-64ozin-2a-42x40mm-4wires-w-1m-cable-and-connector-17hs16-2004s1) | 4 | $9.13 each | 0.45 Nm, 2 A, 42 x 42 x 40 mm, 5 mm D shaft. One at each corner. The US warehouse had 18; shipping was $3.50. Shaft 23 mm long, M3 holes on a 31 mm square. |
| 4 | GT2 pulley, 20 tooth | [ServoCity 3422-0005-0020](https://www.servocity.com/2mm-pitch-gt2-pinion-timing-pulley-5mm-bore-20-tooth) | 4 | $7.99 each | 5 mm bore, 6 mm belt. On the motor shafts. The listing gives no outside size: the model has room for 16 mm across and 16 mm long. Hub toward the motor; slide it until the belt lines up with the slot. |
| 4 | GT2 idler, 20 tooth, toothed | [Printed Solid, LDO 20T idler](https://www.printedsolid.com/products/ldo-2gt-20t-idler-with-5mm-bore-for-6mm-belt) | 4 | $3.90 each | 5 mm bore, 6 mm belt. In the corner blocks. The listing gives no outside size: the slot takes up to 10 mm wide and 19 mm across. It was marked last chance. Modelled 18 OD x 9 wide (EST). Rat Rig has [another](https://us.ratrig.com/3d-printers/v-minion-category/v-minion-parts-accessories/idler-pulley-toothed-for-2gt-20t-5mm-bore-multiple-sizes-and-types.html). |
| 3.5 m | GT2 belt, 6 mm wide | [ServoCity 3426-0006-0005](https://www.servocity.com/2mm-pitch-gt2-timing-belt-6mm-width-5-meter-cut-length/) | 1 x 5 m | $14.99 | Rubber with glass cords. Cut 4 pieces of 876 mm. One per corner. No steel core belt. |
| 4 | 2020 V-slot, black, 400 mm | [eBay 226473552904](https://www.ebay.com/itm/226473552904) | 1 pack of 10 | $42.99 | 20 x 20 x 400 mm, black anodized, no cutting. The track at each corner. 4 packs were left. [OpenBuilds](https://openbuildspartstore.com/v-slot-20x20-linear-rail/) sells V-slot too if this one is gone. Black, so nothing shows past the lid edge. |
| 8 | Spring for the back slide shoes | [McMaster 2006N203](https://www.mcmaster.com/products/springs/length~10-5-mm/) | 2 packs of 5 | EST $8 each | 302 stainless, 10.5 mm long, 5.4 mm OD, 0.4 mm wire, 0.49 N/mm. 2 per carriage, under the screw heads. Any spring close to this works. They end up squeezed to about 5 mm. |
| 1 | Dry PTFE spray | [Home Depot, Blaster 16-TDL](https://www.homedepot.com/p/Blaster-9-3-oz-Advanced-Dry-Lube-Spray-Lubricant-16-TDL/202532762) | 1 x 9.3 oz can | $7.98 | A light coat on the V-slot lips. |
| optional | Slide shoe filament | [igus I180-BL-PF-0175-0700](https://igus.com/product/700) |  |  | 1.75 mm, black. Wears best, but black PETG works too. Only worth it if the PETG shoes wear out. Needs an enclosed printer (P2S and H2S are). See the wear table in the README. |

## Rollers, bars and fabric

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 2 | Roller tube, 2 in, with fabric tape on it | [AV Outlet, Rollease RTEA5T14](https://www.avoutlet.com/window-treatments/shade-components/tubes/rollease-rtea5t14-2) | 2 x 9 ft at $5.40 | $48.60 each | Have them cut to 2558 mm (100-11/16 in), it's free. Ask what shipping costs first: over 8 ft can go oversize. 47.6 mm inside by the listing, not counting 4 pairs of ribs. The end plugs and the axle ring leave a gap for each pair, 18 mm wide and 4.5 mm deep. |
| 1 | 3 in sample of the roller tube | [AV Outlet, RTEA5T14-3S](https://www.avoutlet.com/window-treatments/shade-components/tubes/rollease-rtea5t14-3s/) | 1 | EST $5 | Order this first and try a printed end plug in it. The listing doesn't give the size of the ribs inside. |
| 2 | Roller spring | [McMaster 9662K44](https://www.mcmaster.com/products/continuous-length-springs) | 2 lengths of 36 in | EST $15 each | Compression spring stock, 3/4 in OD, 0.08 in wire, 1.3 lb/in, used whole. One inside each roller. Order one first: the listing doesn't say which way it is wound, and its twist rate is calculated. It works as a torsion spring here. The README says which end it goes in. |
| 2 | Threaded rod, M8 x 1 m | [Zoro G3652801](https://www.zoro.com/zoro-select-fully-threaded-rod-m8-125mm-1-m-steel-grade-2-zinc-plated-finish-2373/i/G3652801/) | 2 | $10.15 each | M8 x 1.25, used whole. The axle inside each spring. It stands still. |
| 2 | Heat shrink, 3/8 in x 4 ft | [Zoro G1646668 (NSI)](https://www.zoro.com/nsi-industries-thinwall-shrink-48-38-twhs-375-48/i/G1646668/) | 2 | $11.89 each | Cut to 860 mm. Sleeve on the axle, so the spring can't tick on the thread. |
| 6 | 608-2RS bearing | [eBay 204366987316](https://ebay.com/itm/204366987316) | 1 pack of 10 | $6.97 | 8 x 22 x 7 mm. 3 per roller. |
| 10 | Small washer, 8 mm hole | [Walmart 1903955500 (Uxcell)](https://www.walmart.com/ip/1903955500) | 1 x 16 washers | $9.49 | 8.5 x 12 x 1 mm (skateboard speed washer). Between the nuts and the bearings. Normal M8 washers are too wide and rub on the seals. |
| 5 | Aluminum tube, 1 x 1.5 x 0.062 in | [OnlineMetals 23220](https://www.onlinemetals.com/en/buy/aluminum-rectangle-tube) | 5 lengths of 144 in | $75.88 each | 6063-T52. Hem bars: 2 at 2561 mm. Ring in the box: 2 at 2513 mm and 2 at 1361 mm. 2 for the bars and 3 for the ring. The two short sides come from one length. Ask what freight costs first. The bars are 2563 mm in the CAD: cut them 1 to 2 mm short. A 1/8 in wall for the ring cuts the droop at the bottom from about 20 to 14 mm and adds about 3.6 kg (EST). |
| 5.1 m | Wire for the bars, 1/16 in | [Home Depot, Everbilt 811062](https://homedepot.com/p/Everbilt-1-16-in-x-50-ft-Galvanized-Vinyl-Coated-Steel-Wire-Rope-811062/300019543) | 1 x 50 ft | $30.34 | 7x7 steel, vinyl coated to 3/32 in, 480 lb. Cut 2 at 2.55 m, loops included. One in each bar, to take out the sag. Pulled to about 95 lb at most. 3.0 m per bar at 135 in. Lawson [1439135](https://www.lawsonproducts.com/products/wire-rope-steel-vinyl-coated-7x7-1-16-480-lbs-breaking-strength-1439135) is the same cable. |
| 4 | Aluminum sleeve for 1/16 in wire | [Home Depot, Everbilt 42574](https://www.homedepot.com/p/Everbilt-1-16-in-Aluminum-Ferrules-10-Pack-42574/205887624) | 1 pack of 10 | $5.98 | One crimped on each loop. |
| 4 | Dowel pin, 5 x 16 mm | [Zoro G3133855](https://www.zoro.com/zoro-select-standard-dowel-pin-5-mm-nominal-dia-16-mm-l-hardened-steel-50-pk-dp5005016-050p1/i/G3133855/) | 1 pack of 50 | $10.45 | Hardened steel. 17 mm fits too. Holds each wire loop in its block. Or cut four from 5 mm steel rod. |
| 0.5 m | Foam backer rod, 1-1/4 in | [McMaster 77605T116](https://www.mcmaster.com/products/backer-rods/diameter~1-1-4/) | 1 x 16 yd | EST $20 | Closed cell, black. Cut 16 pieces of 1 in. 8 per bar, so the wire can't hum. A hardware store has it by the foot. |
| 5 yd | Black duvetyne, 12 oz FR, 54 in wide | [SK Theatrical, 12 oz FR](https://www.sktheatricaldraperies.com/shop/product/54-black-duvetyne-12-oz-fr-1604) | 5 yd | $8.90/yd | 2 masks of 2559 x 560 mm. 5 yd is their minimum and the masks take 3. The rest is spare, or covers the lids instead of the velvet. No sewing: it sticks to the tube and the bar. |
| 11 m | Double-sided cloth tape, 1 in | [Any, for example Uline S-14668](https://www.uline.com/Product/Detail/S-14668/Double-Sided-Tape/Uline-Double-Sided-Carpet-Tape-1-x-36-yds) | 1 roll | EST $14 | Fabric to the bars, two strips on each. Uline sells at least 3 rolls at $14, so a hardware store is cheaper. |

## Printed box and lids

The box and lids read as one black frame 65 mm wide top and bottom and 77 mm at the sides, 39.5 mm deep in front of the screen face and 102 mm off the wall. The tube ring inside it comes from the aluminum tube under "Rollers, bars and fabric".

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 11 kg | Black PETG filament | [Bambu Lab PETG HF refill](https://us.store.bambulab.com/pages/bambu-filament) | 11 x 1 kg | $13.99 each | Black. 9 kg for the box and lids, the rest for the mechanism (EST, printed solid). $13.99 needs 6 rolls or more, a single one was $19.99. The store page had no date, so check it at checkout. Use one brand for the whole box, so it all shrinks the same. |
| 4 | Corner brace, 4 in | [Home Depot, Everbilt 24376](https://www.homedepot.com/p/Everbilt-2-Pack-4-in-Zinc-Plated-Heavy-Duty-Corner-Brace-24376/327600345) | 2 packs of 2 | $8.98 each | Zinc, heavy duty. Inside corners of the tube ring. |
| 12 pairs | Thin reclosable fastener dots | [eBay 186301672684 (VELCRO)](https://ebay.com/itm/186301672684) | 1 pack of 56 | $6.23 | VELCRO Brand Thin, 3/8 in dots. At most 2.5 mm thick when joined. Holds the inner edge of the side lids. Normal hook and loop is 4 mm: too thick. This listing gives no thickness; 3M Dual Lock SJ4570 is 1.7 mm. |
| 3 yd | Black velvet, 44 in wide | [Hobby Lobby Triple Velvet, black](https://www.hobbylobby.com/Fabric-Sewing/Special-Occasion-Fabrics/Velvet-Fabric/Triple-Velvet-Fabric/p/45441) | 3 yd | $18.99/yd | 2 strips of 90 x 2530 mm and 2 strips of 100 x 1550 mm, cut along the length. The face of the lids, no seams. The spare duvetyne would cover them too, but velvet looks deeper beside the image. |
| 1 | Spray adhesive | [Home Depot, 3M Super 77](https://www.homedepot.com/p/3M-14-1-oz-Super-77-Multipurpose-Spray-Adhesive-77-NAT/332102322) | 1 x 14.1 oz can | $13.98 | Velvet to the lids. |
| 1 | Superglue | Any hardware store | 1 bottle | EST $5 | Lid joints, magnets, hall sensors and trapped nuts. |

## Hinge and struts (the whole screen swings up)

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 3 | Steel flat bar, 1/8 x 1-1/2 x 36 in | [Zoro G407044499](https://zoro.com/zoro-select-0125-x-15-carbon-steel-rectangle-bar-commercial-quality-hot-rolled-10001360/i/G407044499) | 4 (sold in twos) | $7.59 each | One bar makes the 6 hinge arms (109 mm each, one 90 degree bend, see hinge_arm.step). Two stay whole. The two whole ones are the wall plates for the struts. Home Depot has the same bar at $24.75. Each arm has 4 countersunk #10 holes and 2 holes of 4.4 mm (`out/step/hinge_arm.step`). |
| 2 | Piano hinge, 1-1/2 x 30 in | [Home Depot, Everbilt 15175](https://www.homedepot.com/p/Everbilt-1-1-2-in-x-30-in-Bright-Nickel-Continuous-Hinge-15175/202034057) | 2 | $10.98 each | Steel, screws included. Between the hinge arms and the wall ledger. Its own screws go into the ledger. The model assumes a knuckle radius of 3 mm (EST). |
| 1 | 1 x 4 board, 10 ft | [Home Depot 0018492 (poplar)](https://homedepot.com/p/1-in-x-4-in-x-10-ft-S4S-Poplar-Board-0018492/202089160) | 1 | EST $28 | Cut to 2673 mm. An 8 ft board is too short. The wall ledger. It shows above the screen, so paint it. |
| 2 | Gas struts, 20 in, 120 lb | [RecPro 20 in 120 lb](https://recpro.com/gas-strut-20-and-120lb-for-rv-automotive-and-agricultural-uses-2-or-4-pack/) | 1 pair | $31.95 | 20 in open, 12 in closed, 10 mm ball sockets. Order last. The size is worked out for 32 kg (EST), so weigh the finished screen first. About 155 lb at 135 in (EST). |
| 2 | Flat bracket with 10 mm ball stud | [McMaster 9512K91](https://www.mcmaster.com/product/9512K91/) | 2 | EST $6 each | 1.45 x 2.25 in plate, three #10 holes. Inside face of each side tube. |
| 2 | 90 degree bracket with 10 mm ball stud | [McMaster 9512K92](https://www.mcmaster.com/products/90-gas-spring-mounts) | 2 | EST $6 each | 1.5 x 2 in, three #10 holes. On the wall plates. |
| 2 + 1 | Latches and a stop chain | Any hardware store | 1 set | EST $10 | The latches hold the bottom shut against the struts. The chain stops the swing at 60 degrees. |
| 1 | Felt pads, 2 mm thick | Any hardware store | 1 pack | EST $5 | Self adhesive. On the back of the box, so it can't buzz on the wall. Heavy duty pads are 5 mm: too thick. |

## Screws, nuts and washers (whole build)

Everything here except the T-nuts is one [Bolt Depot](https://boltdepot.com/) order. The counts cover the whole build, with a few spares in the "Buy" column.

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 16 | M3 x 8 socket head screw | [Bolt Depot 13635](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 20 | $0.11 each | Black. Motors to the motor blocks. |
| 32 | M3 x 10 socket head screw | [Bolt Depot 13636](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 40 | $0.11 each | Black. Lid piece to lid piece. |
| 16 | M3 x 12 socket head screw | [Bolt Depot 13637](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 20 | $0.12 each | Black. 8 for the back slide shoes, 8 for the bars to the carriages. |
| 64 | M3 x 8 flat head screw | [Bolt Depot 13250](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 1 bag of 100 | $8.48 | Black. 60 for the lids, 4 for the roller end plugs. |
| 8 | M3 x 10 flat head screw | [Bolt Depot 13251](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 10 | $0.17 each | Black. Front slide shoes. |
| 40 | M3 nut | [Bolt Depot 4783](https://boltdepot.com/Metric_hex_nuts_Zinc_plated_class_8.8_steel) | 1 bag of 100 | $2.30 | Zinc. 32 for the lids, 8 for the carriages. |
| 88 | M4 x 16 socket head screw | [Bolt Depot 6509](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 1 bag of 100 | $8.88 | Black. Box section to box section. |
| 4 | M4 x 30 socket head screw | [Bolt Depot 6512](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 5 | $0.16 each | Black. Lock the roller axles in their slots. |
| 16 | M4 x 10 flat head screw | [Bolt Depot 13258](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 20 | $0.17 each | Black. Corner blocks to the box. |
| 12 | M4 x 12 flat head screw | [Bolt Depot 13259](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 15 | $0.17 each | Black. Hinge leaves and hinge arms to the box. |
| 12 | M4 x 16 flat head screw | [Bolt Depot 13260](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 15 | $0.19 each | Black. Motor blocks to the box. |
| 4 | M4 x 40 hex bolt, full thread | [Bolt Depot 6045](https://boltdepot.com/Product-Details?F_Units=Metric&Category=Hex_bolts&Subcategory=Tap_bolts&F_Material=Steel&Finish=&Color=&Thread_density=Coarse&Diameter=4mm&Thread_count=&F_Length=40mm) | 5 | $0.22 each | Zinc, 7 mm head. Tightens the wire in each bar. |
| 136 | M4 nut | [Bolt Depot 4784](https://boltdepot.com/Metric_hex_nuts_Zinc_plated_class_8.8_steel) | 2 bags of 100 | $2.54 each | Zinc. 88 box joints, 16 corner blocks, 12 motor blocks, 12 hinge, 4 axle locks, 4 wire bolts. |
| 192 | M4 washer | [Bolt Depot 4525](https://boltdepot.com/Metric_flat_washers_Zinc_plated_steel) | 3 bags of 100 | $1.28 each | Zinc. 176 box joints, 12 motor blocks, 4 wire bolts. The rest are shims for the box strips. |
| 8 | M5 x 10 socket head screw | [Bolt Depot 6519](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_5mm_x_0.8mm) | 10 | $0.13 each | Black. Tracks to the motor blocks, into the T-nuts. |
| 4 | M5 x 30 socket head screw | [Bolt Depot 6525](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_5mm_x_0.8mm) | 5 | $0.19 each | Black. Idler axles. |
| 4 | M5 nylon lock nut | [Bolt Depot 4803](https://boltdepot.com/Product-Details?product=4803) | 5 | $0.09 each | Zinc. Idler axles. |
| 8 | M5 drop-in T-nut for 2020 V-slot | [3D Printing USA, M5 drop-in](https://3dprintingusa.com/a/p/products/m5-drop-in-t-nuts-for-v-slot-20-series-10-pack) | 1 pack of 10 | $4.95 | 2 per motor block, in the back slot of the track. |
| 12 | M8 nut | [Bolt Depot 4788](https://boltdepot.com/Metric_hex_nuts_Zinc_plated_class_8.8_steel) | 15 | $0.06 each | Zinc, 13 mm. 6 per roller, on the axles. |
| 2 | M8 x 40 hex bolt, full thread | [Bolt Depot 6092](https://boltdepot.com/Product-Details?product=6092) | 2 | $0.39 each | Zinc, 13 mm head. Plain end of each roller. The thread has to run all the way to the head. |
| 64 | #8 x 1/2 in flat head self-drilling screw | [Bolt Depot 15911](https://boltdepot.com/Product-Details?product=15911) | 1 bag of 100 | $4.42 | 410 stainless. Box sections to the tube ring. |
| 30 | #8 x 2 in pan head screw | [Bolt Depot 2487](https://boltdepot.com/Sheet_metal_screws_Self_tapping_Phillips_pan_head_Zinc_plated_steel_8) | 35 | $0.12 each | Zinc. Tube ring into the screen's 1x3. Not longer: 2-1/2 in would reach the fabric. |
| 16 | #10 x 3/4 in pan head self-drilling screw | [Bolt Depot 2525](https://boltdepot.com/Product-Details?product=2525) | 20 | $0.09 each | Zinc. Corner braces to the ring. |
| 24 | #10 x 3/4 in flat head self-drilling screw | [Bolt Depot 15919](https://boltdepot.com/Product-Details?product=15919) | 30 | $0.14 each | 410 stainless. Hinge arms to the top tube. |
| 6 | #10-32 x 1-1/2 in pan head screw | [Bolt Depot 1579](https://boltdepot.com/Product-Details?product=1579) | 8 | $0.12 each | Zinc. Flat ball brackets, right through the side tubes. |
| 6 | #10-32 nut | [Bolt Depot 2646](https://boltdepot.com/Product-Details?product=2646) | 8 | $0.05 each | Zinc. For the 1-1/2 in screws. |
| 6 | #10-32 x 1/4 in pan head screw | [Bolt Depot 9249](https://boltdepot.com/Machine_screws_Phillips_pan_head_Zinc_plated_steel_10-32) | 8 | $0.06 each | Zinc. 90 degree ball brackets, into tapped holes in the wall plates. Longer ones would push the plate off the wall. |
| about 20 | 1/4 x 2-1/2 in lag screw | [Bolt Depot 1049](https://www.boltdepot.com/Product-Details.aspx?product=1049) | 20 | $0.20 each | Zinc. 2 in each stud behind the ledger, 1 in each stud behind the wall plates (EST: depends on your studs). |
| about 20 | 1/4 in washer | [Bolt Depot 2976](https://boltdepot.com/SAE_flat_washers_Zinc_plated_steel) | 20 | $0.05 each | Zinc. For the lag screws. |

## Homing and electronics

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 4 | TMC2209 stepper driver | [BIQU, BTT TMC2209](https://biqu.equipment/products/btt-tmc2209-stepper-driver) | 1 pack of 4 | $24.58 | One per motor. |
| 1 | ESP32 board | [Grid Connect, DevKitC-32E](https://www.gridconnect.com/products/esp32-devkitc-32e-wroom-module-development-kit) | 1 | $9.95 | Any ESP32 DevKit works. |
| 1 | 24 V supply, 100 W, fanless | [TRC, Mean Well LRS-100-24](https://www.trcelectronics.com/products/mean-well-lrs-100-24) | 1 | $16.48 | Bare screw terminals, so it needs a cover and an AC cord (see "Not designed yet" below). |
| 1 | 24 V to 5 V converter | [Pololu 2858 (D24V22F5)](https://www.pololu.com/product/2858) | 1 | $26.95 | 5.3 to 36 V in, 5 V 2.5 A out. Runs the ESP32 off the 24 V supply. Any 24 V to 5 V module of 1 A or more works. |
| 4 | Hall switch, A3144 | [eBay 396682475142](https://www.ebay.com/itm/396682475142) | 1 pack of 10 | $7.65 | A3144E, TO-92. Home sensor in each corner block. In the front of the block, above the axle slot, at the 16:9 end. |
| 4 | Magnet, 6 x 3 mm disc | [Apex Magnets, 6 x 3 mm N48](https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets) | 1 pack of 50 | $10.99 | One in each carriage. Check which side the sensor sees before you glue it. N48 gives about 590 gauss at the sensor and it needs 350 (EST). |
| 1 | TVS diode, P6KE27A | [DigiKey P6KE27A](https://www.digikey.ca/en/products/detail/stmicroelectronics/P6KE27A/1038950) | 2 | EST $1.10 each | Listed at CAD 1.51. Across the 24 V rail, for when the power cuts and the bottom bar drops. 23.1 V standoff. Scope the rail on the bench during a drop. |
| 1 | Capacitor, 1000 uF 35 V | [DigiKey ECA-1VM102](https://www.digikey.com/en/products/detail/panasonic-electronic-components/ECA-1VM102/184363) | 1 | EST $1 | 12.5 x 22 mm. On the 24 V rail, next to the drivers. |
|  | Driver board, cables, AC cord, fuse, cover | Not designed yet |  |  | See "Not designed yet" below. |

## Tools

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 1 | Swaging tool for 1/16 in sleeves | [Zoro G0574688 (Prime-Line)](https://zoro.com/primeline-tools-116-in-x-18-in-cable-swage-it-tool-single-pack-gd-52215/i/G0574688) | 1 | $35.19 | Skip it if you have something that crimps 1/16 in sleeves. |
| 1 | Luggage scale | Any | 1 | EST $10 | Reads to 5 kg or more. Sets the spring pull (1.7 kg) and the belt tension. |

## Not designed yet

These are not in the total:

- A carrier board for the four drivers and the ESP32, and something to mount it on behind the screen.
- Cables: 4 wires from each motor (they come with 1 m of cable) and 3 from each hall sensor, plus connectors.
- An AC cord, a fuse and a cover for the 24 V supply. Its screw terminals are bare.
- How a move is started: remote, button or home automation.

## What to order first

1. The 3 in roller tube sample, one roller spring and the V-slot. Print `roller_plug`, `spring_anchor` and `slot_fit_test` and try them on the real parts.
2. Filament for one `shell_rail`. It should come out 297.0 mm long: set the shrinkage from that one.
3. The rest. Ask OnlineMetals and AV Outlet what shipping costs first, because lengths over 8 ft often go as freight.
4. The gas struts last, once the finished screen has been weighed.

## Printed parts

See `out/parts_list.md` (generated): 24 parts, 121 pieces, about 10.2 kg if printed solid. All black PETG except the 8 TPU bumpers (5 g of TPU 95A). The 297 mm box sections need an H2S size bed; everything else fits a P2S.
