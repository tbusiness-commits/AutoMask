# Automated Screen Masking: Full Design Handoff

> History. This is the record of the older split-belt and tape-lift designs. The design being built is the belt-lift: see [`cad/belt_lift/README.md`](cad/belt_lift/README.md).

Owner: Tyler Gauharou (northern NJ). Handoff written Dec 19, 2026 from the claude.ai project "automated Screen masking".
Sources merged here: the project doc `claude/lever-mechanism-calcs.md` (last rewritten Nov 26, 2026), project notes, the two design chats (Apr to Jul 2026 and Nov 22 to 26, 2026), and the source of all five sizer tools (copied into `sizers/`).

---

## 1. Goal and constraints

- DIY automated aspect-ratio masking for a home theater projection screen.
- Primary: top and bottom masking. The system must also be adaptable to left and right masking.
- Screen: 135" diagonal, 16:9, constant-width masking (width fixed, masks move in from top and bottom to cut visible height).
- Widest target ratio: 2.39:1. Ultra Panavision 2.76:1 was ruled out (not worth the extra module length).
- Must adapt to other screen sizes if the screen changes later: one standard unit, cut to width, firmware sets travel.
- Modular units that sit only above and below the screen. Nothing (or only short corner guides) at the screen sides. Full-height side tracks are a drawback.
- Simple, cheap, DIY-able, reliable. Parts relatively easy and cheap to source.
- Compact, professional, unobtrusive packaging. Header/footer height is the key constraint.
- Noise: inaudible from 3 m in the theater. Target: during a move, at 3 m, at least 5 dB below the room background (a good home theater is roughly NC-25 to NC-30, about 30 to 35 dBA).
- Safe failure: on a power cut the masks go to (or stay at) a safe state; opening to 16:9 is the safe direction.
- Tyler's CAD tool: Fusion 360 (parametric).

## 2. Shared numbers and formulas (135" 16:9, constant width)

- Screen 2989 x 1682 mm. 4K pixel pitch 0.78 mm.
- 2.39:1 content height 1250.5 mm. Travel per mask 215.5 mm (about 216).
- Fusion 360 decimal multipliers (diag in any unit, result in same unit):
  - screen width = `diag * 0.8716`
  - screen height = `diag * 0.4904`
  - 2.39:1 content height = `diag * 0.3647`
  - mask travel per side = `diag * 0.0629`
- General: `W = d*0.8716`, `H = d*0.4904`, travel per mask `t = (H - W/ar)/2`.
- Standard unit max travel 300 mm covers screens up to about 188" at 2.39:1 (`maxDiag = maxT / (t/diag)`).
- Move times from 16:9 (both current designs, ~2.4 s full): 1.85:1 in 0.4 s, 2.00:1 in 1.1 s, 2.20:1 in 1.8 s, 2.35:1 in 2.3 s.

## 3. Current status (as of the last session, Nov 26, 2026)

Two candidate architectures are live. Nothing has been built or ordered yet.

1. **Design #1 (parked as the number one choice): split-belt units.** Officially chosen Nov 25, parked as #1 on Nov 26.
2. **Alternative, most recently developed and fully optimized with real parts: tape-lift roller mask units.** Tyler chose this drive on Nov 26: a 0.9 deg stepper plus a separate 5:1 planetary at each pod. The tape-lift sizer defaults are set to this design and all checks pass.

Tyler has not formally declared which of the two will be built. Do not assume; ask him. The tape-lift design is the most detailed and has a full real-parts BOM.

Set aside (kept for reference only): lever module (disc crank and lead-screw crank variants), full-height belt loop, center left/right lead screw, and the original side lead-screw linear-module design.

---

## 4. Tape-lift roller mask units (most developed design)

### 4.1 Concept
- Fabric can only pull, so a bottom roller blind cannot raise its own mask against gravity. Fix: two spring-steel tapes (tape-measure blade, curved profile) push the hem bar. Bottom unit lifts its bar up from the footer; the same module flipped pushes the top bar down from the header.
- Top and bottom units are identical (same module, flipped). Tyler's decision.
- Each mask: fabric on its own constant-force spring roller, with a stiff hem bar at the edge. Fabric and tapes are on separate shafts because the fabric roll grows as it winds, so the two would pay out at different rates. The spring keeps the fabric taut and it follows the bar.
- At each end of each unit a motor pod drives a tape spool. Tapes run in slim corner guides; tape tips clamp in bar end shoes. Bar ends stick out past the fabric into end shoes that ride in the guides.
- Position is nearly linear: about 3.2 turns of a 32 mm spool for full stroke; spool grows only 32 to 32.8 mm. Presets calibrate it out.
- Applies to left/right masking too (same module rotated).

### 4.2 Architecture decisions made during optimization (Nov 26)
- **No cross shaft.** A dual-shaft motor cannot share one planetary gearbox (it bolts to the front shaft only, so the rear shaft would spin 5.18x faster). A full-width cross shaft also has nowhere to go in the side section (it would cross the fabric roller).
- **Motor pod at each end of each unit** (4 pods total). Each side homes on its own switch and re-squares the bar every park. Units cut to any width.
- **Hem bar sag matching.** The fabric couples roller and hem bar, so they bow together under their combined weight. The fabric only stays evenly taut if bar and tube would sag alike on their own. Matched pair: Rollease 2 in roller tube + 1 x 2 x 0.065 in 6063 rectangle tube hem bar, with a full-length 3/16 in steel rod (4.2 N) as ballast inside the top bar.
- **Hem bar (51 mm tall) parks in front of the screen frame border at 16:9** (70 mm border assumed), so it does not add to unit height.
- **Depth reductions (Tyler chose both):**
  - Hem bar slides into a sewn fabric pocket (fabric covers its front, no aluminum shows), so the roller lines up with the bar front instead of sitting behind it.
  - Pod motors folded up beside the corner guide (belt layout: belt runs vertically, motor ~60 mm above the spool on the bottom unit, below it on the top unit; pod tower ~107 mm). Result for belt pods: unit ~62 mm tall x ~61 mm deep (pods ~55 mm deep), down from 87 to 114 mm deep.
  - With the chosen in-line planetary drive there is no fold; motor and gearbox sit in line with the spool and stick out ~124 mm past each corner guide.

### 4.3 Chosen drive (Nov 26, Tyler's pick)
- Per pod: **StepperOnline 17HM15-0904S** (NEMA 17, 0.9 deg / 400 steps per rev, 36 Ncm, 0.9 A, 42 x 42 x 39 mm, 6 ohm, 12 mH, ~$20 to $22.47) + **StepperOnline MGL17-G5** planetary gearbox (5:1, <=30 arcmin backlash, 55 mm long, 5 mm input with built-in coupling for a 21.5 to 25 mm motor shaft, 8 mm keyed output, ~$13.75, rated ~300 N radial).
- Spool clamps directly on the gearbox 8 mm output. No belt, pulleys, or spool bearings. Each tape pulls about 13 N on it.
- Operating point: 40% run current, 260 rpm motor, 16 microsteps, 24 V.
- No integrated 0.9 deg gearmotor was found, hence the separate motor + gearbox.

### 4.4 Optimized design at 135" / 2.39:1 (all checks pass, from the sizer)

| Item | Value |
|---|---|
| Layout | 2 identical units (bottom flipped), motor pod each end, 4 corner guides |
| Standard unit | 300 mm max travel, 62 mm tall (set by fabric roll), ~61 mm deep; covers screens up to ~188" |
| Fabric | 12 oz FR duvetyne (271 g/m2), 54 in wide, railroaded, 3.5 yd total for both masks, no seam; drop per mask 667 mm (stroke + 150 mm spare + bar pocket + tube wrap) |
| Roller tube | Rollease 2 in RTEA5T14 (50.8 mm OD, 0.0625 in wall, 0.5 lb/ft), cut to 3029 mm (screen width + 40); roll 52 to 53 mm on this screen, 54 mm at full 300 mm stroke |
| Roller ends | 4 x 608 bearings in printed end plugs (spring drum end and idle end) |
| Hem bar | 1 x 2 x 0.065 in 6063-T52 tube, 3079 mm (screen width + 90), 20.6 N with fittings (end shoes, clips, felt ~1 N) |
| Ballast | top 4.2 N (3/16 in steel rod, full length), bottom 0 N |
| Roller springs | constant-force strip springs on a 44 mm printed drum: top ~7.5 lb, bottom ~1 lb; ~13 in extension, 5,000+ cycles, coil OD under ~54 mm (or two springs side by side) |
| Fabric tension | top 27.4 N min, bottom 3.7 N min (min allowed 3 N) |
| Edge bow at mid width | top 1.72 mm, bottom 1.58 mm (limit 2 mm); fabric evenly taut in both units. Set presets to overlap the image edge by ~2 mm |
| Tapes | 4 x 3/4 in Stanley PowerLock 33-116 blade (19 mm x 0.13 mm, ~4.5 mm curve depth: measure yours), ~0.55 m each, all four from one 16 ft tape |
| Spools | 32 mm core, grows to 32.8 mm, 3.2 turns full stroke, coil stress 813 MPa (allowed 900) |
| Corner guides | 27 x 13 x 340 mm each, 4 total, printable PETG or nylon; curved channel holds tape profile, entry shoe re-forms the curve as tape leaves the spool |
| Buckling | 426 N per tape over 60 mm unguided after 0.15 kinking knockdown; margin top 324x, bottom 34x (required 3x) |
| Tape loads | top 2.6 N (push), bottom 24.3 to 25.3 N (push); both one-way |
| Torque margin | top 10.2x, bottom 1.74x (required 1.5x) |
| Pinch force if blocked | top 45 N, bottom 23 N (limit 60 N) |
| Power cut | top stays, bottom opens to 16:9 (safe direction) |
| Speed | 2.44 s full move |
| Resolution | 0.0032 mm per microstep (400 steps/rev, 5:1, 16 microsteps). Set firmware steps per mm for 0.9 deg |
| Pod overhang | ~124 mm past each corner guide (motor + gearbox in line with spool) |
| Drivers/control | 4 x TMC2209 (StealthChop, StallGuard), 1 x ESP32, 24 V supply |
| Homing | 4 x micro switch or hall sensor, one per motor, at the 16:9 end |
| Printed parts | 4 corner guides, 4 pod housings, 4 bar end shoes, 2 spring drums, roller end plugs (PETG or nylon) |

### 4.5 Parts list with sources (approximate prices, check before ordering)
- Tape blades: Stanley PowerLock 33-116 3/4 in x 16 ft, ~$18 at Hanes Supply (https://www.hanessupply.com/stanley-33-116), up to ~$27 at Staples or Walmart. 1 in alternative: Stanley 33-425 25 ft, ~$13 Home Depot.
- Motors (4): StepperOnline 17HM15-0904S, ~$20 to $22.47 (listing used: https://www.ebay.com/p/6006302553).
- Gearboxes (4): StepperOnline MGL17-G5, ~$13.75 (https://www.omc-stepperonline.com/mgl-series-planetary-gearbox-gear-ratio-5-1-backlash-30arc-min-for-5mm-shaft-standard-nema-17-stepper-motor-mgl17-g5).
- Roller tubes (2): Rollease RTEA5T14, ~$5.40/ft, stocked in 16 ft (https://www.avoutlet.com/window-treatments/shade-components/tubes/rollease-rtea5t14-2), or Trivantage.
- Hem bars (2): OnlineMetals part 1203, 1 x 2 x 0.065 6063-T52 (https://www.onlinemetals.com/en/buy/aluminum/1-x-2-x-0-065-aluminum-rectangle-tube-6063-t52-extruded/pid/1203). Over 8 ft may ship oversize.
- Fabric: SK Theatrical 54 in black duvetyne 12 oz FR, ~$9.10/yd cut (https://www.sktheatricaldraperies.com/shop/product/54-black-duvetyne-12-oz-fr-1604). SK lists weight per square yard: 12 oz = 271 g/m2, 9 oz = 203 g/m2.
- Roller springs: McMaster-Carr constant-force springs, ~$8 to $20 each. Catalog loads are not round numbers: buy the nearest and set the printed drum diameter so load x drum radius matches. Coil sits on a free spool sized to the spring's ID. 25,000-cycle coils are too big for a 62 mm unit.
- Ballast: 3/16 in steel rod, full bar length (hardware store or McMaster).
- Bearings: 608 (8 x 22 x 7 mm), ~$1 each.
- TMC2209 x4, ESP32, 24 V supply: ~$35 total (Amazon).

### 4.6 Drive alternatives evaluated (keep for fallback)
- **Optimizer's original pick (superseded):** 4 x StepperOnline 17HS16-2004S1 (1.8 deg, 0.45 Nm, 40 mm, ~$9.13), GT2 16T (5 mm bore) to 60T (8 mm bore) belt, 3.75:1, 200 mm closed loop, 35% current, 200 rpm. Needs 8 mm spool shaft on two 608 bearings per pod. Results: 2.4 s, torque margin top 7.6x / bottom 1.5x (exactly 1.50x at 35%; 40% gives 1.73x), pinch 38 N / 17 N.
- **Integrated planetary gearmotor:** StepperOnline 17HS15-1684S-PG5 (5.18:1, 36 Ncm motor, 67.3 mm long, ~$27.69), spool on its 8 mm output. ~35% current at ~280 rpm: 2.35 s, bottom margin ~1.6x, pinch 40 N / 19 N; pods ~54 mm deep but stick out ~97 mm past each guide; backlash <=1 deg stays taken up by the one-way load; gearbox rated ~100 N radial. Main risk: gear noise.
- **Quieter option 1:** 0.9 deg StepperOnline 17HM19-1684S (44 Ncm, 48 mm, ~$11.41), drop-in for the belt pods, needs ~40% current (bottom margin 1.69x, pinch 42 N / 22 N), 0.0042 mm per microstep, double the firmware steps per mm.
- **Quieter option 2:** gimbal BLDC GM4108H-120T with AS5048A encoder under FOC (SimpleFOC). Near silent, 0.12 to 0.18 Nm, so keep the 3.75:1 belt. Needs a FOC driver per motor and loop tuning.
- **Noise plan:** build the first pod, measure at 3 m, move to gimbal motors only if still audible.
- Tubular shade motors do not fit (they turn the roller, not the tapes).
- NEMA 14 options in the sizer: 14HS13-0804S (0.18 Nm, 34 mm), 14HS20-1504S (0.40 Nm, 52 mm, ~$13.05).

### 4.7 Open risks and unknowns (tape-lift)
- **Gear noise vs the 3 m inaudible goal.** MG/MGL gearbox noise is rated <=55 dB, and one buyer called the 17HM15-0904S noisy (on a non-TMC driver). Bench-test one complete pod at 3 m before buying four.
- **Motor shaft length unconfirmed.** The MGL17-G5 coupling needs a 21.5 to 25 mm motor shaft; the 17HM15-0904S listing does not state it.
- **12 mH windings lose torque fast with speed.** Use 24 V and stay near 260 rpm.
- **Bottom torque margin is the tight one** (1.74x at 40%).
- **Still estimated, not from listings:** tape blade thickness (0.13 mm) and curve depth (4.5 mm), duvetyne thickness (0.6 mm for 12 oz), 1.5 in and 1 in roller tube walls, cotton velvet weight/thickness. Measure the blade and enter it.
- **Screen size limit:** with this tube/bar pair, the 2 mm edge-bow target holds up to about 140". Bigger screens need a stiffer tube/bar pair or a looser bow limit.
- Bottom unit opens on power loss (needs hold current to stay); top stays.

### 4.8 Earlier tape-lift iteration (before optimization, for history)
- Center dual-shaft motor, two aluminum half-shafts with a tape spool on each end, 2 corner guides ~27 x 12 x 340 mm.
- Defaults then: 10 N hem bar, top roller 14 N, bottom 6 N, 19 x 0.12 mm tape with 4 mm curve, 30 mm spool core, NEMA 17 40 mm + 5.18:1 planetary at 300 rpm, 70% current. ~2.3 s, unit ~52 mm (motor body), margins top ~7.7x / bottom ~3.1x, tape loads top 2.6 to 5.4 N, bottom 15.4 to 16.6 N, coil stress ~800 MPa on 30 mm, spool growth 2.8%, 0.006 mm/microstep.
- Replaced because of the dual-shaft/planetary conflict and the cross shaft crossing the fabric roller.

---

## 5. Design #1: split-belt units (parked as number one choice)

### 5.1 Concept (revision 2, Nov 24 to 25)
- Separate top and bottom units, each with a dual-shaft motor at the center driving a split cross-shaft (two half-shafts) and two short GT2 belt loops at its corners (4 loops total).
- Belt clamp doubles as the panel mount. One homing switch per unit.
- Masks: rigid panels (nested strips) were the main option; fabric + spring roller also supported by the sizer.

### 5.2 Improvements built in
1. **Standard unit:** belt span sized for 300 mm max travel, covering screens up to ~188" at 2.39:1. Firmware sets travel. Cut to width: half-shafts, panels, housing.
2. **Window-sash constant-force springs:** each panel strip rides its own V-wheel carriage with its own spring (80% of its weight cancelled), so the drive runs direct with no gearbox and holds with power off.
3. **Belt hidden inside the V-slot:** front run in the audience-side slot, back run in the wall-side slot; V-wheels ride the two side faces. Pulley pitch diameter must match slot spacing = extrusion depth minus twice the inset. Clamp grips through the slot with a T-nut-shaped belt block.
4. **Tensioner in the clamp:** toothed GT2 clamp (30 mm) joins both belt ends with a built-in tension screw; idlers are fixed toothed idlers, no slotted mount. Slotted bracket on one side for float.
5. **Dual-shaft motor at center** driving two half-shafts (~1.54 m each on 135").
6. **Homing:** one switch per unit at the 16:9 end; home on power-up and whenever parked at 16:9; soft travel limits; TMC2209 StallGuard as backup and for pinch stop.
7. **Left/right masking:** same unit rotated 90 deg with a vertical split cross-shaft.
8. **Nested panel strips:** 2 strips per mask (128 mm tall each, 15 mm overlap lips, 25 mm panel overlap past travel) cut the unit to ~190 mm tall; 3 strips about 138 mm. Panels: velvet-wrapped foam board or Coroplast, aluminum edge angle on the masking strip.
9. **Quiet:** StealthChop, rubber-isolated motor mounts, felt on lips, stops and edges.

### 5.3 Corner track, belt and pulleys (Nov 25)
- Extrusion: 2020 V-slot aluminum, 4 pieces ~400 mm (398 mm). Not 3D printed (V-wheels wear and dent printed rails).
- Corner track ~30 x 28 x 398 mm; reaches ~339 mm down the screen side from each corner.
- Pulleys: GT2 20T, 8 mm bore, 6 mm belt. Idlers: GT2 20T toothed on fixed axles. Belt runs ~3.6 mm inside the slot face. (2020 depth 20 - 2 x 3.6 = 12.8 mm slot spacing vs 20T pitch dia 12.73 mm.)
- Belt: GT2 6 mm open-ended, rubber/neoprene with fiberglass cords (Gates quality), not steel core. 4 loops ~0.83 m (3.33 m total); buy a 5 m roll. Pulley to idler ~364 mm.
- Verify: belt slides freely in the slot channel; clamp block neck fits the slot opening.
- 3D printable (PETG, ASA or nylon, heat-set inserts): clamps, carriage plates, brackets, motor mount, bushing holders, spring drum mounts, switch mounts, end caps, panel brackets.
- Defaults: ~2.4 to 2.7 s full move; torque margin ~4x (3.9x at 70% current, 120 rpm); holds with power off; ~25 N pinch; precision ~0.014 mm per microstep; belt stretch shift ~0.04 mm and friction hysteresis ~0.14 mm (approach presets from one direction).
- Sash springs (sizer, 2 strips, 12 N panels, 80% cancel): ~2.4 N per strip per side, 8 springs, travel >= 320 mm.

### 5.4 Motor options
- Dual-shaft NEMA 17: StepperOnline 17HS16-2004D (40 mm, 0.45 Nm, ~$10.45) or 17HS19-2004D (48 mm, 0.59 Nm). "D" suffix = dual shaft. Check the rear shaft is at least 15 mm (avoid 17HS8401B-type listings with a 10 mm rear shaft).
- Dual-shaft NEMA 14 works: 14HS13-0804D (0.18 Nm, ~$9.27) gives ~1.9x margin at 70% current and ~12 N pinch; 14HS20-1504D (0.40 Nm, 52 mm) for more margin.
- 5-to-8 mm flexible couplers to the half-shaft stubs, bearing just outboard of each coupler.

### 5.5 Cross-shaft spec (Nov 25, Tyler chose aluminum over carbon fiber and steel)
- 6061-T6 aluminum tube, 10 mm OD x 1 mm wall (8 mm ID), two halves ~1.54 m each per unit; ~0.24 kg per unit.
- 8 mm steel stub shafts (~60 mm) slide 25 to 30 mm into each tube end, cross-drilled and pinned with a 3 mm roll pin. Pulleys, couplers and end bearings mount on the stubs.
- One mid support per half (10 mm bore bearing or snug plastic bushing): sag under 0.2 mm, natural frequency ~40 Hz instead of ~11 Hz.

### 5.6 Note on the split-belt sizer file
The saved sizer defaults lag the final decisions: it still opens at 22T pulleys with a 3 mm inset and lists 8 mm steel half-shafts. The decided parts are 20T with a 3.6 mm inset and the 10 x 1 mm aluminum tube above. Set 20T and 3.6 mm inset when using it.

---

## 6. Quiet-operation plan (applies to any design)
- Target: at 3 m during a move, at least 5 dB below room background (~30 to 35 dBA room).
- Motor: TMC2209 StealthChop, 256 microstep interpolation, lowest run current that keeps ~2x torque margin (tape-lift runs ~1.74x on the bottom unit), 24 V, S-curve acceleration, soft landing at both ends; cruise speed picked by test; slower moves are quieter.
- Structure: rubber NEMA damper mounts plus flexible couplers; damp the long housing; mount units on rubber isolators.
- Moving parts: POM V-wheels snug not tight; belt firm not guitar-string tight; quality constant-force springs on bearing drums; plastic or isolated shaft bearings.
- Impacts: felt on lips, stops and edges; slow down at strip pickup points and in the last few mm.
- Electronics: fanless power supply; controller outside the room or enclosed.
- Verify on the bench with an A-weighted SPL app at 1 m and 3 m vs room background.

## 7. Control and firmware (decided so far)
- ESP32 controller, one TMC2209 per motor (UART for StealthChop, current and StallGuard), 24 V supply.
- Homing: switch at the 16:9 end (one per motor for tape-lift pods, one per unit for split-belt). Home on power-up and whenever parked at 16:9. Soft limits in firmware.
- StallGuard for backup homing and pinch stop (stop or reverse on contact).
- Presets per aspect ratio (1.85, 2.00, 2.20, 2.35, 2.39), with ~2 mm image overlap on the tape-lift design. Spool growth (~2.5%) is calibrated into presets. Approach presets from one direction where hysteresis matters.
- Tape-lift: left and right pods run independently and re-square the bar at every park.
- Decided Dec 24, 2026: a web page and Home Assistant start the moves, built with ESPHome (see `firmware/`). Tyler also chose that day to set the ratios from a test picture: the user moves the masks to a 16:9 and a 2.39 line, and the controller saves the positions and works out the picture size and every other ratio. Was open before that: how presets are triggered (IR, network/Home Assistant, projector trigger or lens-memory link, wall keypad), UI, and firmware framework. Ask Tyler. He has separately explored an ESP32 control panel for the theater, which could be related.
- History: the July 2026 design discussed 4 independent closed-loop drivers and a hybrid of linear encoder + motorized stop pin + current sensing + home switch. The current designs use open-loop steppers with homing and StallGuard instead.

## 8. Sizer tools (source in `sizers/`)
All are self-contained HTML files with the engineering model in plain JS. Settings persist in localStorage. Each has a design sheet with a "Copy as text" button.

| File | Artifact link | Status |
|---|---|---|
| `sizers/tape-lift-roller-mask-sizer.html` | https://claude.ai/artifact/CpC7BZpwsVBo6ty17BD4qE (slug 5fab53be-b3f5-4a44-9f6d-a071fc30b999) | Current; defaults = chosen drive; has "Optimize with real parts", parts list with stores and prices, to-scale unit side section, move-time vs spool chart. localStorage key `tapeSizer6` |
| `sizers/split-belt-masking-sizer.html` | https://claude.ai/artifact/33cHwhNTsitS2xv6aD7swW (slug 108f83af-e1e1-4b5c-a5f7-b3b1ae636971) | Design #1; set 20T + 3.6 mm inset. localStorage key `splitSizer2` |
| `sizers/set-aside/disc-crank-sizer.html` | https://claude.ai/artifact/FkhSudxK5JhYJM6j1D1Upy | Lever module with worm-driven disc |
| `sizers/set-aside/belt-loop-masking-sizer.html` | https://claude.ai/artifact/N5JsptrASKqDsbVV1USmg3 | Full-height belt loop |
| `sizers/set-aside/crank-arm-sizer.html` | https://claude.ai/artifact/7hj9LwADJijsq95ctF9mVK | Center left/right lead screw crank arm |

The page exposes `window.__model()` (current results) and `window.__sumText` (design sheet text); the tape-lift page also exposes `window.__opt()` (runs the optimizer). Useful for headless regression tests (Playwright).

### 8.1 Tape-lift model, key equations (from the sizer source)
- Screen: `W = d*0.8716`, `H = d*0.4904` (d in mm), `t = (H - W/ar)/2`, hem bar/housing length `L = W + 90`, fabric width `W + 40`.
- Spool: tape length `Lp = maxT + 30`; iterate `turns = Lp/(pi*Dm)`, `Dm = Dc + tt*turns`; `Dmax = Dc + 2*tt*turns`.
- Tape section (circular arc, width b, curve depth s, thickness t): `R = (b^2/4 + s^2)/(2s)`, `a = asin(b/2R)`, `I = t*R^3*(a + sin a cos a - 2 sin^2 a / a)`.
- Buckling: `Pcr = pi^2 E I / (K*Lfree)^2 * knockdown` (E 200 GPa, K 1, Lfree 60 mm, knockdown 0.15). Coil stress `= E*tt/Dc` (allowed 900 MPa).
- Fabric roll dia: `D(s) = sqrt(rOD^2 + 4*ft*s/pi)` (s = fabric length on the roll; spare 150 mm).
- Roller tube I uses a 1.08 factor (and area 1.12) over a plain tube for the Rollease profile; aluminum E 69 GPa, density 2.7e-6 kg/mm3.
- Bar: rectangular tube I and area; weight = area x L x density x g + fittings.
- Spring tension on the fabric: `T = lb * 4.448 * drumDia / rollDia` (shade-spring option adds 25% at full extension). Constant-force extension `= t*dr/avgRollDia + pi*dr`.
- Tape loads (positive = tapes push): top `T - Wbar_top` (minus half the fabric weight at the extended end), bottom `Wbar_bot + T` (plus half the fabric weight).
- Coupled sag (k = 5L^3/384): top coupling force `F = (Wb*EIr - Wr*EIb)/EIt`, bottom `F = (Wr*EIb - Wb*EIr)/EIt`, allowed range 0 to 1.6T; if out of range the fabric goes slack by `k*excess*EIt/(EIr*EIb)`. Taut bow `= k*(Wr+Wb)/EIt`.
- Torque per motor: `(nMax/nM + 2*fr/nM) * r / (G*eff)`, available `= hold * 0.6 * current%`. Pinch `= nM*tAvail*G*eff/r - min(load)`. Holds unpowered if `nMax <= 2*fr + nM*hold*0.05*G*eff/r`.
- Move time `= t/(pi*Dm) * G / (rpm/60)`. Resolution `= pi*Dm/(stepsPerRev*G*microsteps)`.
- Packaging: unit height `= max(fabric roll at full stroke, pod height) + 8 mm clearance`; guide `= (tape width + 2*3 + 2) x (curve + 2*3 + 2) x (maxT + 40)`; in-line pod overhang `= motor length + gearbox length + 30`.
- Checks: torque margin >= 1.5, coil stress <= 900 MPa, buckling >= 3x, unit height <= 70 mm, pinch <= 60 N, travel <= 300, one-way load, bow <= 2 mm, slack <= 0.5 mm, bar height <= frame border, fabric tension >= 3 N, skew <= 0.5 mm (cross-shaft layout only), belt fits.

### 8.2 Split-belt model, key equations
- Pulley pitch circumference `= 2*N` mm (GT2), `PD = 2N/pi`. Slot match: `PD` within 1.5 mm of `extrusion depth - 2*inset`.
- Panels: leftover load per unit `(1 - k)*W` where k = spring cancel fraction; with n nested strips the load ranges from `(1-k)W/n` to `(1-k)W`. Sash spring per strip per side `= k*W/n/2`.
- Strip height `= (t + overlap + (n-1)*lip)/n`, unit height `= max(strip pocket + 10, PD + 6, motor frame) + clearance`.
- Belt span `= maxT + clamp + 2*end clearance + PD`, loop `= 2*span + circumference`, cut length `= loop + 60`, track length `= span + PD + 20`.
- Belt stiffness `EA = 450 N/mm per mm width x width` (rubber/fiberglass), `kB = EA*(1/L1 + 1/(loop-L1))`.
- Torque `= (nMax + friction) * r / (G*eff)`, holds if self-locking or `nMax <= friction + 0.05*hold*G*eff/r`.

## 9. Set-aside designs (reference only)
- **Lever module (car-sunshade style, Nov 2026):** levers rotate rods from 0 deg (parallel to screen top) to 90 deg (vertical), pulling the mask down; cam at the hinge. Drive first a center left/right-hand threaded lead screw, then a center disc crank driven by a NEMA 17 worm gearmotor (disc turns 180 deg from 16:9 to widest, two pins 180 deg apart, one rod to each lever, pin radius = half the lever crank), with counterbalance springs at the lever ends. Sizer defaults: 40 N load at the bar (both levers), springs cancel 70% of it, 50:1 worm at 45% efficiency, 600 rpm motor.
- **Full-height belt loop (Nov 24):** one GT2 belt loop per side tied by a header cross-shaft; top hem bar on the front run, bottom bar on the back run, so they close by the same amount and their weights cancel. Dropped because of full-height side tracks.
- **Center left/right lead screw crank arm:** see crank-arm sizer.
- **Original design (Apr to Jul 2026):** two powered commercial linear guide modules (HMS40T-style, 250 mm stroke, 4 mm lead), one per side, top only; bottom panels linked to the top via pulley-and-cable on passive linear slides; Dyneema cable (better flex fatigue than Kevlar over pulleys). Lead screws evaluated: Tr8x2 (self-locking, slow), Tr8x8 (fast, not self-locking), T5x2, Tr5x1; 4 mm lead chosen. Motors evaluated: helical roller drive, opposing-thread rods, integrated NEMA 17 lead screws, NEMA 8 (HT08-021, too weak, 4 mm shaft), NEMA 11 and NEMA 17 through-shaft. Downsides: stiffer and buy-ready, but slower, pricier, bulkier, and two motors per unit unless linked by a belt.
- **Other bottom-mask ideas considered (Nov 26):** thin cords (1 mm Dyneema or steel) from the top unit lifting the bottom bar (one motor for both, but full-height cords at the edges; Dyneema creeps); lever/scissor pushing up from the footer; projector lens memory shifting the scope image down with top-only masking (bottom bar lands on velvet frame).

## 10. Suggested next steps (not yet started)
1. Confirm with Tyler which design goes forward (tape-lift vs split-belt).
2. Tape-lift: buy and bench-test one pod (17HM15-0904S + MGL17-G5 + spool + tape + guide) and measure noise at 1 m and 3 m against room background. Confirm the motor shaft length first.
3. Measure a real 33-116 blade (thickness, curve depth) and the duvetyne thickness; rerun the sizer.
4. Size and pick the actual McMaster constant-force springs; set the printed drum diameter to match.
5. CAD in Fusion 360: pod housing, corner guide with entry shoe, bar end shoe with tape clamp, spring drum, roller end plugs, unit housing.
6. Firmware: ESP32 + 4 x TMC2209 over UART, per-pod homing, presets, S-curve moves, StallGuard pinch stop, power-loss behavior; decide trigger interface.
