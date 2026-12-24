"""Assembly drawings of the belt-lift design as a PDF (11 x 17 in sheets), made from the same solids as the print files.

    pip install cadquery==2.8.0 reportlab scipy pillow
    python drawings.py               -> out/belt_lift_drawings.pdf
    python drawings.py corner roller -> only those sheets, in out/preview/ (names: see SHEETS)

Part numbers are the same on every sheet. Names, quantities and sellers of bought parts are read from BOM.md, so a part
that is renamed there has to be renamed in ITEMS too (the script stops if one doesn't match).
"""
import math
import os
import re
import sys

import cadquery as cq
import numpy as np
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import parts as pt  # noqa: E402
from drawing_kit import DIM, FAINT, INK, MM, RED, SHEET, Part, Sheet, View, fonts  # noqa: E402
from params import P  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT, BACK, SIDE = (0, 1, 0), (0, -1, 0), (1, 0, 0)          # toward the viewer: from the seats, from the wall, from the image toward the edge
ISO = (0.62, 0.68, 0.42)                                       # from the seats, from above, from the image side

# number: (short name, second line, source name). Source: a printed part (parts_list.md) or the "Part" cell in BOM.md
PRINTED = {
    1: ("Corner block", "corner_block_L / _R", ["corner_block_L", "corner_block_R"]),
    2: ("Motor block", "motor_block_L / _R", ["motor_block_L", "motor_block_R"]),
    3: ("Carriage", "carriage_L / _R", ["carriage_L", "carriage_R"]),
    4: ("Slide shoe", "slide_shoe", ["slide_shoe"]),
    5: ("Bar shoe", "bar_shoe", ["bar_shoe"]),
    6: ("Wire block", "wire_block", ["wire_block"]),
    7: ("Roller plug", "roller_plug", ["roller_plug"]),
    8: ("Spring anchor", "spring_anchor", ["spring_anchor"]),
    9: ("Axle ring", "axle_ring", ["axle_ring"]),
    10: ("Drive pulley", "pulley_20T", ["pulley_20T"]),
    11: ("Idler", "idler_20T", ["idler_20T"]),
    12: ("Bumper, TPU", "bumper", ["bumper"]),
    13: ("Box corner", "shell_corner_L / _R", ["shell_corner_L", "shell_corner_R"]),
    14: ("Box section", "shell_rail", ["shell_rail"]),
    15: ("Box section, hinge", "shell_rail_hinge", ["shell_rail_hinge"]),
    16: ("Side section", "shell_side", ["shell_side"]),
    17: ("Side section, motor", "shell_side_motor_L / _R", ["shell_side_motor_L", "shell_side_motor_R"]),
    18: ("Side section, lid rest", "shell_side_post", ["shell_side_post"]),
    19: ("Lid, top and bottom", "lid_rail", ["lid_rail"]),
    20: ("Lid, side", "lid_side", ["lid_side"]),
}
BOUGHT = {
    21: ("Track", "2020 V-slot, 400 mm", "2020 V-slot, black, 400 mm"),
    22: ("Motor", "17HS16-2004S1", "NEMA 17 stepper motor"),
    23: ("Belt", "GT2, 6 mm, 876 mm", "GT2 belt, 6 mm wide"),
    24: ("693ZZ bearing", "3 x 8 x 4", "693ZZ bearing"),
    25: ("608 bearing", "8 x 22 x 7", "608-2RS bearing"),
    26: ("Shoe spring", "2006N203", "Spring for the back slide shoes"),
    27: ("Roller tube", "2 in, 2558 mm", "Roller tube, 2 in, with fabric tape on it"),
    28: ("Roller spring", "9662K44, 36 in", "Roller spring"),
    29: ("Axle rod", "M8 x 1 m", "Threaded rod, M8 x 1 m"),
    30: ("Sleeve on the rod", "heat shrink, 860 mm", "Heat shrink, 3/8 in x 4 ft"),
    31: ("Small washer", "8.5 x 12 x 1", "Small washer, 8 mm hole"),
    32: ("Mask bar", "1 x 1.5 x 0.062 tube", "Aluminum tube, 1 x 1.5 x 0.062 in"),
    33: ("Ring tube", "1 x 1.5 x 0.062 tube", "Aluminum tube, 1 x 1.5 x 0.062 in"),
    34: ("Bar wire", "1/16 in, coated", "Wire for the bars, 1/16 in"),
    35: ("Wire sleeve", "1/16 in, crimped", "Aluminum sleeve for 1/16 in wire"),
    36: ("Dowel pin", "5 x 16", "Dowel pin, 5 x 16 mm"),
    37: ("Foam rod", "1-1/4 in, 8 per bar", "Foam backer rod, 1-1/4 in"),
    38: ("Mask fabric", "duvetyne, 2559 x 560", "Black duvetyne, 12 oz FR, 54 in wide"),
    39: ("Magnet", "6 x 3", "Magnet, 6 x 3 mm disc"),
    40: ("Hall switch", "A3144", "Hall switch, A3144"),
    41: ("Corner brace", "4 in", "Corner brace, 4 in"),
    42: ("Hinge arm", "1/8 x 1-1/2 steel, bent", "Steel flat bar, 1/8 x 1-1/2 x 36 in"),
    43: ("Piano hinge", "1-1/2 x 30 in", "Piano hinge, 1-1/2 x 30 in"),
    44: ("Wall ledger", "1 x 4 board, 2673 mm", "1 x 4 board, 10 ft"),
    45: ("Gas strut", "20 in, 120 lb", "Gas struts, 20 in, 120 lb"),
    46: ("Ball bracket, flat", "9512K91", "Flat bracket with 10 mm ball stud"),
    47: ("Ball bracket, 90 deg", "9512K92", "90 degree bracket with 10 mm ball stud"),
    48: ("Lid fastener dots", "under 2.5 mm", "Thin reclosable fastener dots"),
}
SCREWS = {
    51: ("M3 x 8", "socket head", "M3 x 8 socket head screw"),
    52: ("M3 x 10", "socket head", "M3 x 10 socket head screw"),
    53: ("M3 x 12", "socket head", "M3 x 12 socket head screw"),
    54: ("M3 x 20", "socket head", "M3 x 20 socket head screw"),
    55: ("M3 x 6", "set screw", "M3 x 6 set screw"),
    56: ("M3 x 8", "flat head", "M3 x 8 flat head screw"),
    57: ("M3 x 10", "flat head", "M3 x 10 flat head screw"),
    58: ("M3 nut", "", "M3 nut"),
    59: ("M3 lock nut", "", "M3 nylon lock nut"),
    60: ("M4 x 16", "socket head", "M4 x 16 socket head screw"),
    61: ("M4 x 30", "socket head", "M4 x 30 socket head screw"),
    62: ("M4 x 10", "flat head", "M4 x 10 flat head screw"),
    63: ("M4 x 12", "flat head", "M4 x 12 flat head screw"),
    64: ("M4 x 16", "flat head", "M4 x 16 flat head screw"),
    65: ("M4 x 40", "hex, full thread", "M4 x 40 hex bolt, full thread"),
    66: ("M4 nut", "", "M4 nut"),
    67: ("M4 washer", "", "M4 washer"),
    68: ("M5 x 10", "socket head", "M5 x 10 socket head screw"),
    69: ("M5 T-nut", "drop-in", "M5 drop-in T-nut for 2020 V-slot"),
    70: ("M8 nut", "", "M8 nut"),
    71: ("M8 x 40", "hex, full thread", "M8 x 40 hex bolt, full thread"),
    72: ("#8 x 1/2", "flat, self-drilling", "#8 x 1/2 in flat head self-drilling screw"),
    73: ("#8 x 2", "pan head", "#8 x 2 in pan head screw"),
    74: ("#10 x 3/4", "pan, self-drilling", "#10 x 3/4 in pan head self-drilling screw"),
    75: ("#10 x 3/4", "flat, self-drilling", "#10 x 3/4 in flat head self-drilling screw"),
    76: ("Lag screw", "1/4 x 2-1/2", "1/4 x 2-1/2 in lag screw"),
}
NAMES = {**PRINTED, **BOUGHT, **SCREWS}
OWN_QTY = {4: "16 + 2 spare", 32: "2 at 2561 mm", 33: "2 at 2513, 2 at 1361", 42: "6 arms, 2 wall plates"}

COLOR = {1: "#e8a95b", 2: "#7fb2d9", 3: "#e2796b", 4: "#7d6bb0", 5: "#8cc27e", 6: "#d9c04e", 7: "#e8a95b", 8: "#e2796b", 9: "#7fb2d9",
         10: "#c98bc0", 11: "#c98bc0", 12: "#5a5f66", 13: "#f0c9a4", 14: "#f5dcc3", 15: "#eab98a", 16: "#f5dcc3", 17: "#eab98a", 18: "#f0cfae",
         19: "#b9c3cd", 20: "#a5b2bf", 21: "#aeb7c0", 22: "#8d949c", 23: "#4b4f55", 24: "#c9ced4", 25: "#c9ced4", 26: "#3aa76d", 27: "#d5dade",
         28: "#3aa76d", 29: "#9aa3ac", 30: "#565b61", 31: "#e4e7ea", 32: "#cfe0ee", 33: "#c2d3df", 34: "#ee7a1c", 35: "#d2d6da", 36: "#8b939b",
         37: "#6d737a", 38: "#4a4d52", 39: "#d64545", 40: "#444444", 41: "#8f979f", 42: "#7c8791", 43: "#b8bfc6", 44: "#dcb884", 45: "#8f979f"}
WOOD, SCREEN, METAL = "#ecd9b8", "#ffffff", "#b4bbc2"


# ---------------------------------------------------------------- screws and small bought parts, bottom-right corner
HEADS = {3: (5.5, 3.0, 2.5), 4: (7.0, 4.0, 3.0), 5: (8.5, 5.0, 4.0)}      # socket head: across, high, key


def screw(axis, c, seat, sign, d, L, kind="cap"):
    """Shank from the seat along sign, head on the other side. "flat": seat is the flush face."""
    lohi = lambda a, b: sorted((a, b))
    s = pt.cyl(axis, c, d / 2, *lohi(seat, seat + sign * L))
    if kind == "cap":
        w, h, key = HEADS[d]
        s = s.union(pt.cyl(axis, c, w / 2, *lohi(seat, seat - sign * h))).cut(pt.hexprism(axis, c, key, *lohi(seat - sign * h * 0.45, seat - sign * (h + 1))))
    elif kind == "flat":
        hd = {3: 6.0, 4: 8.0, 4.8: 9.0}[d]
        s = s.union(pt.csk(axis, c, seat, sign, d, hd, L)).cut(pt.hexprism(axis, c, d * 0.6, *lohi(seat + sign * d * 0.45, seat - sign)))
    return s


def nut(axis, c, d, a0, a1):
    af = {3: 5.5, 4: 7.0}[d]
    f = pt.hexprism if axis != "x" else (lambda ax, *a: pt.hexprism_x(*a))
    return f(axis, c, af, a0, a1).cut(pt.cyl(axis, c, d / 2, a0 - 1, a1 + 1))


def corner_screws(p):
    """Everything that is bought or small at one corner and isn't in build.corner_set, as (tag, item, shape). The spots
    are those of parts.fastener_checks."""
    xt, yt, zc = p.x_t, p.y_t, p.z_c0
    ymf, h, out = p.y_motor_face, p.motor_hole_pitch / 2, []
    add = lambda tag, item, w: out.append((tag, item, w))
    for dx in (-h, h):
        for dz in (-h, h):
            add("motor_screws", 51, screw("y", (xt + dx, p.z_p + dz), ymf + p.motor_wall_t, -1, 3, 8))
    for z in pt.tnut_zs(p):
        add("tnut_screws", 68, screw("y", (xt, z), ymf, 1, 5, 10))
        yf = yt - p.ext / 2
        add("tnuts", 69, pt.box(xt - 4.8, xt + 4.8, yf + 2.0, yf + 5.0, z - 3.8, z + 3.8).cut(pt.cyl("y", (xt, z), 2.5, yf, yf + 9)))
    for sy in (1, -1):
        c = (yt + sy * p.shoe_screw_dy, p.shoe_screw_z)
        add("bar_screws", 53, screw("x", c, p.x_bar_end, -1, 3, 12))
        add("bar_nuts", 58, pt.hexprism("x", c, 5.5, p.x_plate_in + 0.55, p.x_plate_in + 2.95).cut(pt.cyl("x", c, 1.5, p.x_plate_in - 1, p.x_plate_in + 4)))
    for dz in (-p.shoe_pitch / 2, p.shoe_pitch / 2):
        c = (xt, zc + dz)
        add("front_shoe_screws", 57, screw("y", c, yt + p.ext / 2 + p.arm_gap + p.arm_t, -1, 3, 10, "flat"))
        seat = yt - p.ext / 2 - p.arm_gap_back - p.arm_t_back + p.shoe_spring_seat
        add("back_shoe_screws", 53, screw("y", c, seat - p.shoe_spring_set, 1, 3, 12))
        add("shoe_springs", 26, pt.cyl("y", c, p.shoe_spring_od / 2, seat - p.shoe_spring_set, seat).cut(pt.cyl("y", c, p.shoe_spring_od / 2 - 0.5, seat - 20, seat + 1)))
    half = p.nut_af / 2 + 0.15
    z_lip, zn = p.z_roller + half + 7.4, p.z_roller - half - 3.5
    c = pt.axle_screw(p)
    add("axle_lock", 61, screw("z", c, z_lip, -1, 4, 30))
    add("axle_lock_nut", 66, nut("z", c, 4, zn - 3.3, zn - 0.1))
    ys = p.y_shell - p.shell_t
    for c in pt.wall_screws(p):
        add("corner_block_screws", 62, screw("y", c, ys, 1, 4, 10, "flat"))
        add("corner_block_nuts", 66, nut("y", c, 4, p.y_wall + 5 - pt.M4_TRAP + 0.05, p.y_wall + 4.85))
    for c in pt.motor_screws(p):
        yw = p.y_wall + 5
        add("motor_block_screws", 64, screw("y", c, ys, 1, 4, 16, "flat"))
        add("motor_block_nuts", 67, pt.cyl("y", c, 4.5, yw, yw + 0.8).cut(pt.cyl("y", c, 2.1, yw - 1, yw + 2)))
        add("motor_block_nuts", 66, nut("y", c, 4, yw + 0.8, yw + 4.0))
    m = (pt.x_magnet(p), zc - p.plate_half_z + p.magnet_up)
    add("magnet", 39, pt.cyl("y", m, p.magnet_d / 2, p.carriage_back + 0.1, p.carriage_back + 0.1 + p.magnet_h))
    yh = p.carriage_back - p.hall_gap
    hall = pt.box(m[0] - 2.1, m[0] + 2.1, yh - 1.6, yh, p.z_hall - 1.6, p.z_hall + 1.6)
    for a in (-1.3, 0.0, 1.3):
        hall = hall.union(pt.box(m[0] + a - 0.25, m[0] + a + 0.25, yh - 1.0, yh - 0.6, p.z_hall + 1.5, p.z_hall + 13))
    add("hall", 40, hall)
    bx, by = pt.bumper_xy(p)
    add("bumper_low", 12, pt.bumper().translate((bx, by, p.z_bumper_bot_top - 10.0)))
    add("bumper_high", 12, pt.bumper().rotate((0, 0, 0), (1, 0, 0), 180).translate(((p.x_plate_in + p.x_plate_out) / 2, yt + 8, p.z_te - 27.0)))
    return out


def wire_hardware(p):
    """The bought parts of parts.bar_wire, one by one."""
    yt, zw = p.y_t, p.z_bar_c - p.wire_e
    x0, xb = p.x_plate_out, p.x_bar_end + pt.WIRE_BLOCK[0]
    xp = xb + pt.WIRE_BLOCK[2]
    c = (yt, zw)
    loop = pt.cyl("y", (xp, zw), p.wire_pin / 2 + p.wire_d, yt - 0.8, yt + 0.8).cut(pt.cyl("y", (xp, zw), p.wire_pin / 2, yt - 1, yt + 1))
    n = cq.Workplane("YZ").polygon(6, 7.0 / math.cos(math.pi / 6)).extrude(3.2).rotate((0, 0, 0), (1, 0, 0), 30).translate((xb + 5.1, yt, zw))
    return [("wire_bolt", 65, pt.cyl("x", c, 2.0, x0 - 1.0, x0 + 39.0).union(pt.hexprism("x", c, 7.0, x0 - 3.8, x0 - 1.0))),
            ("wire_washer", 67, pt.cyl("x", c, 4.5, x0 - 1.0, x0).cut(pt.cyl("x", c, 2.0, x0 - 2, x0 + 1))),
            ("wire_nut", 66, n.cut(pt.cyl("x", c, 2.0, xb, xb + 12))),
            ("wire_pin", 36, pt.cyl("y", (xp, zw), p.wire_pin / 2, yt - 8, yt + 8)),
            ("wire_loop", 34, loop.union(pt.box(xp + 3.0, xp + 12.5, yt - 0.8, yt + 0.8, zw - 2.0, zw + 2.0))),
            ("wire_sleeve", 35, pt.box(xp + 12.0, xp + 21.5, yt - 2.0, yt + 2.0, zw - 3.2, zw + 3.2))]


def axle_hardware(p, spring):
    """The bought parts of parts.roller_axle, one by one."""
    c, xb = (p.y_roller, p.z_roller), pt.plug_bearing_x(p)[0]
    hexa = lambda x, h=p.nut_h: pt.hexprism_x(c, p.nut_af, x, x + h).cut(pt.cyl("x", c, 4.0, x - 1, x + h + 1))
    ring = lambda x: pt.cyl("x", c, 6.25, x, x + 1.0).cut(pt.cyl("x", c, 4.0, x - 1, x + 2))
    x1 = xb - 1.0 - p.nut_h
    out = [("n1", 70, hexa(x1)), ("w1", 31, ring(xb - 1.0)), ("b1", 25, pt.bearing(p, xb))]
    if not spring:
        t = x1 - 1.0 - 5.3
        return out + [("bolt", 71, pt.hexprism_x(c, p.nut_af, t, t + 5.3).union(pt.cyl("x", c, 4.0, t, t + 45.3))), ("w2", 31, ring(x1 - 1.0))]
    t, xa, xr = x1 - p.nut_h, pt.spring_ends_x(p)[1] + 14.0, pt.axle_ring_x(p)
    return out + [("n2", 70, hexa(t)), ("rod", 29, pt.cyl("x", c, 4.0, t, t + p.axle_len)), ("n3", 70, hexa(xa - p.nut_h)), ("n4", 70, hexa(xa)),
                  ("w3", 31, ring(xr - 1.0)), ("b2", 25, pt.bearing(p, xr)), ("w4", 31, ring(xr + p.bearing_w)), ("n5", 70, hexa(xr + p.bearing_w + 1.0)),
                  ("sleeve", 30, pt.cyl("x", c, 4.75, t + 60, t + 920).cut(pt.cyl("x", c, 4.0, t, t + 1000)))]


def pulley_hardware(p):
    """The screws and nuts of parts.idler_axle and parts.pulley_screw, one by one."""
    c, y0, yn = (p.x_t, p.z_i), p.y_t + p.brg_w, p.y_t - p.idler_w / 2 - 0.6 - pt.IDLER_WEB
    ys = p.y_t + p.pulley_belt_from_outer - p.pulley_len + p.set_screw_up
    z0 = p.z_p + p.shaft_flat - 2.5
    sn = pt.hexprism("z", (0, 0), 5.5, p.z_p + 4.1, p.z_p + 6.5).rotate((0, 0, 0), (0, 0, 1), 90).translate((p.x_t, ys, 0))
    return [("idler_screw", 54, screw("y", c, y0, -1, 3, 20)),
            ("idler_nut", 59, pt.hexprism_up(c, 5.5, yn - 4.0, yn).cut(pt.cyl("y", c, 1.5, yn - 5, yn + 1))),
            ("pulley_screw", 55, pt.cyl("z", (p.x_t, ys), 1.5, z0, z0 + 6.0).cut(pt.hexprism("z", (p.x_t, ys), 1.5, z0 + 4.0, z0 + 7))),
            ("pulley_nut", 58, sn.cut(pt.cyl("z", (p.x_t, ys), 1.5, z0 - 1, z0 + 9)))]


def check_hardware(p):
    """The bought parts drawn one by one have to add up to the lumps build.py checks for clearance."""
    for name, mine, model in (("axle, spring end", axle_hardware(p, True), pt.roller_axle(p, True)), ("axle, plain end", axle_hardware(p, False), pt.roller_axle(p, False)),
                              ("bar wire", wire_hardware(p), pt.bar_wire(p)[0]), ("idler axle", pulley_hardware(p)[:2], pt.idler_axle(p)[1]),
                              ("pulley screw", pulley_hardware(p)[2:], pt.pulley_screw(p))):
        ref = model.val()
        ws = [w.val() for tag, i, w in mine if tag != "sleeve"]
        both = ws[0].fuse(*ws[1:]) if len(ws) > 1 else ws[0]
        a, b, common = both.Volume(), ref.Volume(), both.intersect(ref).Volume()
        assert abs(common / b - 1) < 0.02 and abs(a / b - 1) < 0.02, f"{name}: drawing and model differ ({a:.0f}, {b:.0f}, {common:.0f} mm3)"


# ---------------------------------------------------------------- the model, by part number
ITEM_OF = {"corner_block": 1, "motor_block": 2, "carriage": 3, "slide_shoes": 4, "bar_shoe": 5, "wire_block": 6, "roller_plug": 7, "spring_anchor": 8,
           "axle_ring": 9, "pulley_20T": 10, "idler_20T": 11, "extrusion_2020x400": 21, "motor_17HS16": 22, "belt": 23, "idler_bearings": 24,
           "idler_screw": 54, "pulley_screw": 55, "roller_axle": 29, "roller_spring": 28, "hem_bar": 32, "bar_wire": 34, "wire_bolt": 65,
           "roller_tube": 27, "fabric": 38, "hinge_leaves_moving": 43, "hinge_leaves_fixed": 43, "wall_ledger": 44}


def item_of(name, p):
    base = re.sub(r"_(L|R)$", "", name)
    if base in ITEM_OF:
        return ITEM_OF[base]
    if base.startswith("shell_corner"):
        return 13
    m = re.match(r"shell_(bottom|top|right|left)_(\d+)$", base)
    if m:
        if m[1] == "bottom" or m[1] == "top" and not (p.flip and int(m[2]) in p.hinge_segs):
            return 14
        return 15 if m[1] == "top" else {"plain": 16, "motor": 17, "motor2": 17, "post": 18}[pt.side_kind(p, int(m[2]))]
    for k, i in (("tube_", 33), ("ring_brace", 41), ("hinge_arm", 42), ("lid_top", 19), ("lid_bottom", 19), ("lid_", 20)):
        if base.startswith(k):
            return i
    raise KeyError(name)


def color(i):
    return COLOR.get(i, METAL)


class Model:
    """The solids, sorted once and shared by the sheets."""

    def __init__(self):
        self.p = P()
        self.rot, self.mir = build.placers(self.p)

    def make(self, trip):
        return [(n, Part(item_of(n, self.p), s, color(item_of(n, self.p)))) for n, s, _ in trip]

    def structure(self):
        return self.make(build.box_items(self.p))

    def hinge(self):
        return self.make(build.flip_items(self.p)[-1:] + build.fixed_items(self.p))

    def lids(self):
        return self.make(build.covers(self.p))

    def unit(self, top):
        return self.make(build.unit(self.p, top))

    def screen(self):
        return [("frame", Part(None, pt.screen_frame(self.p), WOOD)), ("screen", Part(None, pt.screen_surface(self.p), SCREEN))]

    def corner(self):
        """name -> [Part] at the bottom-right corner, everything on its own."""
        p, d = self.p, {}
        for n, w, _ in build.corner_set(p):
            if n == "wire_bolt":
                continue
            if n in ("idler_screw", "pulley_screw"):                # screw and nut are one lump in the model: split them
                continue
            if n in ("idler_bearings", "slide_shoes"):
                for q in w.solids().vals():
                    key = n if n == "idler_bearings" else "shoes_front" if q.Center().y > p.y_t else "shoes_back"
                    d.setdefault(key, []).append(Part(ITEM_OF[n], q, color(ITEM_OF[n])))
            else:
                d[n] = [Part(ITEM_OF[n], w, color(ITEM_OF[n]))]
        for tag, i, w in corner_screws(p) + wire_hardware(p) + pulley_hardware(p):
            d.setdefault(tag, []).append(Part(i, w, color(i)))
        return d


def clipped(part, *b):
    s = part.shape.intersect(pt.box(*b).val())
    return Part(part.item, s, part.color) if s.Solids() else None


def flat(d):
    return [q for v in d.values() for q in v]


def wall(s, x, y0, y1, w=5.0):
    """Hatched wall to the left of x (mm of paper)."""
    c = s.c
    c.saveState()
    r = c.beginPath()
    r.rect((x - w) * MM, y0 * MM, w * MM, (y1 - y0) * MM)
    c.clipPath(r, stroke=0, fill=0)
    for k in np.arange(y0 - w, y1, 2.0):
        s.seg((x - w, k), (x, k + w), 0.1, FAINT)
    c.restoreState()
    s.seg((x, y0), (x, y1), 0.35)


def phantom(s, pts, color=RED, lw=0.18, close=True):
    pts = list(pts) + ([pts[0]] if close else [])
    for a, b in zip(pts, pts[1:]):
        s.seg(a, b, lw, color, (5, 2.2))


def mark(s, at, letter, d):
    """Section arrow: letter, with an arrow in direction d."""
    at, d = np.array(at, float), np.array(d, float)
    s.seg(at, at + d * 7, 0.35)
    s.arrow(at + d * 8, at, INK, 3.0)
    s.text(at[0] - 4.5 * abs(d[0]) * np.sign(d[0]) - (0 if d[0] else 3.5), at[1] - 1.4, letter, 4.2, "B", INK, "c")


# ---------------------------------------------------------------- sheets
def sheet_general(s, m):
    """1: the whole thing."""
    p, k = m.p, 1 / 12
    W, H = p.W, p.H
    mid = (W / 2, 0, H / 2)
    body = m.structure() + m.hinge() + m.screen()
    units = m.unit(False) + m.unit(True)
    inside = [q for n, q in body + units]
    at = (152, 184)
    v = View(s, inside, FRONT, k, mid, at, line=0.09)
    s.title(26, 262, "Front view, lids off", "as seen from the seats, masks parked (16:9)")
    zt, zl, xo = H - p.z_out, p.z_pivot + p.hinge_gap + p.ledger_w, p.x_out
    v.dim((W - xo, 0, p.z_out), (xo, 0, p.z_out), -72.5, pre="box ")
    v.dim((W, 0, 0), (0, 0, 0), -78, pre="image ")
    v.dim((W - xo, 0, p.z_out), (W - xo, 0, zt), -121, pre="box ")
    v.dim((W, 0, 0), (W, 0, H), -115, pre="image ")
    v.dim((xo, 0, p.z_out), (xo, 0, zl), 118, pre="with ledger ")
    xs = pt.rail_x(p, p.hinge_segs[1])
    xs = sum(xs) / 2
    x = v.to((xs, 0, 0))[0]
    for y, t in ((v.to((0, 0, zl))[1] + 4, "A"), (v.to((0, 0, p.z_out))[1] - 5.5, "B")):
        s.seg((x, y - 3), (x, y + 3), 0.35)
        s.seg((x, y), (x + 5, y), 0.35)
        s.arrow((x + 7, y), (x, y), INK, 2.6)
        s.text(x - 3.4, y - 1.4, t, 4, "B", INK, "c")
    a, b = v.to((95, 0, -90)), v.to((-105, 0, 415))
    phantom(s, [a, (b[0], a[1]), b, (a[0], b[1])])
    s.text(a[0] - 1.5, (a[1] + b[1]) / 2, "Corner,", 2.4, "B", RED, "r")
    s.text(a[0] - 1.5, (a[1] + b[1]) / 2 - 3.2, "sheets 5 to 7", 2.4, "R", RED, "r")
    # side view
    vs = View(s, [q for n, q in body + m.lids()], SIDE, k, (0, 0, H / 2), (302, 184), line=0.09, right=(0, 1, 0), clip=(30, 30, 90, 90))
    s.title(287, 262, "Side", "wall on the left")
    wall(s, vs.to((0, p.y_real_wall, 0))[0], 112, 256, 3.5)
    yf = p.cover_back_y + p.cover_t
    vs.dim((0, p.y_real_wall, p.z_out), (0, yf, p.z_out), -72.5)
    # lids on, both positions
    lids = [q for n, q in m.lids() + m.hinge() + m.screen()]
    t = p.travel
    moving = build.MOVING
    masked = []
    for top in (False, True):
        for n, q in m.unit(top):
            base = re.sub(r"_(L|R)$", "", n)
            masked.append(q.moved(0, 0, (-t if top else t)) if base in moving else q)
        z = sorted((p.z_roller, p.z_bar_c + t))
        w = pt.box(1 - p.tube_past_image, W + p.tube_past_image - 1, p.y_fabric - p.fabric_t, p.y_fabric, *z).val()
        masked.append(Part(38, m.rot(w) if top else w, color(38)))
    ks, ya = 1 / 25, 59
    v1 = View(s, lids, FRONT, ks, mid, (75, ya), line=0.09)
    v2 = View(s, lids + masked, FRONT, ks, mid, (200, ya), line=0.09)
    s.title(22, 96, "Lids on, 16:9", "scale 1:25")
    s.title(147, 96, "Lids on, masked to 2.39:1", "scale 1:25")
    bt = p.z_bar_top_park + t
    v2.dim((W * 0.72, 0, bt), (W * 0.72, 0, H - bt), 14.0, pre="opening ")
    v2.dim((0, 0, 0), (0, 0, bt), 57, slide=0)
    rows = [("Screen", f"{p.diag_in} in, image {W:.0f} x {H:.0f}"), ("Border, top and bottom / sides", f"{-p.z_out:.0f} / {-p.x_out:.0f}"),
            ("Front of the lids, off the wall", f"{yf - p.y_real_wall:.0f}"), ("Front of the lids, ahead of the screen", f"{yf:.1f}"),
            ("Travel per mask, 16:9 to 2.39", f"{t:.1f}"), ("Travel the track allows", f"{p.travel_max:.0f}"),
            ("Weight that swings", "about 32 kg (EST)"), ("Masking units", "2, the top one turned half a turn"), ("Motors, tracks, belts", "4, one at each corner")]
    s.text(322, 257, "Key sizes", 3.6, "B")
    y = s.table(322, 254, (52, 44), rows)
    y -= 9
    s.text(322, y, "Sheets", 3.6, "B")
    y = s.table(322, y - 3, (9, 87), [(i + 1, t) for i, (f, t, sc) in enumerate(SHEETS.values())])
    y -= 9
    s.text(322, y, "How to read this set", 3.6, "B")
    y -= 6
    for t in ("Part numbers are the same on every sheet. The last sheet lists all of them with quantity and seller.",
              "Left and right are as seen from the seats. Corner sheets show the bottom right. Bottom left is its mirror image, and the top unit is the bottom unit turned half a turn.",
              "Every line and dimension is taken from the CAD model. Threads are not drawn. EST marks a value nobody has measured yet.",
              "Nothing has been printed or built from this design so far."):
        y = s.wrap(322, y, t, 94, 2.5, bullet="-") - 1.4


def sheet_structure(s, m):
    """2: the load carrying structure from behind."""
    p, k = m.p, 1 / 10
    W, H = p.W, p.H
    parts = [q for n, q in m.structure() + m.hinge()]
    v = View(s, parts, BACK, k, (W / 2, 0, H / 2), (203, 153), line=0.1)
    s.title(22, 262, "Structure from behind", "as seen from the wall: box sections on the tube ring, hinge arms, hinges and ledger")
    zc = pt.wire_zs(p)
    xo, zt = p.x_out, H - p.z_out
    # struts and their brackets (not in the model)
    for x in (55.0, W - 55.0):
        a, b = v.to((x, 0, p.z_hinge - p.strut_wall)), v.to((x, 0, p.z_hinge - p.strut_stile))
        s.seg(a, b, 1.1, FAINT)
        for q in (a, b):
            s.c.setFillColor(RED)
            s.c.circle(q[0] * MM, q[1] * MM, 0.9 * MM, stroke=0, fill=1)
    v.dim((xo, 0, p.z_out), (W - xo, 0, p.z_out), -92, pre="box ")
    x1, x2 = pt.rail_x(p, 0)[1], pt.rail_x(p, 1)[1]
    v.dim((xo, 0, p.z_out), (x1, 0, p.z_out), -85.5, dec=1)
    v.dim((x1, 0, p.z_out), (x2, 0, p.z_out), -85.5, dec=1)
    v.dim((p.rib_inset, 0, 0), (W - p.rib_inset, 0, 0), -63, pre="tubes 2 x ")
    v.dim((W, 0, p.ring_in), (W, 0, H - p.ring_in), 113, pre="tubes 2 x ")
    v.dim((W - xo, 0, p.z_out), (W - xo, 0, zt), 141, pre="box ")
    v.dim((0, 0, p.ring_in), (0, 0, zc[0]), -112, post=" to cable hole")
    z = [pt.side_z(p, j) for j in range(p.n_side)]
    v.dim((xo, 0, z[2][0]), (xo, 0, z[2][1]), -139, dec=1)
    v.dim((xo, 0, z[3][0]), (xo, 0, z[3][1]), -139, dec=1)
    h = p.hinge_spans
    zy = v.to((0, 0, p.z_pivot + p.ledger_w))[1] - v.at[1]
    for a, b in h:
        v.dim((a, 0, p.z_pivot), (b, 0, p.z_pivot), zy + 6, pre="hinge ")
    v.dim((xo, 0, zt), (h[0][0], 0, zt), zy + 6)
    v.dim((h[0][1], 0, zt), (h[1][0], 0, zt), zy + 6)
    n1 = v.to((55, 0, p.z_hinge - p.strut_wall))
    n2 = v.to((55, 0, p.z_hinge - p.strut_stile))
    s.balloon(45, (100, 176), (np.array(n1) + n2) / 2 + (0.2, -5), "R")
    s.balloon(47, (100, 190), n1, "R")
    s.balloon(46, (100, 162), n2, "R")
    left = [(13, (0, 0, H - 30)), (17, (0, 0, z[4][0] + 60)), (18, (0, 0, z[3][0] + 60)), (16, (0, 0, z[0][0] + 100))]
    for (i, near), y in zip(left, (222, 196, 160, 96)):
        s.balloon(i, (47, y), v.aim(i, None, near), "L")
    for i, x, near, y in ((15, 150, (W * 0.33, 0, H + 30), 199), (14, 203, (W / 2, 0, H + 30), 199), (42, 250, (W * 0.665, 0, H), 199),
                          (33, 150, (W * 0.33, 0, 15), 108), (14, 222, (W / 2 + 190, 0, -40), 108), (41, 286, (W - 80, 0, 60), 108)):
        s.balloon(i, (x, y), v.aim(i, None, near), "R" if i != 41 else "L")
    s.balloon(44, (360, 236), v.aim(44, None, (W, 0, p.z_pivot + 60)), "R")
    s.balloon(43, (360, 226), v.aim(43, None, (h[1][1], 0, p.z_pivot)), "R")
    s.text(358, 206, "Fasteners, all from behind", 3.0, "B")
    y = s.table(358, 203, (8, 56), [(72, "64, box sections to the tube"), (73, "30, tube into the screen's 1x3"), (75, "24, hinge arms to the top tube"),
                                    (74, "16, corner braces to the ring"), (60, "88, section to section, with nuts and 2 washers each"), (76, "about 20, ledger and strut plates to studs")], ("No.", "Quantity and place"))
    s.used.update((72, 73, 74, 75, 60, 76, 66, 67))
    y -= 7
    for t in ("The 10 mm holes in the back are for the screws into the screen frame. Their heads sit on the tube.",
              "Struts and ball brackets are drawn from their pivot points only. They are not in the CAD model.",
              "Two latches at the bottom and a stop chain at 60 deg are needed. Their place is not designed yet."):
        y = s.wrap(358, y, t, 60, 2.4, bullet="-") - 1.4


def sheet_box(s, m):
    """3: one corner of the structure, exploded."""
    p, k = m.p, 1 / 5
    items = dict(m.structure() + m.lids())
    zc = 560.0
    parts, add = [], lambda q, *d: parts.append(q.moved(*d)) if q is not None else None
    add(clipped(items["tube_bottom"], -200, 640, -200, 200, -300, 900), 0, 0, 0)
    add(clipped(items["tube_right"], -200, 640, -200, 200, -300, zc), 0, 0, 0)
    add(items["ring_brace_br"], 70, 0, 70)
    add(items["shell_corner_br"], -90, -190, -90)
    add(items["shell_bottom_1"], 60, -190, -90)
    add(items["shell_right_0"], -90, -190, 60)
    add(items["shell_right_1"], -90, -190, 210)
    add(items["lid_bottom_0"], 0, 230, -90)
    add(items["lid_bottom_1"], 60, 230, -90)
    add(items["lid_right_0"], -90, 230, 0)
    add(items["lid_right_1"], -90, 230, 60)
    add(items["lid_right_2"], -90, 230, 120)
    # screws of these joints, on their way in
    ys, yi, yf = pt.shell_y(p)
    xj, j4, gap = pt.rail_x(p, 0)[1], p.joint_t, 0.8
    for c in pt.rail_bolts(p):
        add(Part(60, screw("x", c, xj - j4 - gap, 1, 4, 16), METAL), -120, -190, -90)
        add(Part(66, nut("x", c, 4, xj + j4 + gap, xj + j4 + 4), METAL), 100, -190, -90)
    xi = p.x_out + p.shell_t
    for dx, dy in pt.SIDE_BOLTS:
        add(Part(60, screw("z", (xi + dx, yi + dy), p.ring_in + j4 + gap, -1, 4, 16), METAL), -90, -190, 25)
    zt = p.rib_inset + p.ring_w / 2
    for i in (0, 1):
        fix, scr = pt.rail_holes(p, i)
        for x in fix:
            add(Part(72, screw("y", (x, zt), ys, 1, 4.8, 12.7, "flat"), METAL), -90 if i == 0 else 60, -290, -90)
    yl = yf - p.lid_flange_d / 2
    for x in [x for x in pt.lid_holes(*pt.rail_x(p, 0)) if x > 5] + list(pt.lid_holes(*pt.rail_x(p, 1))):
        add(Part(56, screw("z", (x, yl), p.z_out, 1, 3, 8, "flat"), METAL), 0, 230, -140)
    for z in pt.lid_holes(*pt.side_z(p, 0)):
        add(Part(56, screw("x", (yl, z), p.x_out, 1, 3, 8, "flat"), METAL), -140, 230, 0)
    xl = pt.lid_rail_x(p)[0][1]
    for z in pt.lid_rail_bolts(p):
        add(Part(52, screw("x", (yf - 6.0, z), xl - 3.0, 1, 3, 10), METAL), 18, 230, -90)
    v = View(s, parts, ISO, k, (120, 0, 300), (205, 145), line=0.12)
    s.title(22, 262, "One corner of the structure, exploded", "bottom right, from the seats. Mechanism left out")
    c = pt.rail_bolts(p)[0]
    v.balloons([33, 41, 14, 72, 60], 88, 72, 200, "L", near={60: (xj - 120, c[0] - 190, c[1] - 90), 33: (400, -38, 15)})
    v.balloons([13, 16, 17, 20, 19, 66, 52, 56], 312, 45, 235, "R")
    s.text(22, 252, "Order: tube ring, box sections from behind, screen, mechanism from the front, lids last.", 2.6)
    s.text(22, 247.8, "Bottom: 2 corners + 7 plain. Top: 2 corners + 6 hinge + 1 plain. Each side: 2 plain, 2 motor, 2 lid rest.", 2.6)
    s.text(22, 243.6, "Lids: 11 pieces top, 11 bottom, 7 each side.", 2.6)


def sheet_edges(s, m):
    """4: slices through the top and bottom edge."""
    p = m.p
    W, H, i = p.W, p.H, p.hinge_segs[1]
    x = sum(pt.rail_x(p, i)) / 2 + 10.0
    near = lambda n, q: q.shape.BoundingBox().xmin < x < q.shape.BoundingBox().xmax
    slab = lambda q: clipped(q, x - 6, x + 6, -400, 400, -400, 4000)
    parts = [slab(q) for n, q in m.structure() + m.hinge() + m.lids() + m.screen() + m.unit(False) + m.unit(True) if near(n, q)]
    # screws at a hinge arm (built on the bottom, turned to the top)
    ys, yi, yf = pt.shell_y(p)
    yb, zt = pt.hinge_bolt_y(p), p.rib_inset + p.ring_w / 2
    c = (W - x, yb)
    zi = p.z_out + p.shell_t
    extra = [(63, screw("z", c, p.z_out - p.hinge_arm_t - 1.2, 1, 4, 12, "flat")), (66, nut("z", c, 4, zi + 1.65, zi + 4.85))]
    extra += [(75, screw("y", (W - x, zt + dz), p.y_shell - p.hinge_arm_t, 1, 4.8, 19, "flat")) for dz in (-6, 6)]
    parts += [Part(a, m.rot(w.val()), METAL) for a, w in extra]
    for q in parts:
        q.color = {None: q.color, 14: "#f0c9a4", 15: "#eab98a"}.get(q.item, q.color)
    a = View(s, parts, SIDE, 1.0, (x, 0, H), (100, 86), cut=(x, 0, 0), depth=1.0, clip=(75, 50, 58, 168), line=0.2)
    b = View(s, parts, SIDE, 1.0, (x, 0, 0), (308, 150), cut=(x, 0, 0), depth=1.0, clip=(75, 50, 70, 98), line=0.2)
    s.title(22, 262, "A-A, top edge", "through a hinge arm. Seats on the right")
    s.title(226, 262, "B-B, bottom edge", "mask parked, with the masked position dashed")
    for v, y0, y1 in ((a, 22, 256), (b, 78, 250)):
        wall(s, v.to((x, p.y_real_wall, 0))[0], y0, y1)
    y_front = p.cover_back_y + p.cover_t
    # A
    a.balloons([44, 43, 42, 63, 66, 15, 19, 34, 32, 38, 27, 28, 29, 33, 75], 165, 40, 246, "R")
    a.dim((x, 0, H), (x, 0, H - p.z_out), 57, pre="border ")
    a.dim((x, p.y_real_wall, H), (x, y_front, H), -58 + 0, post=" off the wall")
    a.dim((x, p.y_real_wall, H), (x, 0, H), -51)
    a.dim((x, p.y_real_wall, p.z_pivot + p.hinge_gap), (x, p.y_real_wall, p.z_pivot + p.hinge_gap + p.ledger_w), -73, dec=1)
    # B
    t = 78.0
    q = [b.to((x, y, p.z_bar_c + t + dz)) for y, dz in ((p.y_bar0, -19.05), (p.y_bar0 + p.bar_d, -19.05), (p.y_bar0 + p.bar_d, 19.05), (p.y_bar0, 19.05))]
    phantom(s, q)
    phantom(s, [b.to((x, p.y_fabric, p.z_roller)), b.to((x, p.y_fabric, p.z_bar_c + t + 19))], close=False)
    s.text(q[2][0] + 2, q[2][1] - 6, "mask partway in", 2.4, "R", RED)
    b.dim((x, 0, 0), (x, 0, p.z_out), 47, pre="border ")
    b.dim((x, 0, p.z_bar_top_park), (x, 0, 0), 53, post=" park gap")
    b.dim((x, p.y_real_wall, p.z_out), (x, y_front, p.z_out), -72, dec=1, post=" off the wall")
    b.dim((x, 0, 0), (x, p.y_bar0, 0), 85)
    b.dim((x, 0, 0), (x, y_front, 0), 92, dec=1)
    b.dim((x, p.y_shell, 0), (x, 0, 0), 92, dec=1)
    b.dim((x, p.y_fabric, 0), (x, 0, 0), 78)
    b.dim((x, p.y_shell - p.shell_t, p.z_out), (x, p.y_shell, p.z_out), -78)
    r = p.roll_max_d / 2
    b.dim((x, p.y_roller, p.z_roller - r), (x, p.y_roller, p.z_out + p.shell_t), -78)
    b.dim((x, p.y_roller, p.z_roller + r), (x, p.y_roller, 0), -78)
    s.note((306, 71), b.to((x, p.y_roller + 4, p.z_roller - r + 0.5)), f"full fabric roll {p.roll_max_d:.0f} dia, tube {p.tube_od:.1f} dia")
    s.note((378, 208), b.to((x, 0, 58)), "screen face")
    s.note((378, 198), b.to((x, -10, 48)), "screen's 1x3, laid flat")
    b.balloons([33, 38, 27, 32, 34, 19, 14], 381, 84, 184, "R")
    s.text(226, 57, "Clearances that matter here (from out/design_check.md)", 3.0, "B")
    s.table(226, 54.5, (92, 92), [("Fabric to the screen face: 6.0", "it can bow about 5.3 toward the screen (EST)"),
                                 ("Top roll to the screen frame: 5.0", "3.1 left after the roller sags (EST)"),
                                 ("Bottom roll to the box: 3.0", "2.2 left after the roller sags (EST)")], row_h=4.4)


def sheet_corner(s, m):
    """5: the corner module, put together."""
    p, k = m.p, 0.5
    d = m.corner()
    b = (-400, 62, -400, 400, -400, 4000)
    ends = [Part(i, w, color(i)) for tag, i, w in axle_hardware(p, False)] + [Part(7, pt.roller_plug(p), color(7))]
    ends += [clipped(Part(i, w, color(i)), *b) for i, w in ((32, pt.hem_bar(p)), (27, pt.roller_tube(p)), (38, pt.fabric_roll(p)), (34, pt.bar_wire(p)[1]))]
    parts = flat(d) + ends
    mid = (p.x_t, p.y_t, 170)
    v = View(s, parts, FRONT, k, mid, (86, 140))
    s.title(22, 262, "Front", "from the seats, parked")
    xl, xr = p.x_corner_out, 0
    v.dim((p.x_t, 0, p.z_tb), (p.x_t, 0, p.z_te), 26, pre="track ")
    v.dim((p.x_t, 0, p.z_i), (p.x_t, 0, p.z_p), 34, dec=1, pre="belt centers ")
    v.dim((0, 0, 0), (0, 0, p.z_unit_bottom), -62, dec=1)
    v.dim((0, 0, p.z_p), (p.x_t, 0, p.z_p), 117, dec=1)
    v.dim((0, 0, p.z_p), (p.x_corner_out, 0, p.z_p), 113 - 235 + 0.5, dec=1)
    a, bb = v.to((66, 0, 0)), v.to((-10, 0, 0))
    phantom(s, [a, v.to((0, 0, 0)), v.to((0, 0, 400))], close=False)
    s.text(a[0] + 1, a[1] + 1.2, "image edge", 2.3, "R", RED)
    # carriage at full travel
    t = p.travel
    z0, z1 = p.z_c0 - p.plate_half_z + t, p.z_c0 + p.plate_half_z + t
    phantom(s, [v.to((p.x_t - 7, 0, z0)), v.to((p.x_plate_out, 0, z0)), v.to((p.x_plate_out, 0, z1)), v.to((p.x_t - 7, 0, z1))])
    v.dim((p.x_plate_out, 0, p.z_c0 + p.plate_half_z), (p.x_plate_out, 0, z1), -18, dec=1, pre="travel ")
    x = v.to((p.x_t, 0, 0))[0]
    for y in (v.to((0, 0, p.z_te + 42))[1] + 2, 15.5):
        s.text(x + 4, y - 1.4, "C", 4, "B", INK, "c")
        s.seg((x, y - 3), (x, y + 3), 0.35)
    c = View(s, parts, SIDE, k, mid, (207, 140), cut=(p.x_t, 0, 0))
    s.title(150, 262, "C-C", "through the middle of the track, seats on the right")
    c.balloons([22, 2, 10, 68, 69, 21, 23, 4, 57, 26, 53, 12, 1, 11, 24, 54], 246, 30, 250, "R")
    c.dim((0, p.y_wall, p.z_unit_bottom), (0, 0, p.z_unit_bottom), -121, dec=1)
    c.dim((0, 0, p.z_unit_bottom), (0, p.y_t, p.z_unit_bottom), -121, dec=1)
    y0 = c.to((0, 0, 0))[0]
    phantom(s, [(y0, 24), (y0, 256)], close=False)
    s.text(y0 - 1, 60, "screen face", 2.3, "R", RED, "l", angle=90)
    c.dim((0, p.y_t, p.z_bumper_bot_top), (0, p.y_t, p.z_bumper_top_bot), -46, pre="stop to stop ")
    iso = View(s, parts, ISO, 0.4, mid, (337, 150))
    s.title(303, 262, "The same corner from the image side", "scale 1:2.5")
    iso.balloons([5, 32, 27, 38, 7, 61, 3], 379, 45, 165, "R")


def sheet_corner_exploded(s, m):
    """6: the corner module, taken apart."""
    p = m.p
    d = m.corner()
    low, up = -62, 62
    mv = {"corner_block": (0, 0, low), "corner_block_nuts": (0, 42, low), "corner_block_screws": (0, -45, low), "hall": (0, 34, low + 26), "bumper_low": (0, -4, low + 40),
          "idler_20T": (-62, 0, low), "idler_bearings": (-62, -16, low), "idler_screw": (0, 62, low), "idler_nut": (0, 0, low - 40),
          "axle_lock": (0, 0, low + 62), "axle_lock_nut": (44, 0, low), "extrusion_2020x400": (0, 0, 0), "belt": (-82, 0, 0),
          "carriage": (52, 0, 40), "magnet": (52, -26, 40), "shoes_front": (0, 48, 40), "front_shoe_screws": (52, 48, 40), "shoes_back": (0, -48, 40),
          "shoe_springs": (52, -34, 40), "back_shoe_screws": (52, -50, 40), "bar_nuts": (30, 0, 40),
          "bar_shoe": (102, 0, 40), "bar_screws": (142, 0, 40), "wire_bolt": (78, 0, 40), "wire_washer": (92, 0, 40), "wire_block": (150, 0, 40),
          "wire_nut": (150, 0, 12), "wire_pin": (150, 34, 40), "wire_loop": (182, 0, 40), "wire_sleeve": (182, 0, 40),
          "motor_block": (0, 0, up), "motor_block_screws": (0, -45, up), "motor_block_nuts": (0, 40, up), "tnut_screws": (0, -48, up - 58), "tnuts": (0, -22, 14),
          "motor_17HS16": (0, -92, up - 12), "motor_screws": (0, 46, up), "pulley_20T": (0, 62, up), "pulley_screw": (0, 62, up + 32), "pulley_nut": (0, 34, up),
          "bumper_high": (0, 0, up - 34)}
    parts = [q.moved(*mv[n]) for n, qs in d.items() for q in qs]
    v = View(s, parts, ISO, 0.4, (p.x_t, p.y_t, 160), (214, 137), line=0.15)
    s.title(22, 262, "Corner module, exploded", "bottom right, from the seats and the image side. 4 of these: 2 as drawn, 2 mirrored")
    v.balloons([22, 64, 2, 68, 69, 53, 26, 39, 5, 3, 6, 36, 35, 66, 62, 1], 100, 30, 245, "L",
               near={53: v_home(d, mv, "back_shoe_screws"), 66: v_home(d, mv, "wire_nut")})
    v.balloons([55, 51, 58, 10, 23, 21, 57, 4, 12, 61, 40, 24, 11, 54, 59], 300, 32, 245, "R",
               near={12: v_home(d, mv, "bumper_low"), 58: v_home(d, mv, "pulley_nut")})
    s.wrap(330, 60, "Not shown apart: mask bar, wire and foam (sheet 9), roller (sheet 8).", 80, 2.4)


def v_home(d, mv, n):
    b = d[n][0].shape.BoundingBox()
    return np.array([(b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, (b.zmin + b.zmax) / 2]) + mv[n]


def sheet_drive(s, m):
    """7: slices through the drive, twice full size."""
    p, k = m.p, 2.0
    d = m.corner()
    lid = [Part(20, pt.lid_side(p, *z), color(20)) for z in pt.lid_side_z(p)[:3]]
    box = [Part(13, pt.shell_corner(p), color(13)), Part(16, pt.shell_side(p, 0), color(16)), Part(17, pt.shell_side(p, p.motor_seg, "motor"), color(17))]
    parts = flat(d) + lid + box
    xt, yt = p.x_t, p.y_t
    a = View(s, parts, SIDE, k, (xt, yt, p.z_p), (105, 205), cut=(xt, 0, 0), clip=(62, 42, 62, 42), line=0.22)
    a.window()
    s.title(22, 262, "D, drive pulley", "slice through the middle of the track, seats on the right")
    b = View(s, parts, SIDE, k, (xt, yt, p.z_i), (105, 73), cut=(xt, 0, 0), clip=(62, 42, 29, 48), line=0.22)
    b.window()
    s.title(22, 127, "E, idler", "same slice, at the outer end of the track")
    a.balloons([22, 2, 51, 55, 58, 10, 23, 21, 68, 69, 20], 160, 146, 246, "R", near={22: (xt, p.y_motor_face - 8, p.z_p), 23: (xt, yt, p.z_p + 7)})
    b.balloons([21, 12, 23, 11, 24, 54, 59, 1], 160, 48, 118, "R", near={23: (xt, yt, p.z_i - 7)})
    a.dim((xt, yt, p.z_p), (xt, yt, p.z_te), -67, dec=1)
    a.dim((xt, yt + p.pulley_belt_from_outer, p.z_p), (xt, p.cover_back_y, p.z_p), 46, dec=1)
    b.dim((xt, yt, p.z_i), (xt, yt, p.z_tb), -67, dec=1)
    b.dim((xt, yt, p.z_i), (xt, yt, p.z_unit_bottom), -67, dec=1)
    # plan slices
    dn, r = (0, 0, 1), (-1, 0, 0)
    for zz, y, t, sub, left, col in ((p.z_c0 + p.shoe_pitch / 2, 200, "F, carriage on the track", "slice through the upper slide shoes, from above, seats at the bottom", 0, [21, 3, 4, 57, 26, 53, 23, 20]),
                                     (p.shoe_screw_z, 92, "G, bar to carriage", "slice through the bar screws, from above", 0, [5, 3, 53, 58, 21, 23])):
        w = View(s, parts, dn, k, (xt, yt, zz), (292, y), right=r, cut=(0, 0, zz), clip=(64, 64, 36, 42), line=0.22)
        w.window()
        s.title(228, y + 62 if y > 150 else y + 47, t, sub)
        w.balloons(col, 364, y - 34, y + 40, "R", near={} if y > 150 else {53: (p.x_bar_end + 1, yt + p.shoe_screw_dy, zz)})
        if y > 150:
            tip, core = p.carriage_front - 10.0, yt + p.ext / 2 - p.slot_core
            if tip < core:
                s.wrap(228, y - 41, f"Found while drawing this: the front shoe screw (57) is too long. An M3 x 10 set flush reaches {core - tip:.1f} into the track's core, so it can't pull the shoe tight. An M3 x 8 clears the core by {tip + 2 - core:.1f}.", 178, 2.5, "B", RED)
            w.dim((p.x_plate_out, yt, zz), (xt - 10, yt, zz), 46, dec=1)
            w.dim((xt + 10, yt, zz), (p.x_plate_in, yt, zz), 50, dec=1)
            w.dim((xt, yt - 10, zz), (xt, p.carriage_back + p.arm_t_back, zz), -68, dec=1)
            w.dim((xt, yt + 10, zz), (xt, yt + 10 + p.arm_gap, zz), -68, dec=1)
            w.dim((xt, p.carriage_front, zz), (xt, p.cover_back_y, zz), -73, dec=1)


def coil_ends(p, m, spans):
    """Real coils of the spring, only where they are looked at."""
    w = pt.roller_spring(p, True, -1)
    out = []
    for q in w.solids().vals():
        c = q.Center().x
        if any(a < c < b for a, b in spans):
            out.append(Part(28, m.mir(cq.Workplane(obj=q)), color(28)))
    return out


def sheet_roller(s, m):
    """8: the roller."""
    p = m.p
    M = lambda i, w: Part(i, m.mir(w), color(i))
    x0, x1 = pt.spring_ends_x(p)
    spring_end = [M(i, w) for tag, i, w in axle_hardware(p, True)] + [M(7, pt.roller_plug(p)), M(8, pt.spring_anchor(p)), M(9, pt.axle_ring(p)), M(1, pt.corner_block(p))]
    spring_end += [M(i, w) for tag, i, w in corner_screws(p) if tag in ("axle_lock", "axle_lock_nut")]
    coils = coil_ends(p, m, [(x0 - 1, 130), (820, x1 + 1)])
    tube = [Part(27, pt.roller_tube(p), color(27)), Part(38, pt.fabric_roll(p), color(38))]
    plain = [Part(i, w, color(i)) for tag, i, w in axle_hardware(p, False)] + [Part(7, pt.roller_plug(p), color(7)), Part(1, pt.corner_block(p), color(1))]
    plain += [Part(i, w, color(i)) for tag, i, w in corner_screws(p) if tag in ("axle_lock", "axle_lock_nut")]
    yr, zr, W = p.y_roller, p.z_roller, p.W
    cut, y = (0, yr, 0), 192
    s.title(22, 262, "Bottom roller, sliced through its axle", "from the seats, full size. The middle is left out twice")
    a = View(s, spring_end + tube + coils, FRONT, 1.0, (W, yr, zr), (62, y), cut=cut, clip=(40, 100, 30, 32), line=0.2)
    b = View(s, spring_end + tube + coils, FRONT, 1.0, (W - 940, yr, zr), (222, y), cut=cut, clip=(52, 52, 30, 32), line=0.2)
    c = View(s, plain + tube, FRONT, 1.0, (0, yr, zr), (356, y), cut=cut, clip=(74, 40, 30, 32), line=0.2)
    for v in (a, b, c):
        v.window()
    s.text(22, y + 52, "Spring end (bottom left)", 2.6, "B")
    s.text(170, y + 52, "Inner end of the axle", 2.6, "B")
    s.text(282, y + 52, "Plain end (bottom right)", 2.6, "B")
    a.row([1, 7, 27, 38, 28], y + 44, 30, 150)
    a.row([70, 31, 25, 30, 29], y - 40, 34, 130)
    b.row([28, 8, 27, 9], y + 44, 185, 262)
    b.row([30, 29, 70, 31, 25], y - 40, 182, 262)
    c.row([27, 7, 25, 1], y + 44, 300, 392)
    c.row([38, 71, 31, 70], y - 40, 300, 392)
    # overall
    k, y2 = 1 / 8, 112
    whole = [Part(i, w, color(i)) for i, w in ((27, pt.roller_tube(p)), (38, pt.fabric_roll(p)))]
    whole = [Part(1, pt.corner_block(p), color(1)), M(1, pt.corner_block(p)), M(28, pt.roller_spring(p, False)), M(8, pt.spring_anchor(p)), M(9, pt.axle_ring(p)), M(7, pt.roller_plug(p)), Part(7, pt.roller_plug(p), color(7))] + whole
    whole += [M(i, w) for tag, i, w in axle_hardware(p, True) if tag != "sleeve"] + [Part(i, w, color(i)) for tag, i, w in axle_hardware(p, False)]
    s.title(22, 136, "Whole roller", "scale 1:8, same slice")
    v = View(s, whole, FRONT, k, (W / 2, yr, zr), (206, y2), cut=cut, line=0.09, hatch=False)
    xt = p.x_tube_end
    v.dim((xt, 0, zr), (W - xt, 0, zr), 13, dec=0, text="tube 2558 (model 2559)")
    x_nut = pt.plug_bearing_x(p)[0] - 1.0 - 2 * p.nut_h
    v.dim((W - x_nut, 0, zr), (W - x_nut - p.axle_len, 0, zr), -10, pre="axle rod ")
    v.dim((W - x0, 0, zr), (W - x1, 0, zr), -16, pre="spring ")
    v.dim((p.x_cheek_in, 0, zr), (W - p.x_cheek_in, 0, zr), -22, dec=0, pre="between the corner blocks ")
    y3 = 78
    s.text(22, y3, "Key", 3.6, "B")
    items = sorted(s.used)
    n = (len(items) + 1) // 2
    s.key(22, y3 - 3, items[:n], (9, 30, 36))
    s.key(100, y3 - 3, items[n:], (9, 30, 36))
    x = 182
    s.text(x, y3, "How it works", 3.6, "B")
    yy = y3 - 6
    for t in ("Turns with the fabric: tube (27), plugs (7), ring (9), the outer races of the three 608 bearings and one end of the spring (28).",
              "Stands still: axle rod (29) with its anchor (8) and the bolt (71). Their outer nut or head sits in a slot in the corner block (1), flat side up, and the M4 x 30 (61) keeps it there.",
              f"Turns wound in when parked: {p.turns_top:g} at the top ({p.tension(True):.0f} N of pull), {p.turns_bot:g} at the bottom ({p.tension(False):.0f} N). EST until the first spring is measured."):
        yy = s.wrap(x, yy, t, 84 if yy < 50 else 84, 2.5, bullet="-") - 1.2
    s.text(282, y3, "Which end the spring goes in", 3.6, "B")
    yy = s.wrap(282, y3 - 6, "A right-hand wound spring goes in the bottom-left and top-right ends. A left-hand one goes in the other two. The listing doesn't say which it is.", 132, 2.5)
    s.wrap(282, yy - 1.2, "The ribs inside the tube are drawn 2 mm high (EST). The plugs and the ring leave gaps 18 wide and 4.5 deep for them.", 132, 2.5)


def sheet_bar(s, m):
    """9: the mask bar, its wire and the joint to the carriage."""
    p = m.p
    d = m.corner()
    bar = [Part(32, pt.hem_bar(p), color(32)), Part(34, pt.bar_wire(p)[1], color(34))]
    xt, yt, zc = p.x_t, p.y_t, p.z_bar_c
    parts = [q for n, v in d.items() for q in v] + bar
    zw = zc - p.wire_e
    a = View(s, parts, FRONT, 1.5, (0, yt, zc), (212, 178), cut=(0, yt, 0), clip=(135, 102, 42, 74), line=0.2)
    a.window()
    s.title(22, 262, "Bar end and carriage, sliced through the bar", "bottom right, from the seats, scale 1.5:1, parked")
    a.balloons([32, 34, 35, 36, 6], 70, 140, 240, "L")
    a.balloons([3, 5, 53, 65, 67, 66, 21, 23, 1, 11], 322, 138, 252, "R", near={11: (xt, yt, p.z_i)})
    xp = p.x_bar_end + pt.WIRE_BLOCK[0] + pt.WIRE_BLOCK[2]
    a.dim((p.x_bar_end, 0, zc - 19), (xp, 0, zw), -46, dec=1, post=" to the pin")
    a.dim((p.x_bar_end, 0, zc), (0, 0, zc), -51, dec=1, post=" past the image")
    # bar cross section
    iy, iz = p.bar_d / 2 - p.bar_wall, p.bar_h / 2 - p.bar_wall
    foam = pt.cyl("x", (yt, zc), 15.9, 190, 215.4).intersect(pt.box(190, 215.4, yt - iy, yt + iy, zc - iz, zc + iz)).cut(pt.cyl("x", (yt, zw), p.wire_coat / 2, 189, 216))
    c = View(s, bar + [Part(37, foam, "#a9b0b7")], SIDE, 1.5, (200, yt, zc), (62, 78), cut=(200, 0, 0), depth=1.0, clip=(22, 24, 34, 34), line=0.2)
    s.title(22, 121, "H, bar at a piece of foam", "1.5:1, seats on the right")
    for i, y in ((32, 98), (37, 80), (34, 62)):
        s.balloon(i, (29, y), c.aim(i, (29, y)), None)
    c.dim((200, yt, zc), (200, yt, zw), 26, dec=1)
    c.dim((200, p.y_bar0, zc), (200, p.y_bar0 + p.bar_d, zc), 33, dec=1)
    c.dim((200, yt, zc - p.bar_h / 2), (200, yt, zc + p.bar_h / 2), 33, dec=1)
    s.text(24, 38, "The fabric is stuck to the back, wrapped over the", 2.4)
    s.text(24, 34.6, "top and front of the bar with double-sided tape.", 2.4)
    s.text(24, 31.2, "Bottom bar shown. The wire is on the roller side.", 2.4)
    # exploded
    mv = {"carriage": (-52, 0, 0), "bar_nuts": (-78, 0, 0), "wire_bolt": (-34, 0, 0), "wire_washer": (-22, 0, 0), "bar_shoe": (0, 0, 0), "bar_screws": (26, 0, 10),
          "wire_block": (52, 0, 0), "wire_nut": (52, 0, -16), "wire_pin": (52, 24, 0), "wire_loop": (78, 0, 0), "wire_sleeve": (78, 0, 0), "magnet": (-52, -14, 0)}
    ex = [q.moved(*mv[n]) for n, v in d.items() if n in mv for q in v]
    ex += [q.moved(150, 0, 0) for q in [clipped(q, -40, 70, -100, 100, -100, 100) for q in bar] if q is not None]
    e = View(s, ex, (0.35, 0.85, 0.38), 0.5, (75, yt, zc), (187, 74), line=0.16)
    s.title(130, 121, "Bar end, exploded", "scale 1:2")
    e.row([32, 36, 53, 5, 3], 109, 132, 264)
    e.row([34, 35, 6, 66, 67, 65, 58], 36, 128, 262)
    # sizes
    xl = 283
    s.title(xl, 121, "Whole bar", "")
    y = s.table(xl, 117, (62, 70), [("Bar tube, in the model", f"{p.bar_len:.0f}, cut it 1 to 2 shorter"), ("Pin to pin", f"make the wire 2450 +/- 10, {W_pins(p):.0f} when tight"),
                                    ("Wire off the bar's center line", f"{p.wire_e:.0f}, toward the roller"), ("Wire pull, bottom / top", "about 420 / 232 N (EST)"),
                                    ("Bend left over at mid span", "0.3 (EST)"), ("Foam pieces", "8 per bar, one every 300 or so"),
                                    ("Fabric", f"{p.W + 2 * p.tube_past_image:.0f} wide, ends 2 inside the bar's ends")])
    s.text(xl, y - 7, "Key", 3.6, "B")
    items = sorted({3, 5, 6, 32, 34, 35, 36, 37, 53, 58, 65, 66, 67})
    s.key(xl, y - 10, items[:7], (8, 25, 33))
    s.key(xl + 67, y - 10, items[7:], (8, 25, 32))


def W_pins(p):
    x = p.x_bar_end + pt.WIRE_BLOCK[0] + pt.WIRE_BLOCK[2]
    return p.W - 2 * x


def sheet_swing(s, m):
    """10: the swing."""
    p, k = m.p, 1 / 10
    W, H = p.W, p.H
    x = sum(pt.rail_x(p, p.hinge_segs[1])) / 2 + 10
    near = lambda q: q.shape.BoundingBox().xmin < x < q.shape.BoundingBox().xmax
    slab = lambda q: clipped(q, x - 6, x + 6, -400, 400, -400, 4000)
    moving = [slab(q) for n, q in m.structure() + m.lids() + m.screen() + m.unit(False) + m.unit(True) if near(q)]
    fixed = [slab(q) for n, q in m.hinge() if near(q)]
    ang = p.strut_stop
    swung = [Part(q.item, build.swing(q.shape, p, ang), q.color) for q in moving]
    py, pz, bw, bs = p.y_pivot, p.z_hinge, p.strut_wall, p.strut_stile
    s.title(22, 262, "Closed, and swung up 60 deg", "slice through a hinge arm, seats on the right")
    ln = math.sqrt(bw ** 2 + bs ** 2 - 2 * bw * bs * math.cos(math.radians(ang)))
    for at, load, a in (((58, 220), moving, 0.0), ((98, 220), swung, ang)):
        v = View(s, load + fixed, SIDE, k, (x, p.y_real_wall, pz), at, line=0.08, hatch=False)
        wall(s, at[0], 55, 240, 4)
        pv = lambda r, g: v.to((x, py + r * math.sin(math.radians(g)), pz - r * math.cos(math.radians(g))))
        s.seg(pv(bw, 0), pv(bs, a), 0.7, RED)
        for q in (pv(bw, 0), pv(bs, a), pv(0, 0)):
            s.c.setFillColor(RED)
            s.c.circle(q[0] * MM, q[1] * MM, 0.8 * MM, stroke=0, fill=1)
        if not a:
            v.dim((x, py, pz), (x, py, H), -9)
            v.dim((x, py, pz), (x, py, pz - bw), -15)
            v.dim((x, py, pz), (x, py, pz - bs), -21)
            v.dim((x, py, pz), (x, py, p.z_out), -27)
    c, q, r = s.c, pv(0, 0), 70
    c.saveState()
    c.setStrokeColor(DIM)
    c.setLineWidth(0.11 * MM)
    c.arc((q[0] - r) * MM, (q[1] - r) * MM, (q[0] + r) * MM, (q[1] + r) * MM, -90, ang)
    c.restoreState()
    e = pv(r / k, ang)
    s.arrow(e, (e[0] - 1.0, e[1] - 1.73), DIM)
    s.text(q[0] + r * 0.5, q[1] - r * 0.866 - 1, f"{ang:.0f} deg", 2.6, "R", DIM, "c", True)
    far = max(q.shape.BoundingBox().ymax for q in swung)
    v.dim((x, p.y_real_wall, p.z_out), (x, far, p.z_out), -162, post=" from the wall")
    s.note((112, 138), ((pv(bw, 0)[0] + pv(bs, ang)[0]) / 2, (pv(bw, 0)[1] + pv(bs, ang)[1]) / 2), f"strut (45): {bs - bw:.0f} long closed,\n{ln:.0f} at 60 deg (EST)")
    s.used.update((45, 46, 47))
    # hinge detail
    zi = p.z_out + p.shell_t
    cc = (W - x, pt.hinge_bolt_y(p))
    zt = p.rib_inset + p.ring_w / 2
    extra = [(63, screw("z", cc, p.z_out - p.hinge_arm_t - 1.2, 1, 4, 12, "flat")), (66, nut("z", cc, 4, zi + 1.65, zi + 4.85))]
    extra += [(75, screw("y", (W - x, zt + dz), p.y_shell - p.hinge_arm_t, 1, 4.8, 19, "flat")) for dz in (-6, 6)]
    det = moving + fixed + [Part(i, m.rot(w.val()), METAL) for i, w in extra]
    h = View(s, det, SIDE, 2.0, (x, py, pz), (302, 196), cut=(x, 0, 0), depth=1.0, clip=(52, 48, 46, 56), line=0.22)
    h.window()
    wall(s, h.to((x, p.y_real_wall, 0))[0], 150, 252, 4)
    s.title(252, 262, "Hinge, closed", "same slice, scale 2:1")
    h.balloons([44, 43, 42, 63, 66, 15, 38], 364, 156, 246, "R")
    h.dim((x, p.y_real_wall, pz), (x, py, pz), -50, dec=1)
    s.text(252, 138, "Struts, brackets and stops", 3.6, "B")
    y = s.table(252, 135, (74, 88), [("Wall bracket (47), ball center", f"{bw - (pz - H):.0f} below the top image edge, about 55 in from the side"),
                                     ("Tube bracket (46), ball center", f"{bs - (pz - H):.0f} below the top image edge, inside face of the side tube"),
                                     ("Strut length closed / at 60 deg", f"{bs - bw:.0f} / {ln:.0f} (the strut goes from {p.strut_closed:.0f} to {p.strut_open:.0f})"),
                                     ("Weight that swings", "about 32 kg, with its center 0.76 m below the hinge (EST)"),
                                     ("Strut force on its wall bracket", "up to about 660 N each: lag its plate into two studs"),
                                     ("Chain stop", "at 60 deg"), ("Latches", "2 at the bottom: the struts push it open past about 5 deg")], row_h=4.6)
    y -= 9
    s.text(252, y, "Look at these before ordering struts", 3.6, "B")
    y -= 6
    for t in ("Struts and ball brackets are drawn from their pivot points only. They are not in the CAD model, so no clearance check covers them.",
              "The latches and the chain have no position or part number yet.",
              "Weigh the finished screen first. The 120 lb strut size comes from the estimated weight."):
        y = s.wrap(252, y, t, 160, 2.5, bullet="-") - 1.2


def bom_rows():
    """Part cell -> (need, seller, link) from BOM.md, and printed part -> quantity from parts_list.md."""
    bom, qty = {}, {}
    for line in open(os.path.join(HERE, "BOM.md")):
        f = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(f) >= 6 and f[1] != "Part" and "---" not in f[0]:
            l = re.match(r"\[(.+?)\]\((.+?)\)", f[2])
            bom[f[1]] = (f[0], l[1] if l else f[2], l[2] if l else None)
    for line in open(os.path.join(HERE, "out", "parts_list.md")):
        f = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(f) == 6 and f[1].isdigit():
            qty[f[0]] = (int(f[1]), f[2])
    return bom, qty


def sheet_list(s, m, where=None):
    """11: every number."""
    bom, qty = bom_rows()
    where = where or {}
    at = lambda i: ", ".join(map(str, where.get(i, []))) or "not drawn"
    rows = []
    for i, (n, sub, src) in PRINTED.items():
        rows.append((i, n, OWN_QTY.get(i, " + ".join(str(qty[q][0]) for q in src)), "print: " + sub, at(i)))
    cols, head = (9, 74, 33, 70, 18), ("No.", "Part", "Quantity", "File, or seller and part number", "Sheets")
    s.title(17, 262, "Parts list", "names and quantities as in BOM.md, links go to the listing")
    cut = []
    for i, (n, sub, src) in {**BOUGHT, **SCREWS}.items():
        need, seller, url = bom[src]
        cut.append((i, src, OWN_QTY.get(i, need), (seller, url) if url else seller, at(i)))
    rows += cut
    half = 40
    s.table(13, 257, (8, 66, 33, 74, 21), rows[:half], head, row_h=5.35, size=2.4)
    s.table(217, 257, (8, 66, 33, 74, 21), rows[half:], head, row_h=5.35, size=2.4)
    left = [b for b in bom if b not in {v[2] for v in (*BOUGHT.values(), *SCREWS.values())}]
    y = 257 - 5.35 * (len(rows) - half + 1) - 6
    s.wrap(218, y, "In BOM.md but not on the drawings: electronics, filament, velvet, glue, tape, felt pads, latches and chain, lubricant, tools, #10-32 screws of the ball brackets and lag washers.", 196, 2.4)
    return left


SHEETS = {"general": (sheet_general, "General arrangement", "1:12"), "structure": (sheet_structure, "Structure, from behind", "1:10"),
          "box": (sheet_box, "Box, ring and lids, exploded", "1:5"), "edges": (sheet_edges, "Sections through the top and bottom edge", "1:1"),
          "corner": (sheet_corner, "Corner module", "1:2"), "corner_exploded": (sheet_corner_exploded, "Corner module, exploded", "1:2.5"),
          "drive": (sheet_drive, "Drive and carriage details", "2:1"), "roller": (sheet_roller, "Roller", "1:1"),
          "bar": (sheet_bar, "Mask bar and wire", "1.5:1"), "swing": (sheet_swing, "Hinge, swing and struts", "1:10"), "list": (sheet_list, "Parts list", "none")}


def main(names):
    fonts()
    m = Model()
    if not names:
        check_hardware(m.p)
    out = os.path.join(build.OUT, "preview") if names else build.OUT
    os.makedirs(out, exist_ok=True)
    info = {"what": f"AutoMask belt-lift, {m.p.diag_in} in 16:9 screen", "model": MODEL, "date": DATE}
    where, bad, c = {}, [], None
    for no, (key, (fn, title, scale)) in enumerate(SHEETS.items(), 1):
        if names and key not in names:
            continue
        if names or c is None:
            c = canvas.Canvas(os.path.join(out, f"sheet_{key}.pdf" if names else "belt_lift_drawings.pdf"), pagesize=(SHEET[0] * MM, SHEET[1] * MM))
            c.setTitle("Belt-lift assembly drawings")
        s = Sheet(c, NAMES, info)
        fn(*((s, m, where) if fn is sheet_list else (s, m)))
        if s.missing:
            bad.append((key, s.missing))
        s.frame(title, no, len(SHEETS), scale)
        c.bookmarkPage(key)
        c.addOutlineEntry(f"{no}  {title}", key)
        for i in s.used:
            where.setdefault(i, []).append(no)
        c.showPage()
        print(f"sheet {no}: {title}", flush=True)
        if names:
            c.save()
    if not names:
        c.save()
        print("not on any sheet:", [NAMES[i][0] for i in NAMES if i not in where])
    if bad:
        sys.exit(f"parts that can't be seen in the view that names them: {bad}")


MODEL, DATE = "Model: cad/belt_lift at a6c00d6", "2026-12-23"

if __name__ == "__main__":
    main(sys.argv[1:])
