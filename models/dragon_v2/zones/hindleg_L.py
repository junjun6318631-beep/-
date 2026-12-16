"""Zone: hindleg_L - thigh (hip->knee) and shin (knee->hock) of the dragon's left hind leg.
Huge thigh with quadriceps, hamstring, haunch; digitigrade shin; armour scales in bands; hock spur."""
import math
from mathutils import Vector
from hmlib import detail as D
from hmlib.ctx import Frame
from shared import *

HIP = Vector(HIND_L["hip"])
KNEE = Vector(HIND_L["knee"])
HOCK = Vector(HIND_L["hock"])
UP = Vector((0, 0, 1))


def _perp(v, e):
    return (v - e * v.dot(e)).normalized()


class Seg:
    """A leg segment: axis A->B, base radius profile, and a list of spheroid masses for the surface."""

    def __init__(self, A, B, ts, rs):
        self.A, self.B = Vector(A), Vector(B)
        self.L = (self.B - self.A).length
        self.e = (self.B - self.A) / self.L
        self.ts, self.rs = ts, rs
        self.o = _perp(Vector((1, 0, 0)), self.e)                       # outside
        f = _perp(Vector((0, -1, 0)), self.e)
        self.f = _perp(f - self.o * f.dot(self.o), self.e)              # front
        self.masses = []                                                # (c, e, half, r)

    def P(self, t):
        return self.A + (self.B - self.A) * t

    def r(self, t):
        for (t0, r0), (t1, r1) in zip(zip(self.ts, self.rs), zip(self.ts[1:], self.rs[1:])):
            if t <= t1:
                return r0 + (r1 - r0) * (t - t0) / (t1 - t0)
        return self.rs[-1]

    def dirn(self, phi):
        a = math.radians(phi)
        return self.o * math.cos(a) + self.f * math.sin(a)

    def add(self, ctx, a, b, r, mat="primary", name="muscle"):
        a, b = Vector(a), Vector(b)
        muscle(ctx, a, b, r, mat=mat, flat=1.0, name=name)
        d = b - a
        self.masses.append(((a + b) / 2, d.normalized(), d.length / 2, r))

    def surf(self, t, phi):
        """(point, normal) on the effective surface at axis fraction t, angle phi."""
        O, d = self.P(t), self.dirn(phi)
        best, n = self.r(t) * 0.97, d
        for c, e, a, r in self.masses:
            o = O - c
            ox = o.dot(e)
            op = o - e * ox
            dx = d.dot(e)
            dp = d - e * dx
            A = dx * dx / (a * a) + dp.dot(dp) / (r * r)
            B = 2 * (ox * dx / (a * a) + op.dot(dp) / (r * r))
            C = ox * ox / (a * a) + op.dot(op) / (r * r) - 1
            disc = B * B - 4 * A * C
            if disc < 0 or A < 1e-9:
                continue
            tt = (-B + math.sqrt(disc)) / (2 * A)
            if tt > best:
                best = tt
                q = O + d * tt - c
                n = (e * (q.dot(e) / (a * a)) + (q - e * q.dot(e)) / (r * r)).normalized()
        return O + d * best, n


def _scales(ctx, seg, t0, t1, step_t, phis, size_fn, jitter=0.2, ymax=1.5, mats=None, name="scale"):
    """Staggered rows of scales over a segment. phis: list of angles (one row's set); odd rows shift."""
    rng = ctx.rng
    mats = mats or SCALE_MATS
    n_rows = max(2, int(round((t1 - t0) / step_t)))
    cnt = 0
    for i in range(n_rows):
        t = t0 + (t1 - t0) * (i + 0.5) / n_rows
        shift = 0.5 * (phis[1] - phis[0]) if i % 2 else 0.0
        for ph in phis:
            phi = ph + shift + rng.uniform(-jitter, jitter) * (phis[1] - phis[0])
            tt = t + rng.uniform(-jitter, jitter) * (t1 - t0) / n_rows
            p, n = seg.surf(tt, phi)
            if p.y > ymax and p.x < 0.75:
                continue
            size = size_fn(phi) * rng.uniform(0.9, 1.1)
            scale(ctx, p, n, seg.e, size, mat=mats[rng.randrange(len(mats))], name=name)
            cnt += 1
    return cnt


def _frange(a, b, n):
    return [a + (b - a) * i / n for i in range(n)]


def build(ctx):
    # ------------------------------------------------------------------ thigh: primary forms
    T = Seg(HIP, KNEE, [0, 1 / 3, 2 / 3, 1], [0.56, 0.50, 0.40, 0.30])
    tp = [tuple(T.P(t)) for t in T.ts]
    limb(ctx, tp, [r * 0.98 for r in T.rs], mat="primary", sides=20, name="thigh")
    # rear of the hip: start well inside the torso's hip mass
    limb(ctx, [tuple(HIP + Vector((-0.12, 0.10, 0.18))), tuple(HIP + (KNEE - HIP) * 0.12)], [0.46, 0.56], sides=16, name="thigh_root")

    o, f, e = T.o, T.f, T.e
    # glute / hip mass fusing with the torso
    T.add(ctx, HIP + o * 0.05 + Vector((0, 0.12, 0.18)), T.P(0.32) + o * 0.12, 0.50, name="glute")
    # quadriceps (front) - two heads
    T.add(ctx, T.P(0.08) + f * 0.30 + o * 0.08, T.P(0.88) + f * 0.20 + o * 0.04, 0.33, name="quad")
    T.add(ctx, T.P(0.14) + f * 0.20 + o * 0.30, T.P(0.82) + f * 0.14 + o * 0.22, 0.26, name="quad_outer")
    # haunch bulge (outside)
    T.add(ctx, T.P(0.05) + o * 0.20 - f * 0.05, T.P(0.65) + o * 0.18 - f * 0.05, 0.36, name="haunch")
    # hamstring (back)
    T.add(ctx, T.P(0.05) - f * 0.30, T.P(0.92) - f * 0.20, 0.31, name="hamstring")
    T.add(ctx, T.P(0.20) - f * 0.22 - o * 0.17, T.P(0.85) - f * 0.14 - o * 0.10, 0.20, name="hamstring_inner")
    # inner thigh
    T.add(ctx, T.P(0.15) - o * 0.25, T.P(0.8) - o * 0.18, 0.26, name="adductor")
    # knee joint
    ctx.sphere(tuple(KNEE), 0.31, mat="scale2", name="knee")
    T.masses.append((KNEE, e, 0.31, 0.31))

    # ------------------------------------------------------------------ shin: primary forms
    S = Seg(KNEE, HOCK, [0, 1 / 3, 2 / 3, 1], [0.30, 0.25, 0.20, 0.17])
    sp = [tuple(S.P(t)) for t in S.ts]
    limb(ctx, sp, [r * 0.98 for r in S.rs], mat="primary", sides=16, name="shin")
    so, sf, se = S.o, S.f, S.e
    # calf mass (back, upper), outer calf, front tibial crest
    S.add(ctx, S.P(0.04) - sf * 0.20, S.P(0.62) - sf * 0.14, 0.22, name="calf")
    S.add(ctx, S.P(0.08) + so * 0.17 - sf * 0.05, S.P(0.58) + so * 0.12, 0.17, name="calf_outer")
    S.add(ctx, S.P(0.05) + sf * 0.16, S.P(0.72) + sf * 0.11, 0.15, name="tibial_crest")
    # tendon running down the back to the hock
    limb(ctx, [tuple(S.P(0.5) - sf * 0.18), tuple(S.P(0.8) - sf * 0.14), tuple(HOCK - sf * 0.10 + se * 0.02)],
         [0.10, 0.07, 0.07], mat="dark", sides=10, name="tendon")
    # hock joint
    ctx.sphere(tuple(HOCK), 0.17, mat="scale2", name="hock")
    ctx.sphere(tuple(HOCK + Vector((0.09, -0.02, 0.02))), 0.11, mat="primary", name="hock_outer")

    # ------------------------------------------------------------------ thigh scales (0.18-0.22 m)
    def thigh_size(phi):
        k = 1.0 + 0.1 * math.cos(math.radians(phi))
        return 0.20 * k * 0.97
    phis = [p for p in _frange(-110, 250, 20) if not (150 <= (p % 360) <= 210)]       # skip the inner face
    _scales(ctx, T, 0.10, 0.99, 0.14 / T.L, phis, thigh_size, name="thigh_scale")
    # a second, smaller row of worn scales on the inner face
    _scales(ctx, T, 0.3, 0.95, 0.20 / T.L, [160, 185, 210], lambda phi: 0.15, name="thigh_scale_in")

    # ------------------------------------------------------------------ shin scales (0.12-0.16, bigger outside/front)
    def shin_size(phi):
        ph = phi % 360
        big = max(0.0, math.cos(math.radians(ph - 45)))         # outside-front biggest
        return 0.12 + 0.07 * big
    sphis = _frange(0, 360, 10)
    _scales(ctx, S, 0.08, 0.93, 0.11 / S.L, sphis, shin_size, name="shin_scale")

    # ridge scales (bone plates) down the front of the shin
    for i in range(5):
        t = 0.12 + 0.16 * i
        p, n = S.surf(t, 90)
        sc = 0.17 - 0.015 * i
        spike(ctx, tuple(p - n * 0.02), tuple(n), sc, 0.045, mat="bone", bend=0.35, back=tuple(-se),
              flat=0.4, segments=4, name="shin_ridge")

    # knee armour: overlapping plates on the front of the knee + two bone spurs
    for k, (dph, dt, sz, m) in enumerate([(90, 0.98, 0.30, "scale3"), (70, 0.98, 0.26, "scale2"),
                                          (112, 0.98, 0.26, "scale3"), (90, 1.02, 0.22, "primary")]):
        p, n = T.surf(dt if dt < 1 else 1.0, dph)
        p = p + e * (0.04 * (k > 2)) + f * 0.0
        scale(ctx, p + e * 0.05, n, e, sz, mat=m, lift=0.45, name="knee_plate")
    for sgn, ph in ((1, 40), (2, 125)):
        p, n = T.surf(1.0, ph)
        spike(ctx, tuple(p - n * 0.04), tuple(n + f * 0.4), 0.26, 0.07, mat="bone", bend=0.3, back=tuple(-f),
              segments=5, name="knee_spur")

    # ------------------------------------------------------------------ back-of-thigh spike ridge (5)
    for i in range(5):
        t = 0.20 + 0.15 * i
        p, n = T.surf(t, 270)
        ln = 0.20 - 0.018 * i
        spike(ctx, tuple(p - n * 0.04), tuple(n * 0.8 - e * 0.2), ln, 0.05, mat="bone", bend=0.35, back=tuple(-e),
              flat=0.8, segments=5, name="thigh_spike")

    # hock spur (bone, pointing back) and a smaller second spur below it
    spike(ctx, tuple(HOCK + Vector((0.0, 0.10, 0.06))), (0, 1, 0.28), 0.37, 0.085, mat="bone", bend=0.3,
          back=(0, 0, -1), segments=6, name="hock_spur")
    spike(ctx, tuple(HOCK + Vector((0.06, 0.12, -0.02))), (0.25, 1, -0.1), 0.2, 0.05, mat="bone_dark", bend=0.3,
          back=(0, 0, -1), segments=5, name="hock_spur2")
    # scale cuff around the hock (armoured band)
    for i in range(10):
        a = 2 * math.pi * i / 10
        c = Vector((math.cos(a), 0.0, math.sin(a)))
        d = (so * math.cos(a) + sf * math.sin(a))
        scale(ctx, HOCK + d * 0.17 - se * 0.08, d, -se, 0.12, mat=SCALE_MATS[i % 3], name="hock_scale")

    # scale cap over the bare knee ball
    for b, na, m0 in ((15, 12, 0), (45, 9, 1), (70, 5, 2)):
        for k in range(na):
            a = -40 + 260 * (k + 0.5 * (b == 45)) / na
            side = o * math.cos(math.radians(a)) + f * math.sin(math.radians(a))
            d = (side * math.cos(math.radians(b)) + e * math.sin(math.radians(b))).normalized()
            scale(ctx, KNEE + d * 0.31, d, e, 0.17, mat=SCALE_MATS[(k + m0) % 3], lift=0.35, name="knee_scale")

    # small bone studs on the haunch and small spines along the outer calf
    for i in range(5):
        p, n = T.surf(0.12 + 0.13 * i, 15 + 14 * (i % 2))
        spike(ctx, tuple(p - n * 0.02), tuple(n), 0.10, 0.03, mat="bone_dark", bend=0.3, back=tuple(e), segments=3,
              name="haunch_stud")
    for i in range(5):
        p, n = S.surf(0.12 + 0.15 * i, -35)
        spike(ctx, tuple(p - n * 0.02), tuple(n), 0.09 - 0.008 * i, 0.028, mat="bone", bend=0.4, back=tuple(se),
              segments=3, name="calf_spine")
    for i in range(4):
        p, n = T.surf(0.3 + 0.16 * i, 235)
        spike(ctx, tuple(p - n * 0.02), tuple(n), 0.08, 0.025, mat="bone", bend=0.3, back=tuple(-e), segments=3,
              name="thigh_barb")

    # ------------------------------------------------------------------ scars
    for ph, t, ang, ln in ((20, 0.35, 35, 0.42), (80, 0.62, -20, 0.28)):
        p, n = T.surf(t, ph)
        u = _perp(e, n)
        w = n.cross(u).normalized()
        d = (u * math.cos(math.radians(ang)) + w * math.sin(math.radians(ang))).normalized()
        v2 = n.cross(d).normalized()
        fr = Frame(p + n * 0.012, v2, d, n, 0.04, ln)
        ctx.box(tuple(fr.center), (0.035, ln, 0.03), mat="bone_dark", orient=fr, name="scar")
    p, n = S.surf(0.4, 30)
    u = _perp(se, n)
    v2 = n.cross(u).normalized()
    fr = Frame(p + n * 0.01, v2, u, n, 0.03, 0.3)
    ctx.box(tuple(fr.center), (0.03, 0.3, 0.025), mat="bone_dark", orient=fr, name="scar")
