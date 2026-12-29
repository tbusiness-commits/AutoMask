# Automated Screen Masking (Singularity Cinemas)

DIY motorized constant-width aspect-ratio masking for Tyler's 16:9 home theater screen (113.8 in now, 135 in later). Top/bottom masking first; must also work for left/right. Masks to 2.39:1.

## Read first
- `cad/belt_lift/README.md`: the design being built, its key numbers and how to change it.
- `cad/belt_lift/`: parametric CadQuery model of the belt-lift design (printable STL/3MF/STEP, BOM, assembly notes). Change `params.py`, run `build.py`.
  - Two versions come from the same source: bolted (`out/`) and printed joints (`out_printed_joints/`). Tyler keeps both working, so every design change goes on both, in the CAD source and in the two Fusion documents ("Belt-lift Masking" and "Belt-lift Masking, printed joints").
- `firmware/`: ESP32 program (ESPHome, web page and Home Assistant) and wiring for the belt-lift. Run `firmware/tests/run.sh` after changing the motion code.
- `sizers/`: the interactive sizer tools (self-contained HTML + JS engineering models). `sizers/set-aside/` holds tools for dropped designs.
- `HANDOFF.md` and `docs/project-doc-original.md` are the record of the older split-belt and tape-lift designs: read them only when a question is about those.

## Current state in one paragraph
The belt-lift design is the one being built, first for the current 113.8 in screen (193.2 mm of travel needed) and able to grow to 135 in later. Fabric roller masks have their springs inside the rollers. At each corner a GT2 belt runs inside a 2020 V-slot track, driven by a NEMA 17. Everything sits in a 3D printed box with velvet lids. Two versions are kept up to date, bolted and printed joints.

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
- Flag estimated values clearly (several specs are still estimates, marked EST in the belt-lift README).

## Conventions
- Units: mm and N internally; inches only where the part is sold that way.
- Keep every part real: name the seller and listing, check dimensions against the listing.
- Sizer pages expose `window.__model()`, `window.__sumText`, and (tape-lift) `window.__opt()`; use Playwright headless to regression-test any model change before publishing.
