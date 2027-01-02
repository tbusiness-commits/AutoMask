"""Build the small test version: printable STL + 3MF + STEP for every part, one STEP of the whole thing, the clearance checks
and the design check sheet, all in out_mini/.

    python build_mini.py            # everything
    python build_mini.py --check    # checks only
    python build_mini.py --zip      # also pack the print files, one folder for each print setting

Sizes that differ from the full-size machine are in mini_params.py, all others in params.py.
"""
import dataclasses
import itertools
import math
import multiprocessing
import os
import sys
import zipfile

import cadquery as cq

import build as full
import mini_parts as mp
import parts as pt
from build import COL, flat, mirror_x, once, overlaps
from mini_params import Mini, mini_checks

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_mini")
MOVING = ("carriage", "bar_shoe", "slide_shoes", "bar_piece", "bar_peg")
DENSITY = 1.27e-6                                           # kg/mm3, PETG
FILL = {"solid": 1.0, "strong": 0.72, "fine": 1.0, "soft": 1.0, "block": 0.34}
SETTINGS = {**full.SETTINGS, "block": "4 walls, 15% gyroid infill, 5 top and 5 bottom layers"}
BLOCKS = ("mini_frame", "mini_post", "mini_foot", "mini_ledger")


def print_setting(name):
    """The corner parts, the box and the lids print as at full size, so they feel and sound the same."""
    own = name.removeprefix("mini_")
    if own.startswith(("shell_", "lid_")) or own == name:
        return full.print_setting(own)
    if name.startswith(BLOCKS):
        return "block"
    return "solid" if name.startswith(("mini_hinge", "mini_tube", "mini_track")) else "strong"


def weight_left(name):
    """Share of a solid print's weight (EST; box, lids and "strong" from the full-size test slices)."""
    k = print_setting(name)
    return FILL[k] if k != "light" else full.LIGHT_SHELL if "shell_" in name else full.LIGHT_LID_SNAP


# ---------------------------------------------------------------- what to print
def printed_parts(p: Mini):
    """name -> (shape the way it prints, quantity, material, note). Names without mini_ are full-size parts: the corner parts
    are the same solids and can be used again in the big one."""
    keep = full_size_parts(p)
    shell = {k: v for k, v in full.shell_print_parts(p).items()}
    wall_down, neg_x_down, pos_x_down, front_down = [("x", 90)], [("y", -90)], [("y", 90)], [("x", -90)]
    rename = {"shell_rail_keyed": "mini_shell_rail", "shell_rail_hinge_keyed": "mini_shell_rail_hinge"}
    out = dict(keep)
    for n, (s, q, mat, note) in shell.items():
        if q:
            out[rename.get(n, "mini_" + n)] = (s, q, mat, note.replace("steel ", ""))
    tracks = flat(mp.track(p), [])
    out.update({
        "mini_track": (tracks, 4, "PETG", "2020 V-slot, 168 mm. Stands on its end, 8 mm brim"),
        "mini_frame_rail_R": (flat(mp.frame_rail(p), front_down), 2, "PETG", "frame, bottom right and top left"),
        "mini_frame_rail_L": (flat(mirror_x(mp.frame_rail(p)), front_down), 2, "PETG", "frame, bottom left and top right"),
        "mini_frame_mid": (flat(mp.frame_mid(p), front_down), 2, "PETG", "frame, middle of the bottom and the top"),
        "mini_frame_side": (flat(mp.frame_side(p), front_down), 2, "PETG", "frame, sides"),
        "mini_bar_piece": (flat(mp.bar_piece(p), []), 6, "PETG", "mask bar, three in each. Stands on its long edge"),
        "mini_bar_peg": (flat(mp.bar_peg(p), wall_down), 4, "PETG", "joins the pieces of a mask bar, glued"),
        "mini_tube_piece": (flat(mp.tube_piece(p), neg_x_down), 6, "PETG", "roller tube, three in each. Stands on its end"),
        "mini_tube_coupler": (flat(mp.coupler(p), neg_x_down), 2, "PETG", "joins two tube pieces, on the spring's side, glued"),
        "mini_tube_coupler_bearing": (flat(mp.coupler(p, True), pos_x_down), 2, "PETG", "the other joint, with a seat for the bearing on the axle"),
        "mini_hinge_arm": (flat(mp.mini_hinge_arm(p, 1), neg_x_down), 2, "PETG", "hinge, on the box. Prints on its edge"),
        "mini_hinge_leaf": (flat(mp.hinge_leaf(p, 1), neg_x_down), 2, "PETG", "hinge, on the ledger. Prints on its edge"),
        "mini_ledger": (flat(mp.mini_ledger(p), wall_down), 1, "PETG", "stand, carries the hinge. H2S bed"),
        "mini_post": (flat(mp.post_half(p), [("y", 90)]), 4, "PETG", "stand, two for each post. H2S bed"),
        "mini_foot": (flat(mp.foot(p), []), 2, "PETG", "stand, H2S bed"),
        "mini_prop": (flat(mp.prop(p), neg_x_down), 2, "PETG", f"holds the screen open at {p.prop_deg:.0f} degrees. H2S bed"),
        "mini_controller_plate": (flat(mp.controller_plate(p), front_down), 1, "PETG", "carries the controller behind the screen"),
    })
    return out


REUSED = ("corner_block_L", "corner_block_R", "motor_block_L", "motor_block_R", "carriage_L", "carriage_R", "bar_shoe", "roller_plug", "spring_anchor",
          "pulley_20T", "idler_20T", "bumper", "slot_fit_test", "slide_shoe")


def full_size_parts(p: Mini):
    """The corner parts, drawn by parts.py."""
    wall_down, plate_down, neg_x_down = [("x", 90)], [("y", 90)], [("y", -90)]
    cb, mb, ca = pt.corner_block(p), pt.motor_block(p), pt.carriage(p)
    return {
        "corner_block_L": (flat(mirror_x(cb), wall_down), 2, "PETG", "bottom-left and top-right"),
        "corner_block_R": (flat(cb, wall_down), 2, "PETG", "bottom-right and top-left"),
        "motor_block_L": (flat(mirror_x(mb), wall_down), 2, "PETG", "bottom-left and top-right"),
        "motor_block_R": (flat(mb, wall_down), 2, "PETG", "bottom-right and top-left"),
        "carriage_L": (flat(mirror_x(ca), []), 2, "PETG", "bottom-left and top-right"),
        "carriage_R": (flat(ca, []), 2, "PETG", "bottom-right and top-left"),
        "bar_shoe": (flat(pt.bar_shoe(p), neg_x_down), 4, "PETG", "ends of the mask bars. Don't glue them, they go on to the big one"),
        "roller_plug": (flat(pt.roller_plug(p), neg_x_down), 4, "PETG", "ends of the rollers"),
        "spring_anchor": (flat(pt.spring_anchor(p), plate_down), 2, "PETG", "holds the inner end of the spring on the axle"),
        "pulley_20T": (flat(pt.pulley(p), [("x", -90)]), 4, "PETG", "drive pulley on the motor shaft"),
        "idler_20T": (flat(pt.idler(p), [("x", -90)]), 4, "PETG", "idler for two 693ZZ bearings"),
        "bumper": (flat(pt.bumper(), []), 8, "TPU 95A", "soft end stops, 2 per track"),
        "slot_fit_test": (flat(pt.slot_fit_test(p), []), 1, "PETG", "print first, with one mini_track: it should slide in the slot with a belt end in it"),
        "slide_shoe": (flat(pt.slide_shoe(p), [("x", 90)]), 18, "PETG", "4 per carriage and 2 spare"),
    }


# ---------------------------------------------------------------- everything in its place
@once
def mini_box(p: Mini):
    """Box sections, frame and hinge arms: what the corner modules sit on."""
    rot, mir = full.placers(p)
    tray, tray_l = pt.shell_corner(p), pt.shell_corner(p, True)
    out = [("shell_corner_br", tray.val(), "printed"), ("shell_corner_bl", mir(tray_l), "printed"),
           ("shell_corner_tl", rot(tray.val()), "printed"), ("shell_corner_tr", rot(mir(tray_l)), "printed")]
    for i in (1, 2):
        out += [(f"shell_bottom_{i}", pt.shell_rail(p, i).val(), "printed"), (f"shell_top_{i}", rot(pt.shell_rail(p, i, True).val()), "printed"),
                (f"hinge_arm_{i}", rot(mp.mini_hinge_arm(p, i).val()), "steel")]
    right = [pt.shell_side(p, 0, "motor").val(), rot(mir(pt.shell_side(p, 0, "motor", True)))]
    for j in (0, 1):
        out += [(f"shell_right_{j}", right[j], "printed"), (f"shell_left_{j}", rot(right[1 - j]), "printed")]
    return out


@once
def mini_frame(p: Mini):
    rot, mir = full.placers(p)
    rail, mid, side = mp.frame_rail(p), mp.frame_mid(p).val(), mp.frame_side(p).val()
    return [("frame_rail_br", rail.val(), "frame"), ("frame_rail_bl", mir(rail), "frame"), ("frame_rail_tl", rot(rail.val()), "frame"),
            ("frame_rail_tr", rot(mir(rail)), "frame"), ("frame_mid_b", mid, "frame"), ("frame_mid_t", rot(mid), "frame"),
            ("frame_side_r", side, "frame"), ("frame_side_l", rot(side), "frame"), ("screen", pt.screen_surface(p).val(), "screen")]


@once
def mini_unit(p: Mini, top: bool, coils=False):
    """One masking unit. As at full size the spring sits in the left end of the bottom roller and the right end of the top one."""
    rot, mir = full.placers(p)
    items = []
    corner = [(n, mp.track(p), c) if n.startswith("extrusion") else (n, w, c) for n, w, c in full.corner_set(p)]
    for side in ("R", "L"):
        ends = [("roller_plug", pt.roller_plug(p), "printed"), ("roller_axle", pt.roller_axle(p, side == "L"), "steel")]
        for n, w, c in corner + ends:
            items.append((f"{'track' if n.startswith('extrusion') else n}_{side}", w.val() if side == "R" else mir(w), c))
    tubes, plain, seat = mp.roller_places(p)
    bars, pegs = mp.bar_places(p)
    items += [("spring_anchor", mir(pt.spring_anchor(p)), "printed"), ("roller_spring", mir(pt.roller_spring(p, coils, -1)), "spring"),
              ("tube_coupler", mir(plain), "printed"), ("tube_coupler_bearing", mir(seat), "printed"), ("fabric", pt.fabric_roll(p).val(), "fabric")]
    items += [(f"tube_piece_{k}", mir(w), "alu") for k, w in enumerate(tubes)]
    items += [(f"bar_piece_{k}", w.val(), "anod") for k, w in enumerate(bars)] + [(f"bar_peg_{k}", w.val(), "printed") for k, w in enumerate(pegs)]
    return [(n, rot(s), c) for n, s, c in items] if top else items


@once
def mini_fixed(p: Mini):
    """What stays put when the screen swings open."""
    rot, mir = full.placers(p)
    out = [("ledger", mp.mini_ledger(p).val(), "wood")] + [(f"hinge_leaf_{i}", rot(mp.hinge_leaf(p, i).val()), "steel") for i in p.hinge_segs]
    out += [(f"hinge_pin_{i}", rot(mp.hinge_pin(p, i).val()), "steel") for i in p.hinge_segs]
    for n, w in (("post_lower", mp.post_half(p)), ("post_upper", mp.upper_post(p)), ("foot", mp.foot(p))):
        out += [(f"{n}_r", w.val(), "wood"), (f"{n}_l", w.translate((p.W - 2 * p.post_x, 0, 0)).val(), "wood")]
    return out


def controller(p: Mini):
    """The plate and a block the size of the board with its heat sinks."""
    w, h, t = mp.CTRL_PLATE
    y = mp.CTRL_Y - 7.0 - t
    return [("controller_plate", mp.controller_plate(p).val(), "printed"),
            ("controller", pt.box(p.W / 2 - mp.BOARD[0] / 2, p.W / 2 + mp.BOARD[0] / 2, y - 3.0 - 25.0, y - 3.0, p.ring_in + mp.BOARD_UP, p.ring_in + mp.BOARD_UP + mp.BOARD[1]).val(), "motor")]


# ---------------------------------------------------------------- checks
CONTACT = [("belt", "carriage"), ("belt", "pulley_20T"), ("belt", "idler_20T"), ("idler_bearings", "idler_screw"), ("fabric", "tube_piece"),
           ("roller_plug", "roller_spring"), ("spring_anchor", "roller_spring"), ("hinge_pin", "hinge_leaf")]


def stem(n):
    """corner_block_R -> corner_block"""
    return n.rsplit("_", 1)[0] if n.rsplit("_", 1)[-1] in ("R", "L", "r", "l", "br", "bl", "tr", "tl", "b", "t", "0", "1", "2") else n


def all_items(p: Mini):
    """Everything that swings, as [(name, shape, moving mask: 0 none, 1 bottom, -1 top)], for the clash check."""
    out = [(n, s, 0) for n, s, _ in mini_box(p) + mini_frame(p) + full.covers(p) + controller(p)]
    for top in (False, True):
        out += [(("top " if top else "bottom ") + n, s, (-1 if top else 1) if stem(n) in MOVING else 0) for n, s, _ in mini_unit(p, top)]
    return out


def clash_check(p: Mini):
    """Every part against every other one in the whole machine, parked, at the scope preset and at full travel."""
    ok, out = {frozenset(c) for c in CONTACT}, []
    items = all_items(p) + [(n, s, 0) for n, s, _ in mini_fixed(p)]
    for k, t in enumerate((0.0, p.travel, p.travel_max)):
        now = [(n, s.translate(cq.Vector(0, 0, m * t)) if m else s, m) for n, s, m in items]
        bbs = [s.BoundingBox() for _, s, _ in now]
        for i, j in itertools.combinations(range(len(now)), 2):
            (a, sa, ma), (b, sb, mb) = now[i], now[j]
            if (k and ma == mb) or full.bb_apart(bbs[i], bbs[j]):
                continue
            if frozenset((stem(a.split(" ")[-1]), stem(b.split(" ")[-1]))) in ok:
                continue
            v = sum(x.Volume() for x in cq.Workplane(obj=sa).intersect(cq.Workplane(obj=sb)).solids().vals())
            if v > 0.05:
                out.append((f"{a} (travel {t:.0f})", b, v))
    return len(items), out


def swing_check(p: Mini):
    """Everything that swings, against the ledger, the hinge leaves, the posts and the feet, and the props in their place at the end."""
    wp = lambda s: cq.Workplane(obj=s)
    still, out = [(n, s) for n, s, _ in mini_fixed(p) if not n.startswith("hinge_pin")], []
    moving = [(n, s) for n, s, _ in all_items(p)]
    for deg in (1, 3, 6, 10, 15, 22, 30, 45, 60, 75, 90):
        fixed = list(still)
        if deg == 1:                                        # the props don't swing, so once is enough for them and the feet
            for s, t in itertools.product((mp.prop(p),), (n for n in still if n[0].startswith(("foot", "post")))):
                v = sum(x.Volume() for x in s.intersect(wp(t[1])).solids().vals())
                if v > 0.05:
                    out.append(("prop in its groove", t[0], v))
        if deg == p.prop_deg:
            _, mir = full.placers(p)
            fixed += [("prop_r", mp.prop(p).val()), ("prop_l", mir(mp.prop(p)))]
        for n, s in moving:
            y0, y1, z0, z1 = full.swung_box(s.BoundingBox(), p, deg)
            for fn, f in fixed:
                b = f.BoundingBox()
                if y1 < b.ymin or b.ymax < y0 or z1 < b.zmin or b.zmax < z0:
                    continue
                v = sum(x.Volume() for x in wp(full.swing(s, p, deg)).intersect(wp(f)).solids().vals())
                if v > 0.05:
                    out.append((f"{n} at {deg} deg", fn, v))
    return out


def corner_base(p: Mini, left=False):
    """Parts near the bottom-right corner under the names the full-size checks use. left: the bottom-left corner, mirrored."""
    clip = pt.box(-300, 250, -200, 200, -300, 300)
    _, mir = full.placers(p)
    join = lambda ss: cq.Workplane(obj=cq.Compound.makeCompound([x for s in ss for x in (mir(cq.Workplane(obj=s)) if left else s).Solids()])).intersect(clip)
    box = {n: s for n, s, _ in mini_box(p) + mini_frame(p) + full.covers(p)}
    tubes, _, _ = mp.roller_places(p)
    side, far = ("left", "bl") if left else ("right", "br")
    base = {n: w for n, w, _ in full.corner_set(p)}
    base.update({"extrusion_2020x400": mp.track(p), "roller_plug": pt.roller_plug(p), "roller_axle": pt.roller_axle(p).intersect(clip),
                 "roller_spring": pt.roller_spring(p, False).intersect(clip), "fabric": pt.fabric_roll(p).intersect(clip),
                 "roller_tube": pt.together(tubes).intersect(clip), "hem_bar": pt.together(mp.bar_places(p)[0]).intersect(clip),
                 "frame": join([box[f"frame_rail_{far}"], box["frame_side_" + side[0]]]), "screen": join([box["screen"]]),
                 "shell_corner": join([box[f"shell_corner_{far}"]]), "shell_rail": join([box[f"shell_bottom_{2 if left else 1}"]]),
                 "shell_side_motor": join([box[f"shell_{side}_0"]]), "shell_side": join([box[f"shell_{side}_1"]]),
                 "box_front": join([box[f"lid_bottom_{2 if left else 0}"]]), "side_trim": join([box[f"lid_{side}_{k}"] for k in (0, 1)])})
    nowhere = pt.box(900, 901, 900, 901, 900, 901)          # the frame stands in for both of these
    return dict(base, tube_ring=nowhere, ring_brace=nowhere)


def joints_check(p: Mini, base):
    """The printed joints going together, in the order of the build steps: frame, box sections, lids."""
    wp = lambda s: cq.Workplane(obj=s)
    box = {n: wp(s) for n, s, _ in mini_box(p) + mini_frame(p) + full.covers(p)}
    out = []
    steps = (0.5, 2.0, 5.0, 12.0, 25.0, 40.0, 57.0)
    go = lambda a, others, way, what: [out.extend(overlaps([(a, box[a].translate((0, way * dy, 0)))], [(o, box[o]) for o in others], f", {what}, {dy:g} mm to go")) for dy in steps]
    go("frame_mid_b", ("frame_rail_br", "frame_rail_bl"), 1, "frame")
    go("frame_side_r", ("frame_rail_br", "frame_rail_tr"), 1, "frame")
    for a, b in (("shell_bottom_1", "shell_corner_br"), ("shell_bottom_2", "shell_bottom_1"), ("shell_corner_bl", "shell_bottom_2"),
                 ("shell_right_1", "shell_right_0"), ("shell_right_0", "shell_corner_br"), ("shell_corner_tr", "shell_right_1")):
        # which of the two slides in from the front depends on which one carries the keys: one of the ways has to be free
        n0 = len(out)
        go(a, (b,), 1, "box")
        first = out[n0:]
        del out[n0:]
        if first:
            go(a, (b,), -1, "box")
    go("frame_rail_br", ("shell_corner_br", "shell_bottom_1"), 1, "frame into the box")
    still = [(n, w) for n, w in base.items() if n not in ("box_front", "side_trim", "wall")]
    strips = {"bottom lids": ("x", pt.lid_rail, pt.lid_rail_x(p)[:2]), "side lids": ("z", pt.lid_side, pt.lid_side_z(p))}
    for name, (axis, make, row) in strips.items():
        stiff = [(name, make(p, *r, clips=False)) for r in row]
        bent = [(name + ", bent finger", w) for r in row for w in pt.bent_clips(p, axis, *r)]
        other = [("side_trim", base["side_trim"])] if axis == "x" else [("box_front", base["box_front"])]
        for dy in (0.0, 0.2, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0, 16.0, 20.0, 24.0):
            out += overlaps([(n, w.translate((0, dy, 0))) for n, w in stiff + bent], still + other, f", {dy:g} mm off")
    return out


def screw_check(p: Mini):
    """Screws and nuts of the mini-only parts: shanks have to hit their pilot holes, heads and tools have to be free."""
    rot, mir = full.placers(p)
    box = {n: cq.Workplane(obj=s) for n, s, _ in mini_box(p) + mini_frame(p) + mini_fixed(p) + full.covers(p) + controller(p)}
    for n, s, _ in mini_unit(p, False) + [(f"top {n}", s, c) for n, s, c in mini_unit(p, True)]:
        box[n] = cq.Workplane(obj=s)
    shank = lambda axis, c, a0, a1, d=3.1: cyl(axis, c, d / 2, *sorted((a0, a1)))
    cyl = pt.cyl
    ys, y0 = p.y_shell, p.y_shell - p.shell_t
    items, zt = [], p.rib_inset + p.ring_w / 2
    for i in range(3):                                      # box to frame, bottom; the top is the same turned
        for x in pt.rail_holes(p, i)[0]:
            items.append((f"#8 x 1/2 into the bottom frame, x {x:.0f}", shank("y", (x, zt), y0, y0 + 12.7), None))
    for z in pt.side_holes(p, 0, "motor")[0]:
        for zz in (z, p.H - z):
            items.append((f"#8 x 1/2 into the side frame, z {zz:.0f}", shank("y", (zt, zz), y0, y0 + 12.7), None))
    for i in p.hinge_segs:
        xm = sum(pt.rail_x(p, i)) / 2
        for dx, dz in itertools.product((-10.0, 10.0), (-6.0, 6.0)):
            s = shank("y", (xm + dx, zt + dz), ys - p.hinge_arm_t, ys - p.hinge_arm_t + 12.7)
            items.append((f"#8 x 1/2 hinge arm {i}", cq.Workplane(obj=rot(s.val())), None))
        for x in pt.rail_holes(p, i, True)[0]:
            s = shank("y", (x, zt), y0, y0 + 12.7)
            items.append((f"#8 x 1/2 into the top frame {i}", cq.Workplane(obj=rot(s.val())), None))
        for x in mp.leaf_screw_x(p, i):
            z1 = p.H - p.z_ledger + p.leaf_t
            items.append((f"#8 x 1/2 hinge leaf {i}", cq.Workplane(obj=rot(shank("z", (x, mp.leaf_screw_y(p)), z1, z1 - 12.7).val())), None))
        for what, s, _ in pt.hinge_fasteners(p, i):
            items.append((f"hinge arm {i}, {what.strip()}", cq.Workplane(obj=rot(s.val())), None))
    for x in (p.post_x, p.W - p.post_x):
        for s in (-1, 1):
            z, yb = p.z_ledger + p.ledger_w / 2 + s * p.z_post_hole, p.y_real_wall - 6.0
            items.append((f"#8 x 1/2 post to ledger, x {x:.0f}", shank("y", (x, z), yb, yb + 12.7), None))
            items.append(("  its head and driver", cyl("y", (x, z), 4.2, yb - 120, yb - 0.01), None))
        for s, way in ((10.0, 1), (-10.0, -1)):
            ya, yb = p.y_post
            a = ya + 5.0 if way > 0 else yb - 5.0
            items.append((f"M4 x 30 in the lap of a post, x {x:.0f}", cyl("y", (x, p.z_lap + s), 2.0, *sorted((a, a + way * 30.0))), None))
            items.append(("  its head", cyl("y", (x, p.z_lap + s), 3.5, *sorted((a - way * 4.0, a - way * 0.01))), None))
            b = a + way * 30.0
            items.append(("  its nut", pt.hexprism("y", (x, p.z_lap + s), 7.0, *sorted((b, b - way * 3.2))), None))
    for dx in mp.CTRL_X:
        items.append(("#8 x 1/2 controller plate", shank("z", (p.W / 2 + dx, mp.CTRL_Y), p.ring_in + 4.0, p.ring_in + 4.0 - 12.7), None))
    # a 13 mm socket (18.6 mm outside) over the last nut on the axle, through the open end of the tube
    sock = cyl("x", (p.y_roller, p.z_roller), 9.3, pt.axle_ring_x(p) + p.bearing_w + 1.2, p.W - p.x_tube_end + 50.0)
    items.append(("socket for the last nut on an axle", cq.Workplane(obj=mir(sock)), ("roller_axle", "roller_plug", "corner_block", "track", "belt", "carriage", "shell", "lid", "motor", "pulley", "idler", "slide", "bar_shoe")))
    bad = []
    for what, s, skip in items:
        b = s.val().BoundingBox()
        for n, w in box.items():
            if (skip and any(k in n for k in skip)) or full.bb_apart(b, w.val().BoundingBox()):
                continue
            v = sum(k.Volume() for k in s.intersect(w).solids().vals())
            if v > 0.05:
                bad.append((what.strip(), n, v))
    return len(items), bad


def masses(p: Mini, parts):
    """(kg of each print, total filament in kg)."""
    m = {n: s.Volume() * DENSITY * weight_left(n) for n, (s, q, *_) in parts.items()}
    return m, sum(m[n] * parts[n][1] for n in m)


def swinging(p: Mini):
    """(kg that swing, height of their center)."""
    items = [(0.28 * 4 + 0.1, p.H / 2), (0.12, 60.0)]       # motors, belts, screws and bearings; the controller
    items += [(0.35, p.z_roller), (0.35, p.H - p.z_roller)]                             # axle, spring, bearings and fabric
    for n, s, c in mini_box(p) + mini_frame(p) + full.covers(p) + mini_unit(p, False) + mini_unit(p, True):
        k = stem(n)
        fill = 0.34 if k.startswith("frame") else 1.0 if k.startswith(("shell_corner", "shell_right", "shell_left", "track", "tube_piece")) else 0.65
        if c in ("steel", "spring", "motor", "belt", "fabric", "screen") and k != "hinge_arm":
            continue
        b = s.BoundingBox()
        items.append((s.Volume() * DENSITY * fill, (b.zmin + b.zmax) / 2))
    m = sum(a for a, _ in items)
    return m, sum(a * z for a, z in items) / m


# ---------------------------------------------------------------- output
def assembly(p: Mini):
    """All of it in one STEP, turned like the full-size one: Front is the view from the seats."""
    a, turn = cq.Assembly(name="belt_lift_mini"), cq.Location(cq.Vector(p.W, 0, 0), cq.Vector(0, 0, 1), 180)
    groups = {"bottom_unit": mini_unit(p, False), "top_unit": mini_unit(p, True), "lids": full.covers(p), "box": mini_box(p), "frame": mini_frame(p),
              "electronics": controller(p), "stand": mini_fixed(p)}
    for g, items in groups.items():
        sub = cq.Assembly(name=g)
        for n, s, c in items:
            sub.add(s, name=n, color=COL[c])
        a.add(sub, loc=turn)
    a.save(os.path.join(OUT, "belt_lift_mini_assembly.step"))


def export(p: Mini, parts):
    for k in ("stl", "step", "3mf"):
        os.makedirs(os.path.join(OUT, k), exist_ok=True)
    kg, total = masses(p, parts)
    rows = []
    for name, (shape, qty, mat, note) in parts.items():
        assert shape.isValid(), name
        for k in ("stl", "3mf"):
            cq.exporters.export(shape, os.path.join(OUT, k, f"{name}.{k}"), tolerance=0.02, angularTolerance=0.15)
        cq.exporters.export(shape, os.path.join(OUT, "step", f"{name}.step"))
        bb = shape.BoundingBox()
        rows.append((name, qty, mat, print_setting(name), f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}", f"{kg[name] * qty * 1000:.0f}", note))
    own = lambda r: r[0].startswith("mini_")
    with open(os.path.join(OUT, "parts_list.md"), "w") as f:
        f.write(f"# Small test version, parts to print\n\n{len(rows)} parts, {sum(r[1] for r in rows)} pieces, about {total:.1f} kg of PETG (EST).\n")
        for title, pick in (("Corner parts, the same as at full size: they can move on to the big one", lambda r: not own(r)), ("Parts only for the small version", own)):
            f.write(f"\n## {title}\n\n| Part | Qty | Material | Print setting | Print size (mm) | Filament, all of them (g, EST) | Note |\n|---|---|---|---|---|---|---|\n")
            for r in filter(pick, rows):
                f.write("| " + " | ".join(str(c) for c in r) + " |\n")
        f.write("\n## Print settings\n\n0.4 mm nozzle, 0.2 mm layers unless it says otherwise.\n\n| Print setting | What to set | Pieces |\n|---|---|---|\n")
        for k, what in SETTINGS.items():
            f.write(f"| {k} | {what} | {sum(r[1] for r in rows if r[3] == k)} |\n")
    return rows, total


def pack(rows):
    sheet = [f"Belt lift, small test version: {len(rows)} parts, {sum(r[1] for r in rows)} pieces", "",
             "Each folder is one print setting. 0.4 mm nozzle, 0.2 mm layers, black PETG unless it says otherwise.",
             "The files lie the way they print. Supports only for the motor blocks, from the build plate.",
             "Brim on mini_track (8 mm), the mini_shell_* sections and the frame (5 mm).", "",
             "Print first: slot_fit_test, one mini_track, one slide_shoe. Then one roller_plug with one mini_tube_piece."]
    with zipfile.ZipFile(os.path.join(OUT, "belt_lift_mini_print_files.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for k, what in SETTINGS.items():
            sheet += ["", f"{k}: {what}"]
            for r in (r for r in rows if r[3] == k):
                sheet.append(f"  {r[1]:3d} x {r[0]}")
                z.write(os.path.join(OUT, "3mf", f"{r[0]}.3mf"), f"belt_lift_mini/{k}/{r[0]}.3mf")
        for kind in ("stl", "step"):
            for r in rows:
                z.write(os.path.join(OUT, kind, f"{r[0]}.{kind}"), f"belt_lift_mini/{kind}/{r[0]}.{kind}")
        z.write(os.path.join(OUT, "parts_list.md"), "belt_lift_mini/parts_list.md")
        z.writestr("belt_lift_mini/how_to_print.txt", "\n".join(sheet) + "\n")


def fastener_checks(p):
    (n, a), (_, b) = (full.fastener_check(p, corner_base(p, left)) for left in (False, True))
    return n, a + b


CHECKS = {"clash": clash_check, "swing": swing_check, "fasteners": fastener_checks, "module": lambda p: full.module_check(p, corner_base(p)) + full.module_check(p, corner_base(p, True)),
          "joints": lambda p: joints_check(p, corner_base(p)), "screws": screw_check, "gaps": lambda p: full.tight_gaps(p, corner_base(p))}


def run_check(job):
    return job[0], CHECKS[job[0]](job[1])


def at_once(p: Mini):
    """All checks side by side."""
    with multiprocessing.get_context("spawn").Pool(min(len(CHECKS), os.cpu_count() or 1)) as pool:
        return dict(pool.map(run_check, [(k, p) for k in CHECKS], chunksize=1))


def main():
    printed = Mini()
    p = dataclasses.replace(printed, clip_pull=0.0)         # the checks show the lids clicked on
    os.makedirs(OUT, exist_ok=True)
    mass, zc = swinging(p)
    table = mini_checks(printed, mass, zc)
    bad = [n for n, _, ok, _ in table if not ok]
    lines = ["# Small test version, design check (generated by build_mini.py)", "",
             f"Picture {p.W:.0f} x {p.H:.0f} mm ({p.diag_in:.1f} in), outside {p.W - 2 * p.x_out:.0f} x {p.H - 2 * p.z_out:.0f} mm, masks to {p.aspect_scope}:1.", "",
             "| Check | Value | Pass | Note |", "|---|---|---|---|"]
    lines += [f"| {n} | {v} | {'yes' if ok else 'NO'} | {note} |" for n, v, ok, note in table]

    def report(title, problems):
        lines.append(f"\n{title}: " + ("all clear." if not problems else ""))
        for a, b, v in problems:
            lines.append(f"- CLASH: {a} / {b}, {v:.2f} mm3")
        bad.extend(problems)
        print(lines[-1 - len(problems)].strip(), flush=True)
        for a, b, v in problems[:40]:
            print(f"   {a} / {b}, {v:.2f} mm3", flush=True)
    results = at_once(p)
    n, c = results["clash"]
    report(f"Every part against every other one, {n} parts, parked, at the scope preset and at full travel ({p.travel_max:.0f} mm)", c)
    report("Swung open to 90 degrees past the ledger, the posts and the feet, props in place at 60", results["swing"])
    k, c = results["fasteners"]
    report(f"Full-size corner fasteners, {k} screw heads, nuts, tool paths and the way in and out for the roller, both corners", c)
    report("Corner module dropping into the box, both corners", results["module"])
    report("Printed joints going together, lids coming off", results["joints"])
    k, c = results["screws"]
    report(f"Screws of the small version, {k} of them", c)
    gaps = results["gaps"]
    lines.append("\nTightest running gaps: " + ", ".join(f"{m} to {f} {d:.1f} mm" for d, m, f, t in gaps[:6]) + ".")
    if "--check" not in sys.argv:
        parts = printed_parts(printed)
        rows, total = export(printed, parts)
        if "--zip" in sys.argv:
            pack(rows)
        assembly(p)
        print(f"{len(rows)} parts, {sum(r[1] for r in rows)} pieces, {total:.1f} kg")
    with open(os.path.join(OUT, "design_check.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(l for l in lines if l.startswith("|") or l.startswith("\nTight")))
    print("PROBLEMS" if bad else "all good", len(bad))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
