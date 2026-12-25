# Belt-lift BOM (both units, 4 corners, 113.8 in screen on a 1x3 wrapped frame)

The bought parts come to **about $1,065** before tax and shipping, or **about $1,041 with the two 10% sign-up codes** below. About $105 of that is estimated, because the listing showed no price. Prices are from December 2026 and change often, so check each listing before ordering. "EST" marks a price or a size that is not from a listing: measure the part and change `params.py` if it differs. Cut lengths and screw counts for other settings are in `out/parts_list.md` (generated).

**Two codes before you pay.** Sign up with your email at [Zoro](https://www.zoro.com/coupons-promo-codes/) and for the newsletter at [Speedy Metals](https://www.speedymetals.com/), and each sends a code for 10% off. That is $15.25 at Zoro and $8.24 at Speedy Metals. Zoro leaves some brands out, and it is not confirmed that its code covers the ring tube ($13 of the $15).

**No aluminum part is longer than 6 ft**, so nothing goes by freight and nothing pays the large package fee that UPS charges over 96 in. Only the ledger board is longer (10 ft): get that one at a store.

## Drive

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 4 | NEMA 17 stepper motor | [StepperOnline 17HS16-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-64ozin-2a-42x40mm-4wires-w-1m-cable-and-connector-17hs16-2004s1) | 4 | $9.13 each | 0.45 Nm, 2 A, 42 x 42 x 40 mm, 5 mm D shaft. One at each corner. The US warehouse had 18; shipping was $3.50. Shaft 23 mm long, M3 holes on a 31 mm square. |
| 8 | 693ZZ bearing | [Walmart 20102303656 (Uxcell)](https://www.walmart.com/ip/Uxcell-10-Pack-693ZZ-Deep-Groove-Ball-Bearings-3-x-8-x-4mm-Silent-Chrome-Steel-Double-Shield-Bearing-Electric-Motor-Home-Appliances-Industrial-Machin/20102303656) | 1 pack of 10 | $7.99 | 3 x 8 x 4 mm. 2 in each printed idler. The pulleys and idlers themselves are printed. Shields, not rubber seals, turn easier. See "Printed belt pulleys" in the README. |
| 3.5 m | GT2 belt, 6 mm wide | [ServoCity 3426-0006-0005](https://www.servocity.com/2mm-pitch-gt2-timing-belt-6mm-width-5-meter-cut-length/) | 1 x 5 m | $14.99 | Rubber with glass cords. Cut 4 pieces of 876 mm. One per corner. No steel core belt. |
| 4 | 2020 V-slot, black, 400 mm | [eBay 226473552904](https://www.ebay.com/itm/226473552904) | 1 pack of 10 | $42.99 | 20 x 20 x 400 mm, black anodized, no cutting. The track at each corner. 4 packs were left. [OpenBuilds](https://openbuildspartstore.com/v-slot-20x20-linear-rail/) sells V-slot too if this one is gone. Black, so nothing shows past the lid edge. |
| 8 | Spring for the back slide shoes | [Walmart 16536902792 (Uxcell)](https://www.walmart.com/ip/Compression-Spring-5-mm-OD-0-4-mm-Wire-20-mm-Free-Length-Extension-Spring-for-DIY-Projects-Silver-Tone-Pack-of-10/16536902792) | 1 pack of 10 | $7.99 | 304 stainless, 0.4 mm wire, 5 mm OD, 20 mm long. **Cut 4 of them in half**: 8 springs of 10 mm, about 0.5 N/mm (EST). 2 per carriage, under the screw heads, squeezed to about 5 mm. One line of the listing says 2 mm OD and 0.3 mm wire, so measure them when they arrive. No cutting: [ten of 10 mm](https://www.walmart.com/ip/20048959425) at $10.34. McMaster 2006N203 fits too ($13.66 for 5). |
| 1 | Dry PTFE spray | [Home Depot, Blaster 16-TDL](https://www.homedepot.com/p/Blaster-9-3-oz-Advanced-Dry-Lube-Spray-Lubricant-16-TDL/202532762) | 1 x 9.3 oz can | $7.98 | A light coat on the V-slot lips. |
| optional | Slide shoe filament | [igus I180-BL-PF-0175-0700](https://igus.com/product/700) |  |  | 1.75 mm, black. Wears best, but black PETG works too. Only worth it if the PETG shoes wear out. Needs an enclosed printer (P2S and H2S are). See the wear table in the README. |

## Rollers, bars and fabric

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 2 | Roller tube, 2 in, with fabric tape on it, 6 ft | [AV Outlet, Rollease RTEA5T14-6](https://www.avoutlet.com/window-treatments/shade-components/tubes/rollease-rtea5t14-6) | 2 | $29.19 each | Have them cut to 1820 mm (71-5/8 in), it's free. The spring end of each roller. 47.6 mm inside by the listing, not counting 4 pairs of ribs. The end plugs, the axle ring and the joint leave a gap for each pair, 18 mm wide and 4.5 mm deep. The listing doesn't give the size of the ribs, so try one `roller_plug` and one `roller_joint` in the real tube before you print the others. |
| 2 | Roller tube, 2 in, with fabric tape on it, 3 ft | [AV Outlet, Rollease RTEA5T14-3](https://www.avoutlet.com/window-treatments/shade-components/tubes/rollease-rtea5t14-3) | 2 | $14.60 each | Have them cut to 738 mm (29-1/16 in). The other end of each roller, joined inside with `roller_joint`. At 135 in: 4 ft lengths, cut to 1208 mm. |
| 2 | Roller spring | [McMaster 9662K44](https://www.mcmaster.com/products/continuous-length-springs) | 2 lengths of 36 in | EST $15 each | Compression spring stock, 3/4 in OD, 0.08 in wire, 1.3 lb/in, used whole. One inside each roller. Order one first: the listing doesn't say which way it is wound, and its twist rate is calculated. It works as a torsion spring here. The README says which end it goes in. |
| 2 | Threaded rod, M8 x 1 m | [Zoro G3652801](https://www.zoro.com/zoro-select-fully-threaded-rod-m8-125mm-1-m-steel-grade-2-zinc-plated-finish-2373/i/G3652801/) | 2 | $10.15 each | M8 x 1.25, used whole. The axle inside each spring. It stands still. |
| 2 | Heat shrink, 3/8 in, 860 mm | [eBay 222710969663](https://www.ebay.com/itm/222710969663) | 1 x 10 ft | $9.25 | Free shipping. Two pieces of 860 mm, the rest is spare. Sleeve on the axle, so the spring can't tick on the thread. |
| 6 | 608-2RS bearing | [eBay 204366987316](https://ebay.com/itm/204366987316) | 1 pack of 10 | $6.97 | 8 x 22 x 7 mm. 3 per roller. |
| 10 | Small washer, 8 mm hole | [Walmart 1903955500 (Uxcell)](https://www.walmart.com/ip/1903955500) | 1 x 16 washers | $9.49 | 8.5 x 12 x 1 mm (skateboard speed washer). Between the nuts and the bearings. Normal M8 washers are too wide and rub on the seals. |
| 14 | Aluminum flat bar, 3/16 x 1/2 x 36 in | [Speedy Metals, 6061-T6511](https://speedymetals.com/p-2231-316-x-12-6061-t6511-aluminum-extruded.aspx) | 14 lengths of 36 in | $4.37 each | The edges of both mask bars: 8 x 900, 4 x 760 and 8 x 66 mm. The last two make the 8 x 200 mm in the roller joints. A 36 in length can come out 1/2 in short or long. 17 at 135 in. Zoro G901840665 is the same size at $6.19, sold in twos. |
| 9 | Aluminum tube, 1 x 1.5 x 0.062 x 36 in | [Zoro G005373809](https://www.zoro.com/zoro-select-aluminum-rectangle-tube-36-in-overall-l-23220360/i/G005373809/) | 9 lengths of 36 in | $14.69 each | The ring in the box: 4 x 811, 2 x 891, 2 x 907 and 2 x 454 mm, joined with printed plugs. The longest cuts need at least 910 mm of a stick and the listing gives no tolerance, so measure them when they arrive. 12 at 135 in. |
| 60 to 70 ml | Epoxy, slow cure (30 min) | [Walmart, Bob Smith BSI-205](https://www.walmart.com/ip/Bob-Smith-Industries-bsi-205-Slow-Cure-30-Min-Epoxy-4-5-oz/291984163) | 1 x 4.5 oz | $15.90 | Mask bars and all the joints. The 5 minute kind sets before a bar is in its cradles. You also need 120 grit paper, alcohol, packing tape, fishing line and a few small clamps. |
| 5 yd | Black duvetyne, 12 oz FR, 54 in wide | [SK Theatrical, 12 oz FR](https://www.sktheatricaldraperies.com/shop/product/54-black-duvetyne-12-oz-fr-1604) | 5 yd | $8.90/yd | 2 masks of 2559 x 560 mm. 5 yd is their minimum and the masks take 3. The rest is spare, or covers the lids instead of the velvet. No sewing: it sticks to the tube and the bar. |
| 31 m | Double-sided cloth tape, 1 in | [Any, for example Uline S-14668](https://www.uline.com/Product/Detail/S-14668/Double-Sided-Tape/Uline-Double-Sided-Carpet-Tape-1-x-36-yds) | 1 roll of 36 yd | EST $14 | 11 m for the fabric on the bars, two strips on each, and about 20 m for the velvet on the lids. A 36 yd roll is 33 m, so it just covers both. Uline sells at least 3 rolls at $14, so a hardware store is cheaper. |

## Printed box and lids

The box and lids read as one black frame 66 mm wide top and bottom and 77 mm at the sides, 36 mm deep in front of the screen face and 98 mm off the wall. The aluminum tube for the ring inside it is under "Rollers, bars and fabric".

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 9.8 kg | Black PETG filament | [Bambu Lab PETG HF refill](https://us.store.bambulab.com/pages/bambu-filament) | 11 x 1 kg | $13.99 each | Black. 7.1 kg for the box and lids, 0.9 for the mechanism, 1.8 for the bar cores, joints and glue-up cradles (EST, from test slices at the settings in `out/parts_list.md`). $13.99 needs 6 rolls or more, a single one was $19.99. The store page had no date, so check it at checkout. Use one brand for the whole box, so it all shrinks the same. |
| 4 | Corner brace, 4 in | [Home Depot, Everbilt 24376](https://www.homedepot.com/p/Everbilt-2-Pack-4-in-Zinc-Plated-Heavy-Duty-Corner-Brace-24376/327600345) | 2 packs of 2 | $8.98 each | Zinc, heavy duty. Inside corners of the tube ring. |
| 12 pairs | Thin reclosable fastener dots | [eBay 186301672684 (VELCRO)](https://ebay.com/itm/186301672684) | 1 pack of 56 | $6.23 | VELCRO Brand Thin, 3/8 in dots. At most 2.5 mm thick when joined. Holds the inner edge of the side lids. Normal hook and loop is 4 mm: too thick. This listing gives no thickness; 3M Dual Lock SJ4570 is 1.7 mm. |
| 2 yd | Black velvet, 44 in wide | [Hobby Lobby Triple Velvet, black](https://www.hobbylobby.com/Fabric-Sewing/Special-Occasion-Fabrics/Velvet-Fabric/Triple-Velvet-Fabric/p/45441) | 2 yd | $18.99/yd | The face of the lids. Cut along the length: 2 strips of 90 x 1390 mm and 2 of 90 x 1160 mm for the top and bottom, 2 of 100 x 1560 mm for the sides. That gives one seam at the top and one at the bottom, on the joint where the lids for 135 in go in later. They lie side by side in half the width: keep the rest for those lids. The spare duvetyne would cover them too, but velvet looks deeper beside the image. |
| 1 | Superglue | Any hardware store | 1 bottle | EST $5 | Lid joints, magnets, hall sensors and trapped nuts. |

## Hinge and struts (the whole screen swings up)

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 1 | Steel flat bar, 1/8 x 1-1/2 x 36 in | [Speedy Metals, hot rolled](https://www.speedymetals.com/p-4019-18-x-1-12-hot-rolled-commercial-quality-steel.aspx) | 1 | $4.76 | One bar makes the 6 hinge arms (109 mm each, one 90 degree bend). Each arm has 4 countersunk #10 holes and 2 holes of 4.4 mm (`out/step/hinge_arm.step`). In one order with the aluminum flat bar. |
| 2 | Steel flat bar, 1/8 x 2 x 36 in | [Speedy Metals, hot rolled](https://speedymetals.com/p-4020-18-x-2-hot-rolled-commercial-quality-steel.aspx) | 2 | $8.21 each | Wall plates for the struts, screwed flat across two studs. They are 2 in wide because the holes of the ball bracket are 1-1/2 in apart. |
| 2 | Piano hinge, 1-1/2 x 30 in | [Home Depot, Everbilt 15175](https://www.homedepot.com/p/Everbilt-1-1-2-in-x-30-in-Bright-Nickel-Continuous-Hinge-15175/202034057) | 2 | $10.98 each | Steel, screws included. Between the hinge arms and the wall ledger. Its own screws go into the ledger. The model assumes a knuckle radius of 3 mm (EST). |
| 1 | 1 x 4 board, 10 ft | [Home Depot 0018492 (poplar)](https://homedepot.com/p/1-in-x-4-in-x-10-ft-S4S-Poplar-Board-0018492/202089160) | 1 | EST $28 | Cut to 2673 mm. An 8 ft board is too short. The wall ledger. It shows above the screen, so paint it. |
| 2 | Gas struts, 20 in, 120 lb | [RecPro 20 in 120 lb](https://recpro.com/gas-strut-20-and-120lb-for-rv-automotive-and-agricultural-uses-2-or-4-pack/) | 1 pair | $31.95 | 20 in open, 12 in closed, 10 mm ball sockets. Order last. The size is worked out for 31 kg (EST), so weigh the finished screen first. About 160 lb at 135 in (EST). |
| 2 | Flat bracket with 10 mm ball stud | [McMaster 9512K91](https://www.mcmaster.com/product/9512K91/) | 2 | $2.20 each | 1.45 x 2.25 in plate, three #10 holes. Inside face of each side tube, over a 9 mm hole for the rivet of the stud. |
| 2 | 90 degree bracket with 10 mm ball stud | [McMaster 9512K92](https://www.mcmaster.com/products/90-gas-spring-mounts) | 2 | $2.84 each | 1.5 x 2 in, three #10 holes. On the wall plates. |
| 2 + 1 | Latches and a stop chain | Any hardware store | 1 set | EST $10 | The latches hold the bottom shut against the struts. The chain stops the swing at 60 degrees. |
| 1 | Felt pads, 2 mm thick | Any hardware store | 1 pack | EST $5 | Self adhesive. On the back of the box, so it can't buzz on the wall. Heavy duty pads are 5 mm: too thick. |

## Screws, nuts and washers (whole build)

Everything here except the T-nuts is one [Bolt Depot](https://boltdepot.com/) order. The counts cover the whole build, with a few spares in the "Buy" column.

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 16 | M3 x 8 socket head screw | [Bolt Depot 13635](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 20 | $0.11 each | Black. Motors to the motor blocks. |
| 32 | M3 x 10 socket head screw | [Bolt Depot 13636](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 40 | $0.11 each | Black. Lid piece to lid piece. |
| 16 | M3 x 12 socket head screw | [Bolt Depot 13637](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 20 | $0.12 each | Black. 8 for the back slide shoes, 8 for the bars to the carriages. |
| 4 | M3 x 20 socket head screw | [Bolt Depot 13639](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 5 | $0.13 each | Black. Axles of the printed idlers. |
| 4 | M3 x 6 set screw | [Bolt Depot 8828](https://boltdepot.com/Metric_set_screws_Allen_Cup_point_Alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 5 | $0.13 each | Black, cup point, 1.5 mm key. Printed pulleys to the motor shafts. |
| 72 | M3 x 8 flat head screw | [Bolt Depot 13250](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_3mm_x_0.5mm) | 1 bag of 100 | $8.48 | Black. 60 for the lids, 8 for the front slide shoes, 4 for the roller end plugs. |
| 44 | M3 nut | [Bolt Depot 4783](https://boltdepot.com/Metric_hex_nuts_Zinc_plated_class_8.8_steel) | 1 bag of 100 | $2.30 | Zinc. 32 for the lids, 8 for the carriages, 4 in the printed pulleys. |
| 4 | M3 nylon lock nut | [Bolt Depot 4370](https://boltdepot.com/Product-Details?product=4370) | 5 | $0.06 each | Zinc. Axles of the printed idlers. |
| 88 | M4 x 16 socket head screw | [Bolt Depot 6509](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 1 bag of 100 | $8.88 | Black. Box section to box section. |
| 4 | M4 x 30 socket head screw | [Bolt Depot 6512](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 5 | $0.16 each | Black. Lock the roller axles in their slots. |
| 16 | M4 x 10 flat head screw | [Bolt Depot 13258](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 20 | $0.17 each | Black. Corner blocks to the box. |
| 12 | M4 x 12 flat head screw | [Bolt Depot 13259](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 15 | $0.17 each | Black. Hinge leaves and hinge arms to the box. |
| 12 | M4 x 16 flat head screw | [Bolt Depot 13260](https://boltdepot.com/Metric_socket_flat_head_Class_12.9_alloy_steel_black_oxide_finish_4mm_x_0.7mm) | 15 | $0.19 each | Black. Motor blocks to the box. |
| 132 | M4 nut | [Bolt Depot 4784](https://boltdepot.com/Metric_hex_nuts_Zinc_plated_class_8.8_steel) | 2 bags of 100 | $2.54 each | Zinc. 88 box joints, 16 corner blocks, 12 motor blocks, 12 hinge, 4 axle locks. |
| 188 | M4 washer | [Bolt Depot 4525](https://boltdepot.com/Metric_flat_washers_Zinc_plated_steel) | 3 bags of 100 | $1.28 each | Zinc. 176 box joints, 12 motor blocks. The rest are shims for the box strips. |
| 8 | M5 x 12 socket head screw | [Bolt Depot 6520](https://boltdepot.com/Metric_socket_cap_Class_12.9_alloy_steel_black_oxide_finish_5mm_x_0.8mm) | 10 | $0.13 each | Black. Tracks to the motor blocks, into the T-nuts. 10 mm ones reach only about 0.6 mm into the nut (EST, depends on the T-nut), so take 12. |
| 8 | M5 drop-in T-nut for 2020 V-slot | [3D Printing USA, M5 drop-in](https://3dprintingusa.com/a/p/products/m5-drop-in-t-nuts-for-v-slot-20-series-10-pack) | 1 pack of 10 | $4.95 | 2 per motor block, in the back slot of the track. |
| 12 | M8 nut | [Bolt Depot 4788](https://boltdepot.com/Metric_hex_nuts_Zinc_plated_class_8.8_steel) | 15 | $0.06 each | Zinc, 13 mm. 6 per roller, on the axles. |
| 2 | M8 x 40 hex bolt, full thread | [Bolt Depot 6092](https://boltdepot.com/Product-Details?product=6092) | 2 | $0.39 each | Zinc, 13 mm head. Plain end of each roller. The thread has to run all the way to the head. |
| 88 | #8 x 1/2 in flat head self-drilling screw | [Bolt Depot 15911](https://boltdepot.com/Product-Details?product=15911) | 1 bag of 100 | $4.42 | 410 stainless. 64 for the box sections to the tube ring, 24 for the joints in the ring. 22 of them hold the glue-up cradles first. |
| 30 | #8 x 2 in pan head screw | [Bolt Depot 2487](https://boltdepot.com/Sheet_metal_screws_Self_tapping_Phillips_pan_head_Zinc_plated_steel_8) | 35 | $0.12 each | Zinc. Tube ring into the screen's 1x3. Not longer: 2-1/2 in would reach the fabric. |
| 16 | #10 x 3/4 in pan head self-drilling screw | [Bolt Depot 2525](https://boltdepot.com/Product-Details?product=2525) | 20 | $0.09 each | Zinc. Corner braces to the ring. |
| 24 | #10 x 3/4 in flat head self-drilling screw | [Bolt Depot 15919](https://boltdepot.com/Product-Details?product=15919) | 30 | $0.14 each | 410 stainless. Hinge arms to the top tube. |
| 6 | #10-32 x 1-1/2 in pan head screw | [Bolt Depot 1579](https://boltdepot.com/Product-Details?product=1579) | 8 | $0.12 each | Zinc. Flat ball brackets, right through the side tubes. |
| 6 | #10-32 nut | [Bolt Depot 2646](https://boltdepot.com/Product-Details?product=2646) | 8 | $0.05 each | Zinc. For the 1-1/2 in screws. |
| 6 | #10-32 x 1/4 in pan head screw | [Bolt Depot 9249](https://boltdepot.com/Machine_screws_Phillips_pan_head_Zinc_plated_steel_10-32) | 8 | $0.06 each | Zinc. 90 degree ball brackets, into tapped holes in the wall plates, with a #10 washer under each head. Longer ones would push the plate off the wall. |
| 6 | #10 washer | [Bolt Depot 2975](https://boltdepot.com/SAE_flat_washers_Zinc_plated_steel) | 8 | $0.05 each | Zinc. Under the heads of the 1/4 in screws. |
| about 20 | 1/4 x 2-1/2 in lag screw | [Bolt Depot 1049](https://www.boltdepot.com/Product-Details.aspx?product=1049) | 20 | $0.20 each | Zinc. 2 in each stud behind the ledger, 1 in each stud behind the wall plates (EST: depends on your studs). |
| about 20 | 1/4 in washer | [Bolt Depot 2976](https://boltdepot.com/SAE_flat_washers_Zinc_plated_steel) | 20 | $0.05 each | Zinc. For the lag screws. |

## Homing and electronics

| Need | Part | Seller and part number | Buy | Price | Notes |
|---|---|---|---|---|---|
| 1 | Controller, ESP32 with four TMC2209 | [FYSETC E4](https://www.fysetc.com/products/e4-board-built-in-wi-fi-bluetooth-4-pcs-tmc2209-240mhz-16m-flash) | 1 | $28.80 | Replaces the ESP32 board, four driver sticks, 5 V converter and carrier board. Wiring and the second option: `firmware/wiring/README.md`. |
| 1 | 24 V supply, 40 W, plugs into the wall | [TRC, Mean Well SGA40U24-P1J](https://www.trcelectronics.com/products/mean-well-sga40u24-p1j) | 1 | $17.63 | 5.5 x 2.1 mm plug, 5 ft lead, no cord needed. A move takes about 20 W (EST). No mains wiring, fuse or cover to make. The lead loops over the top hinge and about 2 ft of it is left at the top left corner of the screen, so you need an outlet or an extension cord there. An old 18 to 20 V laptop charger with the same plug should work too: the board takes 12 to 24 V (EST, not tried). |
| 1 | DC jack to screw terminal | [Pololu 2449](https://www.pololu.com/product/2449) | 1 | $2.95 | 5.5 x 2.1 mm. |
| 13 m | Network cable, Cat5e, 50 ft | [eBay 361515587851](https://www.ebay.com/itm/361515587851) | 1 | $5.99 | Free shipping. Two motor extensions and all four sensors, plugs cut off. Two wires for each motor lead: see `firmware/wiring/README.md`. Lengths are EST. |
| 1 kit | JST-XH plugs, 2.54 mm, 2 to 4 pins | Any | 1 | EST $10 | For the motor and sensor plugs on the board. |
| 4 | Hall switch, A3144 | [eBay 396682475142](https://www.ebay.com/itm/396682475142) | 1 pack of 10 | $7.65 | A3144E, TO-92. Home sensor in each corner block. In the front of the block, above the axle slot, at the 16:9 end. |
| 4 | Magnet, 6 x 3 mm disc | [Apex Magnets, 6 x 3 mm N48](https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets) | 1 pack of 50 | $10.99 | One in each carriage. Check which side the sensor sees before you glue it. N48 gives about 590 gauss at the sensor and it needs 350 (EST). |
| 1 | TVS diode, P6KE27A | [DigiKey P6KE27A](https://www.digikey.ca/en/products/detail/stmicroelectronics/P6KE27A/1038950) | 2 | EST $1.10 each | Listed at CAD 1.51. Across the 24 V rail, for when the power cuts and the bottom bar drops. 23.1 V standoff. Scope the rail on the bench during a drop. |
| 1 | Capacitor, 1000 uF 35 V | [DigiKey ECA-1VM102](https://www.digikey.com/en/products/detail/panasonic-electronic-components/ECA-1VM102/184363) | 1 | EST $1 | 12.5 x 22 mm. On the 24 V rail, next to the drivers. |

## Tools

A luggage scale that reads to 5 kg sets the spring pull (1.7 kg) and the belt tension. Borrow one, or hang a bottle with 1.7 liters of water on the cord instead (README, step 26).

## Second version: printed joints

The list above is for the bolted version. The version with printed joints (`out_printed_joints/`, see the README) takes the same parts except for these rows. It has **412 screws, nuts and washers instead of 896** and comes to **about $1,040, $24 less** (about $1,017 with the two codes).

| Part | Bolted | Printed joints | Buy | Saves |
|---|---|---|---|---|
| M4 x 16 socket head screw | 88 | none | 0 | $8.88 |
| M3 x 10 socket head screw | 32 | none | 0 | $4.40 |
| M3 x 8 flat head screw | 72 | 20: 8 for the lids, 8 for the front slide shoes, 4 for the roller end plugs | 25 at $0.16 | $4.48 |
| M4 washer | 188 | 12, motor blocks | 1 bag of 100 | $2.56 |
| M4 nut | 132 | 44: 16 corner blocks, 12 motor blocks, 12 hinge, 4 axle locks | 1 bag of 100 | $2.54 |
| M3 nut | 44 | 12: 8 for the carriages, 4 in the printed pulleys | 15 at $0.05 | $1.55 |
| #8 x 1/2 in flat head self-drilling screw | 88 | 72: 48 for the box to the tube ring, 24 for the joints in the ring | 1 bag of 100 | nothing |

It prints from the same 11 rolls: 9.9 kg instead of 9.8 (EST), with the four test pieces.

The upgrade to 135 in comes to about $402 instead of $410: the 22 extra #8 x 1/2 in are left over from the first bag, and it takes no M4 x 16.

## Not designed yet

Not in the total: something to mount the controller board on behind the screen. Measure the board first.

## Later: from 113.8 in to 135 in

About $410 before tax and shipping, not counting the new screen's own frame and fabric (EST $123 of it; prices per line are in the spreadsheet). What the README section "Upgrade to a bigger screen" comes down to in parts to buy. Everything not listed here stays.

| Need | Part | Why |
|---|---|---|
| 2 | Aluminum tube 1 x 1.5 x 0.062 x 36 in, cut to 2 x 469.3 and 2 x 264 mm | Pieces that go into the ring |
| 17 | Aluminum flat bar 3/16 x 1/2 x 36 in | Both mask bars are new |
| 2 + 2 | Roller tube 2 in, 6 ft and 4 ft, cut to 1820 and 1209 mm | The old rollers are glued together, so they can't be made longer |
| 1 set | Mask fabric, 1 x 4 board 3143 mm long | Full width, so new |
| 1 roll | Double-sided cloth tape, 1 in x 36 yd | The first roll is used up. The velvet stays on the old lids, and the new ones take the offcut |
| 2 | Gas struts, about 160 lb (EST) | Weigh the finished screen first |
| 16 | Printed pieces: 4 `shell_rail_insert`, 2 `shell_side_insert`, 4 `tube_plug`, 6 lids, plus 2 `roller_joint`, 2 `bar_shoe` and the cores of both bars | See `out/upgrade_135/upgrade.md`. With printed joints: 4 `shell_rail_insert_keyed`, 2 `shell_side_insert_keyed`, 4 `lid_rail_insert_snap`, 2 `lid_side_insert_snap`, see `out_printed_joints/upgrade_135/upgrade.md` |

## What to order first

1. The roller tubes, one roller spring and the V-slot. Print `roller_plug`, `roller_joint`, `spring_anchor` and `slot_fit_test` and try them on the real parts. When the belt, a motor and the 693ZZ bearings are there, try one `pulley_20T` and one `idler_20T` before you print the others.
2. Filament for one `shell_rail`. It should come out 297.0 mm long: set the shrinkage from that one. For the version with printed joints, print its four test pieces first (`test_box_key`, `test_box_slot`, `test_lid_key`, `test_lid_slot`, about 80 g).
3. Two or three lengths of the flat bar and the epoxy, for a test joint and the first edge of a mask bar. Then the rest.
4. The gas struts last, once the finished screen has been weighed.

## Printed parts

See `out/parts_list.md` (generated): 38 parts, 181 pieces, about 9.8 kg of plastic (EST), with a print setting for each part. All black PETG except the 8 TPU bumpers (5 g of TPU 95A). The 297 mm box sections need an H2S size bed; everything else fits a P2S. With printed joints it is `out_printed_joints/parts_list.md`: 46 parts, 185 pieces, four of them test pieces, and the same beds (302 mm with the keys).
