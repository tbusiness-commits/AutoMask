"""Preview scenes as GLB (open in any glTF viewer, or Windows 3D Viewer).

    python render.py   -> out/preview/*.glb

tools/shot.mjs turns them into the PNGs in out/ (needs Node, three and Playwright).
"""
import os
import sys

import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as pt  # noqa: E402
from build import COL, OUT, corner_set, unit  # noqa: E402
from params import P  # noqa: E402


def scene_corner(p: P, travel=0.0):
    a = cq.Assembly(name="corner")
    clip = pt.box(-140, 80, -70, 60, -150, 340)
    moving = {"carriage", "bar_shoe", "v_wheels"}
    for n, wp, c in corner_set(p):
        s = wp.translate((0, 0, travel)) if n in moving else wp
        a.add(s.val(), name=n, color=COL[c])
    a.add(pt.roller_plug(p, p.drum_d_bot).val(), name="roller_plug", color=COL["printed"])
    a.add(pt.spool(p, p.coil_id_bot).val(), name="spool", color=COL["printed"])
    a.add(pt.hem_bar(p).translate((0, 0, travel)).intersect(clip).val(), name="hem_bar", color=COL["alu"])
    a.add(pt.roller_tube(p).intersect(clip).val(), name="roller_tube", color=COL["alu"])
    fab = pt.fabric_roll(p).intersect(clip)
    a.add(fab.val(), name="fabric", color=COL["fabric"])
    return a


def scene_full(p: P):
    a = cq.Assembly(name="full")
    for top in (False, True):
        for n, s, c in unit(p, top):
            a.add(s, name=("t_" if top else "b_") + n, color=COL[c])
    fb = p.frame_border
    a.add(pt.box(-fb, p.W + fb, p.y_wall, 0, -fb, p.H + fb).cut(pt.box(0, p.W, -100, 10, 0, p.H)).val(),
          name="frame", color=COL["frame"])
    a.add(pt.box(0, p.W, -12, -10, 0, p.H).val(), name="screen", color=COL["screen"])
    return a


def main():
    p = P()
    d = os.path.join(OUT, "preview")
    os.makedirs(d, exist_ok=True)
    scene_corner(p).export(os.path.join(d, "corner_park.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_corner(p, p.travel).export(os.path.join(d, "corner_scope.glb"), tolerance=0.1, angularTolerance=0.2)
    scene_full(p).export(os.path.join(d, "full.glb"), tolerance=0.5, angularTolerance=0.3)


if __name__ == "__main__":
    main()
