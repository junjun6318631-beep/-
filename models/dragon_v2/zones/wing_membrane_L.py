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

    skins = {}
    # ------------------------------------------------------------------ skin: one sheet per panel
    # (rebuilt by the orchestrator: rows of strip cells read as stacked slats with stepped edges)
    for pn in panels:
        NS, NT = (20, 6) if pn.name == "pro" else (44, 30)
        pts = [[tuple(pn.P(i / NS, j / NT)) for j in range(NT + 1)] for i in range(NS + 1)]
        keep = [[pn.tear_d((i + 0.5) / NS, (j + 0.5) / NT) >= rng.uniform(0.8, 1.25) for j in range(NT)]
                for i in range(NS)]
        skins[pn.name] = ctx.sheet(pts, TH, mat="membrane", keep=keep, name="skin_" + pn.name)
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
                c0 = pn.P(s0 + ds / 2, t0_ + dt / 2)
                along = pn.P(s0 + ds, t0_ + dt / 2) - pn.P(s0, t0_ + dt / 2)
                across = (pn.P(s0 + ds / 2, t0_ + dt) - pn.P(s0 + ds / 2, t0_)).length
                ctx.lay_patch([skins[pn.name]], tuple(c0), across * 0.5, shape="ellipse",
                              scale=(along.length / max(across, 1e-3), 1.0), dir=tuple(along),
                              height=TH * 0.25, profile="lens", mat="belly",
                              up=tuple(pn.nrm(s0, t0_)), name="scar_" + pn.name)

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
    # Veins are low ridges sunk into the skin, a shade darker than the membrane (how a bat wing's
    # vessels read through the skin), not tubes on top of it. They branch like a tree from the bones
    # and taper; a vein never crosses another one (checked in the panel's (s, t) space). They are
    # laid with ctx.lay_curve so their base follows the real skin faces between the control points.
    drawn = {}                                                          # panel -> [(s, t) polylines]
    surf = {k: ctx.surface([v]) for k, v in skins.items()}

    def _cross(p1, p2, q1, q2):
        def o(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return (o(p1, p2, q1) * o(p1, p2, q2) < 0) and (o(q1, q2, p1) * o(q1, q2, p2) < 0)

    def vein(pn, pts, r0, r1, name, parent=None):
        keep = []
        lines = drawn.setdefault(pn.name, [])
        for i, (s, t) in enumerate(pts):
            if pn.tear_d(s, t) < 1.12:
                break
            if keep and any(_cross(keep[-1], (s, t), q[j], q[j + 1])
                            for q in lines if q is not parent for j in range(len(q) - 1)):
                break
            keep.append((s, t))
        if len(keep) < 3:
            return None
        lines.append(keep)
        # laid ON the skin sheet: the path is resampled and every vertex dropped onto the real
        # faces, so the vein follows the billow instead of cutting the chords under it
        path = [tuple(pn.P(s, t) + pn.nrm(s, t) * (TH * 0.5)) for s, t in keep]
        ctx.lay_curve(surf[pn.name], path, width=2 * r0, height=0.4 * r0, profile="ridge",
                      taper=(1.0, max(r1 / r0, 0.2)), fade=0.25, up=tuple(pn.nrm(*keep[0])),
                      mat="membrane_vein", name=name)
        return keep

    def branch(pn, par, f0, t_end, s_end, r0, name, m=5):
        i0 = int(round(f0 * (len(par) - 1)))
        sm, tm = par[i0]
        pts = [(sm + (s_end - sm) * (k / m), tm + (t_end - tm) * (1 - (1 - k / m) ** 2)) for k in range(m + 1)]
        return vein(pn, pts, r0, r0 * 0.3, name, parent=par)

    # main veins leave the bone and fan towards the trailing edge; the one that leaves nearest the
    # wrist reaches furthest into the panel, so the fan never crosses itself
    fan = [(0.12, 0.40), (0.32, 0.29), (0.52, 0.19), (0.72, 0.10)]
    for pn in panels:
        if pn.name == "pro":
            continue
        for side in (0, 1):
            mains = []
            for k, (s0, tend) in enumerate(fan):
                tend += rng.uniform(-0.02, 0.02)
                pts = []
                for m in range(9):
                    f = m / 8
                    s = s0 + (0.97 - s0) * f
                    t = tend * (1 - (1 - f) ** 2)
                    pts.append((s, 1 - t if side else t))
                mains.append((vein(pn, pts, 0.016 - 0.002 * k, 0.005, "vein_" + pn.name), tend))
            # each main vein sends one branch into the gap towards its outer neighbour, and the
            # branch one short twig back towards the bone side
            for k, (par, tend) in enumerate(mains):
                if not par:
                    continue
                outer = mains[k - 1][1] if k else 0.48
                tb = (tend + outer) / 2
                b = branch(pn, par, 0.45, 1 - tb if side else tb, 0.95, 0.009 - 0.001 * k, "vein_branch_" + pn.name)
                if b:
                    tw = tend + (tb - tend) * 0.35
                    branch(pn, b, 0.4, 1 - tw if side else tw, 0.9, 0.005, "vein_twig_" + pn.name, m=3)

    # the leading panel: two veins from the elbow
    pro = panels[0]
    for tt in (0.35, 0.7):
        vein(pro, [(0.1 + 0.8 * m / 5, tt * math.sin(math.pi * (0.1 + 0.8 * m / 5)) ** 0.5) for m in range(6)],
             0.013, 0.004, "vein_pro")

    for S_ in surf.values():
        S_.free()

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
