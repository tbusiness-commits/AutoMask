"""Pictures of the small test version, into out_mini/. Needs a screen: on a server run it with xvfb-run -a.

    python render_mini.py            # all
    python render_mini.py front open # some
"""
import dataclasses
import math
import os
import sys

import cadquery as cq
import vtk

import build as full
import build_mini as bm
import mini_parts as mp
import parts as pt
from mini_params import Mini

COLOR = {"printed": (0.36, 0.40, 0.47), "frame": (0.50, 0.42, 0.30), "anod": (0.55, 0.58, 0.63), "alu": (0.62, 0.66, 0.72), "motor": (0.20, 0.20, 0.22), "belt": (0.95, 0.60, 0.10),
         "fabric": (0.10, 0.10, 0.11), "screen": (0.96, 0.96, 0.96), "steel": (0.72, 0.73, 0.76), "shoe": (0.85, 0.35, 0.20), "velvet": (0.15, 0.15, 0.17),
         "wood": (0.42, 0.55, 0.45), "spring": (0.20, 0.80, 0.40)}


def actor(s, color, opacity=1.0, tol=0.08):
    pts, tri = s.tessellate(tol, 0.25)
    points, cells = vtk.vtkPoints(), vtk.vtkCellArray()
    for q in pts:
        points.InsertNextPoint(-q.x, -q.y, q.z)                                         # seats toward -y, like the STEP and the Fusion model
    for t in tri:
        cells.InsertNextCell(3, t)
    poly = vtk.vtkPolyData()
    poly.SetPoints(points)
    poly.SetPolys(cells)
    n = vtk.vtkPolyDataNormals()
    n.SetInputData(poly)
    n.SetFeatureAngle(30)
    m = vtk.vtkPolyDataMapper()
    m.SetInputConnection(n.GetOutputPort())
    a = vtk.vtkActor()
    a.SetMapper(m)
    a.GetProperty().SetColor(*color)
    a.GetProperty().SetOpacity(opacity)
    a.GetProperty().SetAmbient(0.28)
    a.GetProperty().SetDiffuse(0.75)
    a.GetProperty().SetSpecular(0.08)
    e = vtk.vtkFeatureEdges()
    e.SetInputConnection(n.GetOutputPort())
    e.BoundaryEdgesOff(), e.NonManifoldEdgesOff(), e.ManifoldEdgesOff(), e.FeatureEdgesOn()
    e.SetFeatureAngle(30)
    e.ColoringOff()
    em = vtk.vtkPolyDataMapper()
    em.SetInputConnection(e.GetOutputPort())
    ea = vtk.vtkActor()
    ea.SetMapper(em)
    ea.GetProperty().SetColor(0.03, 0.03, 0.04)
    ea.GetProperty().SetLineWidth(1.0)
    return a, ea


def shot(name, items, direction, zoom=1.15, size=(1600, 1100), focus=None, up=(0, 0, 1)):
    r = vtk.vtkRenderer()
    r.SetBackground(0.97, 0.97, 0.98)
    for s, c, *o in items:
        for a in actor(s, COLOR[c], *o):
            r.AddActor(a)
    w = vtk.vtkRenderWindow()
    w.SetOffScreenRendering(1)
    w.SetMultiSamples(8)
    w.SetSize(*size)
    w.AddRenderer(r)
    r.SetUseSSAO(False)
    c = r.GetActiveCamera()
    c.ParallelProjectionOn()
    b = r.ComputeVisiblePropBounds()
    f = focus or [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
    c.SetFocalPoint(*f)
    c.SetPosition(*(a + 3000 * d for a, d in zip(f, direction)))
    c.SetViewUp(*up)
    r.ResetCamera()
    if focus:
        c.SetFocalPoint(*f)
        c.SetPosition(*(a + 3000 * d for a, d in zip(f, direction)))
        r.ResetCameraClippingRange()
    c.Zoom(zoom)
    w.Render()
    g = vtk.vtkWindowToImageFilter()
    g.SetInput(w)
    g.ReadFrontBufferOff()
    o = vtk.vtkPNGWriter()
    o.SetFileName(os.path.join(bm.OUT, f"{name}.png"))
    o.SetInputConnection(g.GetOutputPort())
    o.Write()
    print(name, flush=True)


def machine(p, travel=0.0, lids=True, deg=0.0, stand=True):
    """Everything as [(shape, color)], masks moved in by travel, swung open by deg."""
    out = []
    for n, s, m in bm.all_items(p):
        col = next((c for k, x, c in table(p) if k == n), "printed")
        if n.startswith("lid_") and not lids:
            continue
        s = s.translate(cq.Vector(0, 0, m * travel)) if m else s
        out.append((full.swing(s, p, deg) if deg else s, col))
    if travel:
        rot, _ = full.placers(p)
        drop = pt.box(1 - p.tube_past_image, p.W + p.tube_past_image - 1, p.y_fabric - p.fabric_t, p.y_fabric, p.z_roller, p.z_bar_c + travel + p.bar_h / 2).val()
        out += [(full.swing(x, p, deg) if deg else x, "fabric") for x in (drop, rot(drop))]
    return out + ([(s, c) for _, s, c in bm.mini_fixed(p)] if stand else [])


def table(p):
    rows = bm.mini_box(p) + bm.mini_frame(p) + full.covers(p) + bm.controller(p)
    return rows + [(("top " if t else "bottom ") + n, s, c) for t in (False, True) for n, s, c in bm.mini_unit(p, t)]


def unit3(x, y, z):
    n = math.sqrt(x * x + y * y + z * z)
    return x / n, y / n, z / n


def main():
    p = dataclasses.replace(Mini(), clip_pull=0.0)
    _, mir = full.placers(p)
    props = [(mp.prop(p).val(), "wood"), (mir(mp.prop(p)), "wood")]
    near = lambda items, *b: [(s, c) for s, c in items if not full.bb_apart(s.BoundingBox(), pt.box(*b).val().BoundingBox())]
    shots = {
        "front": lambda: shot("front", machine(p, p.travel), unit3(0.45, -1, 0.35), 1.35),
        "lids_off": lambda: shot("lids_off", machine(p, p.travel, lids=False), unit3(0.35, -1, 0.3), 1.35),
        "back": lambda: shot("back", machine(p), unit3(-0.5, 1, 0.3), 1.35),
        "open": lambda: shot("open", machine(p, deg=p.prop_deg) + props, unit3(1, -0.55, 0.18), 1.3),
        "corner": lambda: shot("corner", near(machine(p, 30.0, lids=False, stand=False), -90, 60, -70, 60, -80, 170), unit3(0.35, -1, 0.35), 3.6, focus=(20, 0, 60)),
        "hinge": lambda: shot("hinge", near(machine(p), 130, 300, -110, 60, 380, 500), unit3(0.5, 0.7, 0.75), 4.5, focus=(-220, 40, 430)),
    }
    for k in sys.argv[1:] or shots:
        shots[k]()


if __name__ == "__main__":
    main()
