"""Preview scenes as GLB (open in any glTF viewer, or Windows 3D Viewer).

    python render.py   -> out/preview/*.glb

tools/shot.mjs turns them into the PNGs in out/ (needs Node, three and Playwright).
"""
import os
import sys

import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as pt  # noqa: E402
from build import COL, OUT, corner_set, covers, fixed_items, flip_items, unit  # noqa: E402
from params import P  # noqa: E402


def scene_corner(p: P, travel=0.0):
    a = cq.Assembly(name="corner")
    clip = pt.box(-140, 80, -70, 60, -150, 340)
    moving = {"carriage", "bar_shoe", "v_wheels", "slide_shoes"}
    for n, wp, c in corner_set(p):
        s = wp.translate((0, 0, travel)) if n in moving else wp
        a.add(s.val(), name=n, color=COL[c])
    a.add(pt.roller_plug(p, p.drum_d_bot).val(), name="roller_plug", color=COL["printed"])
    a.add(pt.spool(p, p.coil_id_bot).val(), name="spool", color=COL["printed"])
    a.add(pt.hem_bar(p).translate((0, 0, travel)).intersect(clip).val(), name="hem_bar", color=COL["anod"])
    a.add(pt.roller_tube(p).intersect(clip).val(), name="roller_tube", color=COL["alu"])
    fab = pt.fabric_roll(p).intersect(clip)
    a.add(fab.val(), name="fabric", color=COL["fabric"])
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


def main():
    p = P()
    d = os.path.join(OUT, "preview")
    os.makedirs(d, exist_ok=True)
    scene_corner(p).export(os.path.join(d, "corner_park.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_corner(p, p.travel).export(os.path.join(d, "corner_scope.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_full(p).export(os.path.join(d, "full.glb"), tolerance=0.5, angularTolerance=0.3)
    scene_full(p, True).export(os.path.join(d, "full_covered.glb"), tolerance=0.5, angularTolerance=0.3)


if __name__ == "__main__" and "--viewer" not in sys.argv:
    main()


# ---------------------------------------------------------------- web viewer models
def viewer_models(p: P, d):
    """GLBs for viewer/index.html: static assembly, the two moving groups, and the printed parts."""
    from build import printed_parts
    moving = {"carriage", "bar_shoe", "v_wheels", "slide_shoes", "hem_bar"}
    groups = {"static": cq.Assembly(name="static"), "move_bottom": cq.Assembly(name="move_bottom"),
              "move_top": cq.Assembly(name="move_top")}
    for top in (False, True):
        for n, s, c in unit(p, top):
            base = n.rsplit("_", 1)[0] if n.endswith(("_L", "_R")) else n
            if base == "fabric":
                continue  # the viewer draws the fabric roll and drop itself
            g = ("move_top" if top else "move_bottom") if base in moving else "static"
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
        a.export(os.path.join(d, f"{k}.glb"), tolerance=0.3, angularTolerance=0.2)
        glb_to_json(os.path.join(d, f"{k}.glb"))
    pa = cq.Assembly(name="parts")
    for name, (shape, qty, mat, note) in printed_parts(p).items():
        pa.add(shape, name=name, color=cq.Color(0.85, 0.45, 0.2) if "TPU" in mat else cq.Color(0.3, 0.42, 0.6))
    pa.export(os.path.join(d, "parts.glb"), tolerance=0.05, angularTolerance=0.15)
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
            "flip": p.flip, "y_pivot": p.y_pivot, "z_pivot": p.z_pivot, "diag": p.diag_in,
            "checks": [{"n": n, "v": v, "ok": ok} for n, v, ok, _ in checks(p)]}
    with open(os.path.join(d, "model.json"), "w") as f:
        json.dump(meta, f)


if __name__ == "__main__" and "--viewer" in sys.argv:
    viewer_meta(P(), os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer"))
