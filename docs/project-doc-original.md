# Masking mechanism: options, calcs and current direction (Nov 22 to 26, 2026)

## Status (Nov 26)
- Design #1 (parked as the number one choice, Nov 26): split-belt units. Separate top and bottom units, each with a center motor, split cross-shaft and two short belt loops at its corners. Modular top/bottom, only short tracks at the corners.
- Alternative in progress (Nov 26): tape-lift roller masks. Same module for top and bottom; fabric on a spring roller, hem bar positioned by two spring-steel tapes, now driven by a motor pod at each end (optimized with real parts, see below). Solves the bottom roller blind's gravity problem.
- Noise goal for any design: inaudible from 3 m in the theater.
- Lever module, full-height belt loop and lead-screw variants are set aside (kept below for reference).

## Alternative: tape-lift roller mask units, optimized with real parts (Nov 26)
- Fixes from the optimization pass:
  - Drive: a dual-shaft motor can't share one planetary gearbox (it bolts to the front shaft only, so the rear shaft would spin 5.18x faster). A full-width cross shaft also has nowhere to go in the side section (it would cross the fabric roller). New layout: a motor pod at each end of each unit (motor, GT2 16T to 60T belt, 8 mm spool shaft on two 608 bearings, home switch). No cross shaft; each side homes on its own and re-squares the bar every park; units cut to any width
  - Hem bar sag: the fabric couples roller and hem bar, so they bow together under their combined weight; the fabric only stays evenly taut if bar and tube would sag alike on their own. Matched pair: Rollease 2 in roller tube + 1 x 2 x 0.065 in 6063 tube hem bar, full-length 3/16 in steel rod (4.2 N) as ballast in the top bar
  - Hem bar (51 mm tall) parks in front of the screen frame border at 16:9, so it doesn't add to unit height
  - Depth reduction (Nov 26): hem bar slides into a sewn fabric pocket (fabric covers its front, no aluminum shows) so the roller lines up with the bar front instead of sitting behind it; pod motors fold up beside the corner guide (belt runs vertically, motor ~60 mm above the spool on the bottom unit, below it on the top unit; pod tower ~107 mm long). Unit is now ~62 mm tall x ~61 mm deep (pods ~55 mm deep), down from 87 to 114 mm deep
- Optimized design (135", 2.39:1), all checks pass:
  - Tapes: 3/4 in Stanley PowerLock 33-116 blade (19 x 0.13 mm, ~4.5 mm curve, measure it), 4 pieces ~0.55 m from one tape measure; 32 mm spool core, coil stress 813 MPa; buckling margin 34x or more
  - Fabric: 12 oz FR duvetyne (SK Theatrical, 54 in, railroaded, ~3.5 yd for both masks, no seam) on Rollease 2 in tube (RTEA5T14, 0.0625 in wall, 0.5 lb/ft)
  - Springs: constant-force strip springs on a 44 mm printed drum, top ~7.5 lb, bottom ~1 lb (5,000+ cycles, ~13 in extension, coil OD under ~54 mm); fabric tension top 27 N, bottom 3.7 N
  - Drive (optimizer pick, superseded by the chosen drive below): 4 x 17HS16-2004S1 (one per pod), GT2 16T (5 mm) to 60T (8 mm), 200 mm loop, 35% run current, 200 rpm; TMC2209 per motor, ESP32, 24 V
  - Results: 2.4 s full move, unit 62 mm tall (fabric roll) x ~61 mm deep with the depth changes above; torque margin top 7.6x, bottom 1.5x; pinch top 38 N, bottom 17 N; mask edge bow ~1.6 to 1.7 mm at mid width (set presets to overlap the image ~2 mm)
  - Power cut: both masks open to 16:9
  - Planetary alternative (Nov 26): StepperOnline 17HS15-1684S-PG5 gearmotor (5.18:1 built in, 36 Ncm motor, 67.3 mm long, ~$28) with the spool on its 8 mm output shaft; no belt, pulleys or spool bearings. Needs ~35% current at ~280 rpm: 2.35 s, bottom torque margin ~1.6x, pinch 40 N top / 19 N bottom; pods ~54 mm deep but stick out ~97 mm past each guide; backlash <=1 deg stays taken up by the one-way load. Main risk is gear noise vs the 3 m inaudible goal, so bench-test one before choosing it over the belt pods
  - Quieter motor options (Nov 26): (1) 0.9 deg NEMA 17 StepperOnline 17HM19-1684S (44 Ncm, 48 mm, ~$11.41), drop-in for the belt pods, smoother/quieter, needs ~40% current (bottom torque margin 1.69x, pinch 42 N top / 22 N bottom), 0.0042 mm per microstep, double firmware steps per mm; (2) gimbal BLDC GM4108H-120T with AS5048A encoder under FOC (SimpleFOC), near silent, 0.12 to 0.18 N m so keep the 3.75:1 belt, needs a FOC driver per motor and loop tuning. Plan: build the first pod with the 0.9 deg stepper, measure at 3 m, go to gimbal motors only if still audible. Tubular shade motors don't fit (they turn the roller, not the tapes)
- Parts audit (Nov 26): every part checked against its listing. Fixes: duvetyne weight is per square yard on SK's page, so 12 oz = 271 g/m2 (not 227) and 9 oz = 203 g/m2; 33-116 costs ~$18 to $27 (not ~$10); 17HS16-2004S1 is ~$9.13; top ballast is now a real full-length 3/16 in steel rod (4.2 N) instead of 3.5 N; added 4 x 608 roller end bearings; CF springs: McMaster loads aren't round numbers, so set the printed drum dia to match, ~13 in extension, 5,000+ cycles (25,000-cycle coils are too big for a 62 mm unit), coil OD under ~54 mm or use two springs side by side; fabric drop per mask 667 mm (two fit in 54 in). Still estimated: blade thickness/curve, fabric thickness, 1.5 in and 1 in tube walls, velvet. Bottom torque margin sits right at 1.50x at 35% current; 40% gives 1.73x
- Chosen drive (Nov 26, Tyler): smaller 0.9 deg stepper + separate 5:1 planetary at each pod, in line with the spool. StepperOnline 17HM15-0904S (0.9 deg, 36 Ncm, 0.9 A, 42x42x39 mm, 6 ohm, 12 mH, ~$20 to $22.47) + StepperOnline MGL17-G5 gearbox (5:1, <=30 arcmin backlash, 55 mm long, 5 mm input coupling for a 21.5 to 25 mm motor shaft, 8 mm keyed output, ~$13.75); spool clamps on the gearbox output (no belt, pulleys or spool bearings). At 40% current and 260 rpm: 2.44 s full move, torque margin top 10.2x, bottom 1.74x, pinch 45 N top / 23 N bottom, 0.0032 mm per microstep, unit 62 x 61 mm, pods stick out ~124 mm past each guide. Watch: 12 mH winding loses torque fast with speed (24 V supply, stay near 260 rpm); one buyer called this motor noisy on a non-TMC driver; MG/MGL gearbox noise rated <=55 dB, so bench-test one pod at 3 m
- Limits: with these tubes the 2 mm edge-bow target holds up to about 140"; bigger screens need a stiffer tube/bar pair or a looser bow limit
- Other options considered earlier: thin cords from the top unit lifting the bottom bar, lever/scissor from below, or projector lens memory with top-only masking
- Sizer has an "Optimize with real parts" button, a parts list with stores and prices, and a to-scale unit side section: "Tape-lift roller mask sizer" (https://claude.ai/artifact/CpC7BZpwsVBo6ty17BD4qE)

## Design #1: split-belt units, revision 2 (Nov 24)
Improvements built in:
1. Standard unit: belt span sized for 300 mm max travel, covering screens up to about 188" at 2.39:1. Smaller screens use part of the stroke; firmware sets travel. Cut to width per screen: half-shafts, panels, unit housing.
2. Window-sash constant-force springs: each panel strip rides its own V-wheel carriage with its own spring (80% of its weight cancelled), so the drive runs direct with no gearbox and holds with power off.
3. Belt hidden inside the V-slot: front and back runs sit in opposite slots of the extrusion, so pulley pitch diameter must match slot spacing (extrusion depth minus twice the inset). Clamp grips through the slot with a T-nut-shaped belt block.
4. Tensioner in the clamp: toothed GT2 clamp joins both belt ends with a built-in tension screw; idlers are fixed toothed idlers with no slotted mount.
5. Dual-shaft motor at the center of each unit driving two half-shafts (~1.54 m each on 135"); see cross-shaft spec below.
6. Homing: one switch per unit at the 16:9 end, home each unit on power-up and whenever parked at 16:9, soft travel limits, TMC2209 StallGuard as backup and for pinch stop.
7. Left/right masking: same unit rotated 90 deg with a vertical split cross-shaft.
8. Nested panel strips: 2 strips per mask (128 mm tall each, 15 mm overlap lips) cut the unit to ~190 mm; 3 strips about 138 mm.
9. Quiet: StealthChop, rubber-isolated motor mounts, felt on lips, stops and edges.

### Corner track, belt and pulleys (Nov 25)
- Extrusion: 2020 V-slot aluminum, 4 pieces ~400 mm; not 3D printed (V-wheels wear and dent printed rails)
- Belt runs: front run in the audience-side slot, back run in the wall-side slot; V-wheels ride the two side faces
- Pulleys: GT2 20T, 8 mm bore, 6 mm belt; idlers GT2 20T toothed on fixed axles (runs ~3.6 mm inside the slot face)
- Belt: GT2 6 mm open-ended, rubber/neoprene with fiberglass cords (Gates quality); not steel core. 4 loops ~0.83 m; buy a 5 m roll
- Verify: belt slides freely in the slot channel; clamp block neck fits the slot opening
- 3D printable (PETG, ASA or nylon; heat-set inserts): clamps, carriage plates, brackets, motor mount, bushing holders, spring drum mounts, switch mounts, end caps, panel brackets
- Defaults: ~2.4 to 2.7 s full move; torque margin ~4x; holds with power off; ~25 N pinch force; corner track ~30 x 28 x 398 mm
- Tool with design sheet: "Split-belt masking sizer" (https://claude.ai/artifact/33cHwhNTsitS2xv6aD7swW) (set 20T and 3.6 mm inset to match chosen parts)

### Motor options (Nov 25)
- Dual-shaft NEMA 17: StepperOnline 17HS16-2004D (40 mm, 0.45 N m, ~$10.45) or 17HS19-2004D (48 mm, 0.59 N m); "D" suffix = dual shaft; check rear shaft is at least 15 mm (avoid 17HS8401B-type listings with a 10 mm rear shaft)
- Dual-shaft NEMA 14 works for the split-belt units: 14HS13-0804D (0.18 N m, ~$9.27) gives ~1.9x margin at 70% current and ~12 N pinch force; 14HS20-1504D (0.40 N m, 52 mm long) for more margin
- 5-to-8 mm flexible couplers to the half-shaft stubs, bearing just outboard of each coupler

## Cross-shaft spec (Nov 25)
- 6061-T6 aluminum tube, 10 mm OD x 1 mm wall (8 mm ID), two halves ~1.54 m each per unit; ~0.24 kg per unit
- 8 mm steel stub shafts (~60 mm) slide 25 to 30 mm into each tube end, cross-drilled and pinned with a 3 mm roll pin; pulleys, couplers and end bearings mount on the stubs
- One mid support per half (10 mm bore bearing or snug plastic bushing): sag under 0.2 mm, natural frequency ~40 Hz instead of ~11 Hz

## Quiet-operation plan (Nov 25)
- Target: during a move, at 3 m, at least 5 dB below the room's background (a good home theater is roughly NC-25 to NC-30, about 30 to 35 dBA)
- Motor: TMC2209 StealthChop, 256 microstep interpolation, lowest run current that keeps ~2x torque margin, 24 V supply, S-curve acceleration, soft landing at both ends; cruise speed picked by test; slower moves are quieter
- Structure: rubber NEMA damper mount plus flexible couplers; damp the long housing; mount units on rubber isolators
- Moving parts: POM V-wheels snug not tight; belt firm not guitar-string tight; quality constant-force springs on bearing drums; plastic or isolated shaft bearings
- Impacts: felt on lips, stops and edges; slow down at the strip pickup point and last few mm
- Electronics: fanless power supply, controller outside the room or enclosed
- Verify on the bench with an A-weighted SPL app at 1 m and 3 m vs room background

## Set aside (reference)
- Lever module (disc + rods + counterbalance): "Disc crank sizer" (https://claude.ai/artifact/FkhSudxK5JhYJM6j1D1Upy)
- Full-height belt loop: "Belt loop masking sizer" (https://claude.ai/artifact/N5JsptrASKqDsbVV1USmg3)
- Center left/right lead screw: "Crank arm sizer" (https://claude.ai/artifact/7hj9LwADJijsq95ctF9mVK)
- Original side lead-screw modules (250 mm stroke, 4 mm lead): stiffer and buy-ready, but slower, pricier, bulkier, and two motors per unit unless linked by a belt

## Shared numbers (135" 16:9, constant width)
- Screen 2989 x 1682 mm; 4K pixel pitch 0.78 mm; 2.39:1 travel per mask 215.5 mm
