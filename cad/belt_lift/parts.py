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
M3_NUT, M4_NUT, M5_NUT = 5.7, 7.2, 8.2   # across flats, with clearance
M4_TRAP = 3.4                        # M4 nut trap depth in the corner block's wall plate
# idler axle: head sink, web behind the idler slot, nylock trap depth
IDLER_SINK, IDLER_WEB, IDLER_NUT = 5.4, 6.0, 5.6


# ---------------------------------------------------------------- corner block
def corner_block(p: P):
    """Wall bracket at the outer (bottom) end of the track: holds the toothed idler,
    the bottom 12 mm of the track, the roller end bearing, the spring spool, the
    soft stop and the hall home sensor. Right hand (seen from the room), bottom unit.
    The roller sits behind the parked bar, so the block stays within 84 mm of the image edge."""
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
    # idler slot through the block (belt band); idler axle M5 x 30 from the front, head sunk flush so it
    # clears the velvet boards, nylock dropped into a trap from the block's outer end
    iw = p.idler_w / 2 + 0.6
    body = body.cut(box(xt - so - 1, xt + so + 1, yt - iw, yt + iw, p.z_i - p.idler_od / 2 - 1.0, p.z_tb + 0.01))
    body = body.cut(cyl("y", (xt, p.z_i), M5 / 2, yw0 - 1, yt + so + 1))
    body = body.cut(cyl("y", (xt, p.z_i), 4.6, yt + so - IDLER_SINK, yt + so + 1))
    y_nut = yt - iw - IDLER_WEB
    body = body.cut(hexprism("y", (xt, p.z_i), M5_NUT, y_nut - IDLER_NUT, y_nut))
    body = body.cut(box(xt - M5_NUT / 2, xt + M5_NUT / 2, y_nut - IDLER_NUT, y_nut, zb - 1, p.z_i))

    # shelf under the carriage plate: TPU bumper and hall sensor
    x_pl = (p.x_plate_in, p.x_plate_out)
    zs = p.z_bumper_bot_top - 7.0
    shelf = box(xt + s, x_pl[1] + 2, yt - so, yt + so, zs - 6, zs)
    # 45 deg wedge behind the shelf so it prints without supports
    ov = x_pl[1] + 2 - (xt + so)
    wedge = (cq.Workplane("XY").polyline([(xt + so - 0.5, yt - so - ov - 0.5), (xt + so - 0.5, yt - so + 0.1), (x_pl[1] + 2, yt - so + 0.1),
                                          (x_pl[1] + 2, yt - so)]).close().extrude(6).translate((0, 0, zs - 6)))
    body = body.union(shelf).union(wedge)
    xb = (x_pl[0] + x_pl[1]) / 2
    body = body.cut(cyl("z", (xb, yt + 8), 4.1, zs - 3, zs + 1))                      # TPU bumper
    # hall sensor (TO-92, flat side up) on a raised pad, close enough for the magnet to switch it
    yh, zh = yt + p.hall_dy, p.z_bumper_bot_top - p.hall_drop
    body = body.union(box(xb - 4.4, xb + 4.4, yt - so, yh + 3.2, zs - 0.01, zh))
    body = body.cut(box(xb - 2.3, xb + 2.3, yh - 1.7, yh + 1.7, zh - 1.7, zh + 1))
    body = body.cut(box(xb - 2.0, xb + 2.0, yt - so - 1, yh, zh - 1.2, zh + 1))              # its three leads

    # roller cheek: 608 bearing, dowel stub axle, spring spool post below it
    cheek = box(xc0, xc1, yw0 + 5, p.y_roller + 13, zb, z_ch)
    body = body.union(cheek)
    body = body.cut(cyl("x", (p.y_roller, p.z_roller), p.bearing_od / 2 + 0.05, xc1 - p.bearing_w, xc1 + 1))
    body = body.cut(cyl("x", (p.y_roller, p.z_roller), 5.5, xc0 - 1, xc1))
    body = body.cut(cyl("x", (p.y_roller, p.z_spool), 5.3 / 2, xc0 - 1, xc1 + 1))
    # printed box: M4 x 10 flat heads from behind into nuts trapped in the wall plate.
    # wood or wall: #8 screws, counterbored from the front; drive them before fitting the carriage
    for (x, z) in wall_screws(p):
        if p.printed:
            body = body.cut(cyl("y", (x, z), 2.2, yw0 - 1, yw0 + 6))
            body = body.cut(hexprism("y", (x, z), M4_NUT, yw0 + 5 - M4_TRAP, yw0 + 30))
            continue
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
    # wall screws in vertical slots (+/- 4 mm): pull the block up to tension the belt, then tighten
    # (printed box: M4 x 16 flat heads from behind, washer and nut on the front of the plate)
    for (x, z) in motor_screws(p):
        for r, y0, y1 in ((4.6 / 2, yw0 - 1, yw0 + 6), (5.2 if p.printed else 4.8, yw0 + (5 if p.printed else 3), yw0 + 30)):
            body = body.cut(cyl("y", (x, z - 4), r, y0, y1)).cut(cyl("y", (x, z + 4), r, y0, y1))
            body = body.cut(box(x - r, x + r, y0, y1, z - 4, z + 4))
    return body


def motor_screws(p: P):
    """Slot centers in the motor block's wall plate."""
    zw0 = p.z_te - 44.0
    return ((p.x_t - 18, zw0 + 9), (p.x_t + 18, zw0 + 9), (p.x_t + p.motor_w / 2 + 0.6 + 4.0 + 6, p.z_p))


def tnut_zs(p: P):
    z0 = p.z_te - 30.0
    return (z0 + 6, z0 + 14)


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
        yf = p.ext / 2 + p.arm_gap                         # front arm inner face, from the track center
        yb = p.ext / 2 + p.arm_gap_back                    # back arm inner face
        c = box(x0, x1, yt - yb - p.arm_t_back, yt + yf + p.arm_t, zc - hz, zc + hz)
        if with_head:
            # front arm: countersunk M3 x 10 pull the shoes tight against it (fixed side)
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
                c = c.cut(cyl("y", (xt, zc + dz), p.shoe_spring_od / 2 + 0.4, yo - 1, yo + p.shoe_spring_seat))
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
            zs = zc + p.shoe_screw_z - p.z_c0
            c = c.cut(cyl("x", (yc, zs), M3 / 2, x0 - 1, x1 + 1))
            c = c.cut(hexprism("x", (yc, zs), M3_NUT, x0 - 1, x0 + 3.0))
        # magnet pocket in the bottom face (hall home sensor)
        xb = (x0 + x1) / 2
        c = c.cut(cyl("z", (xb, yt + p.hall_dy), p.magnet_d / 2 + 0.1, zc - hz - 1, zc - hz + p.magnet_h + 0.2))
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


# ---------------------------------------------------------------- bar shoe
def bar_shoe(p: P):
    """Plug for the hem bar end. On the slide carriage its flange runs up past the bar, so the two
    screws into the carriage sit above the bar where a driver reaches them (behind the side trim)."""
    yt, zc, zs = p.y_t, p.z_bar_c, p.shoe_screw_z       # bar center, carriage screws
    x0 = p.x_plate_out
    x1 = x0 + p.shoe_flange_t
    fy = max(p.bar_d / 2, p.shoe_screw_dy + 3.5)
    z_top = p.z_c0 + p.plate_half_z if p.guide == "slides" else zc + p.bar_h / 2
    f = box(x0, x1, yt - fy, yt + fy, zc - p.bar_h / 2, z_top)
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
def roller_plug(p: P):
    """Tube end plug + spring drum + stub axle socket, the same at all four roller ends. Right end,
    axis along x. The 8 mm dowel is a slip fit: it slides in through the bearing from outside once the
    roller is up, and the M3 x 20 that holds the outer spring end also locks it."""
    yc, zc = p.y_roller, p.z_roller
    xe = p.x_tube_end
    drum_d = p.drum_d
    tid = p.tube_od - 2 * p.tube_wall
    ins = cyl("x", (yc, zc), tid / 2 - 0.15, xe, xe + 35)
    # hollow, closed with a 45 deg cone so it prints without supports, insert end down
    rh = tid / 2 - 4
    ins = ins.cut(cyl("x", (yc, zc), rh, xe + 1 + rh, xe + 36))
    ins = ins.cut(cq.Workplane("XZ").polyline([(xe + 1, 0), (xe + 1.02 + rh, 0), (xe + 1.02 + rh, rh)]).close()
                  .revolve(360, (0, 0, 0), (1, 0, 0)).translate((0, yc, zc)))
    flange = cyl("x", (yc, zc), p.tube_od / 2, xe - 3, xe)              # no wider than the tube: clears the parked bar
    drum = cyl("x", (yc, zc), drum_d / 2, xe - 3 - p.drum_len, xe - 3)
    ring = cyl("x", (yc, zc), 6.0, p.x_cheek_in, xe - 3 - p.drum_len)
    b = ins.union(flange).union(drum).union(ring)
    b = b.cut(cyl("x", (yc, zc), p.dowel_d / 2 + 0.1, p.x_cheek_in - 1, p.x_cheek_in + 20))
    # spring end screws: M3 self-tap into the drum, one per spring
    for xs in spring_xs(p):
        b = b.cut(cyl("z", (xs, yc), 1.25, zc, zc + drum_d / 2 + 1))
    return b


def spring_xs(p: P):
    xm = p.x_tube_end - 3 - p.drum_len / 2
    return (xm - 6.5, xm + 6.5)


def spool_core(p: P):
    """Core radius, 15% over the coil's inside radius (Lee Spring: 10 to 20%), so the coils grip it and don't rattle."""
    return p.coil_id * 1.15 / 2


def spool(p: P):
    """Free-turning spool for the two constant-force coils, on an M5 post."""
    yc, zc = spool_y(p), p.z_spool
    x0 = p.x_cheek_in + 1.0
    L = p.drum_len + 1.0               # 1 mm clear of the roller plug flange
    rf = p.coil_od_max / 2 + 2.3       # flanges, with room for the slightly opened coil
    rc = spool_core(p)
    s = cyl("x", (yc, zc), rc, x0, x0 + L)
    s = s.union(cyl("x", (yc, zc), rf, x0, x0 + 1.6))
    s = s.union(cyl("x", (yc, zc), rf, x0 + L - 1.6, x0 + L))
    # 45 deg cone under one flange, so it prints standing up with no supports. The cone end goes against the
    # cheek: at the other end it would push the inner coil 3 mm out of line with its place on the drum
    xf = x0 + 1.6
    s = s.union(cq.Workplane("XZ").polyline([(xf, 0), (xf, rf), (xf + rf - rc, rc), (xf + rf - rc, 0)]).close()
                .revolve(360, (0, 0, 0), (1, 0, 0)).translate((0, yc, zc)))
    s = s.cut(cyl("x", (yc, zc), 5.4 / 2, x0 - 1, x0 + L + 1))
    return s


def springs(p: P, top=False, t=0.5):
    """Stand-in for the two constant-force springs of one roller end: coil on the spool, strip, first lap on the drum.
    The strip is drawn t thick (really 0.13 mm) so it shows. The drum pulls strip in on its seat side. At the bottom
    roller the strip leaves the coil on that same side (light pull); at the top it leaves the wall side and crosses over
    (strong pull). Drawn at the bottom-right corner like everything else."""
    yc, zs, zd = p.y_roller, p.z_spool, p.z_roller
    core, rd = spool_core(p), p.drum_d / 2
    ro = math.sqrt(core ** 2 + p.spring_len * p.spring_t / math.pi)      # whole strip wound on the core
    side = -1 if top else 1
    r1, r2 = ro - t / 2, rd + t / 2                                       # middle of the strip on coil and drum
    nz = (side * r1 - r2) / (zd - zs)                                     # line touching both circles: its normal
    ny = math.sqrt(1 - nz ** 2)
    a = (yc + side * r1 * ny, zs + side * r1 * nz)
    b = (yc + r2 * ny, zd + r2 * nz)
    strip = [(q[0] + k * ny, q[1] + k * nz) for q, k in ((a, t / 2), (b, t / 2), (b, -t / 2), (a, -t / 2))]
    ring = lambda z, r0, r1, x0, x1: cyl("x", (yc, z), r1, x0, x1).cut(cyl("x", (yc, z), r0, x0 - 1, x1 + 1))
    out = []
    for xs in spring_xs(p):
        x0, x1 = xs - p.spring_w / 2, xs + p.spring_w / 2
        s = cq.Workplane("YZ").polyline(strip).close().extrude(x1 - x0).translate((x0, 0, 0))
        out.append(ring(zs, core, ro, x0, x1).union(ring(zd, rd, rd + t, x0, x1)).union(s).val())
    return cq.Workplane(obj=cq.Compound.makeCompound(out))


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
    """Printed bracket that holds the box front: wall tab, arm under the roller, front tab.
    Gussets are on one side so it prints lying on that side with no supports."""
    yw, yb = p.y_wall, p.cover_back_y
    z0 = -p.cover_edge_gap - p.box_h
    w = 36.0
    arm = box(x - w / 2, x + w / 2, yw, yb, z0, z0 + 8)
    wall = box(x - w / 2, x + w / 2, yw, yw + 6, z0, z0 + 40)          # stays under the roller
    # front tab stays 6 mm under the parked bar: the bar sags up to 3.4 mm at mid span and wears the fabric pocket
    z_ft = p.z_bar_c - p.bar_h / 2 - 6.0 - z0
    front = box(x - w / 2, x + w / 2, yb - 6, yb, z0, z0 + z_ft)
    gus = (cq.Workplane("YZ").polyline([(yw + 6, z0 + 8), (yw + 30, z0 + 8), (yw + 6, z0 + 40)]).close()
           .extrude(4).translate((x - w / 2, 0, 0)))
    fg = (cq.Workplane("YZ").polyline([(yb - 20, z0 + 8), (yb - 6, z0 + 8), (yb - 6, z0 + 22)]).close()
          .extrude(4).translate((x - w / 2, 0, 0)))
    b = arm.union(wall).union(front).union(gus).union(fg)
    for dx in (-8, 12):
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
    flare = (cq.Workplane("XZ").rect(20, 20).workplane(offset=-10).rect(40, 40).loft(ruled=True)
             .translate((x, yb - 15, z)))                                # 45 deg flare: prints wall side down, no supports
    flare = flare.cut(box(x - 7, x + 7, yb - 16, yb - 6, z - 7, z + 7))
    b = col.union(fw).union(ff).union(flare)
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


# ---------------------------------------------------------------- printed box (structure = "printed")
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


RAIL_BOLTS_Y = (10.0, 45.0, 72.0)      # joint bolts, from the inside of the back
SIDE_BOLTS = ((7.5, 27.0), (7.5, 65.0), (42.0, 10.0), (88.0, 10.0))     # (off the outer wall, off the back)


def rail_flange(p: P, x0):
    """End flange of a top or bottom section: low enough to pass under the roller and the parked bar."""
    ys, yi, yf = shell_y(p)
    zi, t = p.z_out + p.shell_t, p.joint_t
    f = box(x0, x0 + t, yi - 0.01, yf - p.lid_flange_d - 0.5, zi - 0.01, zi + p.joint_h)
    f = f.union(box(x0, x0 + t, yi - 0.01, yi + 5.0, zi, 0.5))
    for dy in RAIL_BOLTS_Y:
        f = f.cut(cyl("x", (yi + dy, zi + p.joint_h / 2), 2.2, x0 - 1, x0 + t + 1))
    return f.cut(cyl("x", (yi + 27.5, zi + p.joint_h / 2), 7.0, x0 - 1, x0 + t + 1))      # wires


def side_flange(p: P, z0):
    """End flange of a side section: stays outboard of the track and behind the carriage."""
    ys, yi, yf = shell_y(p)
    xi, t = p.x_out + p.shell_t, p.joint_t
    f = box(xi - 0.01, xi + 15.0, yi - 0.01, yf - p.lid_flange_d - 0.5, z0, z0 + t)
    f = f.union(box(xi, 0.5, yi - 0.01, yi + 20.0, z0, z0 + t))
    for dx, dy in SIDE_BOLTS:
        f = f.cut(cyl("z", (xi + dx, yi + dy), 2.2, z0 - 1, z0 + t + 1))
    return f.cut(cyl("z", (xi + 65.0, yi + 10.0), 7.0, z0 - 1, z0 + t + 1))               # wires


def rail_holes(p: P, i):
    """Holes behind the tube in top or bottom section i: (screws into the tube, screen frame screw)."""
    x0, x1 = rail_x(p, i)
    if i == 0:                                              # corner: starts at the end of the tube
        return (p.rib_inset + p.ring_w / 2, 100.0, x1 - 30.0), 65.0
    return (x0 + 30.0, x1 - 30.0), x0 + 0.3 * (x1 - x0)


def side_holes(p: P, j):
    z0, z1 = side_z(p, j)
    return (z0 + 30.0, z1 - 30.0), (z0 + z1) / 2


def lid_holes(a0, a1):
    """Lid screws along one section, through the outer wall."""
    return tuple(a0 + f * (a1 - a0) for f in (0.25, 0.75))


def wire_zs(p: P):
    """Where the cables cross the side tubes to the space behind the screen: 12 mm holes, one box joint past
    the motors, so the top ones stay clear of the gas struts and their brackets."""
    z = side_z(p, p.motor_seg)[1] + 60.0
    return z, p.H - z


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
            b = b.cut(box(a, a + w, ys - 1, yi + 0.5, zi + p.joint_h + 2, -14.0).edges("|Y").fillet(8.0))
    fix, scr = rail_holes(p, i)
    for x in fix:
        b = b.cut(csk("y", (x, zt), ys, 1))
    b = b.cut(cyl("y", (scr, zt), 5.0, ys - 1, yi + 1))                                     # its head sits on the tube
    for x in lid_holes(x0, x1):                                                             # lid screws, from outside
        if x > 5.0:
            b = b.cut(csk("z", (x, yf - p.lid_flange_d / 2), zo, 1, 3.4, 6.4, 5.0))
    return b


def rail_x(p: P, i):
    return p.x_out + i * p.seg_rail, p.x_out + (i + 1) * p.seg_rail


def shell_rail(p: P, i=1, hinge=False):
    """Plain top or bottom section. With hinge, its middle is slotted for a steel hinge arm."""
    x0, x1 = rail_x(p, i)
    b = rail_body(p, i, windows=not hinge)
    b = b.union(rail_flange(p, x0)).union(rail_flange(p, x1 - p.joint_t))
    if hinge:
        ys, yi, yf = shell_y(p)
        xm, w = (x0 + x1) / 2, p.hinge_arm_w / 2 + 0.5
        b = b.cut(box(xm - w, xm + w, ys - 1, yi, p.z_out - 1, p.ring_in + 1))
        b = b.cut(cq.Workplane("YZ").polyline([(yi - 0.5, p.z_out - 0.1), (yi + 3.5, p.z_out - 0.1), (yi - 0.5, p.z_out + 3.9)]).close()
                  .extrude(2 * w).translate((xm - w, 0, 0)))                                # room for the bend in the arm
        for dx in (-10.0, 10.0):                                                            # M4 through the leaf, the arm and the box
            b = b.cut(cyl("z", (xm + dx, hinge_bolt_y(p)), 2.2, p.z_out - 1, p.z_out + p.shell_t + 1))
    return b


def shell_corner(p: P):
    """Bottom-right corner section: a tray that holds the corner block in the right place."""
    ys, yi, yf = shell_y(p)
    x0, x1 = rail_x(p, 0)
    zo, zi, xi = p.z_out, p.z_out + p.shell_t, p.x_out + p.shell_t
    b = rail_body(p, 0)
    b = b.union(box(x0, xi, ys, yf, zo, p.ring_in))                                         # side wall
    b = b.union(box(0.0, p.rib_inset - 0.2, yi - 0.01, yi + 8.0, 0.0, p.ring_in))
    b = b.union(rail_flange(p, x1 - p.joint_t)).union(side_flange(p, p.ring_in - p.joint_t))
    # the side lid's flange runs to the end: notch the bottom wall for it (the lid covers the notch)
    b = b.cut(box(xi, xi + p.lid_flange_d + 0.5, yf - p.lid_flange_d - 0.5, yf + 1, zo - 1, zi + 0.01))
    # rest for the free edge of the side lid (a square of reclosable fastener goes on top)
    b = b.union(box(-18.0, -8.0, yi - 0.01, yf - 2.5, zi - 0.01, zi + 16.0))
    if p.module_pad > 0:
        b = b.union(box(p.x_corner_out, p.x_cheek_in, yi - 0.01, p.y_wall, p.z_unit_bottom, p.z_roller + 14.0))
    for (x, z) in wall_screws(p):
        b = b.cut(csk("y", (x, z), ys, 1))
    b = b.cut(csk("x", (yf - p.lid_flange_d / 2, -20.0), x0, 1, 3.4, 6.4, 5.0))
    return b


def side_z(p: P, j):
    return p.ring_in + j * p.seg_side, p.ring_in + (j + 1) * p.seg_side


def shell_side(p: P, j=0, kind="plain"):
    """Side section. kind: "plain", "post" (with a rest for the lid's free edge, only where the bar never
    goes) or "motor" (holes that place the motor block, a window behind the motor and T-nut access)."""
    ys, yi, yf = shell_y(p)
    z0, z1 = side_z(p, j)
    xo, xi, xt = p.x_out, p.x_out + p.shell_t, p.rib_inset + p.ring_w / 2
    fix, scr = side_holes(p, j)
    b = box(xo, p.ring_in, ys, yi, z0, z1).union(box(xo, xi, ys, yf, z0, z1))
    b = b.union(box(0.0, p.rib_inset - 0.2, yi - 0.01, yi + 8.0, z0, z1))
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
        zp = zm if kind == "post" else z1 - 25.0
        b = b.union(box(-20.0, -10.0, yi - 0.01, yf - 2.5, zp - 5.0, zp + 5.0))
    for z in fix:
        b = b.cut(csk("y", (xt, z), ys, 1))
    b = b.cut(cyl("y", (xt, scr), 5.0, ys - 1, yi + 1))
    for z in lid_holes(z0, z1):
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


# ---- front lids: printed face down, bolted end to end into one strip, then wrapped in velvet
def lid_rail_x(p: P):
    x0, x1 = p.velvet_gap - p.trim_inner, p.W + p.trim_inner - p.velvet_gap
    n = math.ceil((x1 - x0) / p.lid_max)
    return [(x0 + i * (x1 - x0) / n, x0 + (i + 1) * (x1 - x0) / n) for i in range(n)]


def lid_side_z(p: P):
    z0, z1 = p.z_out, p.H - p.z_out
    n = math.ceil((z1 - z0) / p.lid_max)
    return [(z0 + i * (z1 - z0) / n, z0 + (i + 1) * (z1 - z0) / n) for i in range(n)]


def lid_rail(p: P, x0, x1):
    """Bottom (or top) lid piece: plate, a flange that tucks inside the outer wall, and a gusset at each
    end that stiffens the plate and bolts to the next piece."""
    yf, t = p.cover_back_y, p.cover_t
    zi = p.z_out + p.shell_t + 0.2
    d = p.lid_flange_d
    b = box(x0, x1, yf, yf + t, p.z_out, -p.cover_edge_gap)
    b = b.union(box(x0, x1, yf - d, yf + 0.01, zi, zi + p.lid_flange_t))
    for x in (x0, x1 - 3.0):
        g = (cq.Workplane("YZ").polyline([(yf + 0.01, zi), (yf - d, zi), (yf - d, -64.0), (yf - 1.0, -52.0), (yf + 0.01, -52.0)])
             .close().extrude(3.0).translate((x, 0, 0)))
        for z in lid_rail_bolts(p):
            g = g.cut(cyl("x", (yf - 6.0, z), 1.7, x - 1, x + 4))
        b = b.union(g)
    return b


def lid_rail_bolts(p: P):
    return (p.z_out + p.shell_t + p.lid_flange_t + 4.0, -65.5)


def lid_side(p: P, z0, z1):
    """Side lid piece. Its gussets are short: the track runs right behind them."""
    yf, t = p.cover_back_y, p.cover_t
    xi = p.x_out + p.shell_t + 0.2
    d = p.lid_flange_d
    b = box(p.x_out, -p.trim_inner, yf, yf + t, z0, z1)
    b = b.union(box(xi, xi + p.lid_flange_t, yf - d, yf + 0.01, z0, z1))
    for z in (z0, z1 - 3.0):
        g = box(xi, xi + 11.8, yf - d, yf + 0.01, z, z + 3.0)
        b = b.union(g.cut(cyl("z", (xi + 8.1, yf - 6.0), 1.7, z - 1, z + 4)))
    return b


# ---- aluminum tube ring and steel hinge arms
def ring_parts(p: P):
    """The four tubes, as (name, solid): top and bottom run through, the sides fit between them."""
    i, w, t = p.rib_inset, p.ring_w, p.ring_wall
    y0, y1 = p.y_shell, -p.frame_depth
    L, H = p.W - 2 * i, p.H - 2 * i
    rail = box(0, L, y0, y1, 0, w).cut(box(-1, L + 1, y0 + t, y1 - t, t, w - t))
    side = box(0, w, y0, y1, 0, H - 2 * w).cut(box(t, w - t, y0 + t, y1 - t, -1, H))
    for z in wire_zs(p):
        side = side.cut(cyl("x", ((y0 + y1) / 2, z - i - w), 6.0, -1, w + 1))
    return [("tube_bottom", rail.translate((i, 0, i))), ("tube_top", rail.translate((i, 0, p.H - i - w))),
            ("tube_right", side.translate((i, 0, i + w))), ("tube_left", side.translate((p.W - i - w, 0, i + w)))]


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


# ---------------------------------------------------------------- flip-up carrier (structure = "wood")
def carrier(p: P):
    """Light wooden frame behind everything, perimeter only: 1x6 rails and stiles laid flat, half-lapped
    at the corners. The corner blocks, motor blocks, box brackets and trim standoffs screw to it instead
    of the wall. Its front face is the model's 'wall'."""
    y0, y1 = p.y_wall - p.carrier_t, p.y_wall
    xo = cover_x_out(p)
    zt, zb = p.z_pivot, -(p.cover_edge_gap + p.box_h)
    c = box(xo, p.W - xo, y0, y1, zt - p.rail_w, zt)                # top rail
    c = c.union(box(xo, p.W - xo, y0, y1, zb, zb + p.rail_w))       # bottom rail
    for x0 in (xo, p.W - xo - p.carrier_w):                         # stiles (drawn between the rails, the laps are not)
        c = c.union(box(x0, x0 + p.carrier_w, y0, y1, zb + p.rail_w, zt - p.rail_w))
    return c


def rib(p: P):
    """1x2 on edge, glued and screwed to the carrier all the way round just inside the image edge. It
    carries the screen frame and turns the flat boards into a T section, about 12 times as stiff."""
    i, t = p.rib_inset, p.rib_t
    y0, y1 = p.y_wall, -p.frame_depth
    return (box(i, p.W - i, y0, y1, i, p.H - i)
            .cut(box(i + t, p.W - i - t, y0 - 1, y1 + 1, i + t, p.H - i - t)))


def hinge_leaves(p: P, moving: bool):
    """1-1/2 in steel piano hinges (two 30 in; wood: one 72 in), one leaf on the hinge arms (wood: the
    carrier's top edge) and one under the wall ledger, knuckle in front."""
    y0, y1 = p.y_real_wall + 0.5, p.y_real_wall + p.carrier_t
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
    """Wall ledger above the box (1x4 on the wall), 19 mm thick like the carrier."""
    xo = cover_x_out(p)
    return box(xo, p.W - xo, p.y_real_wall, p.y_real_wall + p.carrier_t, p.z_pivot + p.hinge_gap, p.z_pivot + p.hinge_gap + p.ledger_w)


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
        out.append((f"T-nut screw M5 x 10 head, z {z:.0f}", cyl("y", (xt, z), 4.25, y_mw[0] - 5, y_mw[0] - 0.01), ["motor_block", "motor_17HS16"]))
        out.append(("  driver path from behind", cyl("y", (xt, z), 3.5, p.y_wall - 60, y_mw[0] - 5), ["motor_block"]))
    # bar shoe to carriage (wheel version: lift the carriage off park first, the back screw sits behind the roll)
    zs = p.shoe_screw_z
    for sy in (1, -1):
        c = (yt + sy * p.shoe_screw_dy, zs)
        out.append((f"bar shoe screw M3 x 12 shank, y {c[0]:.0f}", cyl("x", c, 1.5, p.x_plate_in + 0.2, p.x_bar_end), ["carriage", "bar_shoe"]))
        out.append(("  head", cyl("x", c, 2.75, p.x_bar_end + 0.01, p.x_bar_end + 3), ["bar_shoe", "hem_bar", "side_trim", "roller_plug"]))
        out.append(("  hex key path past the bar", cyl("x", c, 1.6, p.x_bar_end + 3, p.x_bar_end + 80), ["bar_shoe", "hem_bar", "frame", "screen"] + (["fabric"] if p.guide == "slides" else [])))
        out.append(("  nut", hexprism("x", c, 5.5, p.x_plate_in + 0.55, p.x_plate_in + 2.95), ["carriage", "extrusion_2020x400"]))
    # idler axle
    iw = p.idler_w / 2 + 0.6
    y_seat = yt + p.ext / 2 + p.clr + 4.0 - IDLER_SINK
    y_nut = yt - iw - IDLER_WEB
    c = (xt, p.z_i)
    out.append(("idler axle M5 x 30 shank", cyl("y", c, 2.5, y_seat - 30, y_seat), ["corner_block"]))
    out.append(("  head, flush", cyl("y", c, 4.25, y_seat + 0.01, y_seat + 5), ["corner_block", "side_trim", "box_front"]))
    out.append(("  nylock in its trap", hexprism("y", c, 8.0, y_nut - 5.2, y_nut - 0.1), ["corner_block"]))
    out.append(("  nylock slides in from the end", box(xt - 4.0, xt + 4.0, y_nut - 5.2, y_nut - 0.1, p.z_unit_bottom - 20, p.z_i), ["corner_block"]))
    # roller dowel, slid in from outside; spring spool post
    out.append(("roller dowel path from outside", cyl("x", (p.y_roller, p.z_roller), 4.0, p.x_cheek_in - 10 - p.dowel_len, p.x_cheek_in - p.bearing_w), ["corner_block", "extrusion_2020x400", "belt", "shell_corner"]))
    out.append(("spool post M5 x 50 head and washer", cyl("x", (p.y_roller, p.z_spool), 5.0, p.x_cheek_in - p.cheek_t - 6, p.x_cheek_in - p.cheek_t - 0.01), ["corner_block"]))
    # back shoe screws with their springs (travel with the carriage)
    if p.guide == "slides":
        y0 = yt - p.ext / 2 - p.arm_gap_back - p.arm_t_back + p.shoe_spring_seat - p.shoe_spring_set
        for dz in (-p.shoe_pitch / 2, p.shoe_pitch / 2):
            out.append((f"back shoe spring and screw, z {dz:+.0f}", cyl("y", (xt, p.z_c0 + dz), 2.75, y0 - 3, y0 + p.shoe_spring_set - 0.01), ["carriage", "corner_block", "motor_block", "frame", "roller_plug", "*travel"]))
    if p.printed:
        return out + box_fasteners(p)
    # wall screws, #8 pan head
    for (x, z) in wall_screws(p):
        out.append((f"corner block wall screw ({x:.0f}, {z:.0f}) driver path", cyl("y", (x, z), 3.5, p.y_wall + 5, p.y_wall + 160), ["corner_block", "extrusion_2020x400"]))
    return out


def box_fasteners(p: P):
    """Bolts that hold the printed box together and the blocks to it."""
    out = []
    ys, yi, yf = shell_y(p)
    yw = p.y_wall
    near = ["corner_block", "motor_block", "extrusion_2020x400", "motor_17HS16", "belt", "fabric", "roller_plug", "spool",
            "springs", "springs_top", "tube_ring", "ring_brace", "frame", "shell_corner", "shell_rail", "shell_side", "shell_side_motor", "box_front", "side_trim"]
    for (x, z) in wall_screws(p):
        out.append((f"corner block nut M4 ({x:.0f}, {z:.0f})", hexprism("y", (x, z), 7.0, yw + 5 - M4_TRAP + 0.05, yw + 5 - 0.15), ["corner_block"]))
        out.append(("  M4 x 10 end", cyl("y", (x, z), 2.0, ys, ys + 10.0), near + ["wall"]))
    for (x, z) in motor_screws(p):
        out.append((f"motor block nut and driver ({x:.0f}, {z:.0f})", cyl("y", (x, z), 5.0, yw + 5.01, yw + 90), ["motor_block", "extrusion_2020x400", "carriage", "motor_17HS16", "shell_side_motor"]))
        out.append(("  M4 x 16", cyl("y", (x, z), 2.0, ys, ys + 16.0), near))
    # joint bolts M4 x 16: head one side, nut the other, 60 mm of hex key
    zc = p.z_out + p.shell_t + p.joint_h / 2
    xj = rail_x(p, 0)[1]
    for dy in RAIL_BOLTS_Y:
        c = (yi + dy, zc)
        out.append((f"bottom joint bolt, y {c[0]:.0f}", cyl("x", c, 3.6, xj - p.joint_t - 4.2, xj - p.joint_t - 0.01), near + ["hem_bar"]))
        out.append(("  nut and washer", cyl("x", c, 4.5, xj + p.joint_t + 0.01, xj + p.joint_t + 8), near + ["hem_bar"]))
        out.append(("  hex key", cyl("x", c, 1.8, xj - p.joint_t - 24, xj - p.joint_t - 4.2), near + ["hem_bar"]))
    for zj in (side_z(p, 0)[0], side_z(p, 0)[1]):
        for dx, dy in SIDE_BOLTS:
            c = (p.x_out + p.shell_t + dx, yi + dy)
            mv = near + ["carriage", "slide_shoes", "bar_shoe", "hem_bar", "*travel_of_moving"]
            out.append((f"side joint bolt ({c[0]:.0f}, {c[1]:.0f}) at z {zj:.0f}", cyl("z", c, 3.6, zj - p.joint_t - 4.2, zj - p.joint_t - 0.01), mv))
            out.append(("  nut and washer", cyl("z", c, 4.5, zj + p.joint_t + 0.01, zj + p.joint_t + 8), mv))
            out.append(("  hex key", cyl("z", c, 1.8, zj + p.joint_t + 0.01, zj + p.joint_t + 24) if zj < 100 else
                        cyl("z", c, 1.8, zj - p.joint_t - 24, zj - p.joint_t - 4.2), mv))
    # lid screws M3 x 8 through the outer wall, and the M3 bolts between lid pieces
    yl = yf - p.lid_flange_d / 2
    x0, x1 = rail_x(p, 0)
    for x in [x for x in lid_holes(x0, x1) if x > 5.0]:
        out.append((f"lid screw M3 x 8, x {x:.0f}", cyl("z", (x, yl), 1.5, p.z_out + 0.1, p.z_out + 8.1), [n for n in near if n != "box_front"] + ["hem_bar"]))
    zs = [-20.0] + [z for j in (0, 1) for z in lid_holes(*side_z(p, j))]
    for z in zs:
        out.append((f"side lid screw M3 x 8, z {z:.0f}", cyl("x", (yl, z), 1.5, p.x_out + 0.1, p.x_out + 8.1), [n for n in near if n != "side_trim"] + ["carriage", "*travel_of_moving"]))
    xl = lid_rail_x(p)[0][1]
    for z in lid_rail_bolts(p):
        out.append((f"lid joint bolt M3 x 10, z {z:.0f}", cyl("x", (yf - 6.0, z), 3.0, xl - 3 - 5, xl - 3.01), near + ["hem_bar"]))
    for zl in (lid_side_z(p)[0][1], lid_side_z(p)[1][1]):
        c = (p.x_out + p.shell_t + 0.2 + 8.1, yf - 6.0)
        out.append((f"side lid joint bolt M3 x 10, z {zl:.0f}", cyl("z", c, 2.9, zl - 3 - 5, zl - 3.01).union(cyl("z", c, 2.9, zl + 3.01, zl + 8)), near + ["carriage", "slide_shoes", "*travel_of_moving"]))
    return out


def hinge_fasteners(p: P, i):
    """Hinge arm bolts at mid span: M4 nuts inside the box, over the roller."""
    xm = sum(rail_x(p, i)) / 2
    out = []
    for dx in (-10.0, 10.0):
        c = (xm + dx, hinge_bolt_y(p))
        zi = p.z_out + p.shell_t
        out.append((f"hinge arm nut M4 ({dx:+.0f})", cyl("z", c, 4.1, zi + 0.01, zi + 5.0), ["shell_rail_hinge", "fabric", "hem_bar", "tube_ring", "box_front"]))
        out.append(("  wrench from the front", box(xm + dx - 6.0, xm + dx + 6.0, c[1] - 6.0, p.cover_back_y + 60, zi + 0.6, zi + 4.0), ["shell_rail_hinge", "fabric", "hem_bar"]))
    return out
