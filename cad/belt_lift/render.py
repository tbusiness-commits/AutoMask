"""Preview scenes as GLB (open in any glTF viewer, or Windows 3D Viewer).

    python render.py             -> out/preview/*.glb
    python render.py --section   -> out/section.png, two slices through the model (needs matplotlib)
    python render.py --joints    -> out_printed_joints/printed_joints.png, how the second version clicks together
                                    (needs matplotlib and a screen: on a server run it with xvfb-run -a)

tools/shot.mjs turns the previews into the PNGs in out/ (needs Node, three and Playwright).
"""
import os
import sys
from dataclasses import replace

import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as pt  # noqa: E402
from build import COL, MOVING, OUT, box_items, corner_set, covers, fixed_items, flip_items, placers, unit  # noqa: E402
from params import P, tube_joint  # noqa: E402


def scene_corner(p: P, travel=0.0, with_box=False):
    """The bottom-right corner as seen from the seats."""
    a = cq.Assembly(name="corner")
    x1 = 400 if with_box else 80
    clip = pt.box(-140, x1, -70, 60, -150, 340)

    def put(n, s, c):
        a.add(s if isinstance(s, cq.Shape) else s.val(), name=n, color=c)

    for n, wp, c in corner_set(p):
        put(n, wp.translate((0, 0, travel)) if n in MOVING else wp, COL[c])
    put("roller_plug", pt.roller_plug(p), COL["printed"])
    put("roller_axle", pt.roller_axle(p, False), COL["steel"])
    for n, w in pt.bar_pieces(p):
        w = w.translate((0, 0, travel)).intersect(clip)
        if w.solids().vals():
            put(n, w, COL["printed" if n == "bar_core" else "anod"])
    put("roller_tube", pt.roller_tube(p).intersect(clip), COL["alu"])
    put("fabric", pt.fabric_roll(p).intersect(clip), COL["fabric"])
    if travel > 0:                                  # fabric from the front of the roll up behind the bar
        put("fabric_drop", pt.box(1 - p.tube_past_image, x1, p.y_fabric - p.fabric_t, p.y_fabric, p.z_roller, p.z_bar_c + travel), COL["fabric"])
    if with_box:                                    # printed box with its lids off, on the tube ring
        near = pt.box(-140, 400, -90, 60, -150, 490).val()
        for n, s, c in box_items(p):
            bb = s.BoundingBox()
            if bb.xmin < 390 and bb.zmin < 480 and bb.zmax > -140:
                put(n, s.intersect(near), cq.Color(0.42, 0.47, 0.55) if c == "printed" else COL[c])
    return a


def scene_shell(p: P):
    """The structure alone: printed box, tube ring, hinge arms, no fronts and no masks."""
    a = cq.Assembly(name="shell")
    for i, (n, s, c) in enumerate(flip_items(p) + fixed_items(p)):
        k = 0.36 if sum(map(ord, n)) % 2 else 0.46   # two shades, so the sections read
        a.add(s, name=n, color=cq.Color(k, k + 0.04, k + 0.11) if c == "printed" else COL[c])
    return a


def scene_full(p: P, with_covers=False):
    a = cq.Assembly(name="full")
    for top in (False, True):
        for n, s, c in unit(p, top):
            a.add(s, name=("t_" if top else "b_") + n, color=COL[c])
    a.add(pt.screen_frame(p).val(), name="frame", color=COL["frame"])
    a.add(pt.screen_surface(p).val(), name="screen", color=COL["screen"])
    for n, s, c in flip_items(p) + fixed_items(p):
        a.add(s, name=n, color=COL[c])
    if with_covers:
        for n, s, c in covers(p):
            a.add(s, name=n, color=COL[c])
    return a


def inside_scenes(p: P, d):
    """For tools/springs.html: the top-right roller end, the inner end of its spring and a bar end, with the front of the
    tube, plugs and bar cut away. The top unit is moved down by the image height, so z counts from the image edge."""
    travel = 65.0
    top = {n: (s, c) for n, s, c in unit(p, True)}
    drop = cq.Vector(0, 0, -p.H)
    rot, mir = placers(p)
    turns = rot(mir(pt.roller_spring(p, True, -1))).translate(drop).Solids()
    back = pt.box(-400, 1400, -400, p.y_roller, -400, 400).val()          # what is left of the parts that are cut open

    def scene(name, x0, x1, names, opened, coils=False):
        a, clip = cq.Assembly(name=name), pt.box(x0, x1, -400, 400, -400, 400).val()
        for n in names:
            s, c = top[n]
            s = s.translate(drop)
            if n in opened:
                s = s.intersect(back)
            a.add(s.intersect(clip), name=n, color=COL[c])
        if coils:
            near = [t for t in turns if x0 < t.BoundingBox().xmin and t.BoundingBox().xmax < x1]
            a.add(cq.Compound.makeCompound(near), name="roller_spring", color=COL["spring"])
        a.export(os.path.join(d, f"{name}.glb"), tolerance=0.06, angularTolerance=0.25)

    ends = ["roller_tube", "fabric", "roller_plug_L", "roller_axle_L"]    # the left hand set, turned over, is the top right corner
    scene("inside_end", -90, 150, ends + ["corner_block_L", "extrusion_2020x400_L", "idler_20T_L", "belt_L"], ("roller_tube", "fabric", "roller_plug_L"), True)
    scene("inside_anchor", 830, 1010, ["roller_tube", "fabric", "roller_axle_L", "spring_anchor", "axle_ring"], ("roller_tube", "fabric", "axle_ring"), True)
    # bottom bar, right end, partway in, with the front half cut off
    a = cq.Assembly(name="inside_bar")
    half, near = pt.box(-400, 400, -400, p.y_t, -400, 400), pt.box(-90, 150, -400, 400, -400, 400)
    up = lambda w: w.translate((0, 0, travel))
    bar = dict(pt.bar_pieces(p))
    for n, w, c in [("hem_bar", bar["hem_bar"].intersect(half), "alu"), ("bar_core", bar["bar_core"].intersect(half), "printed"),
                    ("bar_shoe", pt.bar_shoe(p).intersect(half), "printed"), ("carriage", pt.carriage(p), "printed"), ("slide_shoes", pt.slide_shoes(p), "shoe")]:
        a.add(up(w.intersect(near)).val(), name=n, color=COL[c])
    for n, w, c in [("extrusion", pt.extrusion(p), "anod"), ("belt", pt.belt(p), "belt"), ("corner_block", pt.corner_block(p), "printed"),
                    ("fabric", pt.fabric_roll(p).intersect(near), "fabric"),
                    ("fabric_drop", pt.box(1 - p.tube_past_image, 150, p.y_fabric - p.fabric_t, p.y_fabric, p.z_roller, p.z_bar_c + travel), "fabric")]:
        a.add(w.val(), name=n, color=COL[c])
    a.export(os.path.join(d, "inside_bar.glb"), tolerance=0.05, angularTolerance=0.15)


def joint_scenes(p: P, d):
    """For tools/joints.html: the joints between the short pieces, pulled apart. A mask bar where its strips meet, the ring's
    tube and the roller tube. Each scene has its joint at x = 0. And for tools/glueup.html a cradle with the bar in it."""
    def save(name, items):
        a = cq.Assembly(name=name)
        for k, (n, w, c) in enumerate(items):
            for j, s in enumerate(w.solids().vals()):
                a.add(s, name=f"{n}_{k}_{j}", color=COL[c])
        a.export(os.path.join(d, f"{name}.glb"), tolerance=0.05, angularTolerance=0.15)

    # mask bar: strips and splices lifted off the core
    mid = sum(pt.near_joints(p)) / 2
    w = 150.0
    clip = pt.box(-w, w, -100, 100, -100, 100)
    put = lambda s, dz: s.translate((-p.x_bar_end - mid, -p.y_t, -p.z_bar_c + dz)).intersect(clip)
    strips, splices = pt.bar_strips(p)
    up = lambda s, k: k if s.val().BoundingBox().zmin > p.z_bar_c - p.bar_h / 2 + p.strip_t + 1 else -k
    part = lambda s: 2.0 if s.val().BoundingBox().xmin - p.x_bar_end > mid - 200 else -2.0            # shows where they meet
    items = [("strip", put(s, up(s, 24.0)).translate((part(s), 0, 0)), "alu") for s in strips]
    items += [("splice", put(s, up(s, 12.0) if s.val().BoundingBox().zmin > p.z_bar_c else -12.0), "steel") for s in splices]
    items += [("core", put(s, 0.0), "printed") for s in pt.bar_cores(p)]
    save("joint_bar", [i for i in items if i[1].solids().vals()])
    # ring tube: one piece slid back along the plug
    t = p.ring_wall
    y = (-p.frame_depth - p.y_shell) / 2
    tube = lambda x0, x1: pt.box(x0, x1, -y, y, -p.ring_w / 2, p.ring_w / 2).cut(pt.box(x0 - 1, x1 + 1, -y + t, y - t, -p.ring_w / 2 + t, p.ring_w / 2 - t))
    holes = lambda s, x: s.cut(pt.cyl("z", (x, 0), 2.1, 0, 60))
    save("joint_tube", [("tube", holes(holes(tube(-190, 0), -20), -60), "alu"), ("tube", holes(holes(tube(0, 110), 20), 60).translate((90, 0, 0)), "alu"),
                        ("plug", pt.tube_plug(p), "printed")])
    # roller tube: the same, with the strips in the plug
    if tube_joint(p):
        xj = p.x_tube_end + tube_joint(p)
        home = (-xj, -p.y_roller, -p.z_roller)
        plug, flat_bars = pt.roller_joint(p)
        whole = pt.roller_tube(p).translate(home)
        save("joint_roller", [("tube", whole.intersect(pt.box(-190, 0, -90, 90, -90, 90)), "alu"),
                              ("tube", whole.intersect(pt.box(0, 80, -90, 90, -90, 90)).translate((112, 0, 0)), "alu"),
                              ("plug", plug.translate(home), "printed")] + [("strip", s.translate(home), "steel") for s in flat_bars])
    # glue-up: the middle cradle with a piece of the bar in it, image edge against the wall, and the wedge
    lay = lambda w: (w.translate((-p.x_bar_end - pt.near_joints(p)[1], -p.y_t, -p.z_bar_c)).intersect(pt.box(-75, 75, -50, 50, -50, 50))
                     .rotate((0, 0, 0), (1, 0, 0), 90).translate((0, p.bar_h / 2, pt.CRADLE_FLOOR + p.bar_d / 2)))
    k = p.cradles // 2
    y = pt.bow_at(p, False, 0.5) - pt.CRADLE_MARKS[0]
    items = [("cradle", pt.glue_cradle(p, k), "printed"), ("wedge", pt.glue_wedge(p).translate((-24, p.bar_h, pt.CRADLE_FLOOR)), "printed"),
             ("string", pt.cyl("x", (y, pt.CRADLE_FLOOR + 3.2), 0.35, -110, 110), "belt")]
    for n, ws, c in (("strip", strips, "alu"), ("splice", splices, "steel"), ("core", pt.bar_cores(p), "printed")):
        items += [(n, lay(w), c) for w in ws]
    save("glue_up", [i for i in items if i[1].solids().vals()])


def pulley_scenes(p: P, d):
    """For tools/pulleys.html: the drive pulley on its motor and the idler in its corner block, cut down the middle, and
    the two printed parts with what goes into them pulled apart. All from the bottom-right corner."""
    names = {n: (w, COL[c]) for n, w, c in corner_set(p)}
    inner = pt.box(-400, p.x_t, -400, 400, -400, 4000)                        # the half away from the image stays

    def scene(name, z0, z1, whole, opened):
        a, clip = cq.Assembly(name=name), pt.box(-400, 400, -400, 400, z0, z1)
        for n in whole + opened:
            w = names[n][0].intersect(clip)
            a.add((w.intersect(inner) if n in opened else w).val(), name=n, color=names[n][1])
        a.export(os.path.join(d, f"{name}.glb"), tolerance=0.02, angularTolerance=0.12)

    scene("cut_pulley", p.z_te - 16, p.z_p + 40, ["motor_17HS16", "pulley_screw"], ["pulley_20T", "belt", "motor_block", "extrusion_2020x400"])
    scene("cut_idler", p.z_unit_bottom - 5, p.z_tb + 16, ["idler_screw"], ["idler_20T", "idler_bearings", "belt", "corner_block", "extrusion_2020x400"])
    a = cq.Assembly(name="apart")
    stand = lambda w, z, x, up=0.0: w.translate((-p.x_t, -p.y_t, -z)).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, 0, up))   # hub or cone up
    bearings, screw = pt.idler_axle(p)
    b0, b1 = bearings.solids().vals()
    for n, w, c in [("pulley_20T", stand(pt.pulley(p), p.z_p, -18), "printed"), ("idler_20T", stand(pt.idler(p), p.z_i, 18), "printed"),
                    ("bearing_1", stand(cq.Workplane(obj=b0), p.z_i, 18, 13), "steel"), ("bearing_2", stand(cq.Workplane(obj=b1), p.z_i, 18, 24), "steel")]:
        a.add(w.val(), name=n, color=COL[c])
    ps = pt.pulley_screw(p).solids().vals()
    a.add(stand(cq.Workplane(obj=cq.Compound.makeCompound(ps)), p.z_p, -18).val(), name="pulley_screw", color=COL["steel"])
    a.export(os.path.join(d, "apart.glb"), tolerance=0.02, angularTolerance=0.12)


def main():
    p = P()
    d = os.path.join(OUT, "preview")
    os.makedirs(d, exist_ok=True)
    scene_corner(p).export(os.path.join(d, "corner_park.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_corner(p, p.travel).export(os.path.join(d, "corner_scope.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_full(p).export(os.path.join(d, "full.glb"), tolerance=0.5, angularTolerance=0.3)
    scene_full(p, True).export(os.path.join(d, "full_covered.glb"), tolerance=0.5, angularTolerance=0.3)
    scene_corner(p, 60.0, True).export(os.path.join(d, "corner_box.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_shell(p).export(os.path.join(d, "shell.glb"), tolerance=0.5, angularTolerance=0.3)
    inside_scenes(p, d)
    joint_scenes(p, d)
    pulley_scenes(p, d)


if __name__ == "__main__" and not {"--section", "--joints"} & set(sys.argv):
    main()


# ---------------------------------------------------------------- section drawing
def outline(wire):
    """Points (y, z) along a closed wire, corner to corner."""
    segs = []
    for e in wire:                                          # edges in order
        n = 1 if e.geomType() == "LINE" else 48
        segs.append([e.positionAt(k / n) for k in range(n + 1)])
    if len(segs) > 1 and min((segs[0][0] - q).Length for q in (segs[1][0], segs[1][-1])) < 1e-3:
        segs[0].reverse()
    pts = list(segs[0])
    for s in segs[1:]:
        if (s[0] - pts[-1]).Length > (s[-1] - pts[-1]).Length:
            s.reverse()
        pts += s[1:]
    return [(v.y, v.z) for v in pts]


def turned(pts, left):
    """The same outline running counterclockwise (left) or clockwise, so holes stay open when filled."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:]))
    return pts if (area > 0) == left else pts[::-1]


def slice_x(shape, x):
    """Faces of a solid cut at x, each as a list of outlines (outer first, then holes)."""
    cut = shape.intersect(pt.box(x, x + 1.0, -400, 400, -400, 4000).val())
    return [[turned(outline(f.outerWire()), True)] + [turned(outline(w), False) for w in f.innerWires()] for f in cut.Faces()
            if f.normalAt().x < -0.99 and abs(f.Center().x - x) < 0.01]


def section(p: P, path):
    """Two slices straight through the printed box at a hinge arm, where the roller has its spring in it: top edge and
    bottom edge. The bottom one also shows the mask partway in, so it is clear which side of the screen it runs on."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch, Rectangle
    from matplotlib.path import Path
    assert p.flip, "the drawing is laid out for the flip-up version"
    ink, dim, green = "#1d2126", "#5b636d", "#12a04a"
    red, lid, alu, steel, wood, pine, grey = "#e8543a", "#a83320", "#8fa3b5", "#3d4650", "#cfa56b", "#ead7ba", "#d9dde2"
    i = p.hinge_segs[0]
    x = sum(pt.rail_x(p, i)) / 2                            # the top unit is the bottom one turned: x -> W - x, z -> H - z
    whole = [(slice_x(w.val(), x), "#7e8b98" if n == "bar_core" else "#e4e8ec") for n, w in pt.bar_pieces(p)]
    both = [(slice_x(next(pt.lid_rail(p, *r) for r in pt.lid_rail_x(p) if r[0] < x < r[1]).val(), x), lid),
            (slice_x(pt.ring_parts(p)[0][1].val(), x), alu), *whole, (slice_x(pt.roller_tube(p).val(), x), grey),
            (slice_x(pt.fabric_roll(p).val(), x), ink), (slice_x(pt.roller_spring(p, False).val(), x), green),
            (slice_x(pt.roller_axle(p).val(), x), steel), (slice_x(pt.screen_frame(p).val(), x), pine),
            (slice_x(pt.screen_surface(p).val(), x), ink)]
    low = [(slice_x(pt.shell_rail(p, i).val(), x), red)] + both
    high = [(slice_x(pt.shell_rail(p, i, True).val(), x), red), (slice_x(pt.hinge_arm(p, i).val(), x), steel)] + both
    flip = lambda faces: [[[(y, p.H - z) for y, z in r] for r in f] for f in faces]
    high = [(flip(f), c) for f, c in high] + [(slice_x(pt.ledger(p).val(), p.W - x), wood)]
    high += [(slice_x(pt.hinge_leaves(p, m).val(), p.W - x), steel) for m in (True, False)]

    def draw(ax, faces, fc, **kw):
        for rings in faces:
            verts, codes = [], []
            for r in rings:
                verts += r
                codes += [Path.MOVETO] + [Path.LINETO] * (len(r) - 2) + [Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(verts, codes), **{"fc": fc, "ec": ink, "lw": 0.5, **kw}))

    def lab(ax, at, to, text, c=ink):
        ax.annotate(text, at, to, fontsize=11.5, color=c, va="center", arrowprops=dict(arrowstyle="-", color=dim, lw=0.8, shrinkB=0))

    def name(ax, y, z, text, c=dim, fs=10.5, **kw):
        ax.text(y, z, text, ha="center", va="center", fontsize=fs, color=c, **kw)

    fig, axs = plt.subplots(1, 2, figsize=(13, 8.6), facecolor="white")
    top, bot, H, front = axs[0], axs[1], p.H, p.cover_back_y + p.cover_t
    for ax, z0, items in ((top, H - 82.0, high), (bot, -102.0, low)):
        z1 = z0 + 250.0
        ax.add_patch(Rectangle((p.y_real_wall - 9, z0), 9, z1 - z0, fc="#eceff2", ec="#aab2bb", hatch="///", lw=0.6))
        for faces, c in items:
            draw(ax, faces, c)
        ax.set_xlim(-100, 118)
        ax.set_ylim(z0, z1)
        ax.set_aspect("equal")
        ax.axis("off")
        name(ax, p.y_real_wall - 21, z1 - 8, "WALL", ink, 12, weight="bold")
        ax.annotate("SEATS", (116, z1 - 8), (74, z1 - 8), fontsize=12, weight="bold", color=ink, va="center",
                    arrowprops=dict(arrowstyle="->", color=ink, lw=1.4))
    # the mask partway in: bar moved up, fabric from the roller to the bar
    t = 92.0
    bot.plot([p.y_fabric] * 2, [p.z_roller, p.z_bar_top_park + t], color=ink, lw=2.0)
    for faces, _ in whole:
        draw(bot, [[[(y, z + t) for y, z in r] for r in f] for f in faces], "#eef0f2", ls=(0, (4, 2)), lw=0.9)
    lab(top, (p.y_real_wall + 10, H + 140), (2, H + 148), "wall ledger, 1x4, lagged to the studs")
    lab(top, (p.y_pivot, p.z_hinge), (2, H + 122), "30 in piano hinge (two)")
    top.annotate("steel\nhinge arm", (p.y_shell - 1.5, H - 24), (p.y_shell + 18, H - 52), fontsize=11.5, color=steel, ha="center", va="center",
                 arrowprops=dict(arrowstyle="-", color=dim, lw=0.8, shrinkB=0))
    lab(top, (front - 1.5, H + 54), (54, H + 58), "printed front lid,\nscrews off (velvet)", lid)
    lab(top, (p.y_t + 4, H - p.z_bar_c), (54, H + 14), "mask bar, printed core")
    lab(top, (p.y_t + 4, H - p.z_bar_c + p.bar_h / 2 - p.strip_t / 2), (54, H + 34), "aluminum strips\nglued to its edges")
    lab(top, (-9, H - 40), (54, H - 30), "screen's 1x3 frame")
    lab(bot, (0, 100), (54, 108), "screen face")
    lab(bot, (p.y_t + 4, p.z_bar_c + t), (54, p.z_bar_c + t), "mask partway in: bar\nand fabric run in front\nof the screen")
    lab(bot, (p.y_roller + p.spr_od / 2 - 1.0, p.z_roller + 3), (54, -14), "roller spring on an\naxle that never turns", green)
    lab(bot, (front - 1.5, -50), (54, -44), "printed front lid,\nvelvet wrapped", lid)
    lab(bot, (20, p.z_out + 1.5), (54, -68), "printed box, 3 mm:\nback and outer edge", "#c8402a")
    name(bot, p.y_shell + 19, 58, "1 x 1.5 in\naluminum tube,\nall the way\nround", ink)
    arrow = lambda a, b: bot.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color=ink, lw=1.1, shrinkA=0, shrinkB=0))
    arrow((p.y_real_wall, p.z_out - 12), (front, p.z_out - 12))
    name(bot, (p.y_real_wall + front) / 2, p.z_out - 19, f"{front - p.y_real_wall:.0f} mm off the wall", ink, 12, weight="bold")
    yb = p.y_real_wall - 19
    arrow((yb, 0), (yb, p.z_out))
    bot.plot([yb - 4, 0], [0, 0], color=dim, lw=0.7, ls=(0, (6, 4)))
    bot.text(yb - 3, p.z_out / 2, f"{-p.z_out:.0f} mm border", ha="right", va="center", rotation=90, fontsize=12, color=ink, weight="bold")
    top.set_title("Top edge, through a hinge arm", fontsize=15, color=ink, weight="bold", loc="left")
    bot.set_title("Bottom edge", fontsize=15, color=ink, weight="bold", loc="left")
    fig.text(0.5, 0.02, "Slices through the CAD model, seen from the side. Same scale.", ha="center", fontsize=11, color=dim)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.05, wspace=0.02)
    fig.savefig(path, dpi=130)


if __name__ == "__main__" and "--section" in sys.argv:
    section(P(), os.path.join(OUT, "section.png"))


# ---------------------------------------------------------------- the second version's joints
def shaded(items, eye, target, scale, size):
    """Picture (rows x columns x 3) of (shape, color) pairs with their edges drawn in, looking from eye to target."""
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    for w, rgb in items:
        verts, tris = w.val().tessellate(0.05, 0.2)
        pts, cells, mesh = vtk.vtkPoints(), vtk.vtkCellArray(), vtk.vtkPolyData()
        for v in verts:
            pts.InsertNextPoint(*v.toTuple())
        for t in tris:
            cells.InsertNextCell(3, t)
        mesh.SetPoints(pts)
        mesh.SetPolys(cells)
        whole = vtk.vtkCleanPolyData()                       # one point per corner, so the edges between faces are found
        whole.SetInputData(mesh)
        smooth = vtk.vtkPolyDataNormals()
        smooth.SetInputConnection(whole.GetOutputPort())
        smooth.SetFeatureAngle(25)
        edges = vtk.vtkFeatureEdges()
        edges.SetInputConnection(whole.GetOutputPort())
        edges.SetFeatureAngle(25)
        edges.ColoringOff()
        for source, color, width in ((smooth, rgb, 0), (edges, (0.11, 0.13, 0.15), 1.6)):
            m, a = vtk.vtkPolyDataMapper(), vtk.vtkActor()
            m.SetInputConnection(source.GetOutputPort())
            m.ScalarVisibilityOff()
            if width:
                m.SetResolveCoincidentTopologyToPolygonOffset()
                m.SetRelativeCoincidentTopologyLineOffsetParameters(0, -4)
                a.GetProperty().SetLineWidth(width)
                a.GetProperty().LightingOff()
            a.SetMapper(m)
            a.GetProperty().SetColor(*color)
            a.GetProperty().SetAmbient(0.35)
            a.GetProperty().SetDiffuse(0.7)
            ren.AddActor(a)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(8)
    win.SetSize(*size)
    win.AddRenderer(ren)
    cam = ren.GetActiveCamera()
    cam.SetPosition(*eye)
    cam.SetFocalPoint(*target)
    cam.SetViewUp(0, 0, 1)
    cam.ParallelProjectionOn()
    cam.SetParallelScale(scale)
    ren.ResetCameraClippingRange()
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    grab.ReadFrontBufferOff()
    grab.Update()
    img = grab.GetOutput()
    return vtk_to_numpy(img.GetPointData().GetScalars()).reshape(img.GetDimensions()[1], img.GetDimensions()[0], -1)[::-1, :, :3]


def printed_joints(p: P, path):
    """How the version with printed joints goes together: two box sections, two lids, and slices through a lid on the box."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    ink, dim, box_c, box_2, lid_c, lid_2 = "#1d2126", "#5b636d", "#8f9dab", "#aebac6", "#d98a2b", "#e9ab5c"
    rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    near = lambda w, x, d=0.0, a=80, b=80: w.intersect(pt.box(x - a, x + b, -200, 200, -200, 200)).translate((d, 0, 0))
    x, rows = pt.rail_x(p, 1)[1], pt.lid_rail_x(p)
    xl = rows[1][1]
    sections = shaded([(near(pt.shell_rail(p, 1), x), rgb(box_c)), (near(pt.shell_rail(p, 2), x, 40.0), rgb(box_2))],
                      (x + 330, 420, 260), (x + 20, -10, -22), 72, (1300, 900))
    lids = shaded([(near(pt.lid_rail(p, *rows[1]), xl, 0.0, 95), rgb(lid_c)), (near(pt.lid_rail(p, *rows[2]), xl, 26.0, 1, 95), rgb(lid_2))],
                  (xl - 190, -420, 210), (xl + 16, 24, -42), 60, (1300, 900))
    fig = plt.figure(figsize=(15.6, 11.4), facecolor="white")
    grid = fig.add_gridspec(2, 2, left=0.02, right=0.98, top=0.95, bottom=0.05, wspace=0.05, hspace=0.12, height_ratios=(1, 0.86))
    for k, (img, title) in enumerate(((sections, "Box sections: two keys slide into two slots, front to back"), (lids, "Lids, seen from behind: one key in each joint, superglued"))):
        ax = fig.add_subplot(grid[0, k])
        ax.imshow(img)
        ax.axis("off")
        ax.set_title(title, fontsize=15, color=ink, weight="bold", loc="left")
    on = replace(p, clip_pull=0.0)                          # fingers drawn as they sit behind the rib
    c = pt.lid_clips(on, "x", *rows[1])
    wall, lid = pt.shell_rail(on, 1).val(), pt.lid_rail(on, *rows[1]).val()
    yf, zi = p.cover_back_y, p.z_out + p.shell_t
    notes = {(c[0] + c[1]) / 2: ("Lid on the box, between two fingers", [((yf - 0.6, p.z_out + 0.9), (yf - 6.5, p.z_out - 4.2), "45° bevel: pulls the lid tight to the wall"),
                                 ((yf - p.snap_flange_d - 1.1, zi + 1.0), (yf - 24.5, zi + 6.6), "rib, 1.6 mm high: the lid's\nflange drops behind it")]),
             c[1]: ("Lid on the box, at a spring finger", [((yf - 18.2, zi + 1.4), (yf - 24.5, zi + 7.2), "finger hooks behind the rib\n(3 on each top and bottom lid,\n2 on each side lid)")])}
    for k, (at, (title, marks)) in enumerate(notes.items()):
        ax = fig.add_subplot(grid[1, k])
        for shape, fc in ((wall, box_c), (lid, lid_c)):
            for rings in slice_x(shape, at):
                ax.add_patch(Polygon(rings[0], fc=fc, ec=ink, lw=1.0))
        for tip, to, text in marks:
            ax.annotate(text, tip, to, fontsize=13, color=ink, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=dim, lw=1.0, shrinkB=2))
        ax.text(yf + 1.5, zi + 12.3, "lid", fontsize=13, color="white", ha="center", va="center", weight="bold")
        ax.text(yf - 28.0, zi - 1.5, "outer wall of the box, 3 mm", fontsize=12, color=ink, ha="center", va="center")
        ax.annotate("SEATS", (yf + 11.5, zi + 6), (yf + 5.6, zi + 6), fontsize=12, weight="bold", color=ink, va="center", arrowprops=dict(arrowstyle="->", color=ink, lw=1.4))
        ax.set_xlim(yf - 36, yf + 13)
        ax.set_ylim(p.z_out - 6, zi + 15)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=15, color=ink, weight="bold", loc="left")
    fig.text(0.5, 0.015, "From the CAD model. Put together, the box is no bigger outside than in the bolted version.", ha="center", fontsize=12, color=dim)
    fig.savefig(path, dpi=130)


if __name__ == "__main__" and "--joints" in sys.argv:
    printed_joints(P(joints="printed"), os.path.join(OUT + "_printed_joints", "printed_joints.png"))
