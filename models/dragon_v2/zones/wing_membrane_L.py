"""Zone: wing_membrane_L - torn dark crimson bat-wing skin between the arm, the 4 fingers and the flank.

Panels are parametrised grids P(s, t): s runs along the bones from the wrist to the trailing edge,
t across from bone A to bone B. Each grid cell is one lofted skin strip, so the skin can be torn:
tears skip cells, fray the cells around them and leave dangling flaps. Veins, rolled trailing
edges and a few scales are separate parts on top.
"""
import math
from mathutils import Vector
from shared import *

V = Vector
TH = 0.04                                  # skin thickness
NG = V((-0.46, 0.74, 0.57)).normalized()   # rough wing-plane normal (sag side)


def curve(pts):
    pts = [V(p) for p in pts]
    ls = [0.0]
    for a, b in zip(pts, pts[1:]):
        ls.append(ls[-1] + (b - a).length)
    tot = ls[-1]

    def f(u):
        x = min(max(u, 0.0), 1.0) * tot
        for i in range(1, len(pts)):
            if x <= ls[i] or i == len(pts) - 1:
                k = (x - ls[i - 1]) / max(ls[i] - ls[i - 1], 1e-9)
                return pts[i - 1].lerp(pts[i], min(max(k, 0.0), 1.0))
    return f


def _tri_closest(p, a, b, c):
    """closest point to p on triangle abc (Ericson)."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = ab.dot(ap), ac.dot(ap)
    if d1 <= 0 and d2 <= 0:
        return a
    bp = p - b
    d3, d4 = ab.dot(bp), ac.dot(bp)
    if d3 >= 0 and d4 <= d3:
        return b
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        return a + ab * (d1 / (d1 - d3))
    cp = p - c
    d5, d6 = ab.dot(cp), ac.dot(cp)
    if d6 >= 0 and d5 <= d6:
        return c
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        return a + ac * (d2 / (d2 - d6))
    va = d3 * d6 - d5 * d4
    if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        return b + (c - b) * w
    den = 1.0 / (va + vb + vc)
    return a + ab * (vb * den) + ac * (vc * den)


_FAN = []
PANELS = []


def fan_normal(p, default):
    """normal of the planned plane triangle that p projects onto (oriented like NG)."""
    best, bk = default, 1e9
    for a, b, c in _FAN:
        e1, e2 = b - a, c - a
        h = NG.cross(e2)
        det = e1.dot(h)
        if abs(det) < 1e-9:
            continue
        f = 1.0 / det
        sv = p - a
        u = f * sv.dot(h)
        if u < -1e-6 or u > 1 + 1e-6:
            continue
        q = sv.cross(e1)
        v = f * NG.dot(q)
        if v < -1e-6 or u + v > 1 + 1e-6:
            continue
        k = f * e2.dot(q)
        if abs(k) < abs(bk):
            n = e1.cross(e2).normalized()
            bk, best = k, (n if n.dot(NG) >= 0 else -n)
    return best


def to_proxy(p):
    """p moved along the wing-plane normal onto the planned wing plane (fan of triangles from the
    centroid); unchanged if it lies outside the polygon."""
    best, bk = None, 1e9
    for a, b, c in _FAN:
        e1, e2 = b - a, c - a
        h = NG.cross(e2)
        det = e1.dot(h)
        if abs(det) < 1e-9:
            continue
        f = 1.0 / det
        sv = p - a
        u = f * sv.dot(h)
        if u < -1e-6 or u > 1 + 1e-6:
            continue
        q = sv.cross(e1)
        v = f * NG.dot(q)
        if v < -1e-6 or u + v > 1 + 1e-6:
            continue
        k = f * e2.dot(q)
        if abs(k) < abs(bk):
            bk, best = k, p + NG * k
    if best is not None:
        return best
    q, bd = p, 1e9
    for a, b, c in _FAN:
        r = _tri_closest(p, a, b, c)
        d = (r - p).length_squared
        if d < bd:
            q, bd = r, d
    return q if bd < 0.09 else p


class Panel:
    def __init__(self, name, A, B, ns, nt, scal, sag, tears=()):
        self.name, self.A, self.B = name, A, B
        self.ns, self.nt, self.scal, self.sag = ns, nt, scal, sag
        self.tears = list(tears)
        n = (A(1) - A(0)).cross(B(0.5) - A(0.5)).normalized()
        self.N = n if n.dot(NG) >= 0 else -n

    def U(self, t):
        return 1.0 - self.scal * math.sin(math.pi * t) ** 1.2

    def P(self, s, t):
        u = s * self.U(t)
        a, b = self.A(u), self.B(u)
        p = a.lerp(b, t)
        fac = 1.0 if self.scal > 0 else (1.0 - s ** 3)
        if self.name != "pro":
            w = min(1.0, min(t, 1 - t) / 0.07)
            w = w * w * (3 - 2 * w)
            p = p + (to_proxy(p) - p) * w
        amp = min(self.sag * (b - a).length, 0.07)
        return p + self.N * (amp * math.sin(math.pi * t) * fac)

    def nrm(self, s, t):
        if self.name == "pro":
            return self.N
        return fan_normal(self.P(s, t), self.N)

    def width(self, s, t0, t1):
        return (self.P(s, t1) - self.P(s, t0)).length

    def tear_d(self, s, t):
        """smallest normalised distance to any tear (1 = rim)."""
        best = 9.0
        for (a, b, rs, rt) in self.tears:
            ax, ay, bx, by = a[0] / rs, a[1] / rt, b[0] / rs, b[1] / rt
            px, py = s / rs, t / rt
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            k = 0.0 if L2 < 1e-9 else min(max(((px - ax) * dx + (py - ay) * dy) / L2, 0.0), 1.0)
            d = math.hypot(px - (ax + k * dx), py - (ay + k * dy))
            best = min(best, d)
        return best

    def tear_dir(self, s, t):
        """+1 if the nearest tear lies at larger s than the point."""
        best, sg = 9.0, 1
        for (a, b, rs, rt) in self.tears:
            cs = (a[0] + b[0]) / 2
            d = math.hypot((s - cs) / rs, (t - (a[1] + b[1]) / 2) / rt)
            if d < best:
                best, sg = d, (1 if cs > s else -1)
        return sg


def build(ctx):
    rng = ctx.rng
    W = WING_L
    poly = [V(W["root"]), V(W["elbow"]), V(W["wrist"])] + [V(W["fingers"][i][2]) for i in range(4)] + [V(W["body"])]
    cen = sum(poly, V((0, 0, 0))) / len(poly)
    _FAN[:] = [(cen, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
    wrist = V(W["wrist"])
    fing = [curve(wing_bone_points("finger%d" % i, 8)) for i in range(1, 5)]
    arm_pts = wing_bone_points("forearm", 8)[::-1] + wing_bone_points("humerus", 8)[::-1][1:]
    arm = curve(arm_pts)                                  # wrist -> elbow -> root
    body = V(W["body"])
    rootp = V(W["root"])
    flank = curve([tuple(wrist), tuple(wrist.lerp(body, 0.5) + V((0, 0.12, 0.05))), tuple(body)])
    chord = curve([tuple(wrist), tuple(rootp)])
    prop_b = lambda u: arm(u).lerp(chord(u), 0.75)

    panels = [
        Panel("pro", arm, prop_b, 5, 2, 0.0, 0.10, []),
        Panel("f12", fing[0], fing[1], 6, 7, 0.03, 0.07,
              [((0.55, 0.50), (0.62, 0.55), 0.08, 0.12)]),
        Panel("f23", fing[1], fing[2], 6, 7, 0.03, 0.07,
              [((1.02, 0.55), (0.86, 0.50), 0.11, 0.09)]),
        Panel("f34", fing[2], fing[3], 6, 7, 0.03, 0.07,
              [((0.42, 0.40), (0.42, 0.40), 0.07, 0.10)]),
        Panel("r1", fing[3], flank, 6, 8, 0.03, 0.07,
              [((1.02, 0.42), (0.34, 0.56), 0.15, 0.05), ((0.62, 0.84), (0.62, 0.84), 0.06, 0.08)]),
        Panel("r2", flank, arm, 6, 8, 0.0, 0.05,
              [((0.55, 0.38), (0.55, 0.38), 0.06, 0.08)]),
    ]
    PANELS[:] = panels
    rect = [(-1, -1), (-1, 1), (1, 1), (1, -1)]

    def jagged(k):
        j = [rng.uniform(0.15, 0.55) for _ in range(4)]
        return [(-1, -1), (-0.2, -1 + j[0] * 0.5), (0.5, -1), (1, -0.4 + j[1] * 0.5), (1, 0.5),
                (0.4, 1 - j[2] * 0.6), (-0.4, 1), (-1, 0.3 - j[3] * 0.3)]

    # ------------------------------------------------------------------ skin: one sheet per panel
    # (rebuilt by the orchestrator: rows of strip cells read as stacked slats with stepped edges)
    for pn in panels:
        NS, NT = (20, 6) if pn.name == "pro" else (44, 30)
        pts = [[tuple(pn.P(i / NS, j / NT)) for j in range(NT + 1)] for i in range(NS + 1)]
        keep = [[pn.tear_d((i + 0.5) / NS, (j + 0.5) / NT) >= rng.uniform(0.8, 1.25) for j in range(NT)]
                for i in range(NS)]
        ctx.sheet(pts, TH, mat="membrane", keep=keep, name="skin_" + pn.name)
        # frayed flaps hanging from the rims of the tears
        rims = [(i, j) for i in range(NS) for j in range(NT) if keep[i][j] and any(
            0 <= i + di < NS and 0 <= j + dj < NT and not keep[i + di][j + dj]
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        rng.shuffle(rims)
        for (i, j) in rims[:min(len(rims), 7)]:
            sc, tc = (i + 0.5) / NS, (j + 0.5) / NT
            p0 = pn.P(sc, tc)
            g = V((0, 0, -1))
            g = (g - pn.N * g.dot(pn.N)).normalized()
            sd = pn.N.cross(g).normalized() * rng.uniform(-0.4, 0.4)
            L = rng.uniform(0.12, 0.28)
            hwf = max(pn.width(sc, j / NT, (j + 1) / NT) * 0.5, 0.03) * rng.uniform(0.5, 0.8)
            fpath, fsc = [], []
            for k in range(4):
                u = k / 3
                q = p0 + g * (L * u) + sd * (L * u * u) + pn.N * (0.05 * u * u)
                q.z = max(q.z, 2.72)
                fpath.append(tuple(q))
                fsc.append((hwf * (1 - 0.8 * u), TH * 0.4))
            ctx.loft(fpath, jagged(1), fsc, mat="membrane" if rng.random() < 0.6 else "belly",
                     up=tuple(pn.N), name="flap_" + pn.name)
        # old healed scars: slightly thicker, paler patches on the skin
        if pn.name != "pro":
            for _ in range(3):
                s0, t0_ = rng.uniform(0.2, 0.7), rng.uniform(0.2, 0.65)
                if pn.tear_d(s0 + 0.06, t0_ + 0.08) < 1.6:
                    continue
                ds, dt = rng.uniform(0.08, 0.16), rng.uniform(0.1, 0.2)
                patch = [[tuple(pn.P(s0 + ds * a / 4, t0_ + dt * c / 4) + pn.nrm(s0, t0_) * (TH * 0.45))
                          for c in range(5)] for a in range(5)]
                ctx.sheet(patch, TH * 0.4, mat="belly", name="scar_" + pn.name)

    # ------------------------------------------------------------------ rolled trailing edges
    for pn in panels:
        if pn.scal <= 0:
            continue
        for q in range(4):
            ts = [(q + k / 3) / 4 for k in range(4)]
            if min(pn.tear_d(0.98, t) for t in ts) < 1.1:
                continue
            ctx.loft([tuple(pn.P(0.985, t)) for t in ts], rect,
                     [(0.03, TH * 0.75)] * 4, mat="scale3", up=tuple(pn.nrm(0.985, ts[1])), samples=2,
                     name="edge_" + pn.name)

    # ------------------------------------------------------------------ veins
    def vein(pn, pts, r0, r1, name):
        keep = []
        for (s, t) in pts:
            if pn.tear_d(s, t) < 1.12:
                break
            keep.append((s, t))
        if len(keep) < 3:
            return
        n = len(keep)
        path = [tuple(pn.P(s, t) + pn.nrm(s, t) * (TH * 0.5 + r0 * 0.55)) for s, t in keep]
        prof = [(math.cos(2 * math.pi * k / 6), math.sin(2 * math.pi * k / 6)) for k in range(6)]
        sc_ = [(r0 + (r1 - r0) * i / (n - 1),) * 2 for i in range(n)]
        ctx.loft(path, prof, sc_, mat="scale2", up=tuple(pn.nrm(*keep[n // 2])), samples=2, name=name)

    for pn in panels:
        if pn.name == "pro":
            continue
        starts = [0.14, 0.34, 0.54, 0.74]
        for side in (0, 1):
            for k, s0 in enumerate(starts):
                tend = (0.14 + 0.12 * k + rng.uniform(-0.03, 0.03))
                if side:
                    tend = 1 - tend
                    # B-side vein runs from t=1 back towards the interior
                pts = []
                for m in range(7):
                    f = m / 6
                    s = s0 + (0.96 - s0) * f ** 0.9
                    t = (1.0 if side else 0.0) + (tend - (1.0 if side else 0.0)) * f ** 1.25
                    pts.append((s, t))
                vein(pn, pts, 0.014 - 0.002 * k, 0.005, "vein_" + pn.name)
                # a branch from the middle of the vein
                (sm, tm) = pts[3]
                tb = tend + (0.14 if tend < 0.5 else -0.14)
                bp = [(sm + (0.95 - sm) * m / 4, tm + (tb - tm) * (m / 4) ** 1.2) for m in range(5)]
                vein(pn, bp, 0.008, 0.004, "vein_branch_" + pn.name)

    # fine capillaries crossing between the main veins
    for pn in panels[1:]:
        for k in range(4):
            s0 = rng.uniform(0.2, 0.7)
            t0v = rng.uniform(0.15, 0.7)
            pts = [(s0 + 0.2 * m / 3, t0v + 0.16 * math.sin(m * 1.2 + k) * (1 if k % 2 else -1) + 0.05 * m / 3) for m in range(4)]
            vein(pn, pts, 0.006, 0.0035, "capillary_" + pn.name)

    # the leading panel: two veins from the elbow
    pro = panels[0]
    for tt in (0.35, 0.7):
        vein(pro, [(0.1 + 0.8 * m / 5, tt * math.sin(math.pi * (0.1 + 0.8 * m / 5)) ** 0.5) for m in range(6)],
             0.011, 0.005, "vein_pro")

    # ------------------------------------------------------------------ scales hugging the bones
    for pn, t, ss in ((panels[1], 0.07, (0.12, 0.3, 0.5, 0.7)), (panels[2], 0.07, (0.14, 0.34, 0.54, 0.74)),
                      (panels[3], 0.07, (0.14, 0.34, 0.54)), (panels[4], 0.06, (0.16, 0.38, 0.6)),
                      (panels[5], 0.92, (0.2, 0.4, 0.6, 0.8)), (panels[5], 0.1, (0.3, 0.55, 0.8))):
        for s in ss:
            nn = pn.nrm(s, t)
            p = pn.P(s, t) + nn * (TH * 0.5)
            along = (pn.P(min(s + 0.05, 1), t) - pn.P(s, t)).normalized()
            if pn.tear_d(s, t) < 1.2:
                continue
            scale(ctx, tuple(p), tuple(nn), tuple(along), rng.uniform(0.07, 0.1),
                  mat=("scale3", "scale2")[rng.randrange(2)], name="skin_scale")
