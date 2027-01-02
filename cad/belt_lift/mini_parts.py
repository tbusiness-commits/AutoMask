"""Small test version of the belt lift: the printed parts that stand in for aluminum, steel and wood.

Same rules as parts.py: every part is drawn in its place at the bottom-RIGHT corner as seen from the seats, and turned or
mirrored from there. All corner parts come from parts.py unchanged. Bought things that are smaller here (track, tube) also
have their own shape in this file.
"""
import math

import cadquery as cq

import parts as pt
from mini_params import Mini
from parts import box, csk, cyl, dovetail, hexprism


# ---------------------------------------------------------------- track
def track(p: Mini):
    """Printed 2020 V-slot, 168 mm long. Prints standing up, with a brim. Same slots as the aluminum one, so the same T-nuts,
    slide shoes and carriage fit."""
    a, xt, yt = p.ext / 2, p.x_t, p.y_t
    v, n, c = p.v_open / 2, p.v_neck / 2, p.v_cavity / 2
    dv = (p.v_open - p.v_neck) / 2                                                      # 45 deg
    w = c - (p.v_core - p.v_straight)
    slot = [(a + 1, v), (a, v), (a - dv, n), (a - p.v_lip, n), (a - p.v_lip, c), (a - p.v_straight, c), (a - p.v_core, w)]
    slot = slot + [(x, -y) for x, y in reversed(slot)]
    b = cq.Workplane("XY").rect(p.ext, p.ext).extrude(p.track_len).edges("|Z").chamfer(0.8)
    for k in range(4):
        b = b.cut(cq.Workplane("XY").polyline(slot).close().extrude(p.track_len).rotate((0, 0, 0), (0, 0, 1), 90 * k))
    return b.cut(cyl("z", (0, 0), p.v_bore / 2, -1, p.track_len + 1)).translate((xt, yt, p.z_tb))


# ---------------------------------------------------------------- frame: screen frame and tube ring in one
def frame_y(p: Mini):
    """Back, step between the two depths, front."""
    return p.y_shell, -p.frame_depth, -0.6


def profile_x(p: Mini, x0, x1):
    """Top or bottom member: the front part is as wide as the screen, the back part starts where the tube did."""
    ys, ym, yf = frame_y(p)
    return box(x0, x1, ym, yf, 0, p.ring_in).union(box(max(x0, p.rib_inset), min(x1, p.W - p.rib_inset), ys, ym + 0.01, p.rib_inset, p.ring_in))


def frame_key(p: Mini, axis, at, way, slot=False):
    """Dovetail over the whole depth of the frame, glued."""
    ys, _, yf = frame_y(p)
    size, c = (p.key_root, p.key_tip, p.key_len), p.rib_inset + p.ring_w / 2
    if slot:
        return dovetail(size, axis, at, way, c, ys - 1, yf + 1, p.key_gap)
    return dovetail(size, axis, at, way, c, ys, yf).faces("<Y or >Y").edges().chamfer(0.5)


def pilot(p: Mini, x, z):
    return cyl("y", (x, z), p.pilot_d / 2, p.y_shell - 1, p.y_shell + p.pilot_h)


def rail_pilots(p: Mini):
    """Where the #8 screws from the box and the hinge arms go into a top or bottom member. All members get all of them, so
    the top and the bottom are the same parts."""
    zt, xs = p.rib_inset + p.ring_w / 2, set()
    for i in range(p.n_rail):
        for hinge in (False, True):
            if i in (0, p.n_rail - 1):
                fix = pt.rail_holes(p, 0)[0]
                fix = fix if i == 0 else tuple(p.W - x for x in fix)
            else:
                fix = pt.rail_holes(p, i, hinge)[0]
            xs |= {round(x, 3) for x in fix}
    arm = [(sum(pt.rail_x(p, i)) / 2 + dx, zt + dz) for i in p.hinge_segs for dx in (-10.0, 10.0) for dz in (-6.0, 6.0)]
    return [(x, zt) for x in sorted(xs)] + arm


def frame_rail(p: Mini):
    """Corner piece of the top or bottom member, right hand seen from the seats. Key on top for the side, slot at its end."""
    e = p.frame_end
    b = profile_x(p, 0, e).union(frame_key(p, "z", p.ring_in, 1)).cut(frame_key(p, "x", e, -1, True))
    for x, z in rail_pilots(p):
        if x < e:
            b = b.cut(pilot(p, x, z))
    return b


CTRL_X, CTRL_Y = (-28.0, 28.0), -9.0                         # screws for the controller plate, off the middle of the screen


def frame_mid(p: Mini):
    """Middle piece of the top or bottom member, a key at each end. The two holes on the inside carry the controller plate."""
    e = p.frame_end
    b = profile_x(p, e, p.W - e).union(frame_key(p, "x", p.W - e, 1)).union(frame_key(p, "x", e, -1))
    for x, z in rail_pilots(p):
        if e < x < p.W - e:
            b = b.cut(pilot(p, x, z))
    for dx in CTRL_X:
        b = b.cut(cyl("z", (p.W / 2 + dx, CTRL_Y), p.pilot_d / 2, p.ring_in - p.pilot_h, p.ring_in + 1))
    return b


def frame_side(p: Mini):
    """Side member, slots at both ends. The hole in the middle takes the cables from the side box to the space behind the
    screen."""
    ys, ym, yf = frame_y(p)
    i, r, h = p.rib_inset, p.ring_in, p.H - p.ring_in
    b = box(0, r, ym, yf, r, h).union(box(i, r, ys, ym + 0.01, r, h))
    b = b.cut(frame_key(p, "z", r, 1, True)).cut(frame_key(p, "z", h, -1, True))
    for z in {*pt.side_holes(p, 0, "motor")[0], *(p.H - z for z in pt.side_holes(p, 0, "motor")[0])}:
        b = b.cut(pilot(p, i + p.ring_w / 2, z))
    return b.cut(cyl("x", (-29.0, p.H / 2), p.wire_d / 2, -1, r + 1))


# ---------------------------------------------------------------- mask bar
def bar_piece(p: Mini):
    """One of the three pieces of a mask bar, x along the bar, middle at the origin. Both ends have the real socket for a bar
    shoe; where two pieces meet, the sockets hold a glued peg."""
    x, hy, hz = p.bar_piece / 2, p.shoe_plug_y / 2 + p.shoe_plug_fit, p.shoe_plug_z / 2 + p.shoe_plug_fit
    b = box(-x, x, -p.bar_d / 2, p.bar_d / 2, -p.bar_h / 2, p.bar_h / 2).edges("|X").chamfer(0.6)
    end = box(-x - 1, -x + p.shoe_plug_len + 3.0, -hy, hy, -hz, hz)
    end = end.union(box(-x - 1, -x + 1.4, -hy - 1.4, hy + 1.4, -hz - 1.4, hz + 1.4).faces(">X").edges().chamfer(1.399))
    return b.cut(end).cut(end.mirror("YZ"))


def bar_peg(p: Mini):
    """Joins two pieces of a mask bar, glued."""
    return box(-p.peg_len / 2, p.peg_len / 2, -p.shoe_plug_y / 2, p.shoe_plug_y / 2, -p.shoe_plug_z / 2, p.shoe_plug_z / 2).edges("|X").chamfer(0.6).faces("<X or >X").edges().chamfer(1.0)


def bar_places(p: Mini):
    """(pieces, pegs) of the bar in their places at the bottom."""
    x0, c = p.x_bar_end + p.bar_play / 2, (p.y_t, p.z_bar_c)
    at = lambda s, x: s.translate((x, *c))
    return ([at(bar_piece(p), x0 + (k + 0.5) * p.bar_piece) for k in range(p.n_bar)],
            [at(bar_peg(p), x0 + k * p.bar_piece) for k in range(1, p.n_bar)])


# ---------------------------------------------------------------- roller
def tube_piece(p: Mini):
    """A third of a roller tube, standing on its end at x = 0. The ribs inside sit where the real tube has them, so the real
    end plugs slide in."""
    r, ri = p.tube_od / 2, p.tube_od / 2 - p.tube_wall_p
    t = cyl("x", (0, 0), r, 0, p.tube_piece).cut(cyl("x", (0, 0), ri, -1, p.tube_piece + 1))
    for k in range(4):
        for s in (-1, 1):
            y = s * p.tube_rib_y
            rib = box(0, p.tube_piece, y - p.tube_rib_t / 2, y + p.tube_rib_t / 2, math.sqrt(ri ** 2 - y ** 2) - p.tube_rib_in, math.sqrt(ri ** 2 - y ** 2) + 0.7)
            t = t.union(rib.rotate((0, 0, 0), (1, 0, 0), 90 * k + 45))
    # 10 mm from one end, between two pairs of ribs: an M3 x 8 flat head holds the end plug (or a coupler while its glue sets)
    return t.cut(csk("z", (10.0, 0), r, -1, 3.2, 6.4))


def coupler(p: Mini, bearing=False):
    """Glued halfway into two tube pieces. The one with a bearing seat carries the inner end of the axle, which the axle ring
    does at full size: the axle with its spring still slides in and out from the end of the roller."""
    L, c, r = p.coupler_len, (0, 0), p.tube_od / 2 - p.tube_wall_p - p.coupler_fit
    b = cyl("x", c, r, -L / 2, L / 2).faces("<X or >X").edges().chamfer(0.8)
    for k in range(4):                                                                  # the same gaps for the ribs as in the real plugs
        b = b.cut(box(-L, L, -p.tube_rib_gap / 2, p.tube_rib_gap / 2, p.tube_od / 2 - p.tube_wall - p.tube_rib_h, r + 2).rotate((0, 0, 0), (1, 0, 0), 90 * k + 45))
    if not bearing:
        return b.cut(cyl("x", c, 15.0, -L, L))
    rb, seat = p.bearing_od / 2 + 0.05, 14.0
    x = -L / 2 + seat + 2.5                                                             # shoulder for the bearing, then room for a 13 mm socket
    b = b.cut(cyl("x", c, 9.5, -L, L)).cut(cyl("x", c, rb, -L, -L / 2 + seat)).cut(cyl("x", c, 12.0, x + 2.5, L))
    b = b.cut(cq.Workplane(obj=cq.Solid.makeCone(9.5, 12.0, 2.5, cq.Vector(x, 0, 0), cq.Vector(1, 0, 0))))
    return b.cut(cq.Workplane(obj=cq.Solid.makeCone(rb + 2.0, rb, 2.0, cq.Vector(-L / 2, 0, 0), cq.Vector(1, 0, 0))))


def roller_places(p: Mini):
    """(tube pieces, plain coupler, coupler with the bearing) in their places at the bottom, spring in this end."""
    at = lambda s, x: s.translate((x, p.y_roller, p.z_roller))
    x0, u, t = p.x_tube_end, p.tube_piece, tube_piece(p)
    tubes = [at(t, x0 + k * u) for k in range(p.n_tube - 1)]
    tubes.append(at(t.rotate((0, 0, 0), (0, 0, 1), 180), x0 + p.n_tube * u))           # turned around: its hole is at the far end
    return tubes, at(coupler(p), x0 + u), at(coupler(p, True), x0 + 2 * u)


# ---------------------------------------------------------------- hinge, drawn at the bottom unit (build turns it to the top)
def hinge_axis(p: Mini):
    """(y, z) of the pin, turned to the bottom."""
    return p.y_pivot, p.H - p.z_hinge


def mini_hinge_arm(p: Mini, i):
    """The steel arm of the full-size hinge with the piano hinge built on: the same long leg, four screws and two bolts."""
    xm, w, t = sum(pt.rail_x(p, i)) / 2, p.hinge_arm_w / 2, p.hinge_arm_t
    y0, (yp, zp) = p.y_shell - t, hinge_axis(p)
    a = box(xm - w, xm + w, y0, p.y_shell, p.z_out - t, p.ring_in)
    a = a.union(box(xm - w, xm + w, y0, yp - p.knuckle_r, p.z_out - t, p.z_out))
    k1 = xm - w + p.knuckle_w
    a = a.union(box(xm - w, k1, yp - p.knuckle_r - 1, yp, p.z_out - t, p.z_out)).union(cyl("x", (yp, zp), p.knuckle_r, xm - w, k1))
    a = a.cut(cyl("x", (yp, zp), 2.15, xm - w - 1, k1 + 1))
    for dx in (-10.0, 10.0):
        a = a.cut(csk("z", (xm + dx, pt.hinge_bolt_y(p)), p.z_out - t, 1))
        for dz in (-6.0, 6.0):
            a = a.cut(csk("y", (xm + dx, p.rib_inset + p.ring_w / 2 + dz), y0, 1))
    return a


LEAF_SCREWS = (0.0, 25.0)


def hinge_leaf(p: Mini, i):
    """The half of the hinge that stays on the ledger. The pin, an M4 x 30, cuts its own thread in the knuckle."""
    xm, (yp, zp) = sum(pt.rail_x(p, i)) / 2, hinge_axis(p)
    x0 = xm - p.hinge_arm_w / 2 + p.knuckle_w + 0.3
    z1 = p.H - p.z_ledger                                                               # against the ledger
    b = box(x0, x0 + 38.0, p.y_real_wall + 0.5, yp - p.knuckle_r - 0.5, z1, z1 + p.leaf_t)
    b = b.union(box(x0, x0 + p.knuckle_w, yp - p.knuckle_r - 1, yp, z1, z1 + p.leaf_t)).union(cyl("x", (yp, zp), p.knuckle_r, x0, x0 + p.knuckle_w))
    b = b.cut(cyl("x", (yp, zp), 1.8, x0 - 1, x0 + p.knuckle_w + 1))
    for dx in LEAF_SCREWS:
        b = b.cut(csk("z", (x0 + 6.5 + dx, leaf_screw_y(p)), z1 + p.leaf_t, -1))
    return b


def leaf_screw_y(p: Mini):
    return p.y_real_wall + 9.0


def leaf_screw_x(p: Mini, i):
    """Along the bottom unit's x; at the top it is W - x."""
    return [sum(pt.rail_x(p, i)) / 2 - p.hinge_arm_w / 2 + p.knuckle_w + 6.8 + dx for dx in LEAF_SCREWS]


def hinge_pin(p: Mini, i):
    """M4 x 30 socket head with a nut."""
    x0, c = sum(pt.rail_x(p, i)) / 2 - p.hinge_arm_w / 2, hinge_axis(p)
    return cyl("x", c, 2.0, x0, x0 + p.pin_len).union(cyl("x", c, 3.5, x0 - 4.0, x0)).union(hexprism("x", c, 7.0, x0 + 2 * p.knuckle_w + 0.35, x0 + 2 * p.knuckle_w + 3.55))


# ---------------------------------------------------------------- stand, drawn in its place
def mini_ledger(p: Mini):
    """Takes the place of the 1x4 on the wall. Bolted to the posts, or through its two long holes to a wall."""
    y0, y1, z0, z1 = p.y_real_wall, p.y_real_wall + p.ledger_t, p.z_ledger, p.z_ledger + p.ledger_w
    b = box(p.ledger_x, p.W - p.ledger_x, y0, y1, z0, z1).edges("|X").chamfer(1.0)
    for i in p.hinge_segs:
        for x in leaf_screw_x(p, i):
            b = b.cut(cyl("z", (p.W - x, leaf_screw_y(p)), p.pilot_d / 2, z0 - 1, z0 + p.pilot_h))
    for x in (p.post_x, p.W - p.post_x):
        for s in (-1, 1):
            b = b.cut(cyl("y", (x, (z0 + z1) / 2 + s * p.z_post_hole), p.pilot_d / 2, y0 - 1, y0 + p.pilot_h))
    for x in (p.W / 2 - 60.0, p.W / 2 + 60.0):                                          # #8 x 2 in or wall anchors
        b = b.cut(csk("y", (x, (z0 + z1) / 2), y1, -1, 5.0, 10.0, 30.0))
    return b


def post_half(p: Mini):
    """Half of a post; the other half is the same part turned over. Lower one, in its place on the right."""
    x0, x1, (y0, y1) = p.post_x - p.post_w / 2, p.post_x + p.post_w / 2, p.y_post
    z0 = p.z_table + 5.0
    z1, ym = z0 + p.post_len, (y0 + y1) / 2
    b = box(x0, x1, y0, y1, z0, z1).cut(box(x0 - 1, x1 + 1, ym - 0.05, y1 + 1, z1 - p.post_lap - 0.1, z1 + 1))
    # two M4 x 30 through the overlap, one from each side: a head recess and a nut trap on the outside of each half
    b = b.cut(cyl("y", (p.post_x, p.z_lap + 10.0), 2.25, y0 - 1, y1 + 1)).cut(cyl("y", (p.post_x, p.z_lap + 10.0), 4.3, y0 - 1, y0 + 5.0))
    b = b.cut(cyl("y", (p.post_x, p.z_lap - 10.0), 2.25, y0 - 1, y1 + 1)).cut(hexprism("y", (p.post_x, p.z_lap - 10.0), 7.2, y0 - 1, y0 + 8.4))
    # #8 x 1/2 into the ledger, deep in the back (on the lower half they end up inside the foot)
    for s in (-1, 1):
        z = z0 + p.ledger_w / 2 + s * p.z_post_hole
        b = b.cut(csk("y", (p.post_x, z), y0 + 6.0, -1)).cut(cyl("y", (p.post_x, z), 4.8, y0 + 5.99, y1 + 1))
    return b


def upper_post(p: Mini):
    """The same part turned over about the middle of the overlap."""
    return post_half(p).rotate((0, sum(p.y_post) / 2, p.z_lap), (1, sum(p.y_post) / 2, p.z_lap), 180)


def foot(p: Mini):
    """Foot of a post, right hand one in its place; the left one is the same part moved over. The groove near its front end takes the prop."""
    xc, w, (y0, y1) = p.post_x, p.foot_w / 2, p.y_post
    b = box(xc - w, xc + w, -p.foot_back, p.foot_front, p.z_table, p.z_table + p.foot_h).edges("|Z").chamfer(3.0)
    b = b.cut(box(xc - p.post_w / 2 - 0.15, xc + p.post_w / 2 + 0.15, y0 - 0.15, y1 + 0.15, p.z_table + 5.0, p.z_table + p.foot_h + 1))
    yf, zf = prop_foot(p)
    b = b.cut(cyl("x", (yf, zf), PROP_R + 0.3, xc - PROP_W / 2 - 0.5, xc + PROP_W / 2 + 0.5))
    e = yf + PROP_R + 0.3                                                               # front edge of the groove: 2 mm off it, where the prop leans out
    b = b.cut(cq.Workplane("YZ").polyline([(e - 1, zf + 1), (e + 3, zf + 1), (e - 0.5, zf - 2.5), (e - 1, zf - 2.5)]).close().extrude(PROP_W + 1).translate((xc - PROP_W / 2 - 0.5, 0, 0)))
    return b.cut(csk("x", (sum(p.y_post) / 2, p.z_table + 15.0), xc - w, 1, 4.4, 8.4, 9.0))


PROP_W, PROP_R, PROP_T = 20.0, 6.0, 12.0


def prop_foot(p: Mini):
    """(y, z) of the middle of the prop's round end, in the groove of the foot."""
    return p.foot_front - 14.0, p.z_table + p.foot_h


def prop_corner(p: Mini):
    """Back bottom edge of the box with the screen swung to prop_deg, as (y, z), and the directions up its back and along its
    bottom."""
    a = math.radians(p.prop_deg)
    c, s = math.cos(a), math.sin(a)
    dy, dz = p.y_shell - p.shell_t - p.y_pivot, p.z_out - p.z_hinge
    return (p.y_pivot + dy * c - dz * s, p.z_hinge + dy * s + dz * c), (-s, c), (c, s)


def prop(p: Mini):
    """Holds the screen open for work behind it. The pad leans on the back of the box, the lip hooks under its bottom edge.
    In its place, on the right foot."""
    (yc, zc), up, out = prop_corner(p)
    yf, zf = prop_foot(p)
    at = lambda u, v: (yc + u * up[0] + v * out[0], zc + u * up[1] + v * out[1])        # u up the back, v toward the front of the box
    L, t = math.hypot(yc - yf, zc - zf), PROP_T / 2
    n = ((zc - zf) / L, -(yc - yf) / L)                                                 # across the prop, toward the bottom of the box
    shaft = [(yf - t * n[0], zf - t * n[1]), at(13.0, -0.0), at(-5.0, -0.0), at(-5.0, -6.0), (yf + t * n[0], zf + t * n[1])]
    lip = [at(-0.3, -4.0), at(-0.3, 12.0), at(-3.5, 12.0), at(-5.0, 10.0), at(-5.0, -4.0)]
    x0, x1 = p.post_x - PROP_W / 2, p.post_x + PROP_W / 2
    ext = lambda pts: cq.Workplane("YZ").polyline(pts).close().extrude(x1 - x0).translate((x0, 0, 0))
    return ext(shaft).union(ext(lip)).union(cyl("x", (yf, zf), PROP_R, x0, x1))


# ---------------------------------------------------------------- controller plate
CTRL_PLATE, BOARD = (100.0, 78.0, 3.0), (90.0, 67.0)          # plate; FYSETC E4, outline from its page
BOARD_UP = 9.0                                               # lower edge of the board above the frame


def controller_plate(p: Mini):
    """Carries the FYSETC E4 behind the screen, on the middle piece of the bottom member. The drawing of the board gives no hole
    places, so the four slots run in from its corners at 45 degrees: M3 x 12 and nuts at any hole as far from one edge as from
    the other, 3 to 10 mm (EST, measure the board)."""
    w, h, t = CTRL_PLATE
    xm, z0, y1 = p.W / 2, p.ring_in, CTRL_Y - 7.0
    b = box(xm - w / 2, xm + w / 2, y1 - t, y1, z0, z0 + h).edges("|Y").chamfer(3.0)
    b = b.union(box(xm - w / 2, xm + w / 2, y1 - 0.5, CTRL_Y + 6.0, z0, z0 + 4.0))
    zc = z0 + BOARD_UP + BOARD[1] / 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            a, c = [(xm + sx * (BOARD[0] / 2 - d), zc + sz * (BOARD[1] / 2 - d)) for d in (3.0, 10.0)]
            mid, turn = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2), -45.0 * sx * sz
            slot = box(-7 / math.sqrt(2), 7 / math.sqrt(2), y1 - t - 1, y1 + 1, -1.7, 1.7)
            slot = slot.union(cyl("y", (-7 / math.sqrt(2), 0), 1.7, y1 - t - 1, y1 + 1)).union(cyl("y", (7 / math.sqrt(2), 0), 1.7, y1 - t - 1, y1 + 1))
            b = b.cut(slot.rotate((0, 0, 0), (0, 1, 0), turn).translate((mid[0], 0, mid[1])))
    for dx in CTRL_X:
        b = b.cut(csk("z", (xm + dx, CTRL_Y), z0 + 4.0, -1))
    return b
