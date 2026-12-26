# Wiring

![wiring](wiring.png)

## Parts

The recommended board is a **FYSETC E4**: an ESP32 and four TMC2209 drivers on one 90 x 67 mm board, made for 3D printers. It replaces the ESP32 board, the four driver sticks, the 24 V to 5 V converter and the carrier board that would have had to be made. A sealed **24 V supply that plugs into the wall** replaces the open one, so there is no mains wiring, fuse or cover to make.

| Need | Part | Buy | Price |
|---|---|---|---|
| 1 | Controller | [FYSETC E4](https://www.fysetc.com/products/e4-board-built-in-wi-fi-bluetooth-4-pcs-tmc2209-240mhz-16m-flash) | $28.80 |
| 1 | 24 V 1.67 A supply (40 W), 5 ft lead | [TRC, Mean Well SGA40U24-P1J](https://www.trcelectronics.com/products/mean-well-sga40u24-p1j) | $17.63 |
| 1 | DC jack to screw terminal, 5.5 x 2.1 mm | [Pololu 2449](https://www.pololu.com/product/2449) | $2.95 |
| 1 | Network cable, Cat5e, 50 ft | [eBay 361515587851](https://www.ebay.com/itm/361515587851) | $5.99 |
| 1 kit | JST-XH plugs, 2.54 mm, 2 to 4 pins | Any | EST $10 |

FYSETC sells the board as "No WiFi" and "with WiFi" ($32.00). A buyer reports that both have Wi-Fi: the first has the antenna on the board, the second a plug for an outside antenna. Take the second if the Wi-Fi is weak, because the board sits behind the screen next to the aluminum ring.

The P6KE27A, the 1000 uF capacitor, the A3144 sensors and the magnets on the BOM stay.

**Power needed (EST):** about 16 W in the motors during a move, 5 W while the masks hold, and a few watts for the board and drivers. That is about 20 W, and the supply gives 40. An old 18 to 20 V laptop charger should do too, if it has the same plug with plus in the middle: the board takes 12 to 24 V (EST, not tried).

## Connections, FYSETC E4

| Corner, from the seats | Motor plug | Sensor OUT to | GPIO step / dir / sensor | Driver address |
|---|---|---|---|---|
| Bottom left | X | X_MIN | 27 / 26 / 34 | 1 |
| Bottom right | Y | Y_MIN | 33 / 32 / 35 | 3 |
| Top left | Z | Z_MIN | 14 / 12 / 15 | 0 |
| Top right | E | TE (hotend thermistor) | 16 / 17 / 36 | 2 |

- **Motors:** each motor has two coils: black with green, and red with blue. On the plug, the order is blue, red, black, green (pin 1 to 4 on the V1.0 schematic). What matters is that each coil sits on two neighboring pins. If a coil is reversed the motor just turns the other way.
- **Sensors:** looking at the printed side of the A3144 with the legs down: pin 1 is 5 V, pin 2 is GND, pin 3 is OUT. All four take 5 V and GND from the I2C plug. OUT goes to the signal pin of the sensor plug. The board already has the pull-up resistors and filters, to 3.3 V, so the 5 V never reaches the ESP32.
- **Check with a meter first:** power the board, find 5 V and GND on the I2C plug, and mark them. The schematic is for V1.0 and your board may be newer. The sensors die if these are swapped.
- **Sensorless jumpers:** leave the three jumpers near the drivers off. They connect the drivers' stall signals to the sensor inputs.
- **24 V:** jack to the board's 24 V input with 18 AWG, plus to plus. Put the P6KE27A and the capacitor across the same two screws. The stripe on the P6KE27A goes to plus; the stripe on the capacitor marks minus. The board has its own TVS diode, but it only acts above about 31 V, which is over the 29 V the drivers are made for. Keep the P6KE27A.
- **Never unplug a motor while the 24 V is on.** That can kill its driver.

## Where it goes and how long the cables are

Screw the board to the left side tube (from the seats), on standoffs, halfway between its two cable holes. They are 145 mm apart, with the middle about 710 mm above the bottom image edge: clear of the strut bracket, which sits 455 mm below the top edge. There is 43 mm between the wall and the screen frame. The board with heat sinks is about 25 mm high (EST), so measure it before you choose the standoffs. The supply stays at the outlet, and only its thin 24 V lead loops across the hinge. The lead is 5 ft long: from the board up over the hinge takes about 3 ft of it, so have an outlet or an extension cord within 2 ft of the top left corner of the screen.

| Cable | Length each | Note |
|---|---|---|
| Left motors | 0.5 m | their own 1 m cable reaches |
| Right motors | 2.9 m | add 2.2 m |
| Left sensors | 0.9 m | |
| Right sensors | 3.4 m | |

That adds up to about 13 m, and a 50 ft network cable is 15 m (EST: lengths taken from the CAD with some slack). Cut its plugs off. Two of these cables side by side go through a 12 mm hole, but no plug does: pull them through first, then make the ends.

The listing doesn't give the wire size, so count on thin wire, 26 AWG (EST). That is why each motor lead gets two of them.

- **Right motors:** cut the motor's own cable about 10 cm before its end and splice 2.2 m of network cable in between. Then a normal motor wire still goes into the plug on the board. Each coil runs on two twisted pairs:

  | Motor wire | Network wires |
  |---|---|
  | black | blue and orange |
  | green | blue/white and orange/white |
  | red | green and brown |
  | blue | green/white and brown/white |

  This adds 0.3 to 0.5 ohm to each coil (EST), under 1 V of the 24.
- **Sensors:** orange is 5 V, blue is OUT and blue/white is GND, so that OUT is twisted with GND. The other five wires stay loose. Where you can, keep the sensor cables a few cm away from the motor cables.

## Second option: the parts from the first BOM

If you already have the ESP32-DevKitC-32E, the four BTT TMC2209 V1.3 sticks, the LRS-100-24 and the 5 V converter, they work too. Set `board: !include boards/devkit-btt.yaml` in `automask.yaml`. It means soldering a carrier on perfboard, and the LRS-100-24 needs a fused AC inlet and a cover.

| Corner | STEP | DIR | Sensor OUT | MS1 | MS2 |
|---|---|---|---|---|---|
| Bottom left | 27 | 26 | 34 | GND | GND |
| Bottom right | 33 | 32 | 35 | 3.3 V | GND |
| Top left | 14 | 13 | 39 | GND | 3.3 V |
| Top right | 16 | 17 | 36 | 3.3 V | 3.3 V |

- **All four sticks:** EN to GPIO25 with a 10k resistor from EN to 3.3 V, so the motors stay off while the ESP32 starts. VIO to 3.3 V, GND to GND, VM to 24 V with a 100 uF 35 V capacitor right at each stick.
- **UART:** join the four PDN_UART pins. GPIO21 goes straight to them, GPIO22 through a 1k resistor.
- **Sensors:** each OUT needs a 10k resistor to 3.3 V and a 100 nF capacitor to GND at the ESP32. GPIO34 to 39 have no pull-up of their own. The sensors take 5 V from the converter.
- **5 V converter** to the ESP32's 5V pin. Don't have it and USB plugged in at the same time.

## Sources

- Pins: Marlin's `pins_FYSETC_E4.h`, the [E4 V1.0 schematic](https://forum.astronomie.de/attachments/fysetc-e4_v1-0-sch-pdf.416895/) and the [E4 page](https://fysetc.github.io/E4)
- Motor wire colors: [StepperOnline 17HS16-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-64ozin-2a-42x40mm-4wires-w-1m-cable-and-connector-17hs16-2004s1)
- Driver limits: [TMC2209 datasheet](https://www.analog.com/media/en/knowledge-bundles/tmc2209_datasheet_rev1.09.md)
