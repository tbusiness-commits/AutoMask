# AutoMask

DIY motorized constant-width aspect-ratio masking for a 135" 16:9 home theater screen. Top and bottom masks first, adaptable to left and right. Masks to 2.39:1 (215.5 mm travel per mask at 135").

Status: design phase. Two designs are live (split-belt units and tape-lift roller masks) and nothing is built yet.

## What's here

| Path | What it is |
| --- | --- |
| [`HANDOFF.md`](HANDOFF.md) | Full design record: goals, both live designs, specs, parts with links, open risks, formulas, history, next steps |
| [`CLAUDE.md`](CLAUDE.md) | Short project brief and working conventions |
| [`docs/project-doc-original.md`](docs/project-doc-original.md) | The original project doc as of Nov 26, 2026 (verbatim source) |
| [`firmware/`](firmware/README.md) | Masking controller for the belt-lift: ESP32 program with web page and Home Assistant, wiring, set-up steps |
| [`sizers/tape-lift-roller-mask-sizer.html`](sizers/tape-lift-roller-mask-sizer.html) | Interactive sizer for the tape-lift roller mask design |
| [`sizers/split-belt-masking-sizer.html`](sizers/split-belt-masking-sizer.html) | Interactive sizer for the split-belt design |
| [`sizers/set-aside/`](sizers/set-aside/) | Sizers for dropped designs (crank arm, disc crank, belt loop), kept for reference |

## Using the sizers

Each sizer is a self-contained HTML file. Download it and open it in a browser; no install or server needed.
