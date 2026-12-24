"""Small drawing engine for drawings.py: exact line views (hidden lines removed), sections, balloons and dimensions,
straight from the CadQuery solids into a vector PDF.

Every line comes from the solids and every dimension is measured between model points, so a drawing can't disagree with
the model. A balloon's leader is aimed with a picture of which part is in front at each spot, so it always ends on a
visible piece of the part it names.
"""
import math

import cadquery as cq
import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepLib import BRepLib
from OCP.GCPnts import GCPnts_TangentialDeflection
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from PIL import Image
from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from scipy import ndimage

MM = 72 / 25.4
SHEET = (431.8, 279.4)                                  # ANSI B, 17 x 11 in
INK, DIM, FAINT, RED = HexColor("#15181c"), HexColor("#1f4e8c"), HexColor("#7b848e"), HexColor("#b3261e")
PX = 8.0                                                # pixels per mm of paper, for the shading and the balloon aim


def fonts(folder="/usr/share/fonts/truetype/liberation"):
    pdfmetrics.registerFont(TTFont("R", f"{folder}/LiberationSans-Regular.ttf"))
    pdfmetrics.registerFont(TTFont("B", f"{folder}/LiberationSans-Bold.ttf"))


class Part:
    """One solid on a drawing. item = its number in the parts list (None: context only)."""

    def __init__(self, item, shape, color, move=(0, 0, 0)):
        self.item, self.color, self.move = item, color, np.array(move, float)
        shape = shape.val() if isinstance(shape, cq.Workplane) else shape
        self.home = shape
        self.shape = shape.translate(cq.Vector(*map(float, move))) if any(move) else shape

    def moved(self, *d):
        return Part(self.item, self.shape, self.color, d)


def polyline(edge, scale):
    c = BRepAdaptor_Curve(edge)
    pts = GCPnts_TangentialDeflection(c, 0.15, 0.05 * scale)
    return [(pts.Value(i).X(), pts.Value(i).Y()) for i in range(1, pts.NbPoints() + 1)]


class View:
    """One view. n = direction toward the viewer, right = direction to the right on paper. anchor (model point) lands on
    `at` (mm on the sheet). clip = (left, right, down, up) in mm of paper around `at`. cut = a model point on the section
    plane: everything on the viewer's side of it is taken away, and depth is how far behind it the view looks."""

    def __init__(self, sheet, parts, n, scale, anchor, at, right=None, clip=None, cut=None, depth=6000.0, shade=True, hatch=True, line=0.18):
        n = np.array(n, float) / np.linalg.norm(n)
        r = np.cross((0, 0, 1), n) if right is None else np.array(right, float)
        self.n, self.r = n, r / np.linalg.norm(r)
        self.u = np.cross(self.n, self.r)
        self.sheet, self.k, self.anchor, self.at = sheet, scale, np.array(anchor, float), np.array(at, float)
        self.clip = clip or (400, 400, 400, 400)
        self.line, self.hatch, self.depth = line, hatch, depth
        self.cut = None if cut is None else np.array(cut, float)
        self.parts = [q for q in map(self._keep, parts) if q is not None]
        self._raster(shade)
        self._draw(shade)

    # ---- geometry
    def uv(self, pt):
        d = np.asarray(pt, float) - self.anchor
        return d @ self.r, d @ self.u

    def to(self, pt):
        a, b = self.uv(pt)
        return self.at[0] + a * self.k, self.at[1] + b * self.k

    def _keep(self, q):
        """Drop what falls outside the clip window; cut the rest at the section plane."""
        bb = q.shape.BoundingBox()
        cs = np.array([(x, y, z) for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax) for z in (bb.zmin, bb.zmax)]) - self.anchor
        a, b, l, rr, d, up = cs @ self.r * self.k, cs @ self.u * self.k, *self.clip
        if a.max() < -l or a.min() > rr or b.max() < -d or b.min() > up:
            return None
        q.faces = []
        if self.cut is None:
            return q
        dist = (cs + self.anchor - self.cut) @ self.n
        if dist.min() >= -1e-6 or dist.max() < -self.depth:
            return None
        if dist.max() > 1e-6:
            big = 6000.0
            pl = cq.Plane(origin=tuple(self.cut), xDir=tuple(self.r), normal=tuple(self.n))
            tool = cq.Workplane(pl).rect(2 * big, 2 * big).extrude(-self.depth).val()
            s = q.shape.intersect(tool)
            if not s.Solids():
                return None
            new = Part(q.item, s, q.color)
            new.faces = [f for f in s.Faces() if f.geomType() == "PLANE" and np.dot(f.normalAt().toTuple(), self.n) > 0.9999
                         and abs(np.dot(np.array(f.Center().toTuple()) - self.cut, self.n)) < 1e-3]
            return new
        return q

    def _raster(self, shade):
        """Which part is in front at each pixel, and how the light falls on it."""
        l, r, d, up = self.clip
        ext = [[1e9, -1e9], [1e9, -1e9]]
        meshes = []
        for q in self.parts:
            v, t = q.shape.tessellate(max(0.05, 0.05 / self.k), 0.3)
            v = np.array([p.toTuple() for p in v]) - self.anchor
            a, b, z = v @ self.r * self.k, v @ self.u * self.k, v @ self.n
            meshes.append((a, b, z, np.array(t)))
            for e, w in zip(ext, (a, b)):
                e[0], e[1] = min(e[0], w.min()), max(e[1], w.max())
        self.x0, self.x1 = max(-l, ext[0][0] - 1), min(r, ext[0][1] + 1)
        self.y0, self.y1 = max(-d, ext[1][0] - 1), min(up, ext[1][1] + 1)
        W, H = int((self.x1 - self.x0) * PX) + 1, int((self.y1 - self.y0) * PX) + 1
        zb, idb, lum = np.full((H, W), -1e9, np.float32), np.full((H, W), -1, np.int16), np.zeros((H, W), np.float32)
        for i, (a, b, z, t) in enumerate(meshes):
            X, Y = (a - self.x0) * PX, (b - self.y0) * PX
            tx, ty, tz = X[t], Y[t], z[t]
            area = (tx[:, 1] - tx[:, 0]) * (ty[:, 2] - ty[:, 0]) - (tx[:, 2] - tx[:, 0]) * (ty[:, 1] - ty[:, 0])
            c0, c1 = np.ceil(tx.min(1)).clip(0).astype(int), np.floor(tx.max(1)).clip(max=W - 1).astype(int)
            r0, r1 = np.ceil(ty.min(1)).clip(0).astype(int), np.floor(ty.max(1)).clip(max=H - 1).astype(int)
            # light from the upper left of the viewer
            e1 = np.stack([(tx[:, 1] - tx[:, 0]) / PX / self.k, (ty[:, 1] - ty[:, 0]) / PX / self.k, tz[:, 1] - tz[:, 0]], 1)
            e2 = np.stack([(tx[:, 2] - tx[:, 0]) / PX / self.k, (ty[:, 2] - ty[:, 0]) / PX / self.k, tz[:, 2] - tz[:, 0]], 1)
            nn = np.cross(e1, e2)
            nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
            li = 0.74 + 0.26 * np.clip(nn @ np.array([-0.35, 0.45, 0.82]), 0, 1)
            for j in np.nonzero((area > 1e-9) & (c0 <= c1) & (r0 <= r1))[0]:
                gx, gy = np.arange(c0[j], c1[j] + 1)[None, :], np.arange(r0[j], r1[j] + 1)[:, None]
                x, y, A = tx[j], ty[j], area[j]
                w1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / A
                w2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / A
                zz = tz[j, 0] + w1 * (tz[j, 1] - tz[j, 0]) + w2 * (tz[j, 2] - tz[j, 0])
                sl = np.s_[r0[j]:r1[j] + 1, c0[j]:c1[j] + 1]
                ok = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6) & (zz > zb[sl])
                zb[sl][ok], idb[sl][ok], lum[sl][ok] = zz[ok], i, li[j]
        self.ids = idb
        self.items = np.array([q.item if q.item else -1 for q in self.parts] + [-1])
        self.rgb = None
        if shade:
            pal = np.array([[HexColor(q.color).red, HexColor(q.color).green, HexColor(q.color).blue] for q in self.parts] + [[1, 1, 1]])
            col = pal[idb]
            col = col * lum[..., None] if self.cut is None else 1 - (1 - col * lum[..., None]) * 0.45       # behind a section: paler
            img = np.zeros((H, W, 4), np.uint8)
            img[..., :3], img[..., 3] = (col * 255).clip(0, 255), np.where(idb >= 0, 255, 0)
            self.rgb = Image.fromarray(img[::-1])

    # ---- drawing
    def _path(self, polys, close=False):
        c, p = self.sheet.c, self.sheet.c.beginPath()
        for pts in polys:
            for m, (a, b) in enumerate(pts):
                x, y = (self.at[0] + a * self.k) * MM, (self.at[1] + b * self.k) * MM
                (p.moveTo if m == 0 else p.lineTo)(x, y)
            if close:
                p.close()
        return p

    def _draw(self, shade):
        c = self.sheet.c
        c.saveState()
        w = c.beginPath()
        w.rect((self.at[0] + self.x0) * MM, (self.at[1] + self.y0) * MM, (self.x1 - self.x0) * MM, (self.y1 - self.y0) * MM)
        c.clipPath(w, stroke=0, fill=0)
        if self.rgb is not None:
            h, wd = self.rgb.size[1] / PX, self.rgb.size[0] / PX
            c.drawImage(ImageReader(self.rgb), (self.at[0] + self.x0 - 0.5 / PX) * MM, (self.at[1] + self.y0 - 0.5 / PX) * MM, wd * MM, h * MM, mask="auto")
        for i, q in enumerate(self.parts):
            for f in q.faces:
                rings = []
                for wire in [f.outerWire()] + f.innerWires():
                    pts = []
                    for e in ordered(wire):
                        pts += e
                    rings.append([((np.array(v) - self.anchor) @ self.r, (np.array(v) - self.anchor) @ self.u) for v in pts])
                c.saveState()
                c.setFillColor(HexColor(q.color))
                c.drawPath(self._path(rings, True), stroke=0, fill=1, fillMode=0)
                if self.hatch:
                    c.clipPath(self._path(rings, True), stroke=0, fill=0, fillMode=0)
                    self._hatch(rings, 45 if (q.item or i) % 2 else 135)
                c.restoreState()
        a = HLRBRep_Algo()
        for q in self.parts:
            a.Add(q.shape.wrapped)
        o = self.anchor
        a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(*map(float, o)), gp_Dir(*map(float, self.n)), gp_Dir(*map(float, self.r)))))
        a.Update()
        a.Hide()
        h = HLRBRep_HLRToShape(a)
        c.setLineCap(1)
        c.setLineJoin(1)
        for lw, comp in ((self.line, h.VCompound()), (self.line, h.OutLineVCompound()), (self.line * 0.4, h.Rg1LineVCompound())):
            if comp is None or comp.IsNull():
                continue
            BRepLib.BuildCurves3d_s(comp)
            c.setStrokeColor(INK)
            c.setLineWidth(lw * MM)
            c.drawPath(self._path([polyline(e.wrapped, 1 / self.k) for e in cq.Shape.cast(comp).Edges()]), stroke=1, fill=0)
        c.restoreState()

    def _hatch(self, rings, ang, gap=1.5):
        c = self.sheet.c
        P = np.array([q for r in rings for q in r]) * self.k + self.at
        t = math.radians(ang)
        d, m = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        s, w = P @ d, P @ m
        c.setStrokeColor(Color(0, 0, 0, 0.33))
        c.setLineWidth(0.09 * MM)
        for g in np.arange(math.floor(w.min() / gap) * gap, w.max() + gap, gap):
            a, b = d * (s.min() - 1) + m * g, d * (s.max() + 1) + m * g
            c.line(a[0] * MM, a[1] * MM, b[0] * MM, b[1] * MM)

    # ---- annotation
    def window(self):
        """Dash-dot frame round a clipped view."""
        c = self.sheet.c
        c.saveState()
        c.setStrokeColor(FAINT)
        c.setLineWidth(0.13 * MM)
        c.setDash(6, 3)
        c.rect((self.at[0] + self.x0) * MM, (self.at[1] + self.y0) * MM, (self.x1 - self.x0) * MM, (self.y1 - self.y0) * MM)
        c.restoreState()

    def _spots(self, item):
        m = np.isin(self.ids, np.nonzero(self.items == item)[0])
        if not m.any():
            return None
        dt = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
        ys, xs = np.nonzero(dt >= min(0.75 * dt.max(), 7))
        return np.stack([self.at[0] + self.x0 + xs / PX, self.at[1] + self.y0 + ys / PX], 1), dt[ys, xs]

    def aim(self, item, frm, near=None):
        """A visible spot of the part, the one closest to frm (or to a model point, near)."""
        s = self._spots(item)
        if s is None:
            self.sheet.missing.append(item)
            return None
        frm = self.to(near) if near is not None else frm
        return s[0][np.argmin(((s[0] - np.array(frm)) ** 2).sum(1))]

    def balloons(self, items, x, y0, y1, side, near=None, order=True):
        """A column of balloons with names at x, spread from y0 (bottom) to y1 (top). side: "L" or "R" of the view."""
        near = near or {}
        t = {i: self.aim(i, (x, (y0 + y1) / 2), near.get(i)) for i in items}
        items = [i for i in items if t[i] is not None]
        if order:
            items = sorted(items, key=lambda i: t[i][1])
        else:
            items = items[::-1]
        ys = np.linspace(y0, y1, len(items)) if len(items) > 1 else [(y0 + y1) / 2]
        for _ in range(6 if order else 0):              # swap neighbors while that uncrosses leaders, aim again, repeat
            before = list(items)
            for _ in items:
                for a in range(len(items) - 1):
                    if crosses((x, ys[a]), t[items[a]], (x, ys[a + 1]), t[items[a + 1]]):
                        items[a], items[a + 1] = items[a + 1], items[a]
            t = {i: self.aim(i, (x, y), near.get(i)) for i, y in zip(items, ys)}
            if before == items:
                break
        for i, y in zip(items, ys):
            self.sheet.balloon(i, (x, y), t[i], side)

    def row(self, items, y, xa, xb):
        """A row of bare numbers above or below the view, left to right in the order of the parts."""
        t = {i: self.aim(i, ((xa + xb) / 2, y)) for i in items}
        items = sorted((i for i in items if t[i] is not None), key=lambda i: t[i][0])
        for i, x in zip(items, np.linspace(xa, xb, len(items))):
            self.sheet.balloon(i, (x, y), self.aim(i, (x, y)), None)

    def dim(self, a, b, off, text=None, along=None, color=DIM, dec=0, pre="", post="", slide=0.0):
        """Dimension between two model points, measured along "u" (across) or "v" (up) of the view. off = where the
        dimension line sits: mm of paper from `at`, on the other axis."""
        (ua, va), (ub, vb) = self.uv(a), self.uv(b)
        along = along or ("u" if abs(ub - ua) >= abs(vb - va) else "v")
        val = abs(ub - ua) if along == "u" else abs(vb - va)
        text = text or f"{pre}{val:.{dec}f}{post}"
        X, Y = self.at
        if along == "u":
            pa, pb = (X + ua * self.k, Y + va * self.k), (X + ub * self.k, Y + vb * self.k)
            da, db = (pa[0], Y + off), (pb[0], Y + off)
        else:
            pa, pb = (X + ua * self.k, Y + va * self.k), (X + ub * self.k, Y + vb * self.k)
            da, db = (X + off, pa[1]), (X + off, pb[1])
        self.sheet.dimline(pa, pb, da, db, text, color, slide)


def crosses(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def ordered(wire):
    """Edges of a closed wire as point lists, head to tail."""
    segs = []
    for e in wire:
        n = 1 if e.geomType() == "LINE" else 40
        segs.append([e.positionAt(k / n).toTuple() for k in range(n + 1)])
    d = lambda a, b: math.dist(a, b)
    if len(segs) > 1 and min(d(segs[0][0], q) for q in (segs[1][0], segs[1][-1])) < 1e-3:
        segs[0].reverse()
    end = segs[0][-1]
    for s in segs[1:]:
        if d(s[0], end) > d(s[-1], end):
            s.reverse()
        end = s[-1]
    return segs


class Sheet:
    def __init__(self, c, names, info):
        self.c, self.names, self.info, self.used = c, names, info, set()
        self.missing = []                               # numbers a view asked for but can't show: drawings.py stops on these

    # ---- basics, all in mm of paper
    def text(self, x, y, s, size=2.6, font="R", color=INK, align="l", bg=False, angle=0):
        c, pt = self.c, size * MM
        w = pdfmetrics.stringWidth(s, font, pt)
        c.saveState()
        c.translate(x * MM, y * MM)
        c.rotate(angle)
        dx = {"l": 0, "c": -w / 2, "r": -w}[align]
        if bg:
            c.setFillColor(white)
            c.rect(dx - 1.2, -0.25 * pt, w + 2.4, 1.12 * pt, stroke=0, fill=1)
        c.setFillColor(color)
        c.setFont(font, pt)
        c.drawString(dx, 0, s)
        c.restoreState()
        return w / MM

    def wrap(self, x, y, s, width, size=2.6, font="R", color=INK, lead=1.35, bullet=None):
        """Paragraph, returns the y below it."""
        if bullet:
            self.text(x, y, bullet, size, "B", color)
            x, width = x + 5, width - 5
        row = ""
        for word in s.split():
            t = (row + " " + word).strip()
            if pdfmetrics.stringWidth(t, font, size * MM) / MM > width and row:
                self.text(x, y, row, size, font, color)
                y, row = y - size * lead, word
            else:
                row = t
        self.text(x, y, row, size, font, color)
        return y - size * lead

    def seg(self, a, b, lw=0.13, color=INK, dash=None):
        c = self.c
        c.saveState()
        c.setStrokeColor(color)
        c.setLineWidth(lw * MM)
        if dash:
            c.setDash(*dash)
        c.line(a[0] * MM, a[1] * MM, b[0] * MM, b[1] * MM)
        c.restoreState()

    def arrow(self, tip, frm, color=INK, size=2.0):
        d = np.array(tip, float) - np.array(frm, float)
        d /= np.linalg.norm(d) + 1e-9
        m = np.array([-d[1], d[0]])
        p = self.c.beginPath()
        for k, q in enumerate((np.array(tip), tip - d * size + m * size * 0.17, tip - d * size - m * size * 0.17)):
            (p.lineTo if k else p.moveTo)(q[0] * MM, q[1] * MM)
        p.close()
        self.c.saveState()
        self.c.setFillColor(color)
        self.c.drawPath(p, stroke=0, fill=1)
        self.c.restoreState()

    def dimline(self, pa, pb, da, db, text, color, slide=0.0, size=2.5):
        for p, d in ((pa, da), (pb, db)):
            v = np.array(d) - np.array(p)
            n = np.linalg.norm(v)
            if n > 1.2:
                v = v / n
                self.seg(np.array(p) + v * 0.8, np.array(d) + v * 1.2, 0.09, color)
        L = math.dist(da, db)
        v = (np.array(db) - np.array(da)) / L
        vert = abs(v[1]) > abs(v[0])
        w = pdfmetrics.stringWidth(text, "R", size * MM) / MM
        if L < 5.0:                                     # arrows from outside
            for e, s in ((np.array(da), -1), (np.array(db), 1)):
                self.seg(e, e + v * s * 4, 0.11, color)
                self.arrow(e, e + v * s * 4, color, 1.6)
        else:
            self.seg(da, db, 0.11, color)
            self.arrow(da, db, color)
            self.arrow(db, da, color)
        mid = (np.array(da) + np.array(db)) / 2 + v * slide
        if L < w + 5 and not slide:                     # no room between the arrows: text past the far end
            up = v if (v[1] > 0 if vert else v[0] > 0) else -v
            mid = mid + up * (L / 2 + w / 2 + (5 if L < 5 else 1.5))
        if vert:
            self.text(mid[0] + size * 0.35, mid[1], text, size, "R", color, "c", True, 90)
        else:
            self.text(mid[0], mid[1] - size * 0.35, text, size, "R", color, "c", True)

    def balloon(self, item, at, to, side="R"):
        if to is None:
            return
        r, at, to = 2.9, np.array(at, float), np.array(to, float)
        d = (to - at) / (np.linalg.norm(to - at) + 1e-9)
        self.seg(at + d * r, to, 0.13)
        c = self.c
        c.saveState()
        c.setFillColor(INK)
        c.circle(to[0] * MM, to[1] * MM, 0.45 * MM, stroke=0, fill=1)
        c.setFillColor(white)
        c.setStrokeColor(INK)
        c.setLineWidth(0.2 * MM)
        c.circle(at[0] * MM, at[1] * MM, r * MM, stroke=1, fill=1)
        c.restoreState()
        self.text(at[0], at[1] - 0.95, str(item), 2.7, "B", INK, "c")
        self.used.add(item)
        if side is None:                                # number only: the sheet has a key
            return
        name = self.names[item]
        x, al = (at[0] + r + 1.1, "l") if side == "R" else (at[0] - r - 1.1, "r")
        if name[1]:
            self.text(x, at[1] + 0.35, name[0], 2.5, "B", INK, al)
            self.text(x, at[1] - 2.6, name[1], 2.2, "R", FAINT, al)
        else:
            self.text(x, at[1] - 0.9, name[0], 2.5, "B", INK, al)

    def key(self, x, y, items, cols=(9, 34, 40)):
        """What the numbers on the sheet mean, for views where names don't fit."""
        return self.table(x, y, cols, [(i, *self.names[i][:2]) for i in sorted(items)], ("No.", "Part", ""), row_h=3.9)

    def note(self, at, to, s, side="R", color=INK, size=2.4):
        """Plain leader with text, for things without a number."""
        self.seg(at, to, 0.11, color)
        self.c.setFillColor(color)
        self.c.circle(to[0] * MM, to[1] * MM, 0.4 * MM, stroke=0, fill=1)
        rows = s.split("\n")
        for k, row in enumerate(rows):
            self.text(at[0] + (1.2 if side == "R" else -1.2), at[1] - 0.85 + (len(rows) - 1) * size * 0.65 - k * size * 1.3, row, size, "R", color, "l" if side == "R" else "r")

    def title(self, x, y, s, sub=""):
        w = self.text(x, y, s, 3.6, "B")
        if sub:
            self.text(x + w + 2.5, y, sub, 2.5, "R", FAINT)

    def table(self, x, y, cols, rows, head=None, size=2.4, row_h=4.2, zebra=True):
        """cols: widths. Returns y below the table. A cell can be (text, url)."""
        W = sum(cols)
        if head:
            self.c.setFillColor(HexColor("#2c3947"))
            self.c.rect(x * MM, (y - row_h) * MM, W * MM, row_h * MM, stroke=0, fill=1)
            cx = x
            for w, h in zip(cols, head):
                self.text(cx + 1.2, y - row_h + 1.3, h, size, "B", white)
                cx += w
            y -= row_h
        for k, r in enumerate(rows):
            if zebra and k % 2:
                self.c.setFillColor(HexColor("#f0f3f6"))
                self.c.rect(x * MM, (y - row_h) * MM, W * MM, row_h * MM, stroke=0, fill=1)
            cx = x
            for w, s in zip(cols, r):
                url = None
                if isinstance(s, tuple):
                    s, url = s
                s, z = str(s), size
                while pdfmetrics.stringWidth(s, "R", z * MM) / MM > w - 2 and z > 1.9:
                    z -= 0.05
                if pdfmetrics.stringWidth(s, "R", z * MM) / MM > w - 1.2:
                    raise ValueError(f"table cell too long: {s}")
                self.text(cx + 1.2, y - row_h + 1.3, s, z, "R", DIM if url else INK)
                if url:
                    self.c.linkURL(url, (cx * MM, (y - row_h) * MM, (cx + w) * MM, y * MM))
                cx += w
            y -= row_h
        self.seg((x, y), (x + W, y), 0.13, FAINT)
        return y

    def frame(self, title, no, total, scale):
        c, (W, H) = self.c, SHEET
        c.setStrokeColor(INK)
        c.setLineWidth(0.35 * MM)
        c.rect(7 * MM, 7 * MM, (W - 14) * MM, (H - 14) * MM)
        x, w, h = W - 7 - 158, 158, 17
        c.setFillColor(white)
        c.rect(x * MM, 7 * MM, w * MM, h * MM, stroke=1, fill=1)
        self.seg((x + 100, 7), (x + 100, 7 + h), 0.18)
        self.seg((x + 136, 7), (x + 136, 7 + h), 0.18)
        self.text(x + 3, 17, title, 4.2, "B")
        self.text(x + 3, 12.6, self.info["what"], 2.3, "R", FAINT)
        self.text(x + 3, 9.3, self.info["model"], 2.3, "R", FAINT)
        self.text(x + 102.5, 19.3, f"Scale {scale}", 2.5, "B")
        self.text(x + 102.5, 15.6, "Dimensions in mm", 2.2)
        self.text(x + 102.5, 12.3, "Print at 11 x 17 in, 100%", 2.2)
        self.text(x + 102.5, 9.0, self.info["date"], 2.2)
        self.text(x + 147, 17.8, "SHEET", 2.2, "R", FAINT, "c")
        self.text(x + 147, 11.2, f"{no} / {total}", 5.0, "B", INK, "c")
