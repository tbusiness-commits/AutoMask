"""Belt-lift masking: printed parts and stand-in models of bought parts.

Every part is built in installed position for the bottom-RIGHT corner, as
seen from the room, (see params.py for the axes). build.py mirrors and turns them into the
other three corners and lays each printed part flat for printing.
"""
import math
import cadquery as cq
from params import P, bar_bow, core_pieces, ring_joints, strip_joints, tube_joint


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


def hexprism_up(c, af, y0, y1):
    """Hex along y with a corner up: the way a nut comes to rest in a slot it slid up in."""
    return hexprism("y", (0, 0), af, y0, y1).rotate((0, 0, 0), (0, 1, 0), 90).translate((c[0], 0, c[1]))


def slot_y(xc, yc, zc, half_len, r, x0, x1):
    """Obround hole along x, elongated in y."""
    w = cq.Workplane("YZ").slot2D(2 * half_len + 2 * r, 2 * r, 0).extrude(x1 - x0)
    return w.translate((x0, yc, zc))


M3, M4, M5 = 3.4, 4.5, 5.5          # clearance hole diameters
M3_NUT, M4_NUT, M5_NUT = 5.7, 7.2, 8.2   # across flats, with clearance
M4_TRAP = 3.4                        # M4 nut trap depth in the corner block's wall plate
# idler axle M3 x 20: hole for its head, web behind the idler slot, M3 lock nut trap depth
IDLER_HEAD, IDLER_WEB, IDLER_NUT = 6.0, 5.5, 4.4
FRONT_SHOE_SCREW = 8.0               # M3 x 8 flat head
IDLER_IN = 0.6                       # more room in front, to get the idler past the boss from the side


# ---------------------------------------------------------------- corner block
def corner_block(p: P):
    """Bracket at the outer (bottom) end of the track: holds the toothed idler, the bottom 12 mm of the track, the
    dead axle of the roller, the park soft stop and the hall home sensor. Right hand (seen from the room), bottom unit.
    The roller sits behind the parked bar, so the block ends 61 mm outside the image."""
    xt, yt = p.x_t, p.y_t
    zb = p.z_unit_bottom
    s = p.ext / 2 + p.clr
    so = s + 4.0
    yw0 = p.y_wall
    xc0, xc1 = p.x_cheek_in - p.cheek_t, p.x_cheek_in
    yr, zr = p.y_roller, p.z_roller
    half = p.nut_af / 2 + 0.15                   # half height of the axle slot
    z_lip = zr + half + 7.4                      # top of the cheek
    ztop = p.z_tb + p.sock_bot                   # top of the track socket, 2 mm under the parked carriage

    body = box(p.x_corner_out, xc1, yw0, yw0 + 5, zb, z_lip)                          # back plate
    body = body.union(box(xc1 - 1, corner_x_in(p), yw0, yw0 + 5, zb, p.z_roller + 28.0))      # its inner end, behind the roller
    body = body.union(box(p.x_corner_out, xc1, yw0, yr, zb, zb + 5))                  # floor
    body = body.union(box(xt - so, xt + so, yt - so, yt + so, zb, ztop))              # track socket
    body = body.union(box(xt - so, xt + so, yw0, yt - so + 0.01, zb, ztop - 3.0))     # column behind it, carries the soft stop
    xs, ys = axle_screw(p)
    body = body.union(box(xc0, xc1, yw0 + 4, ys + 6.0, zb, z_lip))                    # cheek
    body = body.union(box(xc0, xc1, ys, p.carriage_back - p.hall_gap, zr + half, z_lip))      # its upper lip reaches forward for the sensor
    # rest for the free edge of the side lid, under the parked bar (a square of reclosable fastener goes on it)
    body = body.union(box(xc0, xc1, ys, shell_y(p)[2] - 2.5, zb, p.z_bar_c - p.bar_h / 2 - 2.0))
    body = body.cut(box(xt - s, xt + s, yt - s, yt + s, p.z_tb, ztop + 1))
    # idler slot through the block (belt band). The idler's axle is an M3 x 20 from the front: its head goes through the
    # front wall and holds the inner rings of the two bearings on a small boss at the back of the slot, so nothing else
    # touches. Lock nut dropped into a trap from the block's outer end
    iw = p.idler_w / 2 + 0.6
    body = body.cut(box(xt - so - 1, xt + so + 1, yt - iw, yt + iw + IDLER_IN, p.z_i - p.idler_room / 2 - 1.0, p.z_tb + 0.01))
    body = body.union(cyl("y", (xt, p.z_i), 2.6, yt - iw - 0.5, yt - p.brg_w))
    body = body.cut(cyl("y", (xt, p.z_i), M3 / 2, yw0 - 1, yt + so + 1))
    body = body.cut(cyl("y", (xt, p.z_i), IDLER_HEAD / 2, yt + iw - 1, yt + so + 1))
    y_nut = yt - iw - IDLER_WEB
    body = body.cut(hexprism_up((xt, p.z_i), M3_NUT, y_nut - IDLER_NUT, y_nut))
    body = body.cut(box(xt - M3_NUT / 2, xt + M3_NUT / 2, y_nut - IDLER_NUT, y_nut, zb - 1, p.z_i))
    body = body.cut(cyl("z", bumper_xy(p), 4.1, p.z_bumper_bot_top - 10.0, ztop))     # TPU soft stop, under the carriage's back arm

    # slot for the roller's dead axle, open to the front: the M8 nut (or bolt head) at the end of the axle drops in
    # flat side up and can't turn. An M4 x 30 from above keeps it in and ties the two lips together
    body = body.cut(box(xc1 - p.nut_slot, xc1 + 1, yr - p.nut_af / math.sqrt(3) - 0.3, yt + 60, zr - half, zr + half))
    zn = zr - half - 3.5
    body = body.cut(cyl("z", (xs, ys), M4 / 2, zn - 8.0, z_lip + 1))
    body = body.cut(box(xs - M4_NUT / math.sqrt(3) - 0.1, xc1 + 1, ys - M4_NUT / 2, ys + M4_NUT / 2, zn - M4_TRAP, zn))   # to the nut's corner
    # hall sensor (TO-92, flat side forward) in the front of the upper lip: the magnet slides past it. Leads go up and back
    xh, zh, yh = x_magnet(p), p.z_hall, p.carriage_back - p.hall_gap
    body = body.cut(box(xh - 2.3, xh + 2.3, yh - 1.7, yh + 1, zh - 1.8, zh + 1.8))
    body = body.cut(box(xh - 2.0, xh + 2.0, yh - 1.2, yh + 1, zh, z_lip + 1))
    for (x, z) in wall_screws(p):                # M4 x 10 flat heads from behind the box into nuts trapped in the back plate
        body = body.cut(cyl("y", (x, z), 2.2, yw0 - 1, yw0 + 6))
        body = body.cut(hexprism("y", (x, z), M4_NUT, yw0 + 5 - M4_TRAP, yw0 + 30))
    return body


def corner_x_in(p: P):
    """Inner end of the corner block's back plate, behind the roller."""
    return p.x_cheek_in + 13.0


def wall_screws(p: P):
    """Screws that hold the corner block to the back of the box."""
    zb, xo, xi = p.z_unit_bottom, p.x_corner_out + 5.8, corner_x_in(p) - 6.0
    return [(xo, zb + 9.5), (xo, p.z_roller + 6.0), (xi, zb + 9.5), (xi, p.z_roller + 21.0)]


def axle_screw(p: P):
    """M4 x 30 that keeps the roller axle in its slot: center (x, y)."""
    return p.x_cheek_in - p.nut_slot / 2, p.y_roller + p.nut_af / math.sqrt(3) + 0.5 + 2.0


def bumper_xy(p: P):
    """Park soft stop: under the back arm of the carriage, behind the track."""
    return p.x_t, p.carriage_back - 1.5


def x_magnet(p: P):
    """Home magnet and hall sensor."""
    return p.x_plate_in + 3.2


# ---------------------------------------------------------------- motor block
def motor_block(p: P):
    """Wall bracket at the inner (top) end of the bottom track, beside the image: holds
    the motor (shaft toward the audience), the top 30 mm of the track and the top soft stop.
    The motor goes in from behind through a window in the wall plate, before the block is mounted."""
    xt, yt, zt = p.x_t, p.y_t, p.z_te
    m = p.motor_w / 2
    s = p.ext / 2 + p.clr
    so = s + 4.0
    yw0 = p.y_wall
    x_rib_o = (xt - m - 0.5 - 4.0, xt - m - 0.5)
    x_rib_i = (xt + m + 0.6, xt + m + 0.6 + 4.0)
    y_mw = (p.y_motor_face, p.y_motor_face + p.motor_wall_t)
    z0 = zt - 30.0
    ztop = p.z_p + m + 6.0
    zw0 = z0 - 14.0                                                      # wall plate reaches below for screws
    wp = box(x_rib_o[0], x_rib_i[1] + 12.0, yw0, yw0 + 5, zw0, ztop)
    r_o = box(*x_rib_o, yw0, y_mw[1], z0, ztop)
    r_i = box(*x_rib_i, yw0, y_mw[1], z0, ztop)
    mw = box(x_rib_o[0], x_rib_i[1], *y_mw, z0, ztop)
    sock = box(xt - so, xt + so, y_mw[1] - 0.01, yt + so, z0, zt)
    body = wp.union(r_o).union(r_i).union(mw).union(sock)
    body = body.union(box(xt - 7, xt + 7, *y_mw, z0 - 3, z0 + 1))           # plastic round the lower T-nut screw
    body = body.cut(box(xt - s, xt + s, yt - s, yt + s, z0 - 1, zt + 0.01))           # track socket
    for z in tnut_zs(p):                     # T-nut screws from the back, through the motor wall, below the motor
        body = body.cut(cyl("y", (xt, z), M5 / 2, y_mw[0] - 1, yt))
        body = body.cut(cyl("y", (xt, z), 5.0, yw0 - 1, yw0 + 6))                    # driver hole in the wall plate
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
            # the two lower screws sit beside the track socket: relieve its walls for the head and the key
            body = body.cut(cyl("y", (xt + dx, p.z_p + dz), 3.2, y_mw[1], yt + so + 1))
    body = body.cut(box(xt - m - 0.5, xt + m + 0.5, yw0 - 1, yw0 + 6, p.z_p - m - 0.5, p.z_p + m + 0.5))   # motor window
    # screws in vertical slots (+/- 4 mm): pull the block up to tension the belt, then tighten
    # (M4 x 16 flat heads from behind the box, washer and nut on the front of the plate)
    for (x, z) in motor_screws(p):
        for r, y0, y1 in ((4.6 / 2, yw0 - 1, yw0 + 6), (5.2, yw0 + 5, yw0 + 30)):
            body = body.cut(cyl("y", (x, z - 4), r, y0, y1)).cut(cyl("y", (x, z + 4), r, y0, y1))
            body = body.cut(box(x - r, x + r, y0, y1, z - 4, z + 4))
    return body


def motor_screws(p: P):
    """Slot centers in the motor block's wall plate."""
    zw0 = p.z_te - 44.0
    return ((p.x_t - 18, zw0 + 9), (p.x_t + 18, zw0 + 9), (p.x_t + p.motor_w / 2 + 0.6 + 4.0 + 6, p.z_p))


def tnut_zs(p: P):
    """Two in the back slot of the track: a nut is 10 mm long and a screw head 8.5 wide, and the upper head just clears the motor."""
    z0 = p.z_te - 30.0
    return (z0 + 3, z0 + 14)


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
    yf = p.ext / 2 + p.arm_gap                             # front arm inner face, from the track center
    yb = p.ext / 2 + p.arm_gap_back                        # back arm inner face
    c = box(x0, x1, yt - yb - p.arm_t_back, yt + yf + p.arm_t, zc - hz, zc + hz)
    if with_head:
        # front arm: countersunk M3 x 8 pull the shoes tight against it (fixed side)
        c = c.union(box(xt - 7.0, x1, yt + yf, yt + yf + p.arm_t, zc - hz, zc + hz))
        # back arm: M3 x 12 with a spring under each head pull the back shoes against the slot lips,
        # which holds the carriage snug and takes up wear by itself
        c = c.union(box(xt - 7.0, x1, yt - yb - p.arm_t_back, yt - yb, zc - hz, zc + hz))
        for dz in (-p.shoe_pitch / 2, p.shoe_pitch / 2):
            yo = yt + yf + p.arm_t
            c = c.cut(cyl("y", (xt, zc + dz), M3 / 2, yt + yf - 1, yo + 1))
            c = c.cut(cyl("y", (xt, zc + dz), 3.1, yo - 1.8, yo + 1))
            yo = yt - yb - p.arm_t_back
            c = c.cut(cyl("y", (xt, zc + dz), M3 / 2, yo - 1, yt - yb + 1))
            c = c.cut(cyl("y", (xt, zc + dz), p.shoe_spring_seat_d / 2, yo - 1, yo + p.shoe_spring_seat))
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
            zs = zc + p.shoe_screw_z - p.z_c0
            c = c.cut(cyl("x", (yc, zs), M3 / 2, x0 - 1, x1 + 1))
            c = c.cut(hexprism("x", (yc, zs), M3_NUT, x0 - 1, x0 + 3.0))
        # magnet pocket in the back face, near the lower end (hall home sensor)
        yo = p.carriage_back
        c = c.cut(cyl("y", (x_magnet(p), zc - hz + p.magnet_up), p.magnet_d / 2 + 0.1, yo - 1, yo + p.magnet_h + 0.2))
    return c


def slide_shoe(p: P, zc=0.0, front=True):
    """Slide shoe for the front (or back) slot: a key that rides under the slot lips.
    The front shoes screw tight to their arm; the back ones hang on springs that pull them
    out against the lips. Same part. Print in iglidur i180 (best) or PETG."""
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


# ---------------------------------------------------------------- mask bar
def bar_shoe(p: P):
    """End of a mask bar. Its flange runs up past the bar, so the two screws into the carriage sit above the bar where a
    driver reaches them (behind the side lid). The plug goes in the socket at the end of the bar's core: glued at one end of
    the bar, free to slide at the other, so the bar may come out a little short and may grow when it gets warm."""
    yt, zc, zs = p.y_t, p.z_bar_c, p.shoe_screw_z       # bar center, carriage screws
    x0 = p.x_plate_out
    x1 = x0 + p.shoe_flange_t
    fy, hy, hz = p.shoe_screw_dy + 3.5, p.shoe_plug_y / 2, p.shoe_plug_z / 2
    f = box(x0, x1, yt - p.bar_d / 2, yt + p.bar_d / 2, zc - p.bar_h / 2, p.z_c0 + p.plate_half_z)     # no deeper than the bar beside
    f = f.union(box(x0, x1, yt - fy, yt + fy, zc + p.bar_h / 2, p.z_c0 + p.plate_half_z))                # the roller, wider for the screws
    plug = box(x1 - 1.0, x1 + p.shoe_plug_len, yt - hy, yt + hy, zc - hz, zc + hz).faces(">X").edges().chamfer(1.2)
    root = box(x1 - 1.0, x1 + 1.2, yt - hy - 1.2, yt + hy + 1.2, zc - hz - 1.2, zc + hz + 1.2).faces(">X").edges().chamfer(1.199)
    f = f.union(plug).union(root)                       # the root sits in the chamfer around the socket
    for sy in (1, -1):
        f = f.cut(cyl("x", (yt + sy * p.shoe_screw_dy, zs), M3 / 2, x0 - 1, x1 + 1))
    return f


def bar_strips(p: P):
    """The aluminum of a mask bar in its place: (strips along both edges, the short pieces behind their joints)."""
    x0, y0, y1, zc, g = p.x_bar_end, p.y_t - p.bar_d / 2, p.y_t + p.bar_d / 2, p.z_bar_c, p.strip_gap / 2
    strips, splices = [], []
    for side, joints in zip((1, -1), strip_joints(p)):                                  # toward the image, toward the roller
        z = sorted(zc + side * (p.bar_h / 2 - t) for t in (0.0, p.strip_t))
        ends = [-g, *joints, p.strip_run + g]
        strips += [box(x0 + a + g, x0 + b - g, y0, y1, *z) for a, b in zip(ends, ends[1:])]
        z = sorted(zc + side * (p.core_h / 2 - t) for t in (0.0, p.strip_t))
        splices += [box(x0 + j - p.splice_len / 2, x0 + j + p.splice_len / 2, y0, y1, *z) for j in joints]
    return strips, splices


def near_joints(p: P):
    """The two joints of a mask bar's edges that lie closest together, from its right end (for the pictures)."""
    a, b = strip_joints(p)
    return min(((x, y) for x in a for y in b), key=lambda q: abs(q[0] - q[1])) if a else (p.strip_run / 2,) * 2


def bar_core(p: P, length, kind="plain"):
    """One piece of the bar's printed core, x along the bar, middle at the origin. "end" has the socket for the bar shoe at
    its -x end, "joint" a pocket on top for the short strip behind a joint. Prints standing the way it is drawn. The small
    chamfers along the edges leave room for the glue that squeezes out."""
    x, y, z = length / 2, p.core_d / 2, p.core_h / 2
    c = box(-x, x, -y, y, -z, z).edges("|X").chamfer(0.6)
    if kind == "end":
        hy, hz = p.shoe_plug_y / 2 + p.shoe_plug_fit, p.shoe_plug_z / 2 + p.shoe_plug_fit
        c = c.cut(box(-x - 1, -x + p.shoe_plug_len + 3.0, -hy, hy, -hz, hz))
        mouth = box(-x - 1, -x + 1.4, -hy - 1.4, hy + 1.4, -hz - 1.4, hz + 1.4).faces(">X").edges().chamfer(1.399)
        c = c.cut(mouth)
    if kind == "joint":
        w = p.splice_len / 2 + 5.0
        c = c.cut(box(-w, w, -y - 1, y + 1, z - p.strip_t - p.bar_glue - p.splice_room, z + 1))
    return c


def bar_cores(p: P):
    """All pieces of the core of a mask bar in their places."""
    out = []
    for a, b, kind in core_pieces(p):
        c = bar_core(p, b - a - p.core_gap, "joint" if kind in ("image", "roller") else kind)
        if kind == "roller":
            c = c.rotate((0, 0, 0), (1, 0, 0), 180)
        if kind == "end" and a > 0:
            c = c.rotate((0, 0, 0), (0, 0, 1), 180)
        out.append(c.translate((p.x_bar_end + (a + b) / 2, p.y_t, p.z_bar_c)))
    return out


def bar_core_set(p: P):
    """The different core pieces, as {print name: (solid, number in one bar, note)}."""
    out = {}
    for a, b, kind in core_pieces(p):
        n = b - a - p.core_gap
        name, k, note = {"end": ("bar_core_end", "end", "ends of the mask bars, with the socket for the bar shoe"),
                         "plain": (f"bar_core_{n:.0f}", "plain", "mask bar core")}.get(
                             kind, ("bar_core_joint", "joint", "mask bar core behind a joint of the strips, pocket toward that edge"))
        s, had, _ = out.get(name, (None, 0, ""))
        out[name] = (s or bar_core(p, n, k), had + 1, note)
    return out


def together(parts):
    """Several solids as one shape."""
    return cq.Workplane(obj=cq.Compound.makeCompound([s for w in parts for s in w.solids().vals()]))


def bow_at(p: P, top, u):
    """Bow of a mask bar toward the image (mm) at a share u of its length: the shape an even load bends it to, reversed."""
    return bar_bow(p, top)[1] * 3.2 * (u - 2 * u ** 3 + u ** 4)


CRADLE_FLOOR, CRADLE_MARKS = 6.0, (12.0, 20.0)          # thickness, string marks off the fixed wall: bottom bar, top bar


def cradle_x(p: P, k):
    """Place of cradle k (0 = at the end of the bar) along the strips."""
    return 20.0 + k * (p.strip_run - 40.0) / (p.cradles - 1)


def glue_cradle(p: P, k):
    """Holds a mask bar on its side while the glue sets, number k + 1 from either end. The bar's image edge lies against the
    wall, a wedge presses from the other side. The bow is built in: the two fine slots are for a tight string (B for the bottom
    bar, T for the top one), and each cradle's wall stands off the string by that much less. Its two screws sit under the bar,
    so it fits on the 1x4 that becomes the wall ledger. x along the bar, y = 0 at the wall."""
    w, t, h = 16.0, CRADLE_FLOOR, CRADLE_FLOOR + p.bar_d - 1.0
    y1 = p.bar_h + 5.0                                                                  # the post: 5 to 9 mm of room for the wedge
    c = box(-w, w, -27.0, y1 + 13.0, 0, t).union(box(-w, w, -7.0, 0.0, 0, h)).union(box(-w, w, -27.0, -6.9, 0, t + 3.0))
    c = c.union(cq.Workplane("XY").polyline([(-w, y1), (w, y1 + 4.0), (w, y1 + 13.0), (-w, y1 + 13.0)]).close().extrude(h))
    for y in (p.strip_t, p.bar_h - p.strip_t):                                          # squeezed-out glue stays off the bar's face
        c = c.cut(box(-w - 1, w + 1, y - 2.5, y + 2.5, t - 1.5, t + 1))
    u = cradle_x(p, k) / p.strip_run
    for top, off, name in ((False, CRADLE_MARKS[0], "B"), (True, CRADLE_MARKS[1], "T")):
        y = -off + bow_at(p, top, u)
        c = c.cut(box(-w - 1, w + 1, y - 0.35, y + 0.35, t + 1.8, t + 4))
        c = c.cut(cq.Workplane("XY").text(name, 5.0, 1.0).translate((-w + 4.0, -off - 3.0, t + 2.4)))
    c = c.cut(cq.Workplane("XY").text(str(k + 1), 9.0, 1.0).translate((w - 6.0, y1 + 8.0, h - 0.6)))
    for x in (-9.0, 9.0):                                                               # #8 screws, with 3 mm each way to line it up
        c = c.cut(cq.Workplane("XY").slot2D(10.5, 4.5, 90).extrude(t + 2).translate((x, p.bar_h / 2, -1)))
        c = c.cut(cq.Workplane("XY").slot2D(15.5, 9.5, 90).extrude(t).translate((x, p.bar_h / 2, 2.6)))
    return c


def glue_wedge(p: P):
    """Presses the bar against the cradle's wall: 4 to 10 mm thick, the same 1 in 8 as the cradle's post."""
    return cq.Workplane("XY").polyline([(0, 0), (48.0, 0), (48.0, 10.0), (0, 4.0)]).close().extrude(p.bar_d - 3.0)


# ---------------------------------------------------------------- roller ends
def roller_plug(p: P):
    """Tube end plug, the same at all four roller ends. A 608 bearing goes in from the outside and runs on the dead M8
    axle; inside, the spring grips the cone. Four fingers fit between the tube's ribs, so it can't turn in the tube.
    Right end, axis along x. Prints outside face down, no supports."""
    xe = p.x_tube_end
    r = p.tube_od / 2 - p.tube_wall - 0.15
    rb, bore = p.bearing_od / 2 + 0.05, p.spr_id / 2 - 2.6                              # axle clearance 0.9 mm: it sags a little
    xo, xb = xe - p.flange_t, plug_bearing_x(p)[1]
    xr, r_root, r_tip = xb + (rb - bore) + 5.0, p.spr_id / 2 * 1.04, p.spr_id / 2 * 0.985
    prof = [(xo, rb), (xo, p.tube_od / 2), (xe, p.tube_od / 2), (xe, r), (xe + 35, r), (xe + 35, r - 4.5), (xe + 6, r - 4.5),
            (xe + 6, rb + 4), (xb, rb + 4), (xb + rb + 4 - r_root, r_root), (xr, r_root), (xr + p.spr_grip * p.spr_pitch, r_tip),
            (xr + p.spr_grip * p.spr_pitch, bore), (xb + rb - bore, bore), (xb, rb)]
    b = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0))
    return b.translate((0, p.y_roller, p.z_roller)).cut(tube_rib_gaps(p, xe, xe + 36))


def plug_bearing_x(p: P):
    """The bearing inside a tube end: end play, nut in the cheek slot, second nut, 1 mm washer, bearing."""
    x0 = p.x_cheek_in - p.nut_slot + p.end_play + 2 * p.nut_h + 1.0
    return x0, x0 + p.bearing_w


def spring_ends_x(p: P):
    """Where the spring's coils start, on the plug's cone, and where they end, on the axle's cone."""
    rb, bore = p.bearing_od / 2 + 0.05, p.spr_id / 2 - 2.6
    x0 = plug_bearing_x(p)[1] + rb - bore + 5.0
    return x0, x0 + p.spr_len


def spring_anchor(p: P):
    """Cone that holds the spring's inner end on the dead axle: an M8 nut in its hex pocket and a second nut jammed
    against that one keep it from turning."""
    x1 = spring_ends_x(p)[1]
    r_root, r_tip, bore, grip = p.spr_id / 2 * 1.04, p.spr_id / 2 * 0.985, 4.2, p.spr_grip * p.spr_pitch
    prof = [(x1 - grip, bore), (x1 - grip, r_tip), (x1, r_root), (x1 + 4, 11.0), (x1 + 14, 11.0), (x1 + 14, bore)]
    b = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0)).translate((0, p.y_roller, p.z_roller))
    return b.cut(hexprism("x", (p.y_roller, p.z_roller), p.nut_af + 0.2, x1 + 14 - p.nut_h, x1 + 15))


def axle_ring(p: P):
    """Carries the inner end of the axle on a 608 bearing in the middle of the tube. Turns with the tube, between its ribs."""
    x0 = axle_ring_x(p)
    c, r = (p.y_roller, p.z_roller), p.tube_od / 2 - p.tube_wall - 0.15
    b = cyl("x", c, r, x0 - 1.5, x0 + 8.5).cut(cyl("x", c, p.bearing_od / 2 + 0.05, x0 - 0.0, x0 + 9)).cut(cyl("x", c, 9.0, x0 - 2, x0 + 1))
    for k in range(4):                                                                  # lighter, and it gives a little in the bore
        a = math.radians(90 * k)
        b = b.cut(cyl("x", (c[0] + 17.3 * math.cos(a), c[1] + 17.3 * math.sin(a)), 3.6, x0 - 2, x0 + 9))
    return b.cut(tube_rib_gaps(p, x0 - 2, x0 + 9))


def axle_ring_x(p: P):
    """Outer face of the bearing in the middle of the tube: past the anchor, its second nut and a 1 mm washer."""
    return spring_ends_x(p)[1] + 14.0 + p.nut_h + 1.0


def roller_joint(p: P):
    """Joins the two pieces of a roller tube, drawn for a spring in this end: a printed plug with gaps for the tube's ribs,
    and in its four open slots a piece of the mask bar's strip each, (plug, strips). The strips carry the bending past the
    joint, the plug holds them out against the tube. All of it is glued in."""
    xj, c, r = p.x_tube_end + tube_joint(p), (p.y_roller, p.z_roller), p.tube_od / 2 - p.tube_wall - 0.15
    x0, x1, w = xj - p.roll_plug_len / 2, xj + p.roll_plug_len / 2, p.bar_d / 2
    z1 = math.sqrt(r * r - w * w) - 0.05                                                # corners of the strip just inside the plug's outline
    b = cyl("x", c, r, x0, x1).cut(cyl("x", c, 13.0, x0 - 1, x1 + 1)).cut(tube_rib_gaps(p, x0 - 1, x1 + 1))
    turn = lambda s, k: s.rotate((0, 0, 0), (1, 0, 0), 90.0 * k).translate((0, *c))
    for k in range(4):
        b = b.cut(turn(box(x0 - 1, x1 + 1, -w - 0.15, w + 0.15, z1 - p.strip_t - 0.15, r + 2), k))
    return b, [turn(box(x0, x1, -w, w, z1 - p.strip_t, z1), k) for k in range(4)]


def bearing(p: P, x0):
    c = (p.y_roller, p.z_roller)
    return cyl("x", c, p.bearing_od / 2, x0, x0 + p.bearing_w).cut(cyl("x", c, 4.0, x0 - 1, x0 + 8))


def roller_axle(p: P, spring=True):
    """Bought parts of one roller end: dead axle, nuts, washers and bearings. With the spring it is a 1 m threaded rod with
    two nuts locked together at its end, without it an M8 x 40 bolt with a washer and a nut run up to its head. The
    washers are only 12.5 mm wide, so they stay off the bearings' rubber seals and fit in the slot."""
    c, xb = (p.y_roller, p.z_roller), plug_bearing_x(p)[0]
    nut = lambda x, h=p.nut_h: hexprism_x(c, p.nut_af, x, x + h)
    ring = lambda x: cyl("x", c, 6.25, x, x + 1.0)
    x1 = xb - 1.0 - p.nut_h
    a = nut(x1).union(ring(xb - 1.0)).union(bearing(p, xb))
    if not spring:
        x_tip = x1 - 1.0 - 5.3
        return a.union(nut(x_tip, 5.3)).union(ring(x1 - 1.0)).union(cyl("x", c, 4.0, x_tip + 0.1, x_tip + 45.3))
    x_tip, xa = x1 - p.nut_h, spring_ends_x(p)[1] + 14.0
    a = a.union(nut(x_tip)).union(cyl("x", c, 4.0, x_tip, x_tip + p.axle_len)).union(nut(xa - p.nut_h)).union(nut(xa))
    xr = axle_ring_x(p)
    return a.union(ring(xr - 1.0)).union(bearing(p, xr)).union(ring(xr + p.bearing_w)).union(nut(xr + p.bearing_w + 1.0))


def hexprism_x(c, af, x0, x1):
    """Hex along x with its flats up and down, the way it sits in the cheek slot."""
    return cq.Workplane("YZ").polygon(6, af / math.cos(math.pi / 6)).extrude(x1 - x0).translate((x0, c[0], c[1]))


def roller_spring(p: P, coils=True, hand=1):
    """The torsion spring. coils=False: a plain sleeve of the same size, for the clearance check. hand 1 = right-hand
    wound, -1 = left. One turn of the coil is modeled and repeated."""
    x0, x1 = spring_ends_x(p)
    c, r = (p.y_roller, p.z_roller), p.spr_wire / 2
    if not coils:
        return cyl("x", c, p.spr_od / 2, x0, x1).cut(cyl("x", c, p.spr_id / 2, x0 - 1, x1 + 1))
    n = int(p.spr_coils)
    pitch, rm = (x1 - x0 - 2 * r) / n, p.spr_d / 2
    path = cq.Wire.makeHelix(pitch, pitch, rm, lefthand=hand < 0)
    turn = cq.Workplane("XZ", origin=(rm, 0, 0)).circle(r).sweep(cq.Workplane(obj=path), isFrenet=True).val()
    turn = turn.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)                       # helix axis z -> x
    out = [turn.translate(cq.Vector(x0 + r + k * pitch, c[0], c[1])) for k in range(n)]
    return cq.Workplane(obj=cq.Compound.makeCompound(out))


def turned(pts):
    """Solid of revolution about z from (radius, z) points."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def gt2_teeth(p: P, z0, z1):
    """Solid toothed cylinder for the 2 mm GT2 belt, standing on z. The grooves follow the belt's own tooth (0.75 high,
    tip R0.555, flanks R1.0 centered 0.4 off the middle) with tooth_gap of room all round."""
    r_land = p.pitch_d / 2 - p.belt_pld
    h, tip, flank, off, edge = p.belt_tooth_h, 0.555, 1.0, 0.4, 0.15
    c_tip = (0.0, r_land - (h - tip))
    c_fl = (-off, c_tip[1] + math.sqrt((flank - tip) ** 2 - off ** 2))
    r_tip, r_fl = tip + p.tooth_gap, flank + p.tooth_gap
    # rounded edge of the land: inside the land circle, touching the flank circle from outside
    a, b, d = r_land - edge, r_fl + edge, math.hypot(*c_fl)
    k = (a * a - b * b + d * d) / (2 * d)
    q = math.sqrt(a * a - k * k)
    c_ed = max(((k * c_fl[0] - s * q * c_fl[1]) / d, (k * c_fl[1] + s * q * c_fl[0]) / d) for s in (1, -1))
    at = lambda c, r, t: (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
    ang = lambda c, u: math.atan2(u[1] - c[1], u[0] - c[0])
    t0, t1, t2 = ang((0, 0), c_ed), ang(c_fl, c_ed), ang(c_fl, c_tip)
    # right half of a groove at 12 o'clock: corner points from the land to the bottom, and a point on each arc between
    pts = [at((0, 0), r_land, t0), at(c_fl, r_fl, t1), at(c_fl, r_fl, t2), (0.0, c_tip[1] - r_tip)]
    mids = [at(c_ed, edge, (t0 + t1 + math.pi) / 2), at(c_fl, r_fl, (t1 + t2) / 2), at(c_tip, r_tip, (t2 - math.pi / 2) / 2)]
    left = lambda u: (-u[0], u[1])
    step = 2 * math.pi / p.teeth
    turn = lambda u, i: (u[0] * math.cos(i * step) + u[1] * math.sin(i * step), u[1] * math.cos(i * step) - u[0] * math.sin(i * step))
    w = cq.Workplane("XY").moveTo(*left(pts[0]))
    for i in range(p.teeth):
        for j in (0, 1, 2):
            w = w.threePointArc(turn(left(mids[j]), i), turn(left(pts[j + 1]), i))
        for j in (2, 1, 0):
            w = w.threePointArc(turn(mids[j], i), turn(pts[j], i))
        w = w.threePointArc(turn((0.0, r_land), i + 0.5), turn(left(pts[0]), (i + 1) % p.teeth))
    return w.close().extrude(z1 - z0).translate((0, 0, z0))


def belt_wheel(p: P, top):
    """Toothed ring with a flat flange on the bed; top = (radius, z) points of what sits on the teeth. The second flange
    is a 45 deg cone, so it prints without support. Returns the solid and the height where the teeth end."""
    r, z0 = p.pitch_d / 2 - p.belt_pld, p.pulley_belt_from_outer - p.belt_zone / 2
    z1 = z0 + p.belt_zone
    rf = p.flange_od / 2
    w = gt2_teeth(p, z0 - 0.5, z1 + 0.01).union(turned([(0, 0), (rf, 0), (rf, z0 - 0.45), (r, z0), (0, z0)]))
    return w.union(turned([(0, z1), (r, z1)] + top(r, z1)))


def on_shaft(p: P, w, z):
    """From standing on the bed to its place: flat side toward the room, belt in line with the track."""
    return w.rotate((0, 0, 0), (1, 0, 0), 90).translate((p.x_t, p.y_t + p.pulley_belt_from_outer, z))


def pulley(p: P):
    """Printed 20T drive pulley, same part at all four corners. D bore; an M3 x 6 set screw in a trapped nut presses on
    the flat, so there is no play in it."""
    L, rh, zs = p.pulley_len, p.hub_od / 2, p.pulley_len - p.set_screw_up
    w = belt_wheel(p, lambda r, z: [(rh, z + rh - r), (rh, L - 0.6), (rh - 0.6, L), (0, L)])
    flat = p.shaft_flat - 2.5 + p.shaft_fit / 2
    bore = cyl("z", (0, 0), 2.5 + p.shaft_fit / 2, -1, L + 1).cut(box(-5, 5, flat, 10, -2, L + 2))
    w = w.cut(bore).cut(cyl("y", (0, zs), M3 / 2, 0, rh + 1))
    w = w.cut(box(-M3_NUT / 2, M3_NUT / 2, 3.9, 6.6, zs - 3.3, L + 1))                  # nut goes in from the motor end
    return on_shaft(p, w, p.z_p)


def idler(p: P):
    """Printed 20T idler, same part at all four corners. Two 693ZZ bearings press in from the cone side against a lip that
    only meets their outer rings."""
    W, r_b = p.idler_w, (p.brg_od + p.brg_fit) / 2
    lip = W / 2 - p.brg_w
    w = belt_wheel(p, lambda r, z: [(r + W - z, W), (0, W)])
    return on_shaft(p, w.cut(cyl("z", (0, 0), 3.5, -1, W + 1)).cut(cyl("z", (0, 0), r_b, lip, W + 1)), p.z_i)


def idler_axle(p: P):
    """What the idler turns on: (the two bearings, the M3 x 20 with its lock nut)."""
    c, y0 = (p.x_t, p.z_i), p.y_t + p.brg_w
    pair = None
    for y in (p.y_t - p.brg_w, p.y_t):
        b = cyl("y", c, p.brg_od / 2, y + 0.02, y + p.brg_w - 0.02).cut(cyl("y", c, 1.5, y - 1, y + p.brg_w + 1))
        pair = b if pair is None else pair.union(b)
    y_nut = p.y_t - p.idler_w / 2 - 0.6 - IDLER_WEB
    screw = cyl("y", c, 1.5, y0 - 20.0, y0 + 0.01).union(cyl("y", c, 2.75, y0, y0 + 3.0).cut(hexprism("y", c, 2.5, y0 + 1.5, y0 + 4)))
    return pair, screw.union(hexprism_up(c, 5.5, y_nut - 4.0, y_nut).cut(cyl("y", c, 1.4, y_nut - 5, y_nut + 1)))


def pulley_screw(p: P):
    """M3 x 6 set screw on the flat of the motor shaft, and its nut in the pulley."""
    ys = p.y_t + p.pulley_belt_from_outer - p.pulley_len + p.set_screw_up
    z0 = p.z_p + p.shaft_flat - 2.5
    s = cyl("z", (p.x_t, ys), 1.5, z0, z0 + 6.0).cut(hexprism("z", (p.x_t, ys), 1.5, z0 + 4.0, z0 + 7))
    nut = hexprism("z", (0, 0), 5.5, p.z_p + 4.1, p.z_p + 6.5).cut(cyl("z", (0, 0), 1.4, p.z_p, p.z_p + 10))
    return s.union(nut.rotate((0, 0, 0), (0, 0, 1), 90).translate((p.x_t, ys, 0)))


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
    shaft = cyl("y", (p.x_t, p.z_p), 2.5, y0, y0 + p.motor_shaft_len)
    return b.union(shaft.cut(box(p.x_t - 5, p.x_t + 5, y0 + p.motor_boss_h, y0 + 50, p.z_p + p.shaft_flat - 2.5, p.z_p + 5)))


def hem_bar(p: P):
    """A whole mask bar: strips, the short pieces behind their joints, core."""
    strips, splices = bar_strips(p)
    return together(strips + splices + bar_cores(p))


def bar_pieces(p: P):
    """The same bar by material, as (name, shape): strips, the short pieces behind the joints, core."""
    strips, splices = bar_strips(p)
    return [("hem_bar", together(strips))] + ([("bar_splice", together(splices))] if splices else []) + [("bar_core", together(bar_cores(p)))]


def roller_tube(p: P):
    """Rollease 2 in tube, with its 4 pairs of ribs inside (their size is a guess). In two pieces, drawn for a spring in this end."""
    x0, x1, r = p.x_tube_end, p.W - p.x_tube_end, p.tube_od / 2 - p.tube_wall
    t = cyl("x", (p.y_roller, p.z_roller), p.tube_od / 2, x0, x1).cut(cyl("x", (p.y_roller, p.z_roller), r, x0 - 1, x1 + 1))
    for y in (-4.0, 4.0):
        t = t.union(around_roller(p, box(x0, x1, y - 0.6, y + 0.6, r - 2.0, r + 0.8)))
    xj = x0 + tube_joint(p)
    return t.cut(box(xj - 0.15, xj + 0.15, -200, 200, -200, 200)) if xj > x0 else t


def around_roller(p: P, s):
    """Four copies of a shape, a quarter turn apart and between the axes, around the roller. Draw it above the x axis."""
    q = [s.val().rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90.0 * k + 45.0) for k in range(4)]
    return cq.Workplane(obj=cq.Compound.makeCompound(q)).translate((0, p.y_roller, p.z_roller))


def tube_rib_gaps(p: P, x0, x1):
    """What to cut from a part that slides into the tube: a gap for each pair of ribs."""
    r = p.tube_od / 2 - p.tube_wall
    return around_roller(p, box(x0, x1, -p.tube_rib_gap / 2, p.tube_rib_gap / 2, r - p.tube_rib_h, r + 2.0))


def fabric_roll(p: P):
    """Fabric on the roller at park plus the drop up to the bar (thin sheet)."""
    r = cyl("x", (p.y_roller, p.z_roller), p.roll_max_d / 2, -p.tube_past_image + 1,
            p.W + p.tube_past_image - 1)
    r = r.cut(cyl("x", (p.y_roller, p.z_roller), p.tube_od / 2 + 0.05, -p.tube_past_image,
                  p.W + p.tube_past_image))
    # at park the bar sits in front of the roll, so the drop is only a short tail under the bar
    return r


def belt(p: P):
    """Belt runs (pitch line) as thin strips, and the turns round the pulley and the idler, for the picture and the
    clearance check."""
    xt, yt = p.x_t, p.y_t
    r, y0, y1 = p.pitch_d / 2, yt - p.belt_w / 2, yt + p.belt_w / 2
    out = None
    for sx in (1, -1):
        x = xt + sx * r
        s = box(x - 0.6, x + 0.6, y0, y1, min(p.z_i, p.z_p), max(p.z_i, p.z_p))
        out = s if out is None else out.union(s)
    for z, far in ((p.z_p, 1), (p.z_i, -1)):
        ring = cyl("y", (xt, z), r + 0.6, y0, y1).cut(cyl("y", (xt, z), r - p.belt_pld, y0 - 1, y1 + 1))
        out = out.union(ring.intersect(box(xt - 20, xt + 20, y0 - 1, y1 + 1, *sorted((z, z + 20 * far)))))
    return out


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


# ---------------------------------------------------------------- printed box
# The box wraps the mechanism on three sides: back, outer edge and front. Back and outer edge are one
# printed section (it prints back down, no supports); the front is a separate lid, so the roller can come
# out. The sections screw to a ring of aluminum tube that carries the screen frame, the hinge and the struts.
# As with the units, everything is built for the bottom and the right side and turned for the top and left.
def csk(axis, c, a0, sign, d=4.4, head=8.4, t=None):
    """Clearance hole with a 90 deg countersink in the face at a0; sign = direction into the part."""
    t = t or 12.0
    h = (head - d) / 2
    v = {"x": (sign, 0, 0), "y": (0, sign, 0), "z": (0, 0, sign)}[axis]
    pnt = {"x": (a0, c[0], c[1]), "y": (c[0], a0, c[1]), "z": (c[0], c[1], a0)}[axis]
    cone = cq.Solid.makeCone(head / 2, d / 2, h, cq.Vector(*pnt), cq.Vector(*v))
    lo, hi = sorted((a0, a0 + sign * t))
    return cyl(axis, c, d / 2, lo, hi).union(cq.Workplane(obj=cone))


def shell_y(p: P):
    """Back face, inside of the back, front edge (= back of the lid)."""
    return p.y_shell - p.shell_t, p.y_shell, p.cover_back_y


# ---- bolted joints (joints = "bolted")
# joint bolts of the side sections (off the outer wall, off the back)
SIDE_BOLTS = ((7.5, 27.0), (7.5, 65.0), (30.0, 10.0), (64.0, 10.0))


def rail_bolts(p: P):
    """Joint bolts of the top and bottom sections, (y, z): in the two corners behind the roller. None in front of it, or
    the roller could not come out; there the lid, whose joints fall elsewhere, keeps the sections in line."""
    ys, yi, yf = shell_y(p)
    return ((yi + 7.0, p.z_out + p.shell_t + 7.0), (yi + 7.0, -7.0))


def rail_flange(p: P, x0):
    """End flange of a top or bottom section. The roller fills the box from the image edge to 3 mm off the outer wall, so
    the flange keeps to the back, around it."""
    ys, yi, yf = shell_y(p)
    zi, t = p.z_out + p.shell_t, p.joint_t
    f = box(x0, x0 + t, yi - 0.01, yi + 24.0, zi - 0.01, zi + 16.0).union(box(x0, x0 + t, yi - 0.01, yi + 15.0, zi, 0.5))
    f = f.cut(cyl("x", (p.y_roller, p.z_roller), p.roll_max_d / 2 + p.roll_clear, x0 - 1, x0 + t + 1))
    for c in rail_bolts(p):
        f = f.cut(cyl("x", c, 2.2, x0 - 1, x0 + t + 1))
    return f


def side_flange(p: P, z0):
    """End flange of a side section: stays outboard of the track and behind the carriage."""
    ys, yi, yf = shell_y(p)
    xi, t = p.x_out + p.shell_t, p.joint_t
    f = box(xi - 0.01, xi + 15.0, yi - 0.01, yf - p.lid_flange_d - 0.5, z0, z0 + t)
    f = f.union(box(xi, 0.5, yi - 0.01, yi + 20.0, z0, z0 + t))
    for dx, dy in SIDE_BOLTS:
        f = f.cut(cyl("z", (xi + dx, yi + dy), 2.2, z0 - 1, z0 + t + 1))
    return f.cut(cyl("z", (xi + 47.0, yi + 10.0), 6.0, z0 - 1, z0 + t + 1))               # wires


# ---- printed joints (joints = "printed")
def dovetail(size, axis, at, way, c, y0, y1, gap=0.0):
    """Dovetail key that runs front to back, from y0 to y1, on the end of a part. size: (width at the part, width at the far
    end, length). axis: "x" or "z", the direction it sticks out; at: the end of the part; way: +1 or -1; c: its middle on the
    other axis. With a gap it is the tool that cuts the slot."""
    root, tip, n = size
    k = (tip - root) / 2 / n
    r = root / 2 + gap * math.hypot(1, k)
    half = [(-0.5, r), (0.0, r), (n + gap, r + k * (n + gap))]
    outline = half + [(u, -w) for u, w in reversed(half)]
    pts = [(at + way * u, c + w) if axis == "x" else (c + w, at + way * u) for u, w in outline]
    return cq.Workplane("XZ").polyline(pts).close().extrude(y0 - y1).translate((0, y0, 0))


def box_key(p: P, axis, at, way, c, y1, slot=False):
    """Key between two box sections, from the back of the box to y1, or the slot for it."""
    ys, size = shell_y(p)[0], (p.key_root, p.key_tip, p.key_len)
    if slot:
        return dovetail(size, axis, at, way, c, ys - 1, y1 + 6.0, p.key_gap)                   # open at both ends
    return dovetail(size, axis, at, way, c, ys, y1).faces("<Y or >Y").edges().chamfer(0.5)


def rail_end(p: P, b, x, way, male):
    """Finish the end of a top or bottom section b at x (way: +1 at its high end): a block in each of the two corners behind
    the roller, with a key on it, or with the slot for one. Every section has its keys at one end and its slots at the other,
    the same way round the whole frame."""
    ys, yi, yf = shell_y(p)
    zi, t = p.z_out + p.shell_t, p.joint_t if male else p.key_len + p.key_gap + 3.0
    a, c = sorted((x, x - way * t))
    roll = cyl("x", (p.y_roller, p.z_roller), p.roll_max_d / 2 + p.roll_clear, a - 20, c + 20)
    f = box(a, c, yi - 0.01, yi + 24.0, zi - 0.01, zi + 16.0).union(box(a, c, yi - 0.01, yi + 15.0, -14.0, 0.5))
    b = b.union(f.union(box(a, c, yi - 0.01, yi + 4.0, zi, 0.0)).cut(roll))
    for z, y1 in ((zi + p.snap_rib_h + 5.65, yi + 19.0), (-7.0, yi + 15.0)):               # the outer key slides past the rib for the lids
        b = b.union(box_key(p, "x", x, way, z, y1).cut(roll)) if male else b.cut(box_key(p, "x", x, -way, z, y1, True))
    return b


def side_end(p: P, b, z, way, male):
    """The same for a side section. Between the two blocks only 4 mm stands up from the back: the cables run over it."""
    ys, yi, yf = shell_y(p)
    xi, t = p.x_out + p.shell_t, p.joint_t if male else p.key_len + p.key_gap + 3.0
    a, c = sorted((z, z - way * t))
    top = yf - p.snap_flange_d - 9.0                        # stays behind the lid's spring fingers
    f = box(xi - 0.01, xi + 14.0, yi - 0.01, top, a, c).union(box(-14.0, 0.5, yi - 0.01, yi + 18.0, a, c))
    b = b.union(f.union(box(xi, 0.5, yi - 0.01, yi + 4.0, a, c)))
    for x, y1 in ((xi + p.snap_rib_h + 5.65, top - 2.0), (-7.0, yi + 18.0)):
        b = b.union(box_key(p, "z", z, way, x, y1)) if male else b.cut(box_key(p, "z", z, -way, x, y1, True))
    return b


def snap_outlines(p: P):
    """The lid's click joint, cut across the outer wall. Points are (depth behind the lid, height above the inside of the
    wall). "front" is cut from the wall and "rib" added to it; "lip", "flange" and "clip" are on the lid. As the lid goes on,
    its lip meets the wall's bevel and the end of its flange drops behind the rib. Both faces are at 45 deg, so the flange is
    drawn tight against the wall, and the lid can't tip. The clips hook under the back of the rib."""
    t, f, d = p.shell_t, p.snap_fit, p.snap_flange_d
    edge, hr, ft = t - p.snap_bevel, p.snap_rib_h, p.lid_flange_t
    r0 = d + 2 * f                                          # front face of the rib where it meets the wall; it leans forward
    r1 = r0 + p.snap_rib_t                                  # and its back face
    h1, hb = hr + 0.1, hr - p.clip_bite                     # clip: outer face, tip of the barb
    c1, cb = r1 - h1 + f - p.clip_pull, r1 - hb + f - p.clip_pull
    end, h2 = cb + 0.5 + 1.7 * (h1 + 0.2 - hb), h1 + p.clip_t
    return {
        "front": [(-1.0, 0.5), (p.snap_seat, 0.5), (p.snap_seat, f - edge - p.snap_seat), (f + p.snap_bevel + 1.0, -t - 1.0), (-1.0, -t - 1.0)],
        "rib": [(r0, -0.01), (r0, 0.0), (r0 - hr, hr), (r1 - hr, hr), (r1, 0.0), (r1, -0.01)],
        "lip": [(-0.01, -t), (p.snap_bevel - 0.3, -t), (p.snap_bevel - 0.3, 0.3 - t), (0.0, -edge), (-0.01, -edge)],
        "flange": [(-0.01, f), (d - 0.4, f), (d - 0.4, f + 0.4), (d - ft, f + ft), (-0.01, f + ft)],
        "clip": [(-0.01, h1 - 1.0), (1.0, h1), (c1, h1), (cb, hb), (cb + 0.5, hb), (end, h1 + 0.2), (end, h2), (1.0, h2), (-0.01, h2 + 1.0)]}


def along_wall(p: P, axis, outline, a0, a1):
    """An outline of (depth behind the lid, height above the inside of the wall) as a bar along the bottom wall (axis "x")
    or the right-hand wall (axis "z"), from a0 to a1."""
    yf = p.cover_back_y
    if axis == "x":
        zi = p.z_out + p.shell_t
        return cq.Workplane("YZ").polyline([(yf - d, zi + h) for d, h in outline]).close().extrude(a1 - a0).translate((a0, 0, 0))
    xi = p.x_out + p.shell_t
    return cq.Workplane("XY").polyline([(xi + h, yf - d) for d, h in outline]).close().extrude(a1 - a0).translate((0, 0, a0))


def snap_wall(p: P, b, axis, a0, a1, more=(1.0, 1.0)):
    """Bevel the front edge of an outer wall and put the rib for the lids inside it. more: how far the cut runs past each end."""
    o = snap_outlines(p)
    return b.cut(along_wall(p, axis, o["front"], a0 - more[0], a1 + more[1])).union(along_wall(p, axis, o["rib"], a0, a1))


# ---- holes, for both kinds
def rail_holes(p: P, i, hinge=False):
    """Holes behind the tube in top or bottom section i: (screws into the tube, screen frame screw)."""
    x0, x1 = rail_x(p, i)
    if i == 0:                                              # corner: starts at the end of the tube
        fix, scr = p.corner_holes(x1)
    else:                                                   # with printed joints, its keys hold the ends
        fix, scr = ((x0 + x1) / 2,) if p.keyed and not hinge else (x0 + 30.0, x1 - 30.0), x0 + 0.3 * (x1 - x0)
    return fix, scr if p.frame_screws else None


def side_holes(p: P, j, kind="plain"):
    z0, z1 = side_z(p, j)
    scr = (z0 + z1) / 2 if p.frame_screws else None
    if p.keyed and kind not in ("motor", "motor2"):
        return (z0 + 0.3 * (z1 - z0),), scr
    return (z0 + 30.0, z1 - 30.0), scr


def lid_holes(a0, a1):
    """Lid screws along one section, through the outer wall."""
    return tuple(a0 + f * (a1 - a0) for f in (0.25, 0.75))


def rail_lid_screws(p: P, i):
    """x of the screws that hold the lids to top or bottom section i. Lids that click on have one near each end of a strip,
    so nobody pulls it off by accident."""
    if p.keyed:
        x0, x1 = lid_rail_x(p)[0]
        return (x0 + (x1 - x0) / p.clips_rail,) if i == 0 else ()                              # midway between two clips
    return tuple(x for x in lid_holes(*rail_x(p, i)) if x > 5.0)


def side_lid_screws(p: P, j):
    """The same for side section j. The corner section has one more, in both versions."""
    return () if p.keyed else lid_holes(*side_z(p, j))


def wire_zs(p: P):
    """Where the cables cross the side tubes to the space behind the screen: 12 mm holes in the second box section past the
    motors, between its screws and clear of the tube's joint, so the top ones stay clear of the gas struts too."""
    z = side_z(p, p.motor_seg)[1] + 0.68 * p.seg_side
    return z + p.grow_h, p.H - z                            # after an upgrade both sit in the upper piece of the tube, already drilled


def rail_body(p: P, i, windows=True):
    ys, yi, yf = shell_y(p)
    x0, x1 = rail_x(p, i)
    zo, zi, zt = p.z_out, p.z_out + p.shell_t, p.rib_inset + p.ring_w / 2
    b = box(x0, x1, ys, yi, zo, p.ring_in).union(box(x0, x1, ys, yf, zo, zi))
    b = b.union(box(max(x0, 0.0), x1, yi - 0.01, yi + 8.0, 0.0, p.rib_inset - 0.2))        # ridge that hooks the tube
    if windows:                                                                             # hidden behind the roller: save filament
        w0, w1 = max(x0, 0.0) + 22.0, x1 - 22.0
        n = 2 if w1 - w0 > 160 else 1
        w = (w1 - w0 - (n - 1) * 18.0) / n
        for k in range(n):
            a = w0 + k * (w + 18.0)
            b = b.cut(box(a, a + w, ys - 1, yi + 0.5, zi + 16.0, -14.0).edges("|Y").fillet(8.0))
    fix, scr = rail_holes(p, i, hinge=not windows)
    for x in fix:
        b = b.cut(csk("y", (x, zt), ys, 1))
    if scr is not None:
        b = b.cut(cyl("y", (scr, zt), 5.0, ys - 1, yi + 1))                                 # its head sits on the tube
    for x in rail_lid_screws(p, i):                                                         # lid screws, from outside
        b = b.cut(csk("z", (x, yf - p.lid_flange_d / 2), zo, 1, 3.4, 6.4, 5.0))
    return b


def rail_x(p: P, i):
    x = p.x_out + sum(p.rail_secs[:i])
    return x, x + p.rail_secs[i]


def shell_rail(p: P, i=1, hinge=False):
    """Plain top or bottom section. With hinge, its middle is slotted for a steel hinge arm."""
    x0, x1 = rail_x(p, i)
    b = rail_body(p, i, windows=not hinge)
    if p.keyed:
        b = snap_wall(p, rail_end(p, rail_end(p, b, x0, -1, False), x1, 1, True), "x", x0, x1)
    else:
        b = b.union(rail_flange(p, x0)).union(rail_flange(p, x1 - p.joint_t))
    if hinge:
        ys, yi, yf = shell_y(p)
        xm, w = (x0 + x1) / 2, p.hinge_arm_w / 2 + 0.5
        b = b.cut(box(xm - w, xm + w, ys - 1, yi, p.z_out - 1, p.ring_in + 1))
        b = b.cut(cq.Workplane("YZ").polyline([(yi - 0.5, p.z_out - 0.1), (yi + 3.5, p.z_out - 0.1), (yi - 0.5, p.z_out + 3.9)]).close()
                  .extrude(2 * w).translate((xm - w, 0, 0)))                                # room for the bend in the arm
        # M4 through the leaf, the arm and the box, into nuts trapped in a boss: the roller sits right in front of them
        zi, yb = p.z_out + p.shell_t, hinge_bolt_y(p)
        b = b.union(box(xm - w - 3, xm + w + 3, yi - 0.01, yb + 6.0, zi - 0.01, zi + 1.6 + M4_TRAP)
                    .cut(box(xm - w - 4, xm + w + 4, yi - 1, yi + 0.6, zi - 1, zi + 9)))                                                        # 0.6 mm off the arm
        for dx in (-10.0, 10.0):
            b = b.cut(cyl("z", (xm + dx, yb), 2.2, p.z_out - 1, zi + 8))
            b = b.cut(hexprism("z", (xm + dx, yb), M4_NUT, zi + 1.6, zi + 9))
    return b


def shell_corner(p: P, swap=False):
    """Bottom-right corner section: a tray that holds the corner block in the right place. With printed joints the left hand
    one is not quite its mirror image: swap trades keys for slots before it is mirrored, so they go one way round the frame."""
    ys, yi, yf = shell_y(p)
    x0, x1 = rail_x(p, 0)
    zo, zi, xi = p.z_out, p.z_out + p.shell_t, p.x_out + p.shell_t
    b = rail_body(p, 0)
    b = b.union(box(x0, xi, ys, yf, zo, p.ring_in))                                         # side wall
    b = b.union(box(0.0, p.rib_inset - 0.2, yi - 0.01, yi + 8.0, 0.0, p.ring_in))
    if p.keyed:
        b = side_end(p, rail_end(p, b, x1, 1, not swap), p.ring_in, 1, swap)
    else:
        b = b.union(rail_flange(p, x1 - p.joint_t)).union(side_flange(p, p.ring_in - p.joint_t))
    # the side lid's flange runs to the end: notch the bottom wall for it (the lid covers the notch)
    b = b.cut(box(xi, xi + p.lid_flange_d + 0.5, yf - (p.snap_flange_d if p.keyed else p.lid_flange_d) - 0.5, yf + 1, zo - 1, zi + 0.01))
    if p.keyed:                                             # the side lid covers the bottom wall up to where the bottom lids start
        x = lid_rail_x(p)[0][0]
        b = b.cut(box(x0 - 1, x, yf - p.snap_seat, yf + 1, zo - 1, p.ring_in + 1))
        b = snap_wall(p, snap_wall(p, b, "x", x + 0.5, x1, (1.0, 1.0)), "z", zi, p.ring_in, (p.shell_t + 1.0, 1.0))
    if p.module_pad > 0:
        b = b.union(box(p.x_corner_out, corner_x_in(p), yi - 0.01, p.y_wall, p.z_unit_bottom, p.z_roller + 14.0))
    for (x, z) in wall_screws(p):
        b = b.cut(csk("y", (x, z), ys, 1))
    b = b.cut(csk("x", (yf - p.lid_flange_d / 2, -20.0), x0, 1, 3.4, 6.4, 5.0))
    return b


def side_z(p: P, j):
    z = p.ring_in + sum(p.side_secs[:j])
    return z, z + p.side_secs[j]


def shell_side(p: P, j=0, kind="plain", swap=False):
    """Side section. kind: "plain", "post" (with a rest for the lid's free edge, only where the bar never
    goes) or "motor" (holes that place the motor block, a window behind the motor and T-nut access). swap: see shell_corner."""
    ys, yi, yf = shell_y(p)
    z0, z1 = side_z(p, j)
    xo, xi, xt = p.x_out, p.x_out + p.shell_t, p.rib_inset + p.ring_w / 2
    fix, scr = side_holes(p, j, kind)
    b = box(xo, p.ring_in, ys, yi, z0, z1).union(box(xo, xi, ys, yf, z0, z1))
    b = b.union(box(0.0, p.rib_inset - 0.2, yi - 0.01, yi + 8.0, z0, z1))
    if p.keyed:
        b = snap_wall(p, side_end(p, side_end(p, b, z0, -1, not swap), z1, 1, swap), "z", z0, z1)
    else:
        b = b.union(side_flange(p, z0)).union(side_flange(p, z1 - p.joint_t))
    zm = (z0 + z1) / 2
    if kind == "motor":
        m = p.motor_w / 2 + 0.5
        if p.module_pad > 0:
            zw0 = p.z_te - 44.0
            b = b.union(box(p.x_t - m - 4.0, p.x_t + m + 16.1, yi - 0.01, p.y_wall, zw0 - 6, p.z_p + m + 10))
        b = b.cut(box(p.x_t - m, p.x_t + m, ys - 1, yi + 5, p.z_p - m, p.z_p + m))
        for z in tnut_zs(p):
            b = b.cut(cyl("y", (p.x_t, z), 5.0, ys - 1, yi + 5))
        for (x, z) in motor_screws(p):
            b = b.cut(csk("y", (x, z), ys, 1))
    # no weight-saving windows here: from the side seats you can look past the lid's edge at this wall
    if kind in ("post", "motor"):
        zp = zm if kind == "post" else p.motor_post(z1)
        b = b.union(box(*p.rest_x, yi - 0.01, yf - 2.5, zp - 5.0, zp + 5.0))
    for z in fix:
        b = b.cut(csk("y", (xt, z), ys, 1))
    if scr is not None:
        b = b.cut(cyl("y", (xt, scr), 5.0, ys - 1, yi + 1))
    for z in side_lid_screws(p, j):
        b = b.cut(csk("x", (yf - p.lid_flange_d / 2, z), xo, 1, 3.4, 6.4, 5.0))
    return b


def side_kind(p: P, j):
    """Kind of side section j, counted from the bottom; "motor2" is the top unit's (turned) motor section."""
    n, m = p.n_side, p.motor_seg
    if j == m:
        return "motor"
    if j == n - 1 - m:
        return "motor2"
    return "post" if m < j < n - 1 - m else "plain"


# ---- front lids: printed face down, joined end to end into one strip, then wrapped in velvet
def lid_row(p: P, a0, a1, grow, half):
    """Ends of the lid pieces from a0 to a1, with the inserts of an upgrade near the middle (half: how to round it)."""
    n = math.ceil((a1 - a0 - grow) / p.lid_max)
    one, k = [(a1 - a0 - grow) / n], half(n / 2)
    ends = [a0]
    for c in one * k + p.inserts(grow, p.lid_ins_max) + one * (n - k):
        ends.append(ends[-1] + c)
    return list(zip(ends, ends[1:]))


def lid_rail_x(p: P):
    return lid_row(p, p.velvet_gap - p.trim_inner, p.W + p.trim_inner - p.velvet_gap, p.grow_w, math.ceil)


def lid_side_z(p: P):
    return lid_row(p, p.z_out, p.H - p.z_out, p.grow_h, math.floor)


def lid_clips(p: P, axis, a0, a1):
    """Middles of the spring fingers on a lid from a0 to a1: evenly along a top or bottom strip; on a side lid they keep clear
    of the screw at the end of the strip."""
    n = p.clips_rail if axis == "x" else p.clips_side
    return [a0 + (a1 - a0) * ((k + 0.5) / n if axis == "x" else (k + 1) / (n + 1)) for k in range(n)]


def bent_clips(p: P, axis, a0, a1):
    """Just the spring fingers of a lid, bent far enough in to pass the rib (for the checks)."""
    o, up = snap_outlines(p)["clip"], p.clip_bite + 0.2
    return [along_wall(p, axis, [(d, h + up) for d, h in o], c - p.clip_w / 2, c + p.clip_w / 2) for c in lid_clips(p, axis, a0, a1)]


def snap_lid(p: P, plate, axis, a0, a1, strip, high, clips=True):
    """Finish a lid that clicks on: lip, flange and spring fingers along the outer edge of its plate, and a gusset at each end,
    high above the inside of the wall. The next lid of the strip hangs on a key at the high end; its other end has the slot.
    The key starts at 45 deg behind the plate, so it prints without support and doesn't show from the front."""
    o, yf, dg = snap_outlines(p), p.cover_back_y, p.lid_flange_d
    b = plate.union(along_wall(p, axis, o["lip"], a0, a1))
    at = lid_clips(p, axis, a0, a1)
    ends = [a0] + [c + s * (p.clip_w / 2 + 1.0) for c in at for s in (-1, 1)] + [a1]
    for u0, u1 in zip(ends[::2], ends[1::2]):
        b = b.union(along_wall(p, axis, o["flange"], u0, u1))
    if clips:
        for c in at:
            b = b.union(along_wall(p, axis, o["clip"], c - p.clip_w / 2, c + p.clip_w / 2))
    size, first, last = (p.lid_key_root, p.lid_key_tip, p.lid_key_len), a0 < strip[0][0] + 1.0, a1 > strip[-1][1] - 1.0
    low, f = 3.0 if first else p.lid_key_len + p.key_gap + 2.4, p.snap_fit
    gusset = [(-0.01, f), (dg, f), (dg, high - 3.0), (dg - 3.0, high), (-0.01, high)]
    b = b.union(along_wall(p, axis, gusset, a0, a0 + low)).union(along_wall(p, axis, gusset, a1 - 3.0, a1))
    c = (p.z_out if axis == "x" else p.x_out) + p.shell_t + (f + high) / 2
    if not first:
        b = b.cut(dovetail(size, axis, a0, 1, c, yf - p.snap_flange_d - 1, yf, p.key_gap))              # the key comes in from behind
    if not last:
        n = p.lid_key_len + 1.0
        slope = [(a1, yf), (a1 + n, yf - n), (a1 + n, yf + 1), (a1, yf + 1)]
        cut = (cq.Workplane("XY").polyline(slope).close().extrude(200).translate((0, 0, -100)) if axis == "x" else
               cq.Workplane("YZ").polyline([(y, u) for u, y in slope]).close().extrude(200).translate((-100, 0, 0)))
        b = b.union(dovetail(size, axis, a1, 1, c, yf - dg, yf).cut(cut))
    return b


def lid_rail(p: P, x0, x1, clips=True):
    """Bottom (or top) lid piece: plate, a flange that tucks inside the outer wall, and a gusset at each
    end that stiffens the plate and joins it to the next piece. clips: for the checks, leave out what is meant to bend."""
    yf, t = p.cover_back_y, p.cover_t
    zi, zg = p.z_out + p.shell_t + 0.2, p.z_bar_c - p.bar_h / 2 - 4.5                      # the gusset stays under the parked bar, sagging or not
    d = p.lid_flange_d
    b = box(x0, x1, yf, yf + t, p.z_out, -p.cover_edge_gap)
    if p.keyed:
        return snap_lid(p, b, "x", x0, x1, lid_rail_x(p), zg - p.z_out - p.shell_t, clips)
    b = b.union(box(x0, x1, yf - d, yf + 0.01, zi, zi + p.lid_flange_t))
    for x in (x0, x1 - 3.0):
        g = (cq.Workplane("YZ").polyline([(yf + 0.01, zi), (yf - d, zi), (yf - d, zg - 3.0), (yf - d + 3.0, zg), (yf + 0.01, zg)])
             .close().extrude(3.0).translate((x, 0, 0)))
        for z in lid_rail_bolts(p):
            g = g.cut(cyl("x", (yf - 6.0, z), 1.7, x - 1, x + 4))
        b = b.union(g)
    return b


def lid_rail_bolts(p: P):
    return (p.z_out + p.shell_t + p.lid_flange_t + 4.3,)


def lid_side(p: P, z0, z1, clips=True):
    """Side lid piece. Its gussets are short: the track runs right behind them."""
    yf, t = p.cover_back_y, p.cover_t
    xi = p.x_out + p.shell_t + 0.2
    d = p.lid_flange_d
    b = box(p.x_out, -p.trim_inner, yf, yf + t, z0, z1)
    if p.keyed:
        return snap_lid(p, b, "z", z0, z1, lid_side_z(p), 12.0, clips)
    b = b.union(box(xi, xi + p.lid_flange_t, yf - d, yf + 0.01, z0, z1))
    for z in (z0, z1 - 3.0):
        g = box(xi, xi + 11.8, yf - d, yf + 0.01, z, z + 3.0)
        b = b.union(g.cut(cyl("z", (xi + 8.1, yf - 6.0), 1.7, z - 1, z + 4)))
    return b


# ---- aluminum tube ring and steel hinge arms
def ring_parts(p: P):
    """The four tubes, as (name, solid): top and bottom run through, the sides fit between them. Each is cut from 36 in
    sticks and joined with tube_plug."""
    i, w, t = p.rib_inset, p.ring_w, p.ring_wall
    y0, y1 = p.y_shell, -p.frame_depth
    L, H = p.W - 2 * i, p.H - 2 * i
    rail = box(0, L, y0, y1, 0, w).cut(box(-1, L + 1, y0 + t, y1 - t, t, w - t))
    side = box(0, w, y0, y1, 0, H - 2 * w).cut(box(t, w - t, y0 + t, y1 - t, -1, H))
    for z in wire_zs(p):
        side = side.cut(cyl("x", ((y0 + y1) / 2, z - i - w), 6.0, -1, w + 1))
    at_x, at_z = ring_joints(p)
    for x in at_x:
        rail = rail.cut(box(x - i - 0.15, x - i + 0.15, y0 - 1, y1 + 1, -1, w + 1))
    top = rail.mirror("YZ", (L / 2, 0, 0))
    for z in at_z:
        side = side.cut(box(-1, w + 1, y0 - 1, y1 + 1, z - i - w - 0.15, z - i - w + 0.15))
    return [("tube_bottom", rail.translate((i, 0, i))), ("tube_top", top.translate((i, 0, p.H - i - w))),
            ("tube_right", side.translate((i, 0, i + w))), ("tube_left", side.translate((p.W - i - w, 0, i + w)))]


def tube_plug(p: P):
    """Joins two pieces of the ring's tube: half its length slides in each side, glued, with four screws through the ring's
    inner face that hold it while the glue sets. The shallow grooves keep glue on it on the way in, the middle one shows when
    it is half in. Prints lying flat, x along the tube."""
    g = p.ring_wall + p.tube_plug_fit
    x, y, z = p.tube_plug_len / 2, (-p.frame_depth - p.y_shell) / 2 - g, p.ring_w / 2 - g
    b = box(-x, x, -y, y, -z, z).edges("|X").chamfer(1.0).faces("<X or >X").edges().chamfer(1.0)
    core = box(-x - 1, x + 1, -y + 0.5, y - 0.5, -z + 0.5, z - 0.5)
    for k in range(-3, 4):
        b = b.cut(box(20.0 * k - 1.0, 20.0 * k + 1.0, -y - 1, y + 1, -z - 1, z + 1).cut(core))
    return b


def tube_plugs(p: P):
    """The plugs in their places, as (name, solid)."""
    at_x, at_z = ring_joints(p)
    b, y, m = tube_plug(p), (p.y_shell - p.frame_depth) / 2, p.rib_inset + p.ring_w / 2
    up = b.rotate((0, 0, 0), (0, 1, 0), 90)
    out = [(f"tube_plug_{n}_{k}", b.translate((x, y, z))) for k, a in enumerate(at_x) for n, x, z in (("bottom", a, m), ("top", p.W - a, p.H - m))]
    return out + [(f"tube_plug_{n}_{k}", up.translate((x, y, z))) for k, z in enumerate(at_z) for n, x in (("right", m), ("left", p.W - m))]


def ring_braces(p: P):
    """4 in steel corner braces in the inside corners of the ring, drawn at the bottom right."""
    r, y = p.ring_in, (p.y_shell - p.frame_depth) / 2
    return box(r, r + 102, y - 12.7, y + 12.7, r, r + 3).union(box(r, r + 3, y - 12.7, y + 12.7, r, r + 102))


def hinge_bolt_y(p: P):
    return p.y_pivot - p.knuckle_r - 8.0


def hinge_arm(p: P, i):
    """1/8 x 1-1/2 in steel bar with one bend, drawn on the bottom unit (build.py turns it to the top): the
    long leg lies flush in the back of the box and screws to the tube, the short one sits on the box under
    the hinge leaf."""
    x0, x1 = rail_x(p, i)
    xm, w, t = (x0 + x1) / 2, p.hinge_arm_w / 2, p.hinge_arm_t
    y1 = p.y_shell
    a = box(xm - w, xm + w, y1 - t, y1, p.z_out - t, p.ring_in)
    a = a.union(box(xm - w, xm + w, y1 - t, p.y_pivot - p.knuckle_r, p.z_out - t, p.z_out))
    for dx in (-10.0, 10.0):
        a = a.cut(cyl("z", (xm + dx, hinge_bolt_y(p)), 2.2, p.z_out - t - 1, p.z_out + 1))
        for dz in (-6.0, 6.0):
            a = a.cut(csk("y", (xm + dx, p.rib_inset + p.ring_w / 2 + dz), y1 - t, 1, 5.0, 9.4))
    return a


# ---------------------------------------------------------------- hinge
def hinge_leaves(p: P, moving: bool):
    """Two 1-1/2 x 30 in steel piano hinges, one leaf on the hinge arms and one under the wall ledger, knuckle in front."""
    y0, y1 = p.y_real_wall + 0.5, p.y_real_wall + p.ledger_t
    out = None
    for x0, x1 in p.hinge_spans:
        if moving:
            b = box(x0, x1, y0, y1, p.z_pivot, p.z_pivot + 1.2)
        else:
            b = box(x0, x1, y0, y1, p.z_pivot + p.hinge_gap - 1.2, p.z_pivot + p.hinge_gap)
            b = b.union(cyl("x", (p.y_pivot, p.z_hinge), p.knuckle_r, x0, x1))
        out = b if out is None else out.union(b)
    return out


def ledger(p: P):
    """Wall ledger above the box (1x4 on the wall)."""
    return box(p.x_out, p.W - p.x_out, p.y_real_wall, p.y_real_wall + p.ledger_t, p.z_pivot + p.hinge_gap, p.z_pivot + p.hinge_gap + p.ledger_w)


# ---------------------------------------------------------------- screws, axles and tool paths (checks only)
def fastener_checks(p: P):
    """Heads, nuts, shanks and straight tool paths that have to be clear, as
    (what, solid, [names of parts it must not touch]). build.py intersects each with those parts."""
    xt, yt = p.x_t, p.y_t
    out = []
    m = p.motor_w / 2
    y_mw = (p.y_motor_face, p.y_motor_face + p.motor_wall_t)
    h = p.motor_hole_pitch / 2
    for dx in (-h, h):
        for dz in (-h, h):
            c = (xt + dx, p.z_p + dz)
            out.append((f"motor screw M3 x 8 head ({dx:+.1f}, {dz:+.1f})", cyl("y", c, 2.75, y_mw[1] + 0.01, y_mw[1] + 3), ["motor_block", "extrusion_2020x400"]))
            out.append((f"  hex key path ({dx:+.1f}, {dz:+.1f})", cyl("y", c, 1.6, y_mw[1] + 3, y_mw[1] + 70), ["motor_block", "extrusion_2020x400", "pulley_20T"]))
    out.append(("motor body in from behind", box(xt - m, xt + m, p.y_wall - 50, y_mw[0] - 0.01, p.z_p - m, p.z_p + m), ["motor_block"]))
    for z in tnut_zs(p):
        out.append((f"T-nut screw M5 x 12 head, z {z:.0f}", cyl("y", (xt, z), 4.25, y_mw[0] - 5, y_mw[0] - 0.01), ["motor_block", "motor_17HS16"]))
        out.append(("  driver path from behind", cyl("y", (xt, z), 3.5, p.y_wall - 60, y_mw[0] - 5), ["motor_block"]))
        out.append(("  its T-nut", box(xt - 4.8, xt + 4.8, yt - p.ext / 2 + 2.0, yt - p.ext / 2 + 3.2, z - 5.0, z + 5.0), ["motor_block"]))
    # bar shoe to carriage
    zs = p.shoe_screw_z
    for sy in (1, -1):
        c = (yt + sy * p.shoe_screw_dy, zs)
        out.append((f"bar shoe screw M3 x 12 shank, y {c[0]:.0f}", cyl("x", c, 1.5, p.x_plate_in + 0.2, p.x_bar_end), ["carriage", "bar_shoe"]))
        out.append(("  head", cyl("x", c, 2.75, p.x_bar_end + 0.01, p.x_bar_end + 3), ["bar_shoe", "hem_bar", "side_trim", "roller_plug", "shell_side_motor", "motor_block", "*travel"]))
        out.append(("  hex key path past the bar", cyl("x", c, 1.6, p.x_bar_end + 3, p.x_bar_end + 80), ["bar_shoe", "hem_bar", "frame", "screen", "fabric"]))
        out.append(("  nut", hexprism("x", c, 5.5, p.x_plate_in + 0.55, p.x_plate_in + 2.95), ["carriage", "extrusion_2020x400"]))
    # idler axle M3 x 20, on the bench from the front
    y_seat, y_nut = yt + p.brg_w, yt - p.idler_w / 2 - 0.6 - IDLER_WEB
    c = (xt, p.z_i)
    out.append(("idler axle M3 x 20 shank", cyl("y", c, 1.5, y_seat - 20, y_seat), ["corner_block", "idler_20T"]))
    out.append(("  head on the bearing", cyl("y", c, 2.75, y_seat + 0.01, y_seat + 3), ["corner_block", "idler_20T"]))
    out.append(("  hex key from the front", cyl("y", c, 1.5, y_seat + 3, y_seat + 60), ["corner_block"]))
    out.append(("  lock nut in its trap", hexprism_up(c, 5.5, y_nut - 4.1, y_nut - 0.1), ["corner_block"]))
    out.append(("  lock nut slides in from the end", box(xt - 2.75, xt + 2.75, y_nut - 4.1, y_nut - 0.1, p.z_unit_bottom - 20, p.z_i), ["corner_block"]))
    y_in = yt - p.idler_w / 2 + 0.85                        # held forward, past the boss
    out.append(("idler in from the side", box(xt - 60, xt, y_in, y_in + p.idler_w, p.z_i - p.flange_od / 2, p.z_i + p.flange_od / 2), ["corner_block"]))
    # pulley on the motor shaft: goes on before or after the motor, set screw turned with the pulley in place
    ys = yt + p.pulley_belt_from_outer - p.pulley_len + p.set_screw_up
    out.append(("pulley set screw M3 x 6 on its way in", cyl("z", (xt, ys), 1.5, p.z_p + p.shaft_flat - 2.5, p.z_p + 20), ["pulley_20T", "motor_block", "motor_17HS16", "shell_side_motor"]))
    out.append(("  1.5 mm hex key", cyl("z", (xt, ys), 0.9, p.z_p + 20, p.z_p + 75), ["motor_block", "shell_side_motor", "side_trim"]))
    out.append(("  its nut slides in from the motor end", box(xt - 2.75, xt + 2.75, ys - 40, ys + 2.75, p.z_p + 4.1, p.z_p + 6.5), ["pulley_20T"]))
    out.append(("pulley on the shaft from the front", cyl("y", (xt, p.z_p), p.hub_od / 2, p.y_motor_face + p.motor_boss_h + 0.1, yt + 60), ["motor_block", "extrusion_2020x400"]))
    # the whole roller goes in and out through the front, lids off and bar lifted: straight back at its own height
    x_in, yr, zr, n = p.x_cheek_in, p.y_roller, p.z_roller, p.nut_af / 2
    still = ["corner_block", "extrusion_2020x400", "belt", "frame", "tube_ring", "ring_brace", "shell_corner", "shell_rail"]
    out.append(("roller in from the front, 1 mm to spare", box(p.x_tube_end - p.flange_t - 0.5, 240, yr, 160, zr - p.roll_max_d / 2 - 1, zr + p.roll_max_d / 2 + 1), still))
    out.append(("  its axle nuts", box(x_in - p.nut_slot + 0.4, p.x_tube_end, yr, 160, zr - n, zr + n), still))
    xs, ys = axle_screw(p)
    z_lip, zn = zr + n + 0.15 + 7.4, zr - n - 0.15 - 3.5
    near = still + ["roller_plug", "roller_axle", "fabric", "carriage"]
    out.append(("axle screw M4 x 30 shank", cyl("z", (xs, ys), 2.0, z_lip - 30, z_lip), near))
    out.append(("  head", cyl("z", (xs, ys), 3.5, z_lip + 0.01, z_lip + 4), near))
    out.append(("  hex key from above", cyl("z", (xs, ys), 1.8, z_lip + 4, z_lip + 70), near))
    out.append(("  nut, slides in from the roller side", box(xs, x_in + 12, ys - 3.5, ys + 3.5, zn - 3.3, zn - 0.05)
                .union(hexprism("z", (xs, ys), 7.0, zn - 3.3, zn - 0.05)), ["corner_block"]))
    # front shoe screws: flat heads, flush. The tip has to stay off the track's core, or the shoe can't be pulled tight
    for dz in (-p.shoe_pitch / 2, p.shoe_pitch / 2):
        out.append((f"front shoe screw M3 x 8, z {dz:+.0f}", cyl("y", (xt, p.z_c0 + dz), 1.5, p.carriage_front - FRONT_SHOE_SCREW, p.carriage_front),
                    ["extrusion_2020x400", "corner_block", "motor_block", "side_trim", "*travel"]))
    # back shoe screws with their springs (travel with the carriage)
    y0 = yt - p.ext / 2 - p.arm_gap_back - p.arm_t_back + p.shoe_spring_seat - p.shoe_spring_set
    for dz in (-p.shoe_pitch / 2, p.shoe_pitch / 2):
        out.append((f"back shoe spring and screw, z {dz:+.0f}", cyl("y", (xt, p.z_c0 + dz), 2.75, y0 - 3, y0 + p.shoe_spring_set - 0.01), ["carriage", "corner_block", "motor_block", "frame", "roller_plug", "roller_axle", "*travel"]))
    return out + box_fasteners(p)


def box_fasteners(p: P):
    """Bolts that hold the printed box together and the blocks to it. Printed joints leave only the screws at the ends of the
    lid strips."""
    out = []
    ys, yi, yf = shell_y(p)
    yw = p.y_wall
    near = ["corner_block", "motor_block", "extrusion_2020x400", "motor_17HS16", "belt", "fabric", "roller_plug", "roller_axle", "tube_ring", "ring_brace", "frame", "shell_corner", "shell_rail", "shell_side", "shell_side_motor", "box_front", "side_trim"]
    for (x, z) in wall_screws(p):
        out.append((f"corner block nut M4 ({x:.0f}, {z:.0f})", hexprism("y", (x, z), 7.0, yw + 5 - M4_TRAP + 0.05, yw + 5 - 0.15), ["corner_block"]))
        out.append(("  M4 x 10 end", cyl("y", (x, z), 2.0, ys, ys + 10.0), near + ["wall"]))
    for (x, z) in motor_screws(p):
        out.append((f"motor block nut and driver ({x:.0f}, {z:.0f})", cyl("y", (x, z), 5.0, yw + 5.01, yw + 90), ["motor_block", "extrusion_2020x400", "carriage", "motor_17HS16", "shell_side_motor"]))
        out.append(("  M4 x 16", cyl("y", (x, z), 2.0, ys, ys + 16.0), near))
    # joint bolts M4 x 16: head one side, nut the other, 60 mm of hex key
    xj = rail_x(p, 0)[1]
    for c in () if p.keyed else rail_bolts(p):
        out.append((f"bottom joint bolt, z {c[1]:.0f}", cyl("x", c, 3.6, xj - p.joint_t - 4.2, xj - p.joint_t - 0.01), near + ["hem_bar"]))
        out.append(("  nut and washer", cyl("x", c, 4.5, xj + p.joint_t + 0.01, xj + p.joint_t + 8), near + ["hem_bar"]))
        out.append(("  hex key", cyl("x", c, 1.8, xj - p.joint_t - 24, xj - p.joint_t - 4.2), near + ["hem_bar"]))
    for zj in () if p.keyed else (side_z(p, 0)[0], side_z(p, 0)[1]):
        for dx, dy in SIDE_BOLTS:
            c = (p.x_out + p.shell_t + dx, yi + dy)
            mv = near + ["carriage", "slide_shoes", "bar_shoe", "hem_bar", "*travel_of_moving"]
            out.append((f"side joint bolt ({c[0]:.0f}, {c[1]:.0f}) at z {zj:.0f}", cyl("z", c, 3.6, zj - p.joint_t - 4.2, zj - p.joint_t - 0.01), mv))
            out.append(("  nut and washer", cyl("z", c, 4.5, zj + p.joint_t + 0.01, zj + p.joint_t + 8), mv))
            out.append(("  hex key", cyl("z", c, 1.8, zj + p.joint_t + 0.01, zj + p.joint_t + 24) if zj < 100 else
                        cyl("z", c, 1.8, zj - p.joint_t - 24, zj - p.joint_t - 4.2), mv))
    # lid screws M3 x 8 through the outer wall, and the M3 bolts between lid pieces
    yl = yf - p.lid_flange_d / 2
    for x in rail_lid_screws(p, 0):
        out.append((f"lid screw M3 x 8, x {x:.0f}", cyl("z", (x, yl), 1.5, p.z_out + 0.1, p.z_out + 8.1), [n for n in near if n != "box_front"] + ["hem_bar"]))
    zs = [-20.0] + [z for j in (0, 1) for z in side_lid_screws(p, j)]
    for z in zs:
        out.append((f"side lid screw M3 x 8, z {z:.0f}", cyl("x", (yl, z), 1.5, p.x_out + 0.1, p.x_out + 8.1), [n for n in near if n != "side_trim"] + ["carriage", "*travel_of_moving"]))
    if p.keyed:
        return out
    xl = lid_rail_x(p)[0][1]
    for z in lid_rail_bolts(p):
        out.append((f"lid joint bolt M3 x 10, z {z:.0f}", cyl("x", (yf - 6.0, z), 3.0, xl - 3 - 5, xl - 3.01), near + ["hem_bar"]))
    for zl in (lid_side_z(p)[0][1], lid_side_z(p)[1][1]):
        c = (p.x_out + p.shell_t + 0.2 + 8.1, yf - 6.0)
        out.append((f"side lid joint bolt M3 x 10, z {zl:.0f}", cyl("z", c, 2.9, zl - 3 - 5, zl - 3.01).union(cyl("z", c, 2.9, zl + 3.01, zl + 8)), near + ["carriage", "slide_shoes", "*travel_of_moving"]))
    return out


def hinge_fasteners(p: P, i):
    """Hinge bolts at mid span: M4 x 12 flat heads from outside, through the leaf and the arm, into trapped nuts."""
    xm = sum(rail_x(p, i)) / 2
    out = []
    for dx in (-10.0, 10.0):
        c = (xm + dx, hinge_bolt_y(p))
        zi = p.z_out + p.shell_t
        out.append((f"hinge nut M4 ({dx:+.0f}) in its trap", hexprism("z", c, 7.0, zi + 1.65, zi + 4.85), ["shell_rail_hinge", "fabric", "hem_bar", "tube_ring", "box_front"]))
        out.append(("  M4 x 12", cyl("z", c, 2.0, p.z_out - p.hinge_arm_t - 1.2, p.z_out - p.hinge_arm_t + 10.8), ["shell_rail_hinge", "hinge_arm", "fabric", "hem_bar", "tube_ring", "box_front"]))
    return out
