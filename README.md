# AutoMask

DIY motorized constant-width aspect-ratio masking for a 16:9 home theater screen, first at 113.8 in and able to grow to 135 in. Top and bottom masks first, adaptable to left and right. Masks to 2.39:1.

Status: the belt-lift design is the one being built, in two versions (bolted and printed joints). The split-belt and tape-lift designs are kept for reference.

## What's here

| Path | What it is |
| --- | --- |
| [`cad/belt_lift/`](cad/belt_lift/README.md) | The design being built: parametric CAD model, key numbers, drawings, parts lists |
| [`HANDOFF.md`](HANDOFF.md) | History: full record of the older split-belt and tape-lift designs |
| [`CLAUDE.md`](CLAUDE.md) | Short project brief and working conventions |
| [`docs/project-doc-original.md`](docs/project-doc-original.md) | The original project doc as of Nov 26, 2026 (verbatim source) |
| [`firmware/`](firmware/README.md) | Masking controller for the belt-lift: ESP32 program with web page and Home Assistant, wiring, set-up steps |
| [`sizers/tape-lift-roller-mask-sizer.html`](sizers/tape-lift-roller-mask-sizer.html) | Interactive sizer for the tape-lift roller mask design |
| [`sizers/split-belt-masking-sizer.html`](sizers/split-belt-masking-sizer.html) | Interactive sizer for the split-belt design |
| [`sizers/set-aside/`](sizers/set-aside/) | Sizers for dropped designs (crank arm, disc crank, belt loop), kept for reference |

## Using the sizers

Each sizer is a self-contained HTML file. Download it and open it in a browser; no install or server needed.
