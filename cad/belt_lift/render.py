"""Preview scenes as GLB (open in any glTF viewer, or Windows 3D Viewer).

    python render.py             -> out/preview/*.glb
    python render.py --section   -> out/section.png, two slices through the model (needs matplotlib)
    python render.py --viewer    -> model files for viewer/index.html

tools/shot.mjs turns the previews into the PNGs in out/ (needs Node, three and Playwright).
"""
import os
import sys

import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as pt  # noqa: E402
from build import COL, OUT, box_items, corner_set, covers, fixed_items, flip_items, unit  # noqa: E402
from params import P  # noqa: E402


def scene_corner(p: P, travel=0.0, with_box=False, top=False, cut=None):
    """The bottom-right corner as seen from the seats, or the top-right one (the same parts turned over).
    cut: keep only what lies outside this x, to look into the corner from the middle of the screen."""
    a = cq.Assembly(name="corner")
    x1 = 400 if with_box else 80
    clip = pt.box(-140, x1, -70, 60, -150, 340)
    moving = {"carriage", "bar_shoe", "v_wheels", "slide_shoes"}
    outside = pt.box(-400, cut, -400, 400, -400, p.H + 400).val() if cut is not None else None

    def put(n, s, c, placed=False):
        s = s if isinstance(s, cq.Shape) else s.val()
        if top and not placed:
            s = s.mirror("XY", (0, 0, p.H / 2))
        if outside:
            s = s.intersect(outside)
        if s.Volume() > 0:
            a.add(s, name=n, color=c)

    for n, wp, c in corner_set(p):
        put(n, wp.translate((0, 0, travel)) if n in moving else wp, COL[c])
    put("roller_plug", pt.roller_plug(p), COL["printed"])
    put("spool", pt.spool(p), COL["printed"])
    put("springs", pt.springs(p, top, 0.5 if cut is None else 1.0), COL["spring"])
    put("hem_bar", pt.hem_bar(p).translate((0, 0, travel)).intersect(clip), COL["anod"])
    put("roller_tube", pt.roller_tube(p).intersect(clip), COL["alu"])
    put("fabric", pt.fabric_roll(p).intersect(clip), COL["fabric"])
    if travel > 0:                                  # fabric from the front of the roll up behind the bar
        put("fabric_drop", pt.box(1 - p.tube_past_image, x1, p.y_fabric - p.fabric_t, p.y_fabric, p.z_roller, p.z_bar_c + travel), COL["fabric"])
    if with_box:                                    # printed box with its lids off, on the tube ring
        z0, z1 = (p.H - 490, p.H + 150) if top else (-150, 490)
        near = pt.box(-140, 400, -90, 60, z0, z1).val()
        for n, s, c in box_items(p):
            bb = s.BoundingBox()
            if bb.xmin < 390 and bb.zmin < z1 - 10 and bb.zmax > z0 + 10:
                put(n, s.intersect(near), cq.Color(0.42, 0.47, 0.55) if c == "printed" else COL[c], True)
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


def spring_scenes(p: P, d):
    """For tools/springs.html: a top and a bottom corner with the mask partway in, whole and cut through the inner
    spring. The top one is moved down by the image height, so its z is the bottom one's with the sign turned."""
    for top in (True, False):
        for tail, cut in (("", None), ("_cut", pt.spring_xs(p)[1])):
            a = cq.Assembly(name="springs")
            a.add(scene_corner(p, 65.0, p.printed, top, cut), loc=cq.Location(cq.Vector(0, 0, -p.H if top else 0)))
            a.export(os.path.join(d, f"springs_{'top' if top else 'bottom'}{tail}.glb"), tolerance=0.05, angularTolerance=0.1)


def main():
    p = P()
    d = os.path.join(OUT, "preview")
    os.makedirs(d, exist_ok=True)
    scene_corner(p).export(os.path.join(d, "corner_park.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_corner(p, p.travel).export(os.path.join(d, "corner_scope.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_full(p).export(os.path.join(d, "full.glb"), tolerance=0.5, angularTolerance=0.3)
    scene_full(p, True).export(os.path.join(d, "full_covered.glb"), tolerance=0.5, angularTolerance=0.3)
    if p.printed:
        scene_corner(p, 60.0, True).export(os.path.join(d, "corner_box.glb"), tolerance=0.1, angularTolerance=0.2)
        scene_shell(p).export(os.path.join(d, "shell.glb"), tolerance=0.5, angularTolerance=0.3)
    spring_scenes(p, d)


if __name__ == "__main__" and not {"--viewer", "--section"} & set(sys.argv):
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
    """Two slices straight through the printed box at a hinge arm: top edge and bottom edge. The bottom one also
    shows the mask partway in, so it is clear which side of the screen it runs on."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch, Rectangle
    from matplotlib.path import Path
    assert p.printed and p.flip, "the drawing is laid out for the printed, flip-up version"
    ink, dim = "#1d2126", "#5b636d"
    red, lid, alu, steel, wood, pine, grey = "#e8543a", "#a83320", "#8fa3b5", "#3d4650", "#cfa56b", "#ead7ba", "#d9dde2"
    i = p.hinge_segs[0]
    x = sum(pt.rail_x(p, i)) / 2                            # the top unit is the bottom one turned: x -> W - x, z -> H - z
    bar = slice_x(pt.hem_bar(p).val(), x)
    both = [(slice_x(next(pt.lid_rail(p, *r) for r in pt.lid_rail_x(p) if r[0] < x < r[1]).val(), x), lid),
            (slice_x(pt.ring_parts(p)[0][1].val(), x), alu), (bar, grey), (slice_x(pt.roller_tube(p).val(), x), grey),
            (slice_x(pt.fabric_roll(p).val(), x), ink), (slice_x(pt.screen_frame(p).val(), x), pine),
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
    for ax, z0, items in ((top, H - 72.0, high), (bot, -122.0, low)):
        z1 = z0 + 262.0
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
    t = 108.0
    bot.plot([p.y_fabric] * 2, [p.z_roller, p.z_bar_top_park + t], color=ink, lw=2.0)
    draw(bot, [[[(y, z + t) for y, z in r] for r in f] for f in bar], "#eef0f2", ls=(0, (4, 2)), lw=0.9)
    for ax, zz in ((top, lambda z: H - z), (bot, lambda z: z)):
        name(ax, p.y_roller, zz(p.z_roller), "roller")
        name(ax, p.y_t, zz(p.z_bar_c), "mask\nbar")
    lab(top, (p.y_real_wall + 10, H + 140), (2, H + 150), "wall ledger, 1x4, lagged to the studs")
    lab(top, (p.y_pivot, p.z_hinge), (2, H + 118), "30 in piano hinge (two)")
    lab(top, (p.y_shell - 1.5, H + 62), (-34, H + 74), "steel hinge arm", steel)
    lab(top, (front - 1.5, H + 45), (54, H + 45), "printed front lid,\nscrews off (velvet)", lid)
    lab(top, (-9, H - 42), (54, H - 42), "screen's 1x3 frame")
    name(bot, -8, -73, "printed box, 3 mm:\nback and outer edge", "#c8402a", 11.5)
    name(bot, p.y_shell + 19, 54, "1 x 1.5 in\naluminum tube,\nall the way\nround", ink)
    lab(bot, (0, 117), (54, 117), "screen face")
    lab(bot, (p.y_t + 6, p.z_bar_c + t), (54, p.z_bar_c + t), "mask partway in: bar\nand fabric run in front\nof the screen")
    lab(bot, (front - 1.5, -45), (54, -45), "printed front lid,\nvelvet wrapped", lid)
    bot.annotate("", (p.y_real_wall, p.z_out - 14), (front, p.z_out - 14), arrowprops=dict(arrowstyle="<->", color=ink, lw=1.1, shrinkA=0, shrinkB=0))
    name(bot, (p.y_real_wall + front) / 2, p.z_out - 20, f"{front - p.y_real_wall:.0f} mm off the wall", ink, 12, weight="bold")
    top.set_title("Top edge, through a hinge arm", fontsize=15, color=ink, weight="bold", loc="left")
    bot.set_title("Bottom edge", fontsize=15, color=ink, weight="bold", loc="left")
    fig.text(0.5, 0.02, "Slices through the CAD model, seen from the side. Same scale.", ha="center", fontsize=11, color=dim)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.05, wspace=0.02)
    fig.savefig(path, dpi=130)


if __name__ == "__main__" and "--section" in sys.argv:
    section(P(), os.path.join(OUT, "section.png"))


# ---------------------------------------------------------------- web viewer models
def viewer_models(p: P, d):
    """GLBs for viewer/index.html: static assembly, the roller ends with their springs, the two moving groups, and the
    printed parts."""
    from build import printed_parts
    moving = {"carriage", "bar_shoe", "v_wheels", "slide_shoes", "hem_bar"}
    ends = {"roller_plug", "spool", "springs"}
    groups = {k: cq.Assembly(name=k) for k in ("static", "springs", "move_bottom", "move_top")}
    for top in (False, True):
        for n, s, c in unit(p, top):
            base = n.rsplit("_", 1)[0] if n.endswith(("_L", "_R")) else n
            if base == "fabric":
                continue  # the viewer draws the fabric roll and drop itself
            g = ("move_top" if top else "move_bottom") if base in moving else "springs" if base in ends else "static"
            groups[g].add(s, name=("t_" if top else "b_") + n, color=COL[c])
    groups["static"].add(pt.screen_frame(p).val(), name="frame", color=COL["frame"])
    groups["static"].add(pt.screen_surface(p).val(), name="screen", color=COL["screen"])
    for n, s, c in flip_items(p):
        groups["static"].add(s, name=n, color=COL[c])
    groups["fixed"] = cq.Assembly(name="fixed")
    for n, s, c in fixed_items(p) or [("none", pt.box(0, 1, 0, 1, 0, 1).val(), "steel")]:
        groups["fixed"].add(s, name=n, color=COL[c])
    groups["covers"] = cq.Assembly(name="covers")
    for n, s, c in covers(p):
        groups["covers"].add(s, name=n, color=COL[c])
    for k, a in groups.items():
        fine = 0.2 if k.startswith(("move", "springs")) else 0.6      # the box has hundreds of small holes: keep the download small
        a.export(os.path.join(d, f"{k}.glb"), tolerance=0.3, angularTolerance=fine)
        glb_to_json(os.path.join(d, f"{k}.glb"))
    pa = cq.Assembly(name="parts")
    for name, (shape, qty, mat, note) in printed_parts(p).items():
        pa.add(shape, name=name, color=cq.Color(0.85, 0.45, 0.2) if "TPU" in mat else cq.Color(0.3, 0.42, 0.6))
    pa.export(os.path.join(d, "parts.glb"), tolerance=0.08, angularTolerance=0.3)
    glb_to_json(os.path.join(d, "parts.glb"))


def glb_to_json(path):
    """The artifact host serves .json but not .glb, so wrap the GLB bytes as base64 in JSON."""
    import base64
    import json
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    with open(path[:-4] + ".json", "w") as f:
        json.dump({"glb_base64": data}, f)
    os.remove(path)


if __name__ == "__main__" and "--viewer" in sys.argv:
    vd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer")
    os.makedirs(vd, exist_ok=True)
    viewer_models(P(), vd)


def viewer_meta(p: P, d):
    import json
    from build import printed_parts
    from params import checks
    parts = []
    for name, (shape, qty, mat, note) in printed_parts(p).items():
        bb = shape.BoundingBox()
        parts.append({"name": name, "qty": qty, "mat": mat, "note": note,
                      "size": f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}"})
    meta = {"W": p.W, "H": p.H, "park_gap": p.park_gap, "overlap": p.image_overlap, "travel_max": p.travel_max,
            "y_fab": p.y_roller + p.roll_max_d / 2, "y_roller": p.y_roller, "z_roller": p.z_roller,
            "roll_r": p.roll_max_d / 2, "tube_r": p.tube_od / 2, "x_tube0": p.x_tube_end,
            "bar_bottom_park": p.z_bar_c - p.bar_h / 2, "parts": parts,
            "flip": p.flip, "y_pivot": p.y_pivot, "z_pivot": p.z_hinge, "diag": p.diag_in,
            "checks": [{"n": n, "v": v, "ok": ok} for n, v, ok, _ in checks(p)]}
    with open(os.path.join(d, "model.json"), "w") as f:
        json.dump(meta, f)


if __name__ == "__main__" and "--viewer" in sys.argv:
    viewer_meta(P(), os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer"))
