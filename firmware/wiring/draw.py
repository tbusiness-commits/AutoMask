"""Draws wiring.svg: python draw.py"""
o = []
W, H = 1600, 1120
RED, BLK, GRN, BLU, YEL = "#c8281e", "#222222", "#1d8a3a", "#1f5fc4", "#c98a00"


def t(x, y, s, size=20, a="start", w=400, c="#1b1c1f"):
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{a}" font-weight="{w}" fill="{c}">{s}</text>')


def box(x, y, w, h, fill="#fff", s="#8b8e96", r=8, sw=2):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{s}" stroke-width="{sw}"/>')


def wire(pts, c, w=4):
    d = "M" + "L".join(f"{x} {y}" for x, y in pts)
    o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')


def dot(x, y, c):
    o.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>')


BX, BY, BW, BH = 600, 250, 400, 700
t(40, 56, "Masking controller wiring", 34, w=700)
t(40, 90, "Corners as seen from the seats. Plugs are drawn by function, not where they sit on the board.", 20, c="#55585f")

# board
box(BX, BY, BW, BH, "#e9edf2", "#5a6270", 12, 3)
t(800, 420, "FYSETC E4", 30, "middle", 700)
t(800, 450, "ESP32 and", 18, "middle")
t(800, 473, "four TMC2209", 18, "middle")

# power
box(60, 130, 250, 84)
t(185, 165, "Mean Well SGA40U24", 20, "middle", 700)
t(185, 192, "24 V, 1.67 A, at the outlet", 18, "middle")
box(400, 130, 130, 84)
t(465, 165, "Jack to", 18, "middle")
t(465, 189, "screw terminal", 18, "middle")
wire([(310, 172), (400, 172)], "#444", 9)
box(720, 235, 160, 54, "#fff", "#5a6270", 6)
t(800, 269, "24 V in", 20, "middle", 700)
wire([(530, 152), (840, 152), (840, 235)], RED, 5)
wire([(530, 192), (760, 192), (760, 235)], BLK, 5)
t(852, 226, "+", 24, w=700, c=RED)
t(738, 226, "&#8722;", 24, "middle", 700)
# TVS and capacitor
for x, n1, n2 in ((950, "P6KE27A", "stripe to +"), (1180, "1000 &#181;F", "stripe to &#8722;")):
    box(x, 126, 180, 92, "#fff8e6", "#c9a24a")
    t(x + 90, 164, n1, 20, "middle", 700)
    t(x + 90, 192, n2, 18, "middle")
wire([(840, 152), (950, 152)], RED, 3); dot(840, 152, RED)
wire([(760, 206), (950, 206)], BLK, 3); dot(760, 206, BLK)
wire([(1130, 152), (1180, 152)], RED, 3)
wire([(1130, 206), (1180, 206)], BLK, 3)
t(1385, 164, "Both across the 24 V,", 18)
t(1385, 188, "at the board's terminal", 18)


def corner(left, y, name, plug, plugpin, sens):
    """A motor and its home sensor on one side of the board."""
    mx = 60 if left else 1340
    edge = BX if left else BX + BW
    s = 1 if left else -1
    a = mx + 200 if left else mx            # wire side of the motor box
    box(mx, y, 200, 130, "#dfe2e6", "#5a6270")
    t(mx + 100, y + 34, name, 20, "middle", 700)
    t(mx + 100, y + 64, "motor", 18, "middle")
    px = edge - 14 if left else edge - 106
    box(px, y - 2, 120, 134, "#fff", "#5a6270", 6)
    t(px + 60, y + 58, "Motor", 18, "middle")
    t(px + 60, y + 86, plug, 24, "middle", 700)
    for i, (c, n) in enumerate(((BLU, "blue"), (RED, "red"), (BLK, "black"), (GRN, "green"))):
        yy = y + 20 + i * 30
        wire([(a, yy), (px if left else px + 120, yy)], c)
        t((a + (px if left else px + 120)) / 2, yy - 5, n, 16, "middle", c=c)
    sy = y + 160
    box(mx, sy, 200, 92, "#f6f6f4", "#8b8e96")
    t(mx + 100, sy + 38, "Hall sensor", 19, "middle", 700)
    t(mx + 100, sy + 64, "A3144", 18, "middle")
    box(px, sy + 48, 120, 44, "#fff", "#5a6270", 6)
    t(px + 60, sy + 77, sens, 18, "middle", 700)
    wire([(a, sy + 70), (px if left else px + 120, sy + 70)], YEL)
    t((a + (px if left else px + 120)) / 2, sy + 65, "OUT (pin 3)", 16, "middle", c=YEL)
    rail5, railg = (a + s * 60, a + s * 90)
    wire([(a, sy + 18), (rail5, sy + 18)], RED, 3)
    wire([(a, sy + 44), (railg, sy + 44)], BLK, 3)
    dot(rail5, sy + 18, RED)
    dot(railg, sy + 44, BLK)
    return rail5, railg, sy


l1 = corner(True, 320, "Top left", "Z", 0, "Z_MIN")
corner(True, 640, "Bottom left", "X", 0, "X_MIN")
r1 = corner(False, 320, "Top right", "E", 0, "TE")
corner(False, 640, "Bottom right", "Y", 0, "Y_MIN")
# sensor supply rails
box(700, 890, 200, 80, "#fff", "#5a6270", 6)
t(800, 922, "I2C plug", 20, "middle", 700)
t(730, 955, "5V", 18, "middle", c=RED)
t(870, 955, "GND", 18, "middle")
for rail5, railg, sy in (l1, r1):
    wire([(rail5, sy + 18), (rail5, 1040), (730, 1040), (730, 970)], RED, 3)
    wire([(railg, sy + 44), (railg, 1010), (870, 1010), (870, 970)], BLK, 3)
t(800, 1086, "All four sensors share this 5V (sensor pin 1) and GND (sensor pin 2)", 19, "middle")
# the rails pass behind the motor and signal wires: mark that they don't connect
t(40, 1086, "Crossings without a dot don't connect", 17, c="#55585f")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">'
       f'<rect width="{W}" height="{H}" fill="#fff"/>' + "".join(o) + "</svg>")
open(__file__.replace("draw.py", "wiring.svg"), "w").write(svg)
