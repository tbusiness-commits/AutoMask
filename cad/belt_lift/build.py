"""Build every output: printable STL + 3MF + STEP per part (laid flat for printing),
a full assembly STEP of both units, a clearance check and the design check sheet.

    pip install cadquery==2.8.0
    python build.py                 # both versions: the bolted one in out/, printed joints in out_printed_joints/
    python build.py joints=printed  # only one of them (or joints=bolted)
    python build.py --no-assy       # parts only (fast)
    python build.py --zip           # also pack the print files, one folder for each print setting

Change dimensions in params.py, then run again.
"""
import dataclasses
import itertools
import math
import os
import subprocess
import sys
import textwrap
import zipfile

import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as pt  # noqa: E402
from params import P, checks, ring_cuts, roller_weight, sticks, strip_cuts, tube_joint  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


# How to slice each part (README, "Print settings"), and the share of a solid print's weight that is left at the light
# setting, from test slices: box sections, lids, lids that click on
SETTINGS = {
    "solid": "4 walls, 100% infill",
    "light": "3 walls, 15% gyroid infill, 4 top and 4 bottom layers",
    "strong": "4 walls, 40% gyroid infill",
    "fine": "0.12 mm layers, 4 walls, 100% infill, Arachne wall generator",
    "soft": "TPU 95A, 100% infill",
}
LIGHT_SHELL, LIGHT_LID, LIGHT_LID_SNAP = 0.79, 0.65, 0.69


def print_setting(name):
    """Which of the SETTINGS a printed part takes."""
    if name.startswith(("shell_corner", "shell_side_motor")):       # the sections that carry the corner and motor blocks
        return "solid"
    if name.startswith(("shell_", "lid_", "test_", "bar_core", "glue_")):
        return "light"
    if name.startswith(("pulley", "idler")):
        return "fine"
    return "soft" if name == "bumper" else "strong"


def once(fn):
    """Keep the result for the same dimensions: the big part lists are used by several checks."""
    kept = {}

    def wrapped(p, *args):
        key = (repr(p), args)
        if key not in kept:
            kept[key] = fn(p, *args)
        return list(kept[key])
    return wrapped


def flat(wp, rot):
    """Turn a part to its print orientation and put it on z = 0 at the origin."""
    s = wp.val()
    for axis, ang in rot:
        v = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
        s = s.rotate((0, 0, 0), v, ang)
    bb = s.BoundingBox()
    return s.translate(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def mirror_x(wp):
    return wp.mirror("YZ")


def shell_print_parts(p: P):
    """Box sections print back down, lids face down: no supports. What has printed joints is named for them (shell_*_keyed,
    lid_*_snap), so the files of the two versions can't be mixed up."""
    back_down, face_down = [("x", 90)], [("x", -90)]
    shell = lambda name, hand="": "shell_" + name + ("_keyed" if p.keyed else "") + hand
    lid = lambda name, hand="": "lid_" + name + ("_snap" if p.keyed else "") + hand
    tray, mot = pt.shell_corner(p), pt.shell_side(p, p.motor_seg, "motor")
    tray_l, mot_l = (pt.shell_corner(p, True), pt.shell_side(p, p.motor_seg, "motor", True)) if p.keyed else (tray, mot)
    kinds = [pt.side_kind(p, j) for j in range(p.n_side)]
    nh = len(p.hinge_segs) if p.flip else 0
    lr, ls = pt.lid_rail_x(p), pt.lid_side_z(p)
    nlr, nls = len(p.inserts(p.grow_w, p.lid_ins_max)), len(p.inserts(p.grow_h, p.lid_ins_max))
    out = {
        shell("corner", "_L"): (flat(mirror_x(tray_l), back_down), 2, "PETG", "bottom-left and top-right, holds a corner block"),
        shell("corner", "_R"): (flat(tray, back_down), 2, "PETG", "bottom-right and top-left, holds a corner block"),
        shell("rail"): (flat(pt.shell_rail(p), back_down), 2 * (p.n_rail0 - 2) - nh, "PETG", "top and bottom box sections"),
    }
    if nh:
        out[shell("rail_hinge")] = (flat(pt.shell_rail(p, p.hinge_segs[0], True), back_down), nh, "PETG", "top sections with a slot for a steel hinge arm")
    out.update({
        shell("side_motor", "_L"): (flat(mirror_x(mot_l), back_down), 2, "PETG", "bottom-left and top-right, holds a motor block"),
        shell("side_motor", "_R"): (flat(mot, back_down), 2, "PETG", "bottom-right and top-left, holds a motor block"),
        shell("side"): (flat(pt.shell_side(p), back_down), 2 * kinds.count("plain"), "PETG", "side box sections next to the corners"),
    })
    if "post" in kinds:
        out[shell("side_post")] = (flat(pt.shell_side(p, p.n_side - 1 - kinds[::-1].index("post"), "post"), back_down), 2 * (kinds.count("post") - p.n_side + p.n_side0), "PETG",
                                   "middle side sections, with a rest for the lid")
    for name, make, row, extra, what in (("rail", pt.lid_rail, lr, nlr, "top and bottom front lids"), ("side", pt.lid_side, ls, nls, "side front lids")):
        ends = 2 if p.keyed else 0                                  # a strip that clicks together ends in a lid with no slot and one with no key
        if ends:
            out[lid(name, "_R")] = (flat(make(p, *row[0]), face_down), 2, "PETG", f"{what}, the end at the bottom-right and top-left corners")
        out[lid(name)] = (flat(make(p, *row[ends // 2]), face_down), 2 * (len(row) - extra - ends), "PETG", what + (", between the ends" if ends else ""))
        if ends:
            out[lid(name, "_L")] = (flat(make(p, *row[-1]), face_down), 2, "PETG", f"{what}, the end at the bottom-left and top-right corners")
    if p.grow_w:
        i, k = p.n_rail0 - 4, math.ceil((len(lr) - nlr) / 2)
        out[shell("rail_insert")] = (flat(pt.shell_rail(p, i), back_down), 2 * (p.n_rail - p.n_rail0), "PETG", "upgrade: goes into the middle of the top and the bottom")
        out[lid("rail_insert")] = (flat(pt.lid_rail(p, *lr[k]), face_down), 2 * nlr, "PETG", "upgrade: lid for the top and bottom inserts")
    if p.grow_h:
        j, k = 2, (len(ls) - nls) // 2
        out[shell("side_insert")] = (flat(pt.shell_side(p, j, "post"), back_down), 2 * (p.n_side - p.n_side0), "PETG", "upgrade: goes into the middle of each side")
        out[lid("side_insert")] = (flat(pt.lid_side(p, *ls[k]), face_down), 2 * nls, "PETG", "upgrade: lid for the side inserts")
    return out


def joint_tests(p: P):
    """Short pieces cut from the real parts, to try the printed joints on before printing the rest: the two ends of a box
    section, and the two ends of a lid with a spring finger on each."""
    if not p.keyed:
        return {}
    (a0, a1), (b0, b1) = pt.rail_x(p, 1), pt.lid_rail_x(p)[1]
    section, lid, n = pt.shell_rail(p), pt.lid_rail(p, b0, b1), 60.0
    piece = lambda w, u0, u1: w.intersect(pt.box(u0, u1, -200, 200, -200, 200))
    return {"test_box_key": (flat(piece(section, a1 - 40, a1 + 20), [("x", 90)]), 1, "PETG", "print first: end of a box section with its keys"),
            "test_box_slot": (flat(piece(section, a0 - 1, a0 + 40), [("x", 90)]), 1, "PETG", "print first: the other end, with the slots. Both together take the lid pieces"),
            "test_lid_key": (flat(piece(lid, b1 - n, b1 + 20), [("x", -90)]), 1, "PETG", "print first: end of a lid with its key and a spring finger"),
            "test_lid_slot": (flat(piece(lid, b0 - 1, b0 + n), [("x", -90)]), 1, "PETG", "print first: the other end of a lid, with the slot")}


def glue_up_parts(p: P):
    """Tools for gluing the mask bars. They are used once for each bar and stay out of the finished screen."""
    n = p.cradles
    out = {f"glue_cradle_{k + 1}": (flat(pt.glue_cradle(p, k), []), 1 if 2 * k == n - 1 else 2, "PETG",
                                    "tool: holds a mask bar in its bow while the glue sets, number from either end") for k in range((n + 1) // 2)}
    return {**out, "glue_wedge": (flat(pt.glue_wedge(p), []), n, "PETG", "tool: presses the bar against the cradle's wall")}


def printed_parts(p: P):
    """name -> (shape in print orientation, quantity, material, note)."""
    cb = pt.corner_block(p)
    mb = pt.motor_block(p)
    ca = pt.carriage(p)
    fit = pt.slot_fit_test(p)
    wall_down = [("x", 90)]
    plate_down = [("y", 90)]
    neg_x_down = [("y", -90)]
    return {
        # left and right as seen from the room; the model is built at the bottom-right corner
        "corner_block_L": (flat(mirror_x(cb), wall_down), 2, "PETG", "bottom-left and top-right"),
        "corner_block_R": (flat(cb, wall_down), 2, "PETG", "bottom-right and top-left"),
        "motor_block_L": (flat(mirror_x(mb), wall_down), 2, "PETG", "bottom-left and top-right"),
        "motor_block_R": (flat(mb, wall_down), 2, "PETG", "bottom-right and top-left"),
        # carriage stands on its end: the arms, head and slot surfaces print as one clean outline
        "carriage_L": (flat(mirror_x(ca), []), 2, "PETG", "bottom-left and top-right"),
        "carriage_R": (flat(ca, []), 2, "PETG", "bottom-right and top-left"),
        "bar_shoe": (flat(pt.bar_shoe(p), neg_x_down), 4, "PETG", "same part at all four bar ends"),
        **{n: (flat(w, []), 2 * k, "PETG", note) for n, (w, k, note) in pt.bar_core_set(p).items()},
        **glue_up_parts(p),
        "roller_plug": (flat(pt.roller_plug(p), neg_x_down), 4, "PETG", "tube end with its bearing and the spring's cone, same part at all four roller ends"),
        "spring_anchor": (flat(pt.spring_anchor(p), plate_down), 2, "PETG", "holds the inner end of the spring on the axle"),
        "axle_ring": (flat(pt.axle_ring(p), neg_x_down), 2, "PETG", "carries the inner end of the axle in the tube"),
        **({"roller_joint": (flat(pt.roller_joint(p)[0], neg_x_down), 2, "PETG", "joins the two pieces of a roller tube, with four strips glued in")} if tube_joint(p) else {}),
        # belt pulleys stand on their flat side, so the teeth are drawn by the outer wall and nothing needs support
        "pulley_20T": (flat(pt.pulley(p), [("x", -90)]), 4, "PETG", "GT2 drive pulley on the motor shaft, same part at all four corners"),
        "idler_20T": (flat(pt.idler(p), [("x", -90)]), 4, "PETG", "GT2 idler for two 693ZZ bearings, same part at all four corners"),
        "bumper": (flat(pt.bumper(), []), 8, "TPU 95A", "soft end stops, 2 per track"),
        **shell_print_parts(p),
        **({"tube_plug": (flat(pt.tube_plug(p), []), len(pt.tube_plugs(p)), "PETG", "joins the pieces of the aluminum tube ring")} if pt.tube_plugs(p) else {}),
        **joint_tests(p),
        "slot_fit_test": (flat(fit, []), 1, "PETG", "print first, test in your V-slot"),
        "slide_shoe": (flat(pt.slide_shoe(p), [("x", 90)]), 18, "iglidur i180 or PETG", "4 per carriage + 2 spare; test one in the front slot first"),
    }


def box_hardware(p: P):
    """Cut list and fasteners for the printed box, counted from the model. (qty, item, where)"""
    nr, ns = p.n_rail, p.n_side
    rail, side = ring_cuts(p)
    mm = lambda cuts: " + ".join(f"{c:.0f}" for c in cuts)
    na = len(p.hinge_segs) if p.flip else 0
    corner, plain, arm = (len(pt.rail_holes(p, *a)[0]) for a in ((0,), (1,), (1, True)))
    tube = 4 * corner + (2 * (nr - 2) - na) * plain + na * arm + 2 * sum(len(pt.side_holes(p, j, pt.side_kind(p, j))[0]) for j in range(ns))
    lid_r = 2 * (2 * len(pt.rail_lid_screws(p, 0)) + sum(len(pt.rail_lid_screws(p, i)) for i in range(1, nr - 1)))
    lid_s = 2 * (sum(len(pt.side_lid_screws(p, j)) for j in range(ns)) + 2)
    leg1, leg2 = p.ring_in - p.z_out + p.hinge_arm_t, p.y_pivot - p.knuckle_r - (p.y_shell - p.hinge_arm_t)
    rows = [
        (2, f"Aluminum tube 1 x 1.5 x 0.062 in, {mm(rail)} mm", f"ring, top and bottom ({sum(rail):.0f} mm each once joined)"),
        (2, f"Aluminum tube 1 x 1.5 x 0.062 in, {mm(side)} mm", f"ring, sides ({sum(side):.0f} mm each once joined, between the other two), short piece at the bottom; "
         f"drill two 12 mm cable holes through each, {pt.wire_zs(p)[0] - p.ring_in:.0f} and {pt.wire_zs(p)[1] - p.ring_in:.0f} mm from the bottom end"),
        (4 * len(pt.tube_plugs(p)), "#8 x 1/2 in flat head self-drilling screw", "through the tubes' inner face into the joint plugs, 20 and 60 mm each side of the joint"),
        (4, "4 in steel corner brace", "inside corners of the ring"),
        (16, "#10 x 3/4 in self-drilling screw, pan or hex washer head", "corner braces to the ring"),
        (tube, "#8 x 1/2 in flat head self-drilling screw", "box sections to the ring, from behind"),
        (2 * nr + 2 * ns, "#8 x 2 in pan head wood screw", "ring to the screen frame, from behind (drill 4.5 mm through the tube)"),
        *([] if p.keyed else [(2 * (nr - 1) * len(pt.rail_bolts(p)) + 2 * (ns + 1) * len(pt.SIDE_BOLTS), "M4 x 16 socket head, nut, 2 washers", "section to section")]),
        (4 * 4, "M4 x 10 flat head and nut", "corner blocks to the box, from behind"),
        (4 * 3, "M4 x 16 flat head, washer and nut", "motor blocks to the box, from behind"),
        (lid_r + lid_s, "M3 x 8 flat head", ("ends of the lid strips" if p.keyed else "lids") + ", through the outer wall (drill 2.5 mm into the lid flange)"),
        *([] if p.keyed else [(2 * (len(pt.lid_rail_x(p)) - 1) * len(pt.lid_rail_bolts(p)) + 2 * (len(pt.lid_side_z(p)) - 1), "M3 x 10 and nut", "lid piece to lid piece")]),
    ]
    if na:
        rows += [(na, f"Steel flat bar 1/8 x 1-1/2 in, bent 90 deg into {leg1:.0f} and {leg2:.0f} mm legs (outside sizes)", "hinge arms"),
                 (4 * na, "#10 x 3/4 in flat head self-drilling screw", "hinge arms to the ring"),
                 (2 * na, "M4 x 12 flat head and nut", "hinge leaf, arm and box, from outside into the trapped nuts"),
                 (len(p.hinge_spans), "Piano hinge 1-1/2 x 30 in, steel", "hinge arms to the wall ledger")]
    return rows


def cut_list(p: P):
    """What to saw for the mask bars, the rollers and the ring. (qty, item, where)"""
    rows = [(n, f"6061-T6511 flat bar 3/16 x 1/2 in, {c:.1f} mm", what) for n, c, what in strip_cuts(p)]
    x = tube_joint(p)
    rows += [(2, f"Rollease RTEA5T14 roller tube, {c:.0f} mm", w) for c, w in
             (((x, "rollers, spring end"), (p.tube_len - x, "rollers, plain end")) if x else ((p.tube_len, "rollers"),))]
    return rows


def sticks_to_buy(p: P):
    rail, side = ring_cuts(p)
    strips = [c for n, c, _ in strip_cuts(p) for _ in range(n)]
    return (f"All of it comes from short stock: {sticks(2 * rail + 2 * side, 914.4)} sticks of the 1 x 1.5 in tube and "
            f"{sticks(strips, 902.0)} of the 3/16 x 1/2 in flat bar, 36 in each.")


def export_parts(p: P):
    os.makedirs(os.path.join(OUT, "stl"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "3mf"), exist_ok=True)
    rows = []
    for name, (shape, qty, mat, note) in printed_parts(p).items():
        assert shape.isValid(), name
        cq.exporters.export(shape, os.path.join(OUT, "stl", f"{name}.stl"), tolerance=0.02, angularTolerance=0.15)
        cq.exporters.export(shape, os.path.join(OUT, "step", f"{name}.step"))
        cq.exporters.export(shape, os.path.join(OUT, "3mf", f"{name}.3mf"), tolerance=0.02, angularTolerance=0.15)
        bb = shape.BoundingBox()
        rows.append((name, qty, mat, print_setting(name), f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}",
                     f"{shape.Volume() / 1000:.1f}", note))
    if p.flip:                                                      # bent from steel bar, not printed: STEP only
        cq.exporters.export(pt.hinge_arm(p, p.hinge_segs[0]), os.path.join(OUT, "step", "hinge_arm.step"))
    with open(os.path.join(OUT, "parts_list.md"), "w") as f:
        f.write("# Version with printed joints\n\nParts called `_keyed` or `_snap` only fit this version. All others are the same as in the bolted one.\n\n" if p.keyed else "")
        f.write("| Part | Qty | Material | Print setting | Print size (mm) | Volume each (cm3) | Note |\n|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write("| " + " | ".join(str(c) for c in r) + " |\n")
        f.write("\n## Print settings\n\n0.4 mm nozzle, 0.2 mm layers unless it says otherwise.\n\n| Print setting | What to set | Pieces |\n|---|---|---|\n")
        for k, what in SETTINGS.items():
            f.write(f"| {k} | {what} | {sum(r[1] for r in rows if r[3] == k)} |\n")
        for title, hw in (("Cut list for the mask bars and rollers", cut_list(p)), ("Metal and fasteners for the printed box", box_hardware(p))):
            f.write(f"\n## {title}\n\n| Qty | Item | Where |\n|---|---|---|\n")
            for r in hw:
                f.write("| " + " | ".join(str(c) for c in r) + " |\n")
        f.write(f"\n{sticks_to_buy(p)}\n")
    return rows


def pack_prints(p: P, rows):
    """Zip the print files: the 3MF files in one folder for each print setting, all STL and STEP files next to them, and a
    sheet that says how many to print and how."""
    name, pieces = "belt_lift_printed_joints" if p.keyed else "belt_lift_bolted", sum(r[1] for r in rows)
    sheet = [f"Belt lift, version with {'printed joints' if p.keyed else 'bolted joints'}, {p.diag_in:.1f} in screen: {len(rows)} parts, {pieces} pieces", "",
             "Each folder is one print setting. 0.4 mm nozzle, 0.2 mm layers, black PETG unless it says otherwise.",
             "The files lie the way they print. 5 mm brim on the long box sections (shell_*).",
             "Supports only for the motor blocks, from the build plate.", "",
             textwrap.fill("Print first: " + ", ".join(r[0] for r in rows if r[-1].startswith("print first")) + " and one slide_shoe. Then one roller_plug, "
                           "one spring_anchor, one roller_joint and one shell_rail" + ("_keyed" if p.keyed else "") + ". Try them before you print the rest "
                           "(README, \"Read before printing\").", 100)]
    with zipfile.ZipFile(os.path.join(OUT, f"{name}_print_files.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for k, what in SETTINGS.items():
            sheet += ["", f"{k}: {what}"]
            for r in (r for r in rows if r[3] == k):
                sheet.append(f"  {r[1]:3d} x {r[0]}")
                z.write(os.path.join(OUT, "3mf", f"{r[0]}.3mf"), f"{name}/{k}/{r[0]}.3mf")
        for kind in ("stl", "step"):
            for n in [r[0] for r in rows] + (["hinge_arm"] if p.flip and kind == "step" else []):
                z.write(os.path.join(OUT, kind, f"{n}.{kind}"), f"{name}/{kind}/{n}.{kind}")
        z.write(os.path.join(OUT, "parts_list.md"), f"{name}/parts_list.md")
        z.writestr(f"{name}/how_to_print.txt", "\n".join(sheet) + "\n")


def upgrade_list(p: P):
    """What a grown frame needs, next to the first build at start_w x start_h, as lines of markdown. A print counts as kept
    only if its shape comes out the same at both sizes."""
    p0 = dataclasses.replace(p, frame_w=p.start_w, frame_h=p.start_h)
    size = lambda s: (round(s.Volume(), 1), *(round(v, 2) for v in (s.BoundingBox().xlen, s.BoundingBox().ylen, s.BoundingBox().zlen)))
    old, new = printed_parts(p0), printed_parts(p)
    keep, add, change = [], [], []
    for n, (s, q, _, note) in new.items():
        tool = note.startswith(("tool", "print first"))
        if n in old and size(old[n][0]) == size(s):
            glued = {"bar_shoe": 2, "roller_joint": 2}.get(n, 0)            # glued into bars and rollers that get longer
            if not tool and old[n][1] > glued:
                keep.append(f"{old[n][1] - glued} x {n}")
            if glued:
                change.append(f"{glued} x {n}")
            if q > old[n][1]:
                add.append(f"{q - old[n][1]} x {n}")
        else:
            if not tool:
                (change if n in old or n.startswith("bar_core") else add).append(f"{q} x {n}")
    cut = lambda q: [round(c, 1) for r, n in zip(ring_cuts(q), (2, 2)) for c in r * n]
    tubes, a = cut(p), cut(p0)
    for c in a:
        if c in tubes:
            tubes.remove(c)
    x = tube_joint(p)
    return [f"# Upgrade: {p0.W:.0f} x {p0.H:.0f} mm ({p0.diag_in:.1f} in) to {p.W:.0f} x {p.H:.0f} mm ({p.diag_in:.1f} in)", "",
            f"Generated by build.py. The top and bottom grow by {p.grow_w:.1f} mm and the sides by {p.grow_h:.1f} mm.", "",
            "**Stays, printed parts:** " + ", ".join(keep) + ".", "",
            "**Stays, bought parts:** motors, tracks, belts, bearings, roller springs, axles, hinges and hinge arms, corner braces, electronics, "
            + (f"all {len(a)} ring tubes" if len(tubes) + len(a) == len(cut(p)) else "ring tubes") + ", the velvet on the lids (the new lids take the rest of it).", "",
            "**Add, printed:** " + ", ".join(add) + ".", "",
            "**Add, ring tube 1 x 1.5 x 0.062 in:** " + " + ".join(f"{c:.1f}" for c in tubes) + f" mm ({sticks(tubes, 914.4)} sticks of 36 in).", "",
            "**Replace:** both mask bars (longer, and glued to a different bow" + (", new prints " + ", ".join(change) if change else "") + f"), the mask fabric, the roller tubes (2 x " + (f"{x:.0f} and 2 x {p.tube_len - x:.0f}" if x else f"{p.tube_len:.0f}") + " mm, the old ones are glued together), "
            "the wall ledger, the screen frame and its fabric.", ""]


# ---------------------------------------------------------------- assembly
COL = {
    "printed": cq.Color(0.22, 0.24, 0.28), "alu": cq.Color(0.75, 0.76, 0.78), "motor": cq.Color(0.3, 0.3, 0.32),
    "belt": cq.Color(0.9, 0.55, 0.1), "fabric": cq.Color(0.05, 0.05, 0.05), "frame": cq.Color(0.07, 0.07, 0.08),
    "screen": cq.Color(0.95, 0.95, 0.95), "shoe": cq.Color(0.06, 0.06, 0.06), "anod": cq.Color(0.12, 0.12, 0.13),
    "velvet": cq.Color(0.07, 0.07, 0.08), "wood": cq.Color(0.55, 0.42, 0.28), "steel": cq.Color(0.45, 0.45, 0.47),
    "spring": cq.Color(0.05, 0.85, 0.35),                                           # bright on purpose: it hides inside the roller
}


def placers(p: P):
    """The two moves that turn bottom-right parts into the others: half turn (bottom to top) and left-right mirror."""
    rot = lambda s: s.rotate(cq.Vector(p.W / 2, 0, p.H / 2), cq.Vector(p.W / 2, 1, p.H / 2), 180)
    mir = lambda wp: wp.mirror("YZ", (p.W / 2, 0, 0)).val()
    return rot, mir


@once
def box_items(p: P):
    """Printed box, aluminum tube ring and hinge arms, as (name, shape, color)."""
    rot, mir = placers(p)
    tray, plain = pt.shell_corner(p), pt.shell_rail(p, 1).val()
    tray_l = pt.shell_corner(p, True) if p.keyed else tray
    items = [("shell_corner_br", tray.val(), "printed"), ("shell_corner_bl", mir(tray_l), "printed"),
             ("shell_corner_tl", rot(tray.val()), "printed"), ("shell_corner_tr", rot(mir(tray_l)), "printed")]
    hs = p.hinge_segs if p.flip else []
    hinge = pt.shell_rail(p, hs[0], True).val() if hs else None
    for i in range(1, p.n_rail - 1):
        ins = abs(p.rail_secs[i] - p.seg_rail) > 1e-6
        s = pt.shell_rail(p, i).val() if ins else plain.translate(cq.Vector(pt.rail_x(p, i)[0] - pt.rail_x(p, 1)[0], 0, 0))
        items.append((f"shell_bottom_{i}", s, "printed"))
        if i in hs:
            dx = cq.Vector(pt.rail_x(p, i)[0] - pt.rail_x(p, hs[0])[0], 0, 0)
            items += [(f"shell_top_{i}", rot(hinge.translate(dx)), "printed"),
                      (f"hinge_arm_{i}", rot(pt.hinge_arm(p, hs[0]).val().translate(dx)), "steel")]
        else:
            items.append((f"shell_top_{i}", rot(s), "printed"))
    right, left = [], []
    for j in range(p.n_side):
        k = pt.side_kind(p, j)
        if k == "motor2":                                           # the top unit's motor section
            w = pt.shell_side(p, p.n_side - 1 - j, "motor", True)
            right.append(rot(mir(w)))
            left.append(rot(w.val()))
        else:
            w = pt.shell_side(p, j, k)
            right.append(w.val())
            left.append(mir(w))
    if p.keyed:                                                     # keys go one way round the frame: the left side is the right one turned
        left = [rot(s) for s in reversed(right)]
    for j in range(p.n_side):
        items += [(f"shell_right_{j}", right[j], "printed"), (f"shell_left_{j}", left[j], "printed")]
    items += [(n, w.val(), "alu") for n, w in pt.ring_parts(p)] + [(n, w.val(), "printed") for n, w in pt.tube_plugs(p)]
    br = pt.ring_braces(p)
    items += [("ring_brace_br", br.val(), "steel"), ("ring_brace_bl", mir(br), "steel"),
              ("ring_brace_tl", rot(br.val()), "steel"), ("ring_brace_tr", rot(mir(br)), "steel")]
    return items


def flip_items(p: P):
    """What the masks and the screen are mounted on, the printed box on its tube ring, and the hinge leaves that swing
    with it. As (name, shape, color)."""
    return box_items(p) + ([("hinge_leaves_moving", pt.hinge_leaves(p, True).val(), "steel")] if p.flip else [])


def fixed_items(p: P):
    """Wall ledger and the wall-side hinge leaves with the knuckles (they stay put)."""
    if not p.flip:
        return []
    return [("wall_ledger", pt.ledger(p).val(), "wood"), ("hinge_leaves_fixed", pt.hinge_leaves(p, False).val(), "steel")]


def swing(shape, p: P, deg):
    """Turn a shape about the hinge line; positive swings the bottom toward the room."""
    return shape.rotate(cq.Vector(0, p.y_pivot, p.z_hinge), cq.Vector(1, p.y_pivot, p.z_hinge), deg)


def corner_set(p: P):
    """Everything at the bottom-right corner (seen from the room): (name, workplane, color)."""
    return [
        ("corner_block", pt.corner_block(p), "printed"), ("motor_block", pt.motor_block(p), "printed"),
        ("carriage", pt.carriage(p), "printed"), ("bar_shoe", pt.bar_shoe(p), "printed"),
        ("extrusion_2020x400", pt.extrusion(p), "anod"), ("motor_17HS16", pt.motor(p), "motor"),
        ("pulley_20T", pt.pulley(p), "printed"), ("pulley_screw", pt.pulley_screw(p), "steel"), ("idler_20T", pt.idler(p), "printed"),
        ("idler_bearings", pt.idler_axle(p)[0], "steel"), ("idler_screw", pt.idler_axle(p)[1], "steel"),
        ("slide_shoes", pt.slide_shoes(p), "shoe"),
        ("belt", pt.belt(p), "belt"),
    ]


@once
def unit(p: P, top: bool, coils=False):
    """One masking unit (two corners, bar, roller, fabric) as a list of (name, shape, color). The spring sits in the left
    end of the bottom roller, so in the right end of the top one: that is right for a right-hand wound spring. It is a
    plain sleeve unless coils is set: 150 coils make a STEP file and the checks crawl."""
    items = []
    _, mir = placers(p)
    for side in ("R", "L"):
        ends = [("roller_plug", pt.roller_plug(p), "printed"), ("roller_axle", pt.roller_axle(p, side == "L"), "steel")]
        for n, wp, c in corner_set(p) + ends:
            items.append((f"{n}_{side}", wp.val() if side == "R" else mir(wp), c))
    items += [("spring_anchor", mir(pt.spring_anchor(p)), "printed"), ("axle_ring", mir(pt.axle_ring(p)), "printed"),
              ("roller_spring", mir(pt.roller_spring(p, coils, -1)), "spring"),                # mirrored: left-hand turns right-hand
              *((n, w.val(), "printed" if n == "bar_core" else "anod") for n, w in pt.bar_pieces(p)),
              ("roller_tube", mir(pt.roller_tube(p)), "alu"), ("fabric", pt.fabric_roll(p).val(), "fabric")]
    if tube_joint(p):
        plug, strips = pt.roller_joint(p)
        items += [("roller_joint", mir(plug), "printed"), ("roller_joint_strips", mir(pt.together(strips)), "alu")]
    if top:
        items = [(n, s.rotate(cq.Vector(p.W / 2, 0, p.H / 2), cq.Vector(p.W / 2, 1, p.H / 2), 180), c)
                 for n, s, c in items]
    return items


@once
def covers(p: P):
    """The velvet-wrapped printed lids, as (name, shape, color)."""
    items = []
    rot, mir = placers(p)
    for i, (x0, x1) in enumerate(pt.lid_rail_x(p)):
        s = pt.lid_rail(p, x0, x1).val()
        items += [(f"lid_bottom_{i}", s, "velvet"), (f"lid_top_{i}", rot(s), "velvet")]
    right = [pt.lid_side(p, z0, z1) for z0, z1 in pt.lid_side_z(p)]
    left = [rot(w.val()) for w in reversed(right)] if p.keyed else [mir(w) for w in right]
    for i, w in enumerate(right):
        items += [(f"lid_right_{i}", w.val(), "velvet"), (f"lid_left_{i}", left[i], "velvet")]
    return items


def build_assembly(p: P):
    """Everything in one STEP. The model has the seats at +y; CAD programs look at a part from -y in their Front
    view, so the export is turned half a turn: Front is the view from the seats, x runs left to right from there."""
    a = cq.Assembly(name="belt_lift")
    turn = cq.Location(cq.Vector(p.W, 0, 0), cq.Vector(0, 0, 1), 180)
    for top in (False, True):
        sub = cq.Assembly(name="top_unit" if top else "bottom_unit")
        for n, s, c in unit(p, top):
            sub.add(s, name=n, color=COL[c])
        a.add(sub, loc=turn)
    cv = cq.Assembly(name="velvet_covers")
    for n, s, c in covers(p):
        cv.add(s, name=n, color=COL[c])
    a.add(cv, loc=turn)
    frame = pt.screen_frame(p)
    screen = pt.screen_surface(p)
    a.add(frame.val(), name="screen_frame_ref", color=COL["frame"], loc=turn)
    a.add(screen.val(), name="screen_ref", color=COL["screen"], loc=turn)
    for n, sh, c in flip_items(p) + fixed_items(p):
        a.add(sh, name=n, color=COL[c], loc=turn)
    os.makedirs(OUT, exist_ok=True)
    a.save(os.path.join(OUT, f"belt_lift{'_printed_joints' if p.keyed else ''}_assembly.step"))
    return a


def corner_parts(p: P):
    """Everything near the bottom-right corner, by name, for the clearance checks. The roller end is drawn with the
    spring in it, because a left-hand wound spring goes in this end."""
    clip = pt.box(-300, 250, -200, 200, -300, 500)
    join = lambda ws: cq.Workplane(obj=cq.Compound.makeCompound([s for w in ws for s in w.solids().vals()]))
    near = lambda w: w.intersect(clip)
    base = {n: wp for n, wp, _ in corner_set(p)}
    base.update({"roller_plug": pt.roller_plug(p), "roller_axle": near(pt.roller_axle(p)), "roller_spring": near(pt.roller_spring(p, False)),
                 "frame": near(pt.screen_frame(p)), "wall": pt.box(-250, 200, p.y_real_wall - 20, p.y_real_wall, -250, 450),
                 "hem_bar": near(pt.hem_bar(p)),
                 "roller_tube": near(pt.roller_tube(p)), "fabric": near(pt.fabric_roll(p)), "screen": near(pt.screen_surface(p)),
                 "shell_corner": pt.shell_corner(p), "shell_rail": near(pt.shell_rail(p, 1)),
                 "shell_side": pt.shell_side(p, 0), "shell_side_motor": pt.shell_side(p, p.motor_seg, "motor"),
                 "tube_ring": join([near(w) for n, w in pt.ring_parts(p) if n in ("tube_bottom", "tube_right")]),
                 "ring_brace": pt.ring_braces(p),
                 "box_front": pt.lid_rail(p, *pt.lid_rail_x(p)[0]),
                 "side_trim": join([pt.lid_side(p, *z) for z in pt.lid_side_z(p)[:3]])})
    return base


def roller_end_check(p: P):
    """What corner_parts leaves out: the parts deep inside the tube (spring anchor, axle ring) and the plain roller end
    with its bolt. Returns the clashes."""
    clip = pt.box(p.spr_len - 80, p.spr_len + 120, -200, 200, -200, 200)
    inner = {"spring_anchor": pt.spring_anchor(p), "axle_ring": pt.axle_ring(p), "roller_axle": pt.roller_axle(p).intersect(clip),
             "roller_tube": pt.roller_tube(p).intersect(clip), "roller_spring": pt.roller_spring(p, False).intersect(clip)}
    plain = {"roller_plug": pt.roller_plug(p), "axle_bolt": pt.roller_axle(p, False), "corner_block": pt.corner_block(p),
             "roller_tube": pt.roller_tube(p).intersect(pt.box(-100, 100, -200, 200, -200, 200))}
    ok = {frozenset(("spring_anchor", "roller_spring"))}                    # the coils stretch over the cone
    out = []
    for parts in (inner, plain):
        for a, b in itertools.combinations(parts, 2):
            v = sum(k.Volume() for k in parts[a].intersect(parts[b]).vals())
            if v > 0.05 and frozenset((a, b)) not in ok:
                out.append((a, b, v))
    return out


def joint_check(p: P):
    """The glued joints: pieces of the mask bar and its two shoes, roller joint in its tube, plugs in the ring. Nothing may
    overlap. Returns the clashes."""
    strips, splices = pt.bar_strips(p)
    shoe = pt.bar_shoe(p)
    bar = [("bar strip", w) for w in strips] + [("bar splice", w) for w in splices] + [("bar core", w) for w in pt.bar_cores(p)]
    bar += [("bar_shoe", shoe), ("bar_shoe at the other end", shoe.mirror("YZ", (p.W / 2, 0, 0)))]
    ring = pt.ring_parts(p) + pt.tube_plugs(p)
    groups = [bar, ring]
    if tube_joint(p):
        plug, flat_bars = pt.roller_joint(p)
        groups.append([("roller_joint", plug), ("roller_tube", pt.roller_tube(p))] + [("roller joint strip", w) for w in flat_bars])
    out = []
    for g in groups:
        boxes = [w.val().BoundingBox() for _, w in g]
        for i, j in itertools.combinations(range(len(g)), 2):
            if not bb_apart(boxes[i], boxes[j]):
                v = sum(k.Volume() for k in g[i][1].intersect(g[j][1]).vals())
                if v > 0.05:
                    out.append((g[i][0], g[j][0], v))
    return out


def left_corner(p: P, base):
    """corner_parts for the bottom-left corner, mirrored so that the same checks run on it. Bolted, it is the mirror image of
    the bottom-right one. With printed joints it has keys where the other has slots."""
    _, mir = placers(p)
    clip = pt.box(-300, 250, -200, 200, -300, 500)
    items = {n: s for n, s, _ in box_items(p) + covers(p)}
    back = lambda *names: cq.Workplane(obj=cq.Compound.makeCompound([k for n in names for k in mir(cq.Workplane(obj=items[n])).Solids()])).intersect(clip)
    return dict(base, shell_corner=back("shell_corner_bl"), shell_rail=back(f"shell_bottom_{p.n_rail - 2}"), shell_side=back("shell_left_0"),
                shell_side_motor=back(f"shell_left_{p.motor_seg}"), box_front=back(f"lid_bottom_{len(pt.lid_rail_x(p)) - 1}"),
                side_trim=back("lid_left_0", "lid_left_1", "lid_left_2"))


def overlaps(moved, still, what=""):
    """Solids of one list of (name, workplane) that run into those of another, as (name, name, mm3)."""
    out = []
    for m, a in moved:
        ba = a.val().BoundingBox()
        for f, b in still:
            if m != f and not bb_apart(ba, b.val().BoundingBox()):
                v = sum(k.Volume() for k in a.intersect(b).vals())
                if v > 0.05:
                    out.append((m + what, f, v))
    return out


def keyed_check(p: P, base):
    """Printed joints only. Every key sits free in its slot and every lid free on its wall, along the bottom, up the right
    side and round three corners (the rest is the same, turned). The lids come straight off with their spring fingers bent,
    past the parts behind them. A section in the middle of the bottom, and a motor section, comes out backwards between its
    neighbours, which is how an insert goes in. Then the way the strips go together. Returns (joints checked, clashes)."""
    wp = lambda s: cq.Workplane(obj=s)
    nr, lids = p.n_rail, len(pt.lid_rail_x(p))
    box = {n: wp(s) for n, s, _ in box_items(p)}
    lid = {n: wp(s) for n, s, _ in covers(p)}
    mine = [n for n in box if n.startswith(("shell_bottom", "shell_right", "shell_corner", "tube_bottom", "tube_right", "tube_plug_bottom", "tube_plug_right"))
            and n != "shell_corner_tl"] + ["shell_left_0", f"shell_top_{nr - 2}"]
    covering = [n for n in lid if n.startswith(("lid_bottom", "lid_right"))] + ["lid_left_0", f"lid_top_{lids - 1}"]
    every = [(n, box[n]) for n in mine] + [(n, lid[n]) for n in covering]
    out = []
    for k, one in enumerate(every):
        out += overlaps([one], every[k + 1:])
    joints = 2 * (p.n_rail - 1 + p.n_side + 1)
    # lids off, one strip at a time, the others still on
    still = [(n, w) for n, w in base.items() if n not in ("box_front", "side_trim", "wall")]
    strips = {"bottom lids": ("x", pt.lid_rail, pt.lid_rail_x(p)[:2]), "side lids": ("z", pt.lid_side, pt.lid_side_z(p)[:3])}
    for name, (axis, make, row) in strips.items():
        stiff = [(name, make(p, *r, clips=False)) for r in row]
        bent = [(name + ", bent finger", w) for r in row for w in pt.bent_clips(p, axis, *r)]
        other = [("side_trim", base["side_trim"])] if axis == "x" else [("box_front", base["box_front"])]
        for dy in (0.0, 0.2, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0, 16.0, 20.0, 24.0):
            out += overlaps([(n, w.translate((0, dy, 0))) for n, w in stiff + bent], still + other, f", {dy:g} mm off")
    # one section out from behind
    i, m = p.n_rail0 // 2, p.motor_seg
    for name, near in ((f"shell_bottom_{i}", (f"shell_bottom_{i - 1}", f"shell_bottom_{i + 1}")), (f"shell_right_{m}", (f"shell_right_{m - 1}", f"shell_right_{m + 1}"))):
        near = [(n, box[n]) for n in near + ("tube_bottom", "tube_right")] + [("frame", pt.screen_frame(p))]
        for dy in (1.0, 5.0, 12.0, 20.0, 30.0, 45.0, 60.0, 80.0, 95.0):
            out += overlaps([(name, box[name].translate((0, -dy, 0)))], near, f", {dy:g} mm back")
    # strips are put together on a table: a section goes down onto its neighbour from the front, a lid from behind
    for names, way, items in (([f"shell_bottom_{k}" for k in range(1, nr - 1)], 1, box), ([f"shell_right_{k}" for k in range(p.n_side)], 1, box),
                              ([f"lid_bottom_{k}" for k in range(lids)][::-1], -1, lid), ([f"lid_right_{k}" for k in range(len(pt.lid_side_z(p)))][::-1], -1, lid)):
        names = ["shell_corner_br"] + names + ["shell_corner_bl"] if names[0] == "shell_bottom_1" else names
        for a, b in list(zip(names, names[1:]))[:2] + [tuple(names[-2:])]:
            for dy in (1.0, 5.0, 12.0, 20.0, 30.0):
                out += overlaps([(b, items[b].translate((0, way * dy, 0)))], [(a, items[a])], f", {dy:g} mm to go")
    return joints, out


def module_check(p: P, base):
    """Each corner module is put together on the bench and dropped into the box from the front: move it out step by step
    and look for anything in its way. Returns the clashes."""
    module = ["corner_block", "motor_block", "extrusion_2020x400", "motor_17HS16", "pulley_20T", "pulley_screw", "idler_20T", "idler_screw", "belt", "carriage", "slide_shoes"]
    box = ["shell_corner", "shell_rail", "shell_side", "shell_side_motor", "tube_ring", "ring_brace", "frame", "screen"]
    out = []
    for dy in (1, 3, 6, 10, 15, 20, 27, 34, 42, 50, 60, 70, 80, 95):
        for m in module:
            s = base[m].translate((0, dy, 0))
            for b in box:
                if bb_apart(s.val().BoundingBox(), base[b].val().BoundingBox()):
                    continue
                v = sum(k.Volume() for k in s.intersect(base[b]).vals())
                if v > 0.05:
                    out.append((f"{m} on its way in, {dy} mm out", b, v))
    return out


def midspan_check(p: P):
    """Hinge arm, box, tube and lid against the roller and the bar in the middle of the span, with both
    sagging either way (the top unit is the bottom one turned over). Returns (items checked, clashes)."""
    if not p.flip:
        return 0, []
    i = p.hinge_segs[len(p.hinge_segs) // 2]
    x0, x1 = pt.rail_x(p, i)
    clip = pt.box(x0 - 20, x1 + 20, -200, 200, -300, 200)
    lid = [pt.lid_rail(p, *x) for x in pt.lid_rail_x(p) if x[1] > x0 - 20 and x[0] < x1 + 20]
    fixed = {"shell_rail_hinge": pt.shell_rail(p, i, True), "hinge_arm": pt.hinge_arm(p, i),
             "tube_ring": pt.ring_parts(p)[0][1].intersect(clip), "frame": pt.screen_frame(p).intersect(clip),
             "box_front": cq.Workplane(obj=cq.Compound.makeCompound([w.val() for w in lid]))}
    roll, bar = pt.fabric_roll(p).intersect(clip), pt.hem_bar(p).intersect(clip)
    bad = []
    for a, b in itertools.combinations(fixed, 2):
        v = sum(k.Volume() for k in fixed[a].intersect(fixed[b]).vals())
        if v > 0.05:
            bad.append((f"{a} / {b}", v))
    for n, w, sag in (("roller", roll, 2.0), ("hem bar", bar, 3.5)):
        for dz in (-sag, 0.0, sag):
            for f, o in fixed.items():
                v = sum(k.Volume() for k in w.translate((0, 0, dz)).intersect(o).vals())
                if v > 0.05:
                    bad.append((f"{n} sagging {dz:+.1f} mm / {f}", v))
    items = pt.hinge_fasteners(p, i)
    env = dict(fixed, fabric=roll.union(roll.translate((0, 0, -2.0))), hem_bar=bar)       # the top roller sags toward the bolts
    for what, solid, hosts in items:
        for h in hosts:
            v = sum(k.Volume() for k in solid.intersect(env[h]).vals())
            if v > 0.05:
                bad.append((f"{what} / {h}", v))
    return len(items), bad


MOVING = ("carriage", "bar_shoe", "slide_shoes", "hem_bar", "bar_splice", "bar_core")


def bb_apart(a, b, gap=0.0):
    return (a.xmax + gap < b.xmin or b.xmax + gap < a.xmin or a.ymax + gap < b.ymin or b.ymax + gap < a.ymin
            or a.zmax + gap < b.zmin or b.zmax + gap < a.zmin)


def clearance_check(p: P, base):
    """Pairwise solid overlaps at the bottom-right corner, at park and at full travel."""
    # contacts that are meant to be there (stand-ins are simplified: plain slots, belt strips)
    ok = {frozenset(x) for x in [
        ("carriage", "extrusion_2020x400"), ("carriage", "belt"), ("slide_shoes", "extrusion_2020x400"), ("slide_shoes", "carriage"),
        ("pulley_20T", "belt"), ("idler_20T", "belt"), ("idler_bearings", "idler_screw"),
        ("fabric", "roller_tube"), ("roller_plug", "roller_spring"), ("screen", "frame")]}
    clashes = []
    for travel in (0.0, p.travel_max):
        parts = dict(base)
        for n in MOVING:
            if n in base:
                parts[n] = base[n].translate((0, 0, travel))
        for a, b in itertools.combinations(parts, 2):
            if frozenset((a, b)) in ok or bb_apart(parts[a].val().BoundingBox(), parts[b].val().BoundingBox()):
                continue
            v = parts[a].intersect(parts[b]).val().Volume()
            if v > 0.01:
                clashes.append((travel, a, b, v))
    return clashes


def fastener_check(p: P, base):
    """Screw heads, nuts, axles and straight tool paths against the parts around them: catches a part
    that fits on screen but can't be bolted together. Returns (number checked, problems)."""
    items, bad = pt.fastener_checks(p), []
    for what, solid, hosts in items:
        # "*travel": the item rides on the carriage. "*travel_of_moving": the item stays, the carriage passes it
        rides, passed = "*travel" in hosts, "*travel_of_moving" in hosts
        steps = [k * p.travel_max / 12 for k in range(13)] if passed else (0.0, p.travel / 2, p.travel_max) if rides else (0.0,)
        for t in steps:
            s = solid if passed else solid.translate((0, 0, t))
            for h in hosts:
                if h[0] == "*" or h not in base or (passed and t > 0 and h not in MOVING):
                    continue
                o = base[h].translate((0, 0, t)) if h in MOVING else base[h]
                if bb_apart(s.val().BoundingBox(), o.val().BoundingBox()):
                    continue
                v = sum(k.Volume() for k in s.intersect(o).vals())
                if v > 0.05:
                    bad.append((what.strip(), h, v))
    # the heads and nuts against each other
    metal = [(w.strip(), s, s.val().BoundingBox()) for w, s, _ in items if ("head" in w or w.strip() in ("nut", "its T-nut")) and "path" not in w and "key" not in w]
    for (a, sa, ba), (b, sb, bb) in itertools.combinations(metal, 2):
        if not bb_apart(ba, bb):
            v = sum(k.Volume() for k in sa.intersect(sb).vals())
            if v > 0.05:
                bad.append((a, b, v))
    return len(items), bad


def tight_gaps(p: P, base):
    """Smallest gap between each moving part and each fixed one over the travel, tightest first."""
    fixed = [n for n in base if n not in MOVING and n not in ("extrusion_2020x400", "belt")]
    best = {}
    for t in (0.0, 30.0, p.travel, p.travel_max):
        for m in MOVING:
            if m not in base:
                continue
            s = base[m].translate((0, 0, t)).val()
            for f in fixed:
                if bb_apart(s.BoundingBox(), base[f].val().BoundingBox(), 4.0):
                    continue
                d = s.distance(base[f].val())
                if d < best.get((m, f), (99, 0))[0]:
                    best[(m, f)] = (d, t)
    return sorted(((d, m, f, t) for (m, f), (d, t) in best.items()))


def mass_items(p: P):
    """Rough masses (kg) of what swings, with their center heights (mm), for the strut sizing note."""
    g_al, g_petg = 2.7e-6, 1.28e-6
    lid = g_petg * (LIGHT_LID_SNAP if p.keyed else LIGHT_LID) + 0.17e-6                      # plus velvet and tape

    def printed(n):
        """Printed parts of the box as they are sliced: solid where the corner and motor blocks sit, light elsewhere."""
        if n.startswith("tube_plug"):
            return 0.5e-6                                                                    # mostly infill
        kind, k = n.split("_")[1:3]
        solid = kind == "corner" or (kind in ("right", "left") and pt.side_kind(p, int(k)).startswith("motor"))
        return g_petg * (1 if solid else LIGHT_SHELL)

    items = []
    bar = (p.bar_weight - p.bar_fittings / 2) / 9.81
    roll = roller_weight(p) / 9.81 + 0.6                                                    # with bearings, nuts and plugs
    items += [(bar, p.z_c0), (bar, p.H - p.z_c0), (roll, p.z_roller), (roll, p.H - p.z_roller)]
    items += [(0.28 * 2 + 0.49 * 0.8 + 0.6, 150), (0.28 * 2 + 0.49 * 0.8 + 0.6, p.H - 150)]     # motors, tracks, printed
    for n, sh, c in covers(p):
        bb = sh.BoundingBox()
        items.append((sh.Volume() * lid, (bb.zmin + bb.zmax) / 2))
    for n, sh, c in flip_items(p):
        bb = sh.BoundingBox()
        rho = printed(n) if c == "printed" else g_al if c == "alu" else 7.85e-6
        items.append((sh.Volume() * rho, (bb.zmin + bb.zmax) / 2))
    frame = pt.screen_frame(p).val()
    items.append((frame.Volume() * 0.45e-6 + p.W * p.H * 0.25e-6, p.H / 2))               # 1x3 frame + screen fabric
    return items


def swung_box(bb, p: P, deg):
    """(ymin, ymax, zmin, zmax) of a bounding box turned about the hinge line: quick and never too small."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    pts = [(p.y_pivot + (y - p.y_pivot) * c - (z - p.z_hinge) * s, p.z_hinge + (y - p.y_pivot) * s + (z - p.z_hinge) * c)
           for y in (bb.ymin, bb.ymax) for z in (bb.zmin, bb.zmax)]
    return min(a for a, _ in pts), max(a for a, _ in pts), min(b for _, b in pts), max(b for _, b in pts)


def flip_check(p: P):
    """Swing the moving parts about the hinge line and look for contact with the wall ledger,
    the fixed hinge leaves and the wall; report the rise above the hinge and the strut load."""
    if not p.flip:
        return []
    lines = ["", f"Flip-up: hinge line {p.z_hinge - p.H:.0f} mm above the image top edge, "
             f"{p.y_pivot - p.y_real_wall:.0f} mm off the wall."]
    wall = pt.box(-400, p.W + 400, p.y_real_wall - 30, p.y_real_wall, -400, p.H + 600).val()
    fixed = [("wall ledger", pt.ledger(p).val()), ("wall", wall)]
    clipx = pt.box(-300, 600, -300, 300, p.H - 600, p.H + 400)
    moving = [(n, s) for n, s, _ in unit(p, True)] + [(n, s) for n, s, _ in covers(p)]
    moving += [(n, s) for n, s, _ in flip_items(p) if not n.startswith("hinge")]
    cb = clipx.val().BoundingBox()
    moving = [(n, s) for n, s in moving if not bb_apart(s.BoundingBox(), cb)]
    hits = []
    for deg in [2, 5, 10] + list(range(15, int(p.swing_max) + 1, 15)):
        for n, s in moving:
            y0, y1, z0, z1 = swung_box(s.BoundingBox(), p, deg)
            for fn, f in fixed:
                fb = f.BoundingBox()
                if y1 < fb.ymin or fb.ymax < y0 or z1 < fb.zmin or fb.zmax < z0:
                    continue
                v = swing(s.intersect(clipx.val()), p, deg).intersect(f).Volume()
                if v > 0.5:
                    hits.append((deg, n, fn, v))
    lines.append(f"Swing check to {p.swing_max:.0f} deg (top-right corner, top unit, lids, printed box): "
                 + ("no contact." if not hits else ""))
    for deg, n, fn, v in hits[:12]:
        lines.append(f"- CONTACT at {deg} deg: {n} / {fn}, {v:.0f} mm3")
    # rise above the hinge line and reach toward the room (whole assembly, bounding boxes)
    every = [s for _, s, _ in unit(p, False) + unit(p, True) + covers(p)] + [s for _, s, _ in flip_items(p)]
    every.append(pt.screen_frame(p).val())
    every = [s.BoundingBox() for s in every]
    for deg in (30, 60, 90):
        zmax = max(swung_box(b, p, deg)[3] for b in every)
        ymax = max(swung_box(b, p, deg)[1] for b in every)
        lines.append(f"- at {deg} deg: highest point {zmax - p.z_hinge:.0f} mm above the hinge line, "
                     f"reaches {ymax - p.y_real_wall:.0f} mm out from the wall")
    items = mass_items(p)
    m = sum(k for k, _ in items)
    zc = sum(k * z for k, z in items) / m
    arm = p.z_hinge - zc
    lines.append(f"- swinging mass about {m:.0f} kg (EST), center {arm:.0f} mm below the hinge line; "
                 "holding torque " + ", ".join(f"{m * 9.81 * arm * math.sin(math.radians(a)) / 1000:.0f} N m at {a} deg"
                                               for a in (30, 60, 90)))
    lines += strut_lines(p, m, arm)
    return lines, hits


def strut_lines(p: P, m, arm):
    """Two gas struts behind the screen: wall pivot strut_wall below the hinge line, moving pivot
    strut_stile below it, on the side tube. Net torque through the swing (EST: struts push 25% harder when closed)."""
    a, b, net = p.strut_wall, p.strut_stile, []
    for deg in (5, 30, p.strut_stop):
        t = math.radians(deg)
        ln = math.sqrt(a * a + b * b - 2 * a * b * math.cos(t))
        f = p.strut_n * (1 + 0.25 * (p.strut_open - ln) / (p.strut_open - p.strut_closed))
        net.append(((2 * f * a * b * math.sin(t) / ln - m * 9.81 * (arm * math.sin(t) + 55 * math.cos(t))) / 1000, deg))
    return [f"- two {p.strut_n / 4.448:.0f} lb struts (EST), wall pivot {a:.0f} mm and moving pivot {b:.0f} mm below the hinge line: "
            f"length {b - a:.0f} mm closed, {ln:.0f} mm at {p.strut_stop:.0f} deg (strut {p.strut_closed:.0f} to {p.strut_open:.0f}); "
            "net opening torque " + ", ".join(f"{t:+.0f} N m at {d:.0f} deg" for t, d in net) + ". "
            + (f"It opens by itself past a few degrees, so it needs latches when closed and a chain stop at {p.strut_stop:.0f} deg"
               if net[-1][0] >= 0 else "TOO WEAK to hold it open: use stronger struts or move the pivots")]


def main():
    """python build.py [--no-assy] [--zip] [--out=folder] [name=value ...], for example frame_w=2988.7 frame_h=1681.5

    Makes both versions side by side, so a change to params.py or parts.py always goes through the checks of both. The one with
    printed joints goes to folder_printed_joints. Add joints=bolted or joints=printed to make only that one."""
    given = [a for a in sys.argv[1:] if a.startswith("joints=")]
    if given:
        build([a for a in sys.argv[1:] if a not in given], given[-1].split("=")[1])
        return
    runs = [(k, subprocess.Popen([sys.executable, os.path.abspath(__file__), *sys.argv[1:], f"joints={k}"],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for k in ("bolted", "printed")]
    for k, run in runs:
        print(f"======== {k} joints ========\n{run.communicate()[0]}")
    if any(run.returncode for _, run in runs):
        sys.exit(1)


def build(args, joints):
    global OUT
    OUT = next((a[6:] for a in args if a.startswith("--out=")), OUT) + ("_printed_joints" if joints == "printed" else "")
    p = P(joints=joints, **{k: float(v) for k, v in (a.split("=") for a in args if not a.startswith("--"))})
    printed = p
    if p.keyed:                                                     # the checks and the assembly show the lids clicked on
        p = dataclasses.replace(p, clip_pull=0.0)
    lines = ["# Belt-lift design check" + (", printed joints" if p.keyed else "") + " (generated by build.py)", "",
             f"Screen {p.diag_in:.0f} in, {p.W:.0f} x {p.H:.0f} mm, masks to {p.aspect_scope}:1.", "",
             "| Check | Value | Pass | Note |", "|---|---|---|---|"]
    for n, v, good, note in checks(printed):
        lines.append(f"| {n} | {v} | {'yes' if good else 'NO'} | {note} |")
    base = corner_parts(p)
    clashes = clearance_check(p, base) + [(0.0, *c) for c in roller_end_check(p) + joint_check(p) + module_check(p, base)]
    left = left_corner(p, base) if p.keyed else None
    if left:
        clashes += clearance_check(p, left) + [(0.0, *c) for c in module_check(p, left)]
    lines += ["", "Clearance check, glued joints, both kinds of roller end, corner module on its way into the box, and the "
              + ("bottom-right and bottom-left corners" if left else "bottom-right corner") + " at park and at full travel "
              f"({p.travel_max:.0f} mm): " + ("no clashes." if not clashes else "")]
    for t, a, b, v in clashes:
        lines.append(f"- CLASH at travel {t:.0f}: {a} / {b}, {v:.1f} mm3")
    n, bad = fastener_check(p, base)
    if left:
        bad += fastener_check(p, left)[1]
    lines.append(f"\nFastener check, {n} screw heads, nuts, tool paths and the way in and out for the roller: " + ("all clear." if not bad else ""))
    for what, h, v in bad:
        lines.append(f"- BLOCKED: {what} / {h}, {v:.1f} mm3")
    if p.keyed:
        nk, badk = keyed_check(p, base)
        lines.append(f"\nPrinted joints check, {nk} joints between box sections and all lids; lids coming off, a section coming out backwards for an insert, sections and lids going together into strips: "
                     + ("all clear." if not badk else ""))
        for a, b, v in badk:
            lines.append(f"- CLASH: {a} / {b}, {v:.1f} mm3")
        bad = bad + badk
    nm, badm = midspan_check(p)
    if nm:
        lines.append(f"\nMid-span check (hinge arm, box, tube and lid; roller sagging 2 mm and bar 3.5 mm either way), {nm} bolts: "
                     + ("all clear." if not badm else ""))
        for what, v in badm:
            lines.append(f"- CLASH: {what}, {v:.1f} mm3")
        bad = bad + [(what, "", v) for what, v in badm]
    gaps = tight_gaps(p, base)
    lines.append("\nTightest running gaps: " + ", ".join(f"{m} to {f} {d:.1f} mm" for d, m, f, t in gaps[:6]) + ".")
    clashes = clashes + [(0.0, w, h, v) for w, h, v in bad]
    fl = flip_check(p)
    if fl:
        lines += fl[0]
        clashes = clashes + [(t, a, b, v) for t, a, b, v in fl[1]]
    rows = export_parts(printed)
    if "--zip" in args:
        pack_prints(printed, rows)
    if "--no-assy" not in args:
        build_assembly(p)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "design_check.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    if p.grow_w or p.grow_h:
        with open(os.path.join(OUT, "upgrade.md"), "w") as f:
            f.write("\n".join(upgrade_list(printed)))
    print("\n".join(lines))
    print(f"\n{len(rows)} printed parts written to {OUT}")
    if clashes or not all(good for _, _, good, _ in checks(printed)):
        sys.exit(1)


if __name__ == "__main__":
    main()
