"""Belt-lift masking: printed parts and stand-in models of bought parts.

Every part is built in installed position for the bottom-RIGHT corner, as
seen from the room, (see params.py for the axes). build.py mirrors and turns them into the
other three corners and lays each printed part flat for printing.
"""
import math
import cadquery as cq
from params import P


# ---------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY")
            .box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def cyl(axis, c, r, a0, a1):
    """Cylinder along axis 'x'|'y'|'z', center (two coords of the other axes), from a0 to a1."""
    h = a1 - a0
    if axis == "z":
        return cq.Workplane("XY").circle(r).extrude(h).translate((c[0], c[1], a0))
    if axis == "y":
        # XZ workplane normal is -Y; extrude negative to go +Y
        return cq.Workplane("XZ").circle(r).extrude(-h).translate((c[0], a0, c[1]))
    if axis == "x":
        return cq.Workplane("YZ").circle(r).extrude(h).translate((a0, c[0], c[1]))
    raise ValueError(axis)


def hexprism(axis, c, af, a0, a1):
    """Hex nut pocket, across flats af."""
    h = a1 - a0
    d = af / math.cos(math.pi / 6)
    if axis == "x":
        return cq.Workplane("YZ").polygon(6, d).extrude(h).translate((a0, c[0], c[1]))
    if axis == "y":
        return cq.Workplane("XZ").polygon(6, d).extrude(-h).translate((c[0], a0, c[1]))
    return cq.Workplane("XY").polygon(6, d).extrude(h).translate((c[0], c[1], a0))


def slot_y(xc, yc, zc, half_len, r, x0, x1):
    """Obround hole along x, elongated in y."""
    w = cq.Workplane("YZ").slot2D(2 * half_len + 2 * r, 2 * r, 0).extrude(x1 - x0)
    return w.translate((x0, yc, zc))


M3, M4, M5 = 3.4, 4.5, 5.5          # clearance hole diameters
M3_NUT, M5_NUT = 5.7, 8.2            # across flats, with clearance


# ---------------------------------------------------------------- corner block
def corner_block(p: P):
    """Wall bracket at the outer (bottom) end of the track: holds the toothed idler,
    the bottom 12 mm of the track, the roller end bearing, the spring spool, the
    soft stop and the hall home sensor. Right hand (seen from the room), bottom unit.
    The roller sits behind the parked bar, so the block stays within 97 mm of the image edge."""
    xt, yt = p.x_t, p.y_t
    zb = p.z_unit_bottom
    s = p.ext / 2 + p.clr
    so = s + 4.0
    yw0 = p.y_wall
    xc0, xc1 = p.x_cheek_in - p.cheek_t, p.x_cheek_in
    x_ear = p.x_corner_out
    z_ch = p.z_roller + 14.0                     # cheek top
    ztop_col = p.z_tb + p.sock_bot               # column and socket top (below the parked wheels)

    wp = box(x_ear, xc1, yw0, yw0 + 5, zb, z_ch)                          # wall plate
    fl = box(x_ear, xc1, yw0, p.y_roller, zb, zb + 5)                     # floor
    col = box(xt - so, xt + so, yw0, yt + so, zb, ztop_col)               # column under and behind the track
    body = wp.union(fl).union(col)
    body = body.cut(box(xt - s, xt + s, yt - s, yt + s, p.z_tb, ztop_col + 1))       # track socket
    # idler slot through the block (belt band), idler axle M5 x 35 + nylock
    iw = p.idler_w / 2 + 0.6
    body = body.cut(box(xt - so - 1, xt + so + 1, yt - iw, yt + iw, p.z_i - p.idler_od / 2 - 1.0, p.z_tb + 0.01))
    body = body.cut(cyl("y", (xt, p.z_i), M5 / 2, yw0 - 1, yt + so + 1))

    # shelf under the carriage plate: TPU bumper and hall sensor
    x_pl = (p.x_plate_in, p.x_plate_out)
    zs = p.z_bumper_bot_top - 7.0
    shelf = box(xt + s, x_pl[1] + 2, yt - so, yt + so, zs - 6, zs)
    body = body.union(shelf)
    xb = (x_pl[0] + x_pl[1]) / 2
    body = body.cut(cyl("z", (xb, yt + 8), 4.1, zs - 3, zs + 1))                      # TPU bumper
    body = body.cut(box(xb - 2.4, xb + 2.4, yt - 12 - 2.0, yt - 12 + 2.0, zs - 4, zs + 1))   # TO-92 hall sensor
    body = body.cut(box(xb - 1.0, xb + 1.0, yt - so - 1, yt - 12, zs - 4, zs - 2))     # its wire channel

    # roller cheek: 608 bearing, dowel stub axle, spring spool post below it
    cheek = box(xc0, xc1, yw0 + 5, p.y_roller + 13, zb, z_ch)
    body = body.union(cheek)
    body = body.cut(cyl("x", (p.y_roller, p.z_roller), p.bearing_od / 2 + 0.05, xc1 - p.bearing_w, xc1 + 1))
    body = body.cut(cyl("x", (p.y_roller, p.z_roller), 5.5, xc0 - 1, xc1))
    body = body.cut(cyl("x", (p.y_roller, p.z_spool), 5.3 / 2, xc0 - 1, xc1 + 1))
    # wall screws (#8 or M4), counterbored from the front; drive them before fitting the carriage
    for (x, z) in wall_screws(p):
        body = body.cut(cyl("y", (x, z), 4.6 / 2, yw0 - 1, yw0 + 6))
        body = body.cut(cyl("y", (x, z), 4.8, yw0 + 3, yw0 + 30))
    return body


def wall_screws(p: P):
    zb = p.z_unit_bottom
    xe = p.x_corner_out + 6.0
    xm = p.x_cheek_in - p.cheek_t - 5.2
    return [(xe, zb + 10), (xe, p.z_roller - 10), (xm, zb + 10), (xm, p.z_roller + 6)]


def spool_y(p: P):
    return p.y_roller


# ---------------------------------------------------------------- motor block
def motor_block(p: P):
    """Wall bracket at the inner (top) end of the bottom track, beside the image: holds
    the motor (shaft toward the audience), the top 30 mm of the track and the top soft stop."""
    xt, yt, zt = p.x_t, p.y_t, p.z_te
    m = p.motor_w / 2
    s = p.ext / 2 + p.clr
    so = s + 4.0
    yw0 = p.y_wall
    x_rib_o = (xt - m - 0.5 - 4.0, xt - m - 0.5)
    x_rib_i = (xt + m + 0.6, xt + m + 0.6 + 4.0)
    y_mw = (p.y_motor_face, p.y_motor_face + p.motor_wall_t)
    z0 = zt - 30.0
    ztop = p.z_p + m + 3.0
    zw0 = z0 - 14.0                                                      # wall plate reaches below for screws
    wp = box(x_rib_o[0], x_rib_i[1] + 12.0, yw0, yw0 + 5, zw0, ztop)
    r_o = box(*x_rib_o, yw0, y_mw[1], z0, ztop)
    r_i = box(*x_rib_i, yw0, y_mw[1], z0, ztop)
    mw = box(x_rib_o[0], x_rib_i[1], *y_mw, z0, ztop)
    sock = box(xt - so, xt + so, y_mw[1] - 0.01, yt + so, z0, zt)
    body = wp.union(r_o).union(r_i).union(mw).union(sock)
    body = body.cut(box(xt - s, xt + s, yt - s, yt + s, z0 - 1, zt + 0.01))           # track socket
    for z in (z0 + 6, z0 + 14):              # T-nut screws from the back, through the motor wall, below the motor
        body = body.cut(cyl("y", (xt, z), M5 / 2, y_mw[0] - 1, yt))
    # top bumper tab over the carriage plate
    xb = (p.x_plate_in + p.x_plate_out) / 2
    body = body.union(box(xt + s, p.x_plate_out + 2, yt + 2, yt + 14, z0, z0 + 8))
    body = body.cut(cyl("z", (xb, yt + 8), 4.1, z0 - 1, z0 + 3))
    # motor mount
    body = body.cut(cyl("y", (xt, p.z_p), p.motor_boss_d / 2 + 0.5, y_mw[0] - 1, y_mw[1] + 1))
    h = p.motor_hole_pitch / 2
    for dx in (-h, h):
        for dz in (-h, h):
            body = body.cut(cyl("y", (xt + dx, p.z_p + dz), M3 / 2, y_mw[0] - 1, y_mw[1] + 1))
    # wall screws in vertical slots (+/- 4 mm): pull the block up to tension the belt, then tighten
    for (x, z) in ((xt - 18, zw0 + 9), (xt + 18, zw0 + 9), (x_rib_i[1] + 6, p.z_p)):
        for r, y0, y1 in ((4.6 / 2, yw0 - 1, yw0 + 6), (4.8, yw0 + 3, yw0 + 30)):
            body = body.cut(cyl("y", (x, z - 4), r, y0, y1)).cut(cyl("y", (x, z + 4), r, y0, y1))
            body = body.cut(box(x - r, x + r, y0, y1, z - 4, z + 4))
    return body


# ---------------------------------------------------------------- carriage
def head_section(p: P, xt, yt):
    """Trapezoid that sits inside the slot cavity of the inboard face."""
    xf = xt + p.ext / 2                    # face
    d0, d1, ds = p.slot_lip, p.slot_core - 0.1, p.slot_straight
    hw = p.slot_cavity_w / 2
    hw_bot = hw - (d1 - ds)                # 45 deg taper
    pts = [(xf - d0, yt - hw), (xf - ds, yt - hw), (xf - d1, yt - hw_bot),
           (xf - d1, yt + hw_bot), (xf - ds, yt + hw), (xf - d0, yt + hw)]
    return pts


def carriage(p: P, with_head=True, half_z=None, zc=None):
    xt, yt = p.x_t, p.y_t
    zc = p.z_c0 if zc is None else zc
    hz = p.plate_half_z if half_z is None else half_z
    x0, x1 = p.x_plate_in, p.x_plate_out
    slides = p.guide == "slides"
    if slides:
        yf = p.ext / 2 + p.arm_gap
        c = box(x0, x1, yt - yf - p.arm_t, yt + yf + p.arm_t, zc - hz, zc + hz)
        if with_head:
            for sy in (1, -1):                         # arms over the front and back track faces
                ya = (yt + sy * yf, yt + sy * (yf + p.arm_t))
                c = c.union(box(xt - 7.0, x1, min(ya), max(ya), zc - hz, zc + hz))
                for dz in (-p.shoe_pitch / 2, p.shoe_pitch / 2):      # countersunk M3 shoe screws
                    c = c.cut(cyl("y", (xt, zc + dz), M3 / 2, min(ya) - 1, max(ya) + 1))
                    yo = max(ya) if sy > 0 else min(ya)
                    c = c.cut(cyl("y", (xt, zc + dz), 3.1, yo - sy * 1.8 if sy > 0 else yo, yo + 1 if sy > 0 else yo + 1.8))
    else:
        c = box(x0, x1, yt - p.plate_half_y, yt + p.plate_half_y, zc - hz, zc + hz)
    if with_head and not slides:
        # wheel bosses
        xw_near = xt + p.wheel_w / 2           # wheel center plane = track center
        for sy in (1, -1):
            for dz in (-p.wheel_pitch_z / 2, p.wheel_pitch_z / 2):
                yc = yt + sy * p.wheel_cc_across / 2
                if sy > 0:
                    boss = cyl("x", (yc, zc + dz), 4.5, xw_near, x0)
                    hole = cyl("x", (yc, zc + dz), 5.2 / 2, xw_near - 1, x1 + 1)
                else:
                    boss = (cq.Workplane("YZ").slot2D(2 * p.wheel_slot + 9, 9, 0)
                            .extrude(x0 - xw_near).translate((xw_near, yc, zc + dz)))
                    hole = slot_y(None, yc, zc + dz, p.wheel_slot, 5.2 / 2, xw_near - 1, x1 + 1)
                c = c.union(boss).cut(hole)
    hl = p.head_len / 2 if half_z is None else min(p.head_len / 2, hz)
    # neck
    xf = xt + p.ext / 2
    c = c.union(box(xf - p.slot_lip - 0.01, x0 + 0.01, yt - p.slot_neck_w / 2, yt + p.slot_neck_w / 2,
                    zc - hl, zc + hl))
    # head
    pts = head_section(p, xt, yt)
    head = (cq.Workplane("XY").polyline(pts).close().extrude(2 * hl).translate((0, 0, zc - hl)))
    c = c.union(head)
    # belt tunnel with GT2 comb on the core side
    # belt back surface depth db: pitch line = db + (t - tooth_h) - pld from face
    db = p.belt_inset - (p.belt_t - p.belt_tooth_h) + p.belt_pld
    x_out = xf - db + 0.1                  # outer (lip side) wall of the tunnel
    x_core = xf - db - p.belt_t - 0.1      # core side wall
    tw = p.belt_w / 2 + 0.15
    c = c.cut(box(x_core, x_out, yt - tw, yt + tw, zc - hl - 1, zc + hl + 1))
    # comb ridges (1.0 wide at 2.0 pitch) fill the gaps between belt teeth
    n = int(2 * hl // 2)
    for i in range(n):
        z = zc - hl + 0.5 + i * 2.0
        c = c.union(box(x_core - 0.01, x_core + p.belt_tooth_h, yt - tw - 0.01, yt + tw + 0.01, z, z + 1.0))
    if with_head:
        # bar shoe screws (M3, nuts in pockets on the inner face)
        for sy in (1, -1):
            yc = yt + sy * p.shoe_screw_dy
            c = c.cut(cyl("x", (yc, zc), M3 / 2, x0 - 1, x1 + 1))
            c = c.cut(hexprism("x", (yc, zc), M3_NUT, x0 - 1, x0 + 3.0))
        # magnet pocket in the bottom face (hall home sensor)
        xb = (x0 + x1) / 2
        c = c.cut(cyl("z", (xb, yt - 12), p.magnet_d / 2 + 0.1, zc - hz - 1, zc - hz + p.magnet_h + 0.2))
    return c


def slide_shoe(p: P, zc=0.0, front=True):
    """Slide shoe for the front (or back) slot: a key that rides under the slot lips.
    An M3 screw through the carriage arm pulls it out against the lips: that sets the
    preload and takes up wear. Print in iglidur i180 (best) or PETG."""
    xt, yt = p.x_t, p.y_t
    sy = 1 if front else -1
    yf = yt + sy * p.ext / 2                       # slot face
    d0, d1, ds = p.slot_lip, p.slot_core - 0.4, p.slot_straight
    hw = p.slot_cavity_w / 2 - 0.2
    hw_bot = hw - (d1 - ds)
    prof = [(d0, -hw), (ds, -hw), (d1, -hw_bot), (d1, hw_bot), (ds, hw), (d0, hw)]
    pts = [(xt + w, yf - sy * d) for d, w in prof]
    z0 = zc - p.shoe_len / 2
    key = cq.Workplane("XY").polyline(pts).close().extrude(p.shoe_len).translate((0, 0, z0))
    y_n = sorted((yf - sy * (d0 + 0.01), yf + sy * (p.arm_gap - 0.1)))
    neck = box(xt - p.slot_neck_w / 2 + 0.1, xt + p.slot_neck_w / 2 - 0.1, *y_n, z0, z0 + p.shoe_len)
    sh = key.union(neck)
    y_h = sorted((yf + sy * p.arm_gap, yf - sy * (d1 - 0.8)))
    return sh.cut(cyl("y", (xt, zc), 1.3, *y_h))   # 2.6 mm pilot for the M3 screw


def slide_shoes(p: P):
    out = None
    for front in (True, False):
        for dz in (-p.shoe_pitch / 2, p.shoe_pitch / 2):
            s = slide_shoe(p, p.z_c0 + dz, front)
            out = s if out is None else out.union(s)
    return out


def slot_fit_test(p: P):
    """20 mm slice of the carriage neck, head and belt tunnel. Slide it into the
    end of your V-slot with a belt end in the tunnel before printing the rest."""
    c = carriage(p, with_head=False, half_z=10.0, zc=0.0)
    return c.cut(box(p.x_plate_in + 3, p.x_plate_out + 1, -100, 100, -100, 100))


# ---------------------------------------------------------------- bar shoe
def bar_shoe(p: P):
    yt, zc, zs = p.y_t, p.z_bar_c, p.z_c0       # bar center, carriage screws
    x0 = p.x_plate_out
    x1 = x0 + p.shoe_flange_t
    fy = max(p.bar_d / 2, p.shoe_screw_dy + 3.5)
    f = box(x0, x1, yt - fy, yt + fy, zc - p.bar_h / 2, zc + p.bar_h / 2)
    iy = p.bar_d / 2 - p.bar_wall - 0.25
    iz = p.bar_h / 2 - p.bar_wall - 0.25
    plug = box(x1, x1 + p.shoe_plug_len, yt - iy, yt + iy, zc - iz, zc + iz)
    plug = plug.edges("|X").fillet(1.0)
    f = f.union(plug)
    f = f.cut(box(x1 + 2, x1 + p.shoe_plug_len + 1, yt - iy + 2.4, yt + iy - 2.4,
                  zc - iz + 2.4, zc + iz - 2.4))               # hollow plug
    for sy in (1, -1):
        f = f.cut(cyl("x", (yt + sy * p.shoe_screw_dy, zs), M3 / 2, x0 - 1, x1 + 1))
    return f


# ---------------------------------------------------------------- roller plug
def roller_plug(p: P, drum_d):
    """Tube end plug + spring drum + stub axle socket. Right end, axis along x."""
    yc, zc = p.y_roller, p.z_roller
    xe = p.x_tube_end
    tid = p.tube_od - 2 * p.tube_wall
    ins = cyl("x", (yc, zc), tid / 2 - 0.15, xe, xe + 35)
    ins = ins.cut(cyl("x", (yc, zc), tid / 2 - 4, xe + 3, xe + 36))           # hollow
    flange = cyl("x", (yc, zc), p.roll_max_d / 2 + 1.0, xe - 3, xe)
    drum = cyl("x", (yc, zc), drum_d / 2, xe - 3 - p.drum_len, xe - 3)
    ring = cyl("x", (yc, zc), 6.0, p.x_cheek_in, xe - 3 - p.drum_len)
    b = ins.union(flange).union(drum).union(ring)
    b = b.cut(cyl("x", (yc, zc), p.dowel_d / 2 - 0.05, p.x_cheek_in - 1, p.x_cheek_in + 20))
    # spring end screws: M3 self-tap into the drum, one per spring
    for i in range(2):
        xs = xe - 3 - p.drum_len / 2 + (i - 0.5) * 13.0
        b = b.cut(cyl("z", (xs, yc), 1.25, zc, zc + drum_d / 2 + 1))
    return b


def spool(p: P, coil_id):
    """Free-turning spool for the constant-force spring coil(s), on an M5 post."""
    yc, zc = spool_y(p), p.z_spool
    x0 = p.x_cheek_in + 1.0
    L = p.drum_len + 1.0               # 1 mm clear of the roller plug flange
    s = cyl("x", (yc, zc), coil_id / 2 - 0.3, x0, x0 + L)
    s = s.union(cyl("x", (yc, zc), p.coil_od_max / 2 + 1.5, x0, x0 + 1.6))
    s = s.union(cyl("x", (yc, zc), p.coil_od_max / 2 + 1.5, x0 + L - 1.6, x0 + L))
    s = s.cut(cyl("x", (yc, zc), 5.4 / 2, x0 - 1, x0 + L + 1))
    return s


def bumper():
    """TPU 95A soft stop, press fit in an 8.2 mm pocket."""
    return cyl("z", (0, 0), 4.0, 0, 10).cut(cyl("z", (0, 0), 1.8, 1.5, 11))


# ---------------------------------------------------------------- bought parts (stand-ins)
def extrusion(p: P):
    xt, yt = p.x_t, p.y_t
    e = box(xt - 10, xt + 10, yt - 10, yt + 10, p.z_tb, p.z_te)
    for (cx, cy, w, d) in ((xt + 10, yt, 1, 0), (xt - 10, yt, -1, 0), (xt, yt + 10, 0, 1), (xt, yt - 10, 0, -1)):
        if w:
            e = e.cut(box(min(cx, cx - w * 6), max(cx, cx - w * 6), cy - 3.0, cy + 3.0, p.z_tb - 1, p.z_te + 1))
        else:
            e = e.cut(box(cx - 3.0, cx + 3.0, min(cy, cy - d * 6), max(cy, cy - d * 6), p.z_tb - 1, p.z_te + 1))
    return e


def motor(p: P):
    m = p.motor_w / 2
    y0 = p.y_motor_face
    b = box(p.x_t - m, p.x_t + m, y0 - p.motor_len, y0, p.z_p - m, p.z_p + m)
    b = b.edges("|Y").chamfer(3.0)
    b = b.union(cyl("y", (p.x_t, p.z_p), p.motor_boss_d / 2, y0, y0 + p.motor_boss_h))
    b = b.union(cyl("y", (p.x_t, p.z_p), 2.5, y0, y0 + p.motor_shaft_len))
    return b


def pulley(p: P):
    y1 = p.y_t + p.pulley_belt_from_outer
    return cyl("y", (p.x_t, p.z_p), p.pulley_od / 2, y1 - p.pulley_len, y1)


def idler(p: P):
    return cyl("y", (p.x_t, p.z_i), p.idler_od / 2, p.y_t - p.idler_w / 2, p.y_t + p.idler_w / 2)


def wheels(p: P):
    out = None
    for sy in (1, -1):
        for dz in (-p.wheel_pitch_z / 2, p.wheel_pitch_z / 2):
            w = cyl("x", (p.y_t + sy * p.wheel_cc_across / 2, p.z_c0 + dz), p.wheel_od / 2,
                    p.x_t - p.wheel_w / 2, p.x_t + p.wheel_w / 2)
            out = w if out is None else out.union(w)
    return out


def hem_bar(p: P):
    yt, zc = p.y_t, p.z_bar_c
    b = box(p.x_bar_end, p.W - p.x_bar_end, yt - p.bar_d / 2, yt + p.bar_d / 2, zc - p.bar_h / 2, zc + p.bar_h / 2)
    w = p.bar_wall
    return b.cut(box(p.x_bar_end - 1, p.W - p.x_bar_end + 1, yt - p.bar_d / 2 + w, yt + p.bar_d / 2 - w,
                     zc - p.bar_h / 2 + w, zc + p.bar_h / 2 - w))


def roller_tube(p: P):
    t = cyl("x", (p.y_roller, p.z_roller), p.tube_od / 2, p.x_tube_end, p.W - p.x_tube_end)
    return t.cut(cyl("x", (p.y_roller, p.z_roller), p.tube_od / 2 - p.tube_wall, p.x_tube_end - 1,
                     p.W - p.x_tube_end + 1))


def fabric_roll(p: P):
    """Fabric on the roller at park plus the drop up to the bar (thin sheet)."""
    r = cyl("x", (p.y_roller, p.z_roller), p.roll_max_d / 2, -p.tube_past_image + 1,
            p.W + p.tube_past_image - 1)
    r = r.cut(cyl("x", (p.y_roller, p.z_roller), p.tube_od / 2 + 0.05, -p.tube_past_image,
                  p.W + p.tube_past_image))
    # at park the bar sits in front of the roll, so the drop is only a short tail under the bar
    return r


def belt(p: P):
    """Belt runs (pitch line) as thin strips, for the picture and the clearance check."""
    xt, yt = p.x_t, p.y_t
    r = p.pitch_d / 2
    out = None
    for sx in (1, -1):
        x = xt + sx * r
        s = box(x - 0.6, x + 0.6, yt - p.belt_w / 2, yt + p.belt_w / 2, min(p.z_i, p.z_p), max(p.z_i, p.z_p))
        out = s if out is None else out.union(s)
    return out


# ---------------------------------------------------------------- velvet covers
def cover_x_out(p: P):
    return -(p.trim_inner + p.trim_w)


def box_front(p: P):
    """Bottom box front: 1x6 MDF wrapped in velvet, full width between the side trims."""
    y0 = p.cover_back_y
    ztop = -p.cover_edge_gap
    return box(-p.trim_inner, p.W + p.trim_inner, y0, y0 + p.cover_t, ztop - p.box_h, ztop)


def side_trim(p: P):
    """Side trim (right side as seen from the room): 1x6 MDF, full height of the surround."""
    y0 = p.cover_back_y
    z0 = -p.cover_edge_gap - p.box_h
    return box(cover_x_out(p), -p.trim_inner, y0, y0 + p.cover_t, z0, p.H - z0)


def side_return(p: P):
    """Optional 1/8 in hardboard return on the outer edge of the side trim, back to the wall."""
    z0 = -p.cover_edge_gap - p.box_h
    xo = cover_x_out(p)
    return box(xo, xo + 3.2, p.y_wall, p.cover_back_y, z0, p.H - z0)


def box_bracket(p: P, x=0.0):
    """Printed bracket that holds the box front: wall tab, arm under the roller, front tab."""
    yw, yb = p.y_wall, p.cover_back_y
    z0 = -p.cover_edge_gap - p.box_h
    w = 36.0
    arm = box(x - w / 2, x + w / 2, yw, yb, z0, z0 + 8)
    wall = box(x - w / 2, x + w / 2, yw, yw + 6, z0, z0 + 40)          # stays under the roller
    z_ft = p.z_bar_c - p.bar_h / 2 - 2.0 - z0                   # front tab stays under the parked bar
    front = box(x - w / 2, x + w / 2, yb - 6, yb, z0, z0 + z_ft)
    gus = (cq.Workplane("YZ").polyline([(yw + 6, z0 + 8), (yw + 30, z0 + 8), (yw + 6, z0 + 40)]).close()
           .extrude(6).translate((x - 3, 0, 0)))
    fg = (cq.Workplane("YZ").polyline([(yb - 20, z0 + 8), (yb - 6, z0 + 8), (yb - 6, z0 + 22)]).close()
          .extrude(6).translate((x - 3, 0, 0)))
    b = arm.union(wall).union(front).union(gus).union(fg)
    for dx in (-12, 12):
        for dz in (z0 + 18, z0 + 32):
            b = b.cut(cyl("y", (x + dx, dz), 2.3, yw - 1, yw + 7))           # #8 / M4 into the wall
        for dz in (z0 + 0.45 * z_ft, z0 + 0.8 * z_ft):
            b = b.cut(cyl("y", (x + dx, dz), 1.9, yb - 7, yb + 1))           # #6 wood screw into the MDF
    return b


def box_bracket_xs(p: P):
    """Bracket positions along the bottom box: near each end, then at most 550 mm apart."""
    x0, x1 = 15.0, p.W - 15.0
    n = int((x1 - x0) // 550) + 1
    return [x0 + i * (x1 - x0) / n for i in range(n + 1)]


def trim_standoff(p: P, z=600.0):
    """Printed standoff from the wall to the side trim, between the corners."""
    x = (cover_x_out(p) - p.trim_inner) / 2
    yw, yb = p.y_wall, p.cover_back_y
    col = box(x - 10, x + 10, yw, yb, z - 10, z + 10).cut(box(x - 7, x + 7, yw + 6, yb - 6, z - 7, z + 7))
    fw = box(x - 20, x + 20, yw, yw + 5, z - 20, z + 20)
    ff = box(x - 20, x + 20, yb - 5, yb, z - 20, z + 20)
    b = col.union(fw).union(ff)
    for d in (-14, 14):
        b = b.cut(cyl("y", (x, z + d), 2.3, yw - 1, yw + 6))      # wall screws
        b = b.cut(cyl("y", (x + d, z), 1.9, yb - 6, yb + 1))      # #6 wood screws into the trim
    return b


def screen_frame(p: P):
    """Screen frame, full size: 1x3 boards laid flat behind the fabric (plus any border).
    The standoff cleats behind it are not drawn."""
    fb, bw = p.frame_border, p.frame_board_w
    return (box(-fb, p.W + fb, -p.frame_depth, -0.6, -fb, p.H + fb)
            .cut(box(bw, p.W - bw, -p.frame_depth - 1, 1, bw, p.H - bw)))


def screen_surface(p: P):
    return box(0, p.W, -0.6, 0, 0, p.H)


def frame_and_wall(p: P):
    """Screen frame and wall, bottom-right corner region only."""
    fr = screen_frame(p).intersect(box(-300, 250, -200, 200, -300, 500))
    wall = box(-250, 200, p.y_wall - 20, p.y_wall, -250, 450)
    return fr, wall


# ---------------------------------------------------------------- flip-up carrier
def carrier(p: P):
    """Light wooden frame behind everything, perimeter only: 1x6 top and bottom rails and
    1x4 stiles, laid flat. The corner blocks, motor blocks, box brackets and trim standoffs
    screw to it instead of the wall. The rails are wide enough to reach behind the screen
    frame's top and bottom boards, which sit on 1x2 spacers. Its front face is the model's 'wall'."""
    y0, y1 = p.y_wall - p.carrier_t, p.y_wall
    xo = cover_x_out(p)
    zt, zb = p.z_pivot, -(p.cover_edge_gap + p.box_h)
    c = box(xo, p.W - xo, y0, y1, zt - p.rail_w, zt)                # top rail
    c = c.union(box(xo, p.W - xo, y0, y1, zb, zb + p.rail_w))       # bottom rail
    for x0 in (xo, p.W - xo - p.carrier_w):                         # stiles
        c = c.union(box(x0, x0 + p.carrier_w, y0, y1, zb + p.rail_w, zt - p.rail_w))
    return c


def spacer_xs(p: P):
    return (p.W * 0.12, p.W * 0.5, p.W * 0.88)


def spacers(p: P):
    """1x2 on edge, from the rails to the back of the screen frame's top and bottom boards
    (3 per rail, 89 mm long)."""
    out = None
    zb_top = -(p.cover_edge_gap + p.box_h) + p.rail_w           # top of the bottom rail
    for z0, z1 in ((3.0, zb_top - 3.0), (p.H - zb_top + 3.0, p.H - 3.0)):
        for xc in spacer_xs(p):
            b = box(xc - 44.5, xc + 44.5, p.y_wall, -p.frame_depth, z0, z1)
            out = b if out is None else out.union(b)
    return out


def hinge_xs(p: P):
    """Three hinges, each centered between two box brackets."""
    bx = box_bracket_xs(p)
    mids = [(a + b) / 2 for a, b in zip(bx, bx[1:])]
    n = len(mids)
    return [mids[0], mids[n // 2], mids[-1]] if n >= 3 else mids


def hinge_leaves(p: P, moving: bool):
    """Strap hinge stand-ins: leaf on the carrier (moving) or on the wall ledger, plus the knuckle."""
    out = None
    for x in hinge_xs(p):
        if moving:
            b = box(x - 20, x + 20, p.y_wall, p.y_wall + 2, p.z_pivot - 70, p.z_pivot - 1)
        else:
            b = box(x - 20, x + 20, p.y_wall, p.y_wall + 2, p.z_pivot + 1, p.z_pivot + 60)
            b = b.union(cyl("x", (p.y_pivot, p.z_pivot), p.knuckle_r, x - 20, x + 20))
        out = b if out is None else out.union(b)
    return out


def ledger(p: P):
    """Wall ledger above the carrier (1x4 on the wall); the hinges join it to the carrier top rail."""
    xo = cover_x_out(p)
    return box(xo, p.W - xo, p.y_real_wall, p.y_wall, p.z_pivot + 0.5, p.z_pivot + p.carrier_w)
