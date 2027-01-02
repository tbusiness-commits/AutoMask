# Masking controller: program and wiring

An ESP32 that moves the four corners of the belt-lift masking. You control it from a web page on any phone or computer on your Wi-Fi, and from Home Assistant. It runs on its own: Home Assistant can be off and the page still works.

| | |
|---|---|
| ![web page](page.png) | ![wiring](wiring/wiring.png) |

**Status:** nothing has run on real hardware yet. The full program compiles for both boards. The motion part and the line set-up pass 362 checks against a simulated masking. The compiled program also ran on an emulated ESP32 with simulated drivers and sensors: homing, moves, trim, stop, a custom ratio and the whole line set-up, all from the web page. Motor direction, noise, the exact spot where the sensors switch and the pinch stop can only be checked on the bench.

## What is in here

| Path | What |
|---|---|
| `automask.yaml` | The settings file: screen size, motor currents, and every control you see. Start here |
| `small-test.yaml` | The same program for the 28.9 in [small test version](../cad/belt_lift/SMALL_TEST_VERSION.md): upload this one instead |
| `boards/` | Pins for the two boards: `fysetc-e4.yaml` (recommended) and `devkit-btt.yaml` |
| `components/automask/motion.cpp` | Homing, moves, stop, pinch stop. Plain C++, no ESP32 code |
| `components/automask/calibration.h` | Works out every ratio from the two saved lines |
| `components/automask/stepgen.cpp` | Sends the step pulses from a hardware timer, so Wi-Fi can't disturb the motion |
| `components/automask/tmc2209.cpp`, `automask.cpp` | The drivers, and the link to ESPHome |
| `components/automask/web/` | The web page and the test picture (`tools/test_picture.py` draws it) |
| `wiring/README.md` | Parts, wiring, cable lengths |
| `tests/run.sh` | The tests that run on a PC (needs g++) |

It is built with [ESPHome](https://esphome.io), because then Home Assistant finds the masking by itself, updates go over Wi-Fi, and settings are kept. ESPHome's own stepper code makes its pulses between other jobs, which is uneven and noisy, so the motion part here is its own.

## How it moves

- **Ratios:** 16:9, 1.85, 2.00, 2.20, 2.35, 2.39, or any ratio from 1.78 to 2.76. The positions come from the two lines you save on your own screen (below). Until you do that, they come from `screen_diagonal` with the same formulas as the CAD: 192.2 mm for 2.39 at 113.8 in.
- **Overlap:** a mask goes 3.5 mm past the edge of the film's picture, as in the CAD, so no bright line shows. Change it on the page, 0 to 10 mm.
- **Speed:** 100 mm/s with an S curve at both ends. 2.39 to 16:9 takes 2.4 s. The Speed setting goes from 20 to 120.
- **Homing:** each corner finds its own hall sensor at 20 mm/s, backs off, then touches it again at 4 mm/s. That squares the bar. It takes about 12 s from 2.39, and about 2 s when the masks are already parked.
- **Check at every park:** all four magnets have to be at their sensors at 16:9. If not, steps were lost, and it homes again once.
- **Motors off at 16:9:** after 10 minutes the bars settle 1.9 mm onto the bumpers and the motors switch off. The next move homes first. While a mask is out the motors keep holding.
- **Stop** ends a move smoothly. **Pinch stop** (off until you set it, step 7) stops at once and backs off 15 mm.
- **Power cut:** the bottom mask drops open and the top one stays up, as designed. Nothing moves when the power returns, unless you turn on "Home at power-up".

## Set the ratios from the screen

| Test picture | On your phone |
|---|---|
| ![test picture](components/automask/web/test.png) | ![line set-up](lines.png) |

1. Show the test picture full screen through the projector. Open `http://automask.local/test.png` in a browser on the player, or save it and show it as a photo or from a media server. The white line has to show on all four sides: turn off overscan and any zoom.
2. On the page, open "Set the ratios from the screen" and press Start. The masks stop about 3 mm before the white 16:9 line.
3. Move each mask until its edge just touches the line, without covering it. Look from your seat. Use the arrows with 5, 1 and 0.2 mm for the whole mask, then the left and right end if the line and the bar are not parallel. Save.
4. The masks go to about 5 mm before the yellow 2.39 line. Do the same there and save.

The masks then go to 2.39, and the page shows the picture size it found. The trims go back to 0. The positions stay when the power is off. Do it again after you move or zoom the projector.

**How it works:** the controller keeps 8 numbers, one for each end of each mask at each line. The bar above or below a picture of width W and ratio r is W/2 x (9/16 - 1/r) high, so the position of a mask is a straight line in 1/r. Two points on that line give every other ratio, without a tape measure. It also takes in a picture that is shifted, a bit tilted, or not the same at the top and bottom, and most of the shadow offset from the bars hanging 8 to 33 mm in front of the screen.

**How exact:** each ratio is as good as your eye at the lines. 0.5 mm off at the yellow line gives 0.5 mm at 2.39 and 0.1 mm at 1.85. The picture size is only for information and is less exact: 0.5 mm off on both masks changes the width by 7 mm.

**If the mask already covers the white line when parked,** the picture is more than 7 mm bigger than the screen at that edge. Zoom the projector so it fits.

**The yellow box is 3840 x 1608 pixels** (1920 x 804 in HD), a common size for 2.39 films. Films vary by a few pixels, and the overlap covers that.

## Set it up

Start on the bench with the bars off. The direction check works with one corner connected; homing needs all four sensors.

1. **Install ESPHome** 2026.12 or newer: the ESPHome Device Builder app in Home Assistant, or `pip install esphome` on a computer.
2. **Copy this folder.** For Home Assistant, copy `automask.yaml`, `boards/` and `components/` into `/config/esphome/`.
3. **Secrets:** copy the lines of `secrets.example.yaml` into `secrets.yaml` next to it and fill them in.
4. **Settings:** check the board, `screen_diagonal` and the currents at the top of `automask.yaml`. The screen size only has to be close, because step 8 measures the picture. For the 135 in screen use `screen_diagonal: "135"`, `bottom_run: 1.4A` and `park_gap: 8`.
5. **First upload** over USB, with the 24 V unplugged: `esphome run automask.yaml`, or Install, then Plug into this computer. After that, updates go over Wi-Fi.
6. **Check each corner.** Plug in the 24 V and open `http://automask.local` (or the address your router shows). The status should read "Needs homing". If it names a driver that doesn't answer, check that motor plug's driver and the 24 V.
   - **Direction:** put the carriage in the middle of the track by hand with the power off. Under "Set-up and fine tuning", press the button for that corner. The carriage should move 5 mm toward the middle of the picture. If it goes the other way, change `inverted` for that corner in `automask.yaml` and upload again. Do this for all four before you press a ratio.
   - **Sensor:** the page shows "home sensor not found" if a magnet is the wrong way round. Turn it over.
   - **Home** with your hand on the 24 V plug the first time.
7. **Pinch stop:** in Home Assistant, turn on the four "Load" sensors (they are off by default). Run a few full moves both ways and note the lowest value. Set "Pinch stop level" to about half of it, then block the bar with your hand. Raise it if it doesn't stop, lower it if it stops for no reason. The value changes with speed and current, so set those first. Even without it, the motors stall at roughly 60 N on the whole bar (EST).
8. **Set the ratios from the screen**, as described above. The level settings and trims are only for small changes after that.
9. Turn on **Home at power-up** when everything works.

## Home Assistant

Go to Settings, then Devices & services. The masking shows up as discovered. Add it and paste the `api_key` from your `secrets.yaml`. You get:

| Control | What |
|---|---|
| Aspect ratio | The presets, as a drop-down |
| Custom ratio | Used when Aspect ratio is Custom |
| Stop, Home | Buttons |
| Status, Moving, Problem | What it is doing. Problem is on when it needs you |
| Top mask, Bottom mask | mm of the picture covered |
| Picture size | From the saved lines, or "typed in" |
| Speed, trims, Overlap, levels, Pinch stop level, Home at power-up | Settings |

There is also an action, `esphome.automask_set_ratio`, that takes any ratio. It lets an automation pass on a number that another device reports.

Example: open the masks when the projector turns off. Put your own projector in place of `media_player.projector`, and check the entity names on the masking's device page.

```yaml
automation:
  - alias: Open the masks when the projector turns off
    triggers:
      - trigger: state
        entity_id: media_player.projector
        to: "off"
    actions:
      - action: select.select_option
        target:
          entity_id: select.automask_aspect_ratio
        data:
          option: "16:9"
```

## Who can use the page

Anyone on your Wi-Fi can open the page and move the masks. To ask for a password, add the `auth` line shown under `web_server` in `automask.yaml`. Home Assistant's link and updates over Wi-Fi are encrypted with your key.

## Not verified yet

- The place where the hall sensors switch (2.5 mm inward from park) comes from the CAD's magnet model. The line set-up takes out what is left.
- The motor directions in `automask.yaml` are a best guess. Step 6 checks them.
- The pinch stop reads the driver's load value, which has to be tuned on the real belts.
- The currents are set as RMS amps, read as 65% and 40% of the motor's 2 A. Feel the motors and drivers after an hour of holding.
