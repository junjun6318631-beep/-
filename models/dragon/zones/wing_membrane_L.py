"""Zone: wing_membrane_L - skin panels between the bone lines of shared.WING_L."""
import math
from mathutils import Vector
from shared import WING_L, wing_bone_points, spike

THICK = 0.022


class Rail:
    def __init__(self, pts):
        self.p = [Vector(q) for q in pts]
        self.c = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.c.append(self.c[-1] + (b - a).length)
        self.L = self.c[-1]

    def __call__(self, s):
        t = min(max(s, 0.0), 1.0) * self.L
        for i in range(1, len(self.c)):
            if t <= self.c[i] or i == len(self.c) - 1:
                f = (t - self.c[i - 1]) / ((self.c[i] - self.c[i - 1]) or 1.0)
                return self.p[i - 1].lerp(self.p[i], min(f, 1.0))


class Panel:
    def __init__(self, A, B, scal, sag, ia, ib, n_strips, rows=6):
        self.A, self.B, self.scal, self.sag = A, B, scal, sag
        self.ia, self.ib, self.N, self.rows = ia, ib, n_strips, rows

    def send(self, u):
        return 1.0 - self.scal * math.sin(math.pi * min(max(u, 0), 1)) ** 0.8

    def pt(self, u, s):
        a, b = self.A(s), self.B(s)
        w = (b - a).length
        ea = min(0.3, self.ia / max(w, 1e-3))
        eb = min(0.3, self.ib / max(w, 1e-3))
        uu = ea + (1 - ea - eb) * u
        p = a.lerp(b, uu)
        p.z -= self.sag * w * math.sin(math.pi * u) * (0.25 + 0.75 * min(1.0, s * 2.2))
        return p

    def nrm(self, u, s):
        s = min(max(s, 0.06), 0.94)
        u = min(max(u, 0.05), 0.95)
        ds = self.pt(u, s + 0.04) - self.pt(u, s - 0.04)
        du = self.pt(u + 0.04, s) - self.pt(u - 0.04, s)
        n = ds.cross(du)
        if n.length < 1e-9:
            return Vector((0, 0, 1))
        n.normalize()
        return n if n.z >= 0 else -n

    def surf(self, u, s, lift):
        return self.pt(u, s) + self.nrm(u, s) * lift


def circle(n=6):
    return [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]


RECT = [(-1, -1), (1, -1), (1, 1), (-1, 1)]


def tube(ctx, pts, r0, r1, mat, up, name, sides=6):
    n = len(pts) - 1
    sc = [(r0 + (r1 - r0) * i / n,) * 2 for i in range(n + 1)]
    return ctx.loft([tuple(p) for p in pts], circle(sides), sc, mat=mat, up=tuple(up), samples=2, name=name)


def build(ctx):
    W = WING_L
    rng = ctx.rng
    root, elbow, wrist, body = (Vector(W[k]) for k in ("root", "elbow", "wrist", "body"))
    F = [Rail(wing_bone_points("finger%d" % i, 8)) for i in range(1, 5)]
    arm = Rail([wrist, elbow, root])
    brail = Rail([wrist, wrist.lerp(body, 0.5), body])
    inset = 0.05

    panels = [
        Panel(arm, brail, 0.0, 0.07, 0.07, 0.0, 13),          # arm-to-body skin
        Panel(brail, F[3], 0.16, 0.10, 0.0, inset, 13),       # finger 4 back to the flank
        Panel(F[3], F[2], 0.14, 0.11, inset, inset, 12),      # 3-4
        Panel(F[2], F[1], 0.14, 0.11, inset, inset, 12),      # 2-3
        Panel(F[1], F[0], 0.13, 0.10, inset, inset, 11),      # 1-2
    ]

    # ---- primary: skin strips
    for P in panels:
        N = P.N
        for k in range(N):
            u = (k + 0.5) / N
            se = P.send(u)
            s0 = 0.03
            ss = [s0 + (se - s0) * i / P.rows for i in range(P.rows + 1)]
            path = [P.pt(u, s) for s in ss]
            sc = []
            for s in ss:
                half = (P.pt(u + 0.5 / N, s) - P.pt(u - 0.5 / N, s)).length * 0.5 * 1.07
                sc.append((max(half, 0.012), THICK / 2))
            up = P.nrm(u, 0.5)
            ctx.loft([tuple(p) for p in path], RECT, sc, mat="membrane", up=tuple(up), samples=2,
                     name="skin")

    # ---- secondary: bone-side thickened bands, trailing edge band, hems
    for P in panels:
        for side, u in ((0, 0.0), (1, 1.0)):
            if (side == 0 and P.ia == 0) or (side == 1 and P.ib == 0):
                continue
            for seg in range(2):
                a, b = 0.04 + 0.48 * seg, 0.04 + 0.48 * (seg + 1)
                pts = [P.surf(u, a + (b - a) * i / 4, 0.004) for i in range(5)]
                up = P.nrm(u, 0.5)
                ctx.loft([tuple(p) for p in pts], RECT, [(0.035 - 0.012 * (a + 0.2), 0.016)] * 5,
                         mat="scale3", up=tuple(up), samples=2, name="bone_band")
        if P.scal > 0:
            nseg = 6
            for seg in range(nseg):
                pts = []
                for i in range(4):
                    u = 0.03 + 0.94 * (seg + i / 3.0) / nseg
                    pts.append(P.surf(u, P.send(u) - 0.01, 0.004))
                ctx.loft([tuple(p) for p in pts], RECT, [(0.03, 0.017)] * 4, mat="dark",
                         up=tuple(P.nrm(0.5, 0.8)), samples=2, name="edge_band")
    # flank hem where the skin meets the torso fold
    P0 = panels[0]
    for seg in range(3):
        pts = [P0.pt(0.02 + 0.96 * (seg + i / 3.0) / 3, 1.0) + Vector((0, 0, 0.0)) for i in range(4)]
        ctx.loft([tuple(p) for p in pts], RECT, [(0.05, 0.03)] * 4, mat="scale3", up=(0, 0, 1),
                 samples=2, name="flank_hem")
    ctx.sphere(tuple(root), 0.06, mat="scale3", name="root_knot")
    ctx.sphere(tuple(body), 0.07, mat="scale3", name="body_knot")

    # ---- tertiary: veins, branches, folds, mottling, tears
    for pi, P in enumerate(panels):
        nv = 5
        for k in range(nv):
            u = (k + 1) / (nv + 1)
            se = P.send(u) - 0.05
            pts = [P.surf(u, 0.06 + (se - 0.06) * i / 5, 0.012) for i in range(6)]
            tube(ctx, pts, 0.014, 0.005, "scale2", P.nrm(u, 0.5), "vein")
            for sgn in (-1, 1):
                sb = 0.45 + 0.1 * ((k + pi) % 3)
                for s0 in (sb - 0.25, sb):
                    u2 = u + sgn * 0.12
                    if not 0.05 < u2 < 0.95:
                        continue
                    s1 = min(s0 + 0.26, P.send(u2) - 0.05)
                    if s1 <= s0 + 0.08:
                        continue
                    pts = [P.surf(u + (u2 - u) * (i / 3.0) ** 0.8, s0 + (s1 - s0) * i / 3.0, 0.01)
                           for i in range(4)]
                    tube(ctx, pts, 0.008, 0.003, "scale2", P.nrm(u, 0.5), "vein_branch", sides=5)
        # soft skin folds across the panel
        for s in (0.3, 0.52, 0.74):
            us = [u / 8.0 for u in range(1, 8) if s < P.send(u / 8.0) - 0.06]
            if len(us) < 3:
                continue
            pts = [P.surf(u, s, 0.006) for u in us]
            n = len(pts) - 1
            ctx.loft([tuple(p) for p in pts], circle(6), [(0.02 * math.sin(math.pi * i / n) ** 0.5 + 0.006,) * 2 for i in range(n + 1)],
                     mat="membrane", up=tuple(P.nrm(0.5, s)), samples=2, name="fold")
        # painted mottling
        for _ in range(8):
            u, s = rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.7)
            if s > P.send(u) - 0.1:
                continue
            c = P.surf(u, s, 0.002)
            nn = P.nrm(u, s)
            fr = ctx.frame(tuple(c), dir=tuple(nn), w=0.2, h=0.2)
            r = rng.uniform(0.07, 0.16)
            prof = [(r * math.cos(a) * rng.uniform(0.8, 1.2), r * 0.7 * math.sin(a) * rng.uniform(0.8, 1.2))
                    for a in [2 * math.pi * j / 7 for j in range(7)]]
            ctx.prism(tuple(c), prof, 0.014, mat="scale2", smooth=3, orient=fr, spin=rng.uniform(0, 180),
                      name="mottle")

    # tears with ragged rims
    tears = [(1, 0.5, 0.55), (2, 0.55, 0.5), (4, 0.4, 0.6), (0, 0.6, 0.6), (3, 0.7, 0.4), (1, 0.3, 0.35), (2, 0.35, 0.7), (4, 0.7, 0.4)]
    for pi, u, s in tears:
        P = panels[pi]
        c = P.surf(u, s, 0.0)
        nn = P.nrm(u, s)
        fr = ctx.frame(tuple(c), dir=tuple(nn), w=0.2, h=0.2)
        n = 9
        prof = [((0.075 + rng.uniform(-0.03, 0.04)) * math.cos(2 * math.pi * j / n),
                 (0.05 + rng.uniform(-0.02, 0.03)) * math.sin(2 * math.pi * j / n)) for j in range(n)]
        ctx.prism(tuple(c), prof, THICK + 0.012, mat="dark", orient=fr, spin=rng.uniform(0, 180), name="tear")
        for j in range(6):
            a = 2 * math.pi * j / 6 + rng.uniform(-0.2, 0.2)
            d = (fr.u * math.cos(a) + fr.v * math.sin(a))
            base = Vector(c) + d * 0.1 + Vector(nn) * 0.012
            spike(ctx, tuple(base), tuple(-d * 0.6 + Vector(nn) * 0.5), rng.uniform(0.05, 0.09), 0.016,
                  mat="membrane", bend=0.3, back=tuple(nn), segments=3, name="tear_flap")
