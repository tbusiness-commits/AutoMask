# Automated Screen Masking (Singularity Cinemas)

DIY motorized constant-width aspect-ratio masking for Tyler's 135" 16:9 home theater screen. Top/bottom masking first; must also work for left/right. Masks to 2.39:1 (215.5 mm travel per mask).

## Read first
- `HANDOFF.md`: complete design record (goals, both live designs, every spec, parts with links, open risks, formulas, history, next steps).
- `docs/project-doc-original.md`: the claude.ai project doc as it stood on Nov 26, 2026 (verbatim source).
- `cad/belt_lift/`: parametric CadQuery model of the belt-lift design (printable STL/3MF/STEP, BOM, assembly notes). Change `params.py`, run `build.py`.
  - Two versions come from the same source: bolted (`out/`) and printed joints (`out_printed_joints/`). Tyler keeps both working, so every design change goes on both, in the CAD source and in the two Fusion documents ("Belt-lift Masking" and "Belt-lift Masking, printed joints").
  - Small test version (28.9 in, all structure printed, real motors and electronics): `cad/belt_lift/SMALL_TEST_VERSION.md`, built by `build_mini.py` from the same `params.py`, so corner changes reach it too. After a change there, also run `build_mini.py`. Its Fusion document is "Belt-lift Masking, small test version".
- `firmware/`: ESP32 program (ESPHome, web page and Home Assistant) and wiring for the belt-lift. Run `firmware/tests/run.sh` after changing the motion code.
- `sizers/`: the interactive sizer tools (self-contained HTML + JS engineering models). `sizers/set-aside/` holds tools for dropped designs.

## Current state in one paragraph
Two designs are live and nothing is built. Design #1 (parked as top choice): split-belt units, a center dual-shaft NEMA 17 per unit, split 10 x 1 mm aluminum cross-shaft, short GT2 belts hidden in 2020 V-slot corner tracks, nested sash-sprung panels. Most developed alternative: tape-lift roller masks, two identical units (bottom flipped), duvetyne on a constant-force spring roller, hem bar pushed by steel tape-measure blades driven from a motor pod at each end (17HM15-0904S 0.9 deg stepper + MGL17-G5 5:1 planetary, ESP32 + 4 x TMC2209, 24 V). The tape-lift unit is 62 x 61 mm and passes every check at 135". Ask Tyler which one goes forward before doing design work that depends on it.

## Hard requirements
- Inaudible from 3 m during a move (at least 5 dB under a ~30 to 35 dBA room).
- Modules only above and below the screen (short corner guides OK, no full-height side tracks).
- One standard unit (300 mm max travel, ~188" max screen), cut to width; firmware sets travel.
- Cheap, DIY-able, easy-to-source parts; compact, professional look.
- Power loss must leave masks safe (opening to 16:9 is the safe direction).

## Working with Tyler
- Manufacturing/tooling engineer, 10+ years of CAD, uses Fusion 360 (parametric). Expect him to know mechanical terms.
- Terse messages, "what if" design questions. Answer quickly and back answers with numbers.
- He likes tools he can adjust himself: a sizer plus a design sheet with a "Copy as text" button.
- Never use em dashes in anything written for him.
- For emails or messages he sends, he writes the copy; you format and lightly polish.
- Flag estimated values clearly (several specs are still estimates, see HANDOFF.md section 4.7).

## Conventions
- Units: mm and N internally; inches only where the part is sold that way.
- Keep every part real: name the seller and listing, check dimensions against the listing.
- Sizer pages expose `window.__model()`, `window.__sumText`, and (tape-lift) `window.__opt()`; use Playwright headless to regression-test any model change before publishing.
