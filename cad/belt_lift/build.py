"""Build every output: printable STL + 3MF + STEP per part (laid flat for printing),
a full assembly STEP of both units, a clearance check and the design check sheet.

    pip install cadquery==2.8.0
    python build.py            # writes out/
    python build.py --no-assy  # parts only (fast)

Change dimensions in params.py, then run again.
"""
import itertools
import math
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
        # carriage stands on its end: the arms, head and slot surfaces print as one clean outline
        "carriage_L": (flat(mirror_x(ca), []), 2, "PETG", "bottom-left and top-right"),
        "carriage_R": (flat(ca, []), 2, "PETG", "bottom-right and top-left"),
        "bar_shoe": (flat(pt.bar_shoe(p), neg_x_down), 4, "PETG", "same part at all four bar ends"),
        "roller_plug": (flat(pt.roller_plug(p), plate_down), 4, "PETG",
                        f"{p.drum_d:.0f} mm spring drum, same part at all four roller ends"),
        "spool": (flat(pt.spool(p), neg_x_down), 4, "PETG", "carries two 1845N4 coils"),
        "bumper": (flat(pt.bumper(), []), 8, "TPU 95A", "soft end stops, 2 per track"),
        "box_bracket": (flat(pt.box_bracket(p), neg_x_down), 2 * len(pt.box_bracket_xs(p)), "PETG",
                        "holds the velvet box fronts, top and bottom"),
        "trim_standoff": (flat(pt.trim_standoff(p), [("x", 90)]), 4, "PETG", "holds the side trims, 2 per side"),
        "slot_fit_test": (flat(fit, []), 1, "PETG", "print first, test in your V-slot"),
        **({"slide_shoe": (flat(pt.slide_shoe(p), [("x", 90)]), 18, "iglidur i180 or PETG",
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
    "velvet": cq.Color(0.07, 0.07, 0.08), "wood": cq.Color(0.55, 0.42, 0.28), "steel": cq.Color(0.45, 0.45, 0.47),
}


def flip_items(p: P):
    """Carrier, rib and the carrier-side hinge leaf (they swing), as (name, shape, color)."""
    if not p.flip:
        return []
    return [("carrier", pt.carrier(p).val(), "wood"), ("rib", pt.rib(p).val(), "wood"),
            ("hinge_leaves_moving", pt.hinge_leaves(p, True).val(), "steel")]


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
        ("pulley_20T", pt.pulley(p), "alu"), ("idler_20T", pt.idler(p), "alu"),
        ("v_wheels", pt.wheels(p), "wheel") if p.guide == "wheels" else ("slide_shoes", pt.slide_shoes(p), "wheel"),
        ("belt", pt.belt(p), "belt"),
    ]


def unit(p: P, top: bool):
    """One masking unit (two corners, bar, roller, fabric) as a list of (name, shape, color)."""
    items = []
    plug, spool = pt.roller_plug(p), pt.spool(p)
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
    for n, sh, c in flip_items(p) + fixed_items(p):
        a.add(sh, name=n, color=COL[c])
    os.makedirs(OUT, exist_ok=True)
    a.save(os.path.join(OUT, "belt_lift_assembly.step"))
    return a


def corner_parts(p: P):
    """Everything near the bottom-right corner, by name, for the clearance checks."""
    fr, wall = pt.frame_and_wall(p)
    clip = pt.box(-300, 250, -200, 200, -300, 500)
    if p.flip:
        wall = pt.carrier(p).intersect(clip)
        fr = fr.union(pt.rib(p).intersect(clip))
    base = {n: wp for n, wp, _ in corner_set(p)}
    base.update({"roller_plug": pt.roller_plug(p), "spool": pt.spool(p),
                 "frame": fr, "wall": wall, "hem_bar": pt.hem_bar(p).intersect(clip),
                 "roller_tube": pt.roller_tube(p).intersect(clip), "fabric": pt.fabric_roll(p).intersect(clip),
                 "box_front": pt.box_front(p).intersect(clip), "side_trim": pt.side_trim(p).intersect(clip),
                 "screen": pt.screen_surface(p).intersect(clip),
                 "side_return": pt.side_return(p).intersect(clip), "box_bracket": pt.box_bracket(p, pt.box_bracket_xs(p)[0])})
    return base


MOVING = ("carriage", "bar_shoe", "v_wheels", "slide_shoes", "hem_bar")


def bb_apart(a, b, gap=0.0):
    return (a.xmax + gap < b.xmin or b.xmax + gap < a.xmin or a.ymax + gap < b.ymin or b.ymax + gap < a.ymin
            or a.zmax + gap < b.zmin or b.zmax + gap < a.zmin)


def clearance_check(p: P, base):
    """Pairwise solid overlaps at the bottom-right corner, at park and at full travel."""
    # contacts that are meant to be there (stand-ins are simplified: plain slots, belt strips)
    ok = {frozenset(x) for x in [
        ("carriage", "extrusion_2020x400"), ("carriage", "belt"), ("v_wheels", "extrusion_2020x400"), ("slide_shoes", "extrusion_2020x400"), ("slide_shoes", "carriage"),
        ("motor_17HS16", "pulley_20T"), ("pulley_20T", "belt"), ("idler_20T", "belt"),
        ("hem_bar", "bar_shoe"), ("box_front", "box_bracket"), ("box_front", "side_trim"),
        ("side_trim", "side_return"), ("box_bracket", "wall"), ("side_return", "wall"), ("roller_plug", "roller_tube"), ("fabric", "roller_tube"),
        ("screen", "frame")]}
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
        steps = (0.0, p.travel / 2, p.travel_max) if "*travel" in hosts else (0.0,)
        for t in steps:
            s = solid.translate((0, 0, t))
            for h in hosts:
                if h == "*travel" or h not in base:
                    continue
                o = base[h].translate((0, 0, t)) if h in MOVING else base[h]
                if bb_apart(s.val().BoundingBox(), o.val().BoundingBox()):
                    continue
                v = sum(k.Volume() for k in s.intersect(o).vals())
                if v > 0.05:
                    bad.append((what.strip(), h, v))
    return len(items), bad


def tight_gaps(p: P, base):
    """Smallest gap between each moving part and each fixed one over the travel, tightest first."""
    fixed = [n for n in base if n not in MOVING and n not in ("extrusion_2020x400", "belt", "side_return")]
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
    import math
    g_al = 2.7e-6
    items = []
    h, d, t = p.bar_h, p.bar_d, p.bar_wall
    bar = (h * d - (h - 2 * t) * (d - 2 * t)) * p.bar_len * g_al
    tube = math.pi / 4 * (p.tube_od ** 2 - (p.tube_od - 2 * p.tube_wall) ** 2) * p.tube_len * g_al
    zt, zb = p.H - p.z_c0, p.z_c0
    items += [(bar, zb), (bar + p.ballast_top / 9.81, zt), (tube + 0.6, p.z_roller), (tube + 0.6, p.H - p.z_roller)]
    items += [(0.28 * 2 + 0.49 * 0.8 + 0.6, 150), (0.28 * 2 + 0.49 * 0.8 + 0.6, p.H - 150)]     # motors, tracks, printed
    for n, sh, c in covers(p):
        dens = 0.75e-6 if c == "velvet" else 0.6e-6
        bb = sh.BoundingBox()
        items.append((sh.Volume() * dens, (bb.zmin + bb.zmax) / 2))
    for n, sh, c in flip_items(p):
        bb = sh.BoundingBox()
        items.append((sh.Volume() * (0.45e-6 if c == "wood" else 7.85e-6), (bb.zmin + bb.zmax) / 2))
    frame = pt.screen_frame(p).val()
    items.append((frame.Volume() * 0.45e-6 + p.W * p.H * 0.25e-6, p.H / 2))               # 1x3 frame + screen fabric
    return items


def flip_check(p: P):
    """Swing the moving parts about the hinge line and look for contact with the wall ledger,
    the fixed hinge leaves and the wall; report the rise above the hinge and the strut load."""
    if not p.flip:
        return []
    lines = ["", f"Flip-up: hinge line {p.z_hinge - p.H:.0f} mm above the image top edge, "
             f"{p.knuckle_r:.0f} mm in front of the carrier face."]
    wall = pt.box(-400, p.W + 400, p.y_real_wall - 30, p.y_real_wall, -400, p.H + 600).val()
    fixed = [("wall ledger", pt.ledger(p).val()), ("wall", wall)]
    clipx = pt.box(-300, 600, -300, 300, p.H - 600, p.H + 400)
    moving = [(n, s) for n, s, _ in unit(p, True)] + [(n, s) for n, s, _ in covers(p)]
    moving += [(n, s) for n, s, _ in flip_items(p) if not n.startswith("hinge")]
    moving = [(n, s.intersect(clipx.val())) for n, s in moving]
    moving = [(n, s) for n, s in moving if s.Volume() > 1]
    hits = []
    for deg in [2, 5, 10] + list(range(15, int(p.swing_max) + 1, 15)):
        for n, s in moving:
            r = swing(s, p, deg)
            for fn, f in fixed:
                bb1, bb2 = r.BoundingBox(), f.BoundingBox()
                if (bb1.xmax < bb2.xmin or bb2.xmax < bb1.xmin or bb1.ymax < bb2.ymin or bb2.ymax < bb1.ymin
                        or bb1.zmax < bb2.zmin or bb2.zmax < bb1.zmin):
                    continue
                v = r.intersect(f).Volume()
                if v > 0.5:
                    hits.append((deg, n, fn, v))
    lines.append(f"Swing check to {p.swing_max:.0f} deg (top-right corner, top unit, covers, carrier): "
                 + ("no contact." if not hits else ""))
    for deg, n, fn, v in hits[:12]:
        lines.append(f"- CONTACT at {deg} deg: {n} / {fn}, {v:.0f} mm3")
    # rise above the hinge line and reach toward the room (whole assembly, bounding boxes)
    every = [s for _, s, _ in unit(p, False) + unit(p, True) + covers(p)] + [s for _, s, _ in flip_items(p)]
    every.append(pt.screen_frame(p).val())
    for deg in (30, 60, 90):
        zmax = max(swing(s, p, deg).BoundingBox().zmax for s in every)
        ymax = max(swing(s, p, deg).BoundingBox().ymax for s in every)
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
    """Two gas struts behind the screen: wall pivot strut_wall below the hinge line, stile pivot
    strut_stile below it. Net torque through the swing (EST: struts push 25% harder when closed)."""
    a, b, net = p.strut_wall, p.strut_stile, []
    for deg in (5, 30, p.strut_stop):
        t = math.radians(deg)
        ln = math.sqrt(a * a + b * b - 2 * a * b * math.cos(t))
        f = p.strut_n * (1 + 0.25 * (p.strut_open - ln) / (p.strut_open - p.strut_closed))
        net.append(f"{(2 * f * a * b * math.sin(t) / ln - m * 9.81 * (arm * math.sin(t) + 55 * math.cos(t))) / 1000:+.0f} N m at {deg:.0f} deg")
    return [f"- two {p.strut_n / 4.448:.0f} lb struts (EST), wall pivot {a:.0f} mm and stile pivot {b:.0f} mm below the hinge line: "
            f"length {b - a:.0f} mm closed, {ln:.0f} mm at {p.strut_stop:.0f} deg (strut {p.strut_closed:.0f} to {p.strut_open:.0f}); "
            "net opening torque " + ", ".join(net) + ". It wants to open once past a few degrees, so it needs latches when closed"]


def main():
    p = P()
    lines = ["# Belt-lift design check (generated by build.py)", "",
             f"Screen {p.diag_in:.0f} in, {p.W:.0f} x {p.H:.0f} mm, masks to {p.aspect_scope}:1.", "",
             "| Check | Value | Pass | Note |", "|---|---|---|---|"]
    for n, v, good, note in checks(p):
        lines.append(f"| {n} | {v} | {'yes' if good else 'NO'} | {note} |")
    base = corner_parts(p)
    clashes = clearance_check(p, base)
    lines += ["", "Clearance check, bottom-right corner at park and at full travel "
              f"({p.travel_max:.0f} mm): " + ("no clashes." if not clashes else "")]
    for t, a, b, v in clashes:
        lines.append(f"- CLASH at travel {t:.0f}: {a} / {b}, {v:.1f} mm3")
    n, bad = fastener_check(p, base)
    lines.append(f"\nFastener check, {n} screw heads, nuts, axles and tool paths: " + ("all clear." if not bad else ""))
    for what, h, v in bad:
        lines.append(f"- BLOCKED: {what} / {h}, {v:.1f} mm3")
    gaps = tight_gaps(p, base)
    lines.append("\nTightest running gaps: " + ", ".join(f"{m} to {f} {d:.1f} mm" for d, m, f, t in gaps[:6]) + ".")
    clashes = clashes + [(0.0, w, h, v) for w, h, v in bad]
    fl = flip_check(p)
    if fl:
        lines += fl[0]
        clashes = clashes + [(t, a, b, v) for t, a, b, v in fl[1]]
    rows = export_parts(p)
    if "--no-assy" not in sys.argv:
        build_assembly(p)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "design_check.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\n{len(rows)} printed parts written to {OUT}")
    if clashes or not all(good for _, _, good, _ in checks(p)):
        sys.exit(1)


if __name__ == "__main__":
    main()
