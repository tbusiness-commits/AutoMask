"""Build every output: printable STL + 3MF + STEP per part (laid flat for printing),
a full assembly STEP of both units, a clearance check and the design check sheet.

    pip install cadquery==2.8.0
    python build.py            # writes out/
    python build.py --no-assy  # parts only (fast)

Change dimensions in params.py, then run again.
"""
import itertools
import os
import sys

import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as pt  # noqa: E402
from params import P, checks  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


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
        "carriage_L": (flat(mirror_x(ca), [("y", -90)]), 2, "PETG", "bottom-left and top-right"),
        "carriage_R": (flat(ca, plate_down), 2, "PETG", "bottom-right and top-left"),
        "bar_shoe": (flat(pt.bar_shoe(p), neg_x_down), 4, "PETG", "same part at all four bar ends"),
        "roller_plug_top": (flat(pt.roller_plug(p, p.drum_d_top), neg_x_down), 2, "PETG",
                            f"{p.drum_d_top:.0f} mm drum, top roller, both ends"),
        "roller_plug_bottom": (flat(pt.roller_plug(p, p.drum_d_bot), neg_x_down), 2, "PETG",
                               f"{p.drum_d_bot:.0f} mm drum, bottom roller, both ends"),
        "spool_top": (flat(pt.spool(p, p.coil_id_top), neg_x_down), 2, "PETG", "for 1845N8 coils"),
        "spool_bottom": (flat(pt.spool(p, p.coil_id_bot), neg_x_down), 2, "PETG", "for 1845N3 coils"),
        "bumper": (flat(pt.bumper(), []), 8, "TPU 95A", "soft end stops, 2 per track"),
        "box_bracket": (flat(pt.box_bracket(p), [("x", 90)]), 2 * len(pt.box_bracket_xs(p)), "PETG",
                        "holds the velvet box fronts, top and bottom"),
        "trim_standoff": (flat(pt.trim_standoff(p), [("x", 90)]), 4, "PETG", "holds the side trims, 2 per side"),
        "slot_fit_test": (flat(fit, plate_down), 1, "PETG", "print first, test in your V-slot"),
        **({"slide_shoe": (flat(pt.slide_shoe(p), [("x", -90)]), 18, "iglidur i180 or PETG",
                           "4 per carriage + 2 spare; test one in the front slot first")} if p.guide == "slides" else {}),
    }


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
        rows.append((name, qty, mat, f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}",
                     f"{shape.Volume() / 1000:.1f}", note))
    with open(os.path.join(OUT, "parts_list.md"), "w") as f:
        f.write("| Part | Qty | Material | Print size (mm) | Volume each (cm3) | Note |\n|---|---|---|---|---|---|\n")
        for r in rows:
            f.write("| " + " | ".join(str(c) for c in r) + " |\n")
    return rows


# ---------------------------------------------------------------- assembly
COL = {
    "printed": cq.Color(0.22, 0.24, 0.28), "alu": cq.Color(0.75, 0.76, 0.78), "motor": cq.Color(0.3, 0.3, 0.32),
    "belt": cq.Color(0.9, 0.55, 0.1), "fabric": cq.Color(0.05, 0.05, 0.05), "frame": cq.Color(0.07, 0.07, 0.08),
    "screen": cq.Color(0.95, 0.95, 0.95), "wheel": cq.Color(0.06, 0.06, 0.06), "anod": cq.Color(0.12, 0.12, 0.13),
    "velvet": cq.Color(0.07, 0.07, 0.08),
}


def corner_set(p: P):
    """Everything at the bottom-right corner (seen from the room): (name, workplane, color)."""
    return [
        ("corner_block", pt.corner_block(p), "printed"), ("motor_block", pt.motor_block(p), "printed"),
        ("carriage", pt.carriage(p), "printed"), ("bar_shoe", pt.bar_shoe(p), "printed"),
        ("extrusion_2020x400", pt.extrusion(p), "anod"), ("motor_17HS16", pt.motor(p), "motor"),
        ("pulley_20T", pt.pulley(p), "alu"), ("idler_20T", pt.idler(p), "alu"),
        ("v_wheels", pt.wheels(p), "wheel") if p.guide == "wheels" else ("slide_shoes", pt.slide_shoes(p), "wheel"),
        ("belt", pt.belt(p), "belt"),
    ]


def unit(p: P, top: bool):
    """One masking unit (two corners, bar, roller, fabric) as a list of (name, shape, color)."""
    items = []
    plug = pt.roller_plug(p, p.drum_d_top if top else p.drum_d_bot)
    spool = pt.spool(p, p.coil_id_top if top else p.coil_id_bot)
    for side in ("R", "L"):
        for n, wp, c in corner_set(p) + [("roller_plug", plug, "printed"), ("spool", spool, "printed")]:
            s = wp.val() if side == "R" else wp.mirror("YZ", (p.W / 2, 0, 0)).val()
            items.append((f"{n}_{side}", s, c))
    items += [("hem_bar", pt.hem_bar(p).val(), "anod"), ("roller_tube", pt.roller_tube(p).val(), "alu"),
              ("fabric", pt.fabric_roll(p).val(), "fabric")]
    if top:
        items = [(n, s.rotate(cq.Vector(p.W / 2, 0, p.H / 2), cq.Vector(p.W / 2, 1, p.H / 2), 180), c)
                 for n, s, c in items]
    return items


def covers(p: P):
    """Velvet-wrapped MDF surround and its printed brackets, as (name, shape, color)."""
    items = []
    rot = lambda s: s.rotate(cq.Vector(p.W / 2, 0, p.H / 2), cq.Vector(p.W / 2, 1, p.H / 2), 180)
    front = pt.box_front(p).val()
    items += [("box_front_bottom", front, "velvet"), ("box_front_top", rot(front), "velvet")]
    for i, x in enumerate(pt.box_bracket_xs(p)):
        s = pt.box_bracket(p, x).val()
        items += [(f"box_bracket_b{i}", s, "printed"), (f"box_bracket_t{i}", rot(s), "printed")]
    trim, ret = pt.side_trim(p), pt.side_return(p)
    for side, f in (("R", lambda w: w.val()), ("L", lambda w: w.mirror("YZ", (p.W / 2, 0, 0)).val())):
        items += [(f"side_trim_{side}", f(trim), "velvet"), (f"side_return_{side}", f(ret), "velvet")]
        for z in (600.0, p.H - 600.0):
            items.append((f"trim_standoff_{side}_{z:.0f}", f(pt.trim_standoff(p, z)), "printed"))
    return items


def build_assembly(p: P):
    a = cq.Assembly(name="belt_lift")
    for top in (False, True):
        sub = cq.Assembly(name="top_unit" if top else "bottom_unit")
        for n, s, c in unit(p, top):
            sub.add(s, name=n, color=COL[c])
        a.add(sub)
    cv = cq.Assembly(name="velvet_covers")
    for n, s, c in covers(p):
        cv.add(s, name=n, color=COL[c])
    a.add(cv)
    frame = pt.screen_frame(p)
    screen = pt.screen_surface(p)
    a.add(frame.val(), name="screen_frame_ref", color=COL["frame"])
    a.add(screen.val(), name="screen_ref", color=COL["screen"])
    os.makedirs(OUT, exist_ok=True)
    a.save(os.path.join(OUT, "belt_lift_assembly.step"))
    return a


def clearance_check(p: P):
    """Pairwise solid overlaps at the bottom-right corner, at park and at full travel."""
    fr, wall = pt.frame_and_wall(p)
    clip = pt.box(-300, 250, -200, 200, -300, 500)
    base = {n: wp for n, wp, _ in corner_set(p)}
    base.update({"roller_plug": pt.roller_plug(p, p.drum_d_top), "spool": pt.spool(p, p.coil_id_top),
                 "frame": fr, "wall": wall, "hem_bar": pt.hem_bar(p).intersect(clip),
                 "roller_tube": pt.roller_tube(p).intersect(clip), "fabric": pt.fabric_roll(p).intersect(clip),
                 "box_front": pt.box_front(p).intersect(clip), "side_trim": pt.side_trim(p).intersect(clip),
                 "side_return": pt.side_return(p).intersect(clip), "box_bracket": pt.box_bracket(p, pt.box_bracket_xs(p)[0])})
    # contacts that are meant to be there (stand-ins are simplified: plain slots, belt strips)
    ok = {frozenset(x) for x in [
        ("carriage", "extrusion_2020x400"), ("carriage", "belt"), ("v_wheels", "extrusion_2020x400"), ("slide_shoes", "extrusion_2020x400"), ("slide_shoes", "carriage"),
        ("motor_17HS16", "pulley_20T"), ("pulley_20T", "belt"), ("idler_20T", "belt"),
        ("hem_bar", "bar_shoe"), ("box_front", "box_bracket"), ("box_front", "side_trim"),
        ("side_trim", "side_return"), ("box_bracket", "wall"), ("side_return", "wall"), ("roller_plug", "roller_tube"), ("fabric", "roller_tube")]}
    clashes = []
    for travel in (0.0, p.travel_max):
        parts = dict(base)
        for n in ("carriage", "bar_shoe", "v_wheels", "slide_shoes", "hem_bar"):
            if n in base:
                parts[n] = base[n].translate((0, 0, travel))
        for a, b in itertools.combinations(parts, 2):
            if frozenset((a, b)) in ok:
                continue
            bba, bbb = parts[a].val().BoundingBox(), parts[b].val().BoundingBox()
            if (bba.xmax < bbb.xmin or bbb.xmax < bba.xmin or bba.ymax < bbb.ymin or bbb.ymax < bba.ymin
                    or bba.zmax < bbb.zmin or bbb.zmax < bba.zmin):
                continue
            v = parts[a].intersect(parts[b]).val().Volume()
            if v > 0.01:
                clashes.append((travel, a, b, v))
    return clashes


def main():
    p = P()
    lines = ["# Belt-lift design check (generated by build.py)", "",
             f"Screen {p.diag_in:.0f} in, {p.W:.0f} x {p.H:.0f} mm, masks to {p.aspect_scope}:1.", "",
             "| Check | Value | Pass | Note |", "|---|---|---|---|"]
    for n, v, good, note in checks(p):
        lines.append(f"| {n} | {v} | {'yes' if good else 'NO'} | {note} |")
    clashes = clearance_check(p)
    lines += ["", "Clearance check, bottom-right corner at park and at full travel "
              f"({p.travel_max:.0f} mm): " + ("no clashes." if not clashes else "")]
    for t, a, b, v in clashes:
        lines.append(f"- CLASH at travel {t:.0f}: {a} / {b}, {v:.1f} mm3")
    rows = export_parts(p)
    if "--no-assy" not in sys.argv:
        build_assembly(p)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "design_check.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\n{len(rows)} printed parts written to {OUT}")
    if clashes:
        sys.exit(1)


if __name__ == "__main__":
    main()
