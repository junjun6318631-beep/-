"""Zone: fore_arm_L - heavy left foreleg: shoulder -> elbow -> wrist (wrist joint r=0.2 at wrist_L)."""
import math
from mathutils import Vector
from shared import *

S_ = FORE_L["shoulder"]
E_ = FORE_L["elbow"]
W_ = FORE_L["wrist"]
UP = Vector((0, 0, 1))
X = Vector((1, 0, 0))

R_UP = [0.46, 0.37, 0.27]      # upper arm radii (shoulder, mid, elbow)
R_FO = [0.27, 0.25, 0.19]      # forearm radii (elbow, mid, wrist)


class Seg:
    def __init__(self, A, B, radii, e1, e2, emph):
        self.A, self.B, self.r = Vector(A), Vector(B), radii
        self.d = (self.B - self.A).normalized()
        self.L = (self.B - self.A).length
        self.e1 = (e1 - self.d * e1.dot(self.d)).normalized()          # angle 0
        e2 = (e2 - self.d * e2.dot(self.d)).normalized()
        self.e2 = e2                                                    # angle 90
        self.emph = Vector(emph).normalized()                          # where plates grow bigger

    def radius(self, t):
        a, b, c = self.r
        return a + (b - a) * t * 2 if t < 0.5 else b + (c - b) * (t - 0.5) * 2

    def dirn(self, ang):
        a = math.radians(ang)
        return self.e1 * math.cos(a) + self.e2 * math.sin(a)


MUSCLES = []


def mass(ctx, A, B, offdir, off, rw, rt, name, mat="primary"):
    """Smooth ellipsoid muscle from A to B, centre pushed `off` along offdir, half width rw, thickness rt."""
    A, B = Vector(A), Vector(B)
    od = Vector(offdir).normalized()
    a, b = A + od * off, B + od * off
    d = (b - a)
    L = d.length
    dn = d / L
    od = (od - dn * od.dot(dn)).normalized()
    u = dn.cross(od).normalized()
    n = 9
    path, sc = [], []
    for i in range(n):
        f = i / (n - 1)
        s = max(math.sqrt(max(1 - (2 * f - 1) ** 2, 0)), 0.06)
        path.append(tuple(a + d * f))
        sc.append((rw * s, rt * s))
    prof = [(math.cos(2 * math.pi * k / 14), math.sin(2 * math.pi * k / 14)) for k in range(14)]
    ctx.loft(path, prof, sc, mat=mat, up=tuple(od), samples=2, name=name)
    MUSCLES.append((a, dn, L, od, u, rw, rt))


def inside_muscle(p):
    for a, dn, L, od, u, rw, rt in MUSCLES:
        v = p - a
        t = v.dot(dn) / L
        if 0.02 < t < 0.98:
            s = math.sqrt(max(1 - (2 * t - 1) ** 2, 1e-4))
            if (v.dot(od) / (rt * s)) ** 2 + (v.dot(u) / (rw * s)) ** 2 < 1.0:
                return True
    return False


def surf(sg, t, ang, extra=0.0):
    """Surface point/normal of segment sg at t (0..1) and angle, pushed out over muscle masses."""
    n = sg.dirn(ang)
    C = sg.A + sg.d * (sg.L * t)
    p = C + n * sg.radius(t)
    k = 0
    while inside_muscle(p) and k < 50:
        p = p + n * 0.01
        k += 1
    return p + n * extra, n


def bands(ctx, sg, t0, t1, base, spacing, name):
    rng = ctx.rng
    rows = max(2, int((t1 - t0) * sg.L / spacing))
    cnt = 0
    for i in range(rows):
        t = t0 + (t1 - t0) * (i + 0.5) / rows
        r = sg.radius(t)
        n = max(6, int(2 * math.pi * r / (base * 0.86)))
        off = 0.5 if i % 2 else 0.0
        for j in range(n):
            ang = 360.0 * (j + off) / n + rng.uniform(-4, 4)
            tt = t + rng.uniform(-0.02, 0.02)
            p, nn = surf(sg, tt, ang)
            w = max(0.0, nn.dot(sg.emph))
            sz = base * (0.86 + 0.34 * w) * rng.uniform(0.92, 1.06) * (r / sg.radius(0.5)) ** 0.25
            m = SCALE_MATS[rng.randrange(3)] if w < 0.5 else ("primary" if rng.random() < 0.55 else "scale2")
            scale(ctx, p, nn, sg.d, sz, mat=m, name=name)
            cnt += 1
    return cnt


def build(ctx):
    up = Seg(S_, E_, R_UP, X, Vector((0, -1, 0)), X + Vector((0, -0.7, 0)))
    fo = Seg(E_, W_, R_FO, X, UP, X + UP * 0.6)
    # keep e2 orientation: upper 90 = front, forearm 90 = top (back of the forearm)
    mid_u = (S_ + E_) / 2
    mid_f = (E_ + W_) / 2

    # ---------------- 1. primary forms
    limb(ctx, [S_, mid_u, E_], R_UP, name="upper_arm")
    limb(ctx, [E_, mid_f, W_], R_FO, name="forearm")
    ctx.sphere(tuple(E_), 0.29, mat="primary", name="elbow")
    ctx.sphere(tuple(W_), 0.2, mat="scale2", name="wrist_joint")
    # muscles
    mass(ctx, S_ + (E_ - S_) * 0.05, S_ + (E_ - S_) * 0.62, up.e1 * 0.8 + UP * 0.6, 0.30, 0.27, 0.19, "deltoid")
    mass(ctx, S_ + (E_ - S_) * 0.22, S_ + (E_ - S_) * 0.88, up.e2, 0.27, 0.19, 0.15, "biceps")
    mass(ctx, S_ + (E_ - S_) * 0.08, S_ + (E_ - S_) * 0.90, -up.e2, 0.28, 0.23, 0.18, "triceps")
    mass(ctx, S_ + (E_ - S_) * 0.30, S_ + (E_ - S_) * 0.85, -up.e1, 0.23, 0.16, 0.13, "brachialis")
    mass(ctx, E_ + (W_ - E_) * 0.04, E_ + (W_ - E_) * 0.66, fo.e1, 0.20, 0.17, 0.12, "flexor_out")
    mass(ctx, E_ + (W_ - E_) * 0.04, E_ + (W_ - E_) * 0.62, fo.e2, 0.20, 0.17, 0.11, "extensor_top")
    mass(ctx, E_ + (W_ - E_) * 0.10, E_ + (W_ - E_) * 0.58, -fo.e1, 0.19, 0.14, 0.10, "flexor_in")
    mass(ctx, E_ + (W_ - E_) * 0.06, E_ + (W_ - E_) * 0.55, -fo.e2, 0.19, 0.14, 0.10, "flexor_under")

    # ---------------- elbow spur, bone cap
    ctx.sphere(tuple(E_ + Vector((0.03, 0.14, 0.04))), 0.16, mat="bone_dark", name="elbow_cap")
    spike(ctx, tuple(E_ + Vector((0.03, 0.15, 0.12))), (0.1, 0.4, 0.9), 0.4, 0.1, mat="bone", bend=0.2,
          back=(0, 0, 1), name="elbow_spur")
    spike(ctx, tuple(E_ + Vector((0.22, 0.04, 0.12))), (0.5, 0.9, 0.5), 0.14, 0.05, mat="bone", bend=0.3,
          back=(0, 0, -1), name="elbow_spur_out")
    spike(ctx, tuple(E_ + Vector((-0.12, 0.08, 0.14))), (-0.3, 0.9, 0.5), 0.12, 0.045, mat="bone_dark", bend=0.3,
          back=(0, 0, -1), name="elbow_spur_in")

    # ---------------- 2. armour scales in staggered bands
    n1 = bands(ctx, up, 0.24, 0.97, 0.19, 0.125, "scale_up")
    n2 = bands(ctx, fo, 0.10, 0.96, 0.135, 0.092, "scale_fo")

    # big outer plates over the muscles (bigger, bone-edged)
    for t, ang, sz in [(0.38, 20, 0.26), (0.55, -10, 0.25), (0.72, 25, 0.24), (0.5, 60, 0.23), (0.82, 5, 0.22), (0.3, 40, 0.24), (0.62, 55, 0.22)]:
        p, nn = surf(up, t, ang, 0.03)
        scale(ctx, p, nn, up.d, sz, mat="scale3", lift=0.4, name="plate_up")
    for t, ang, sz in [(0.22, 40, 0.17), (0.40, 25, 0.17), (0.58, 25, 0.17), (0.34, 45, 0.17), (0.17, 30, 0.16)]:
        p, nn = surf(fo, t, ang, 0.03)
        scale(ctx, p, nn, fo.d, sz, mat="scale3", lift=0.4, name="plate_fo")

    # ---------------- bone spikes down the back (top) of the forearm
    for i, t in enumerate([0.16, 0.32, 0.48, 0.64, 0.80]):
        p, nn = surf(fo, t, 90, -0.02)
        ln = 0.22 - 0.025 * i
        ctx.sphere(tuple(p), 0.065 - 0.005 * i, mat="scale2", dir=tuple(nn), hemi=True, name="spike_base")
        spike(ctx, tuple(p), tuple(nn * 0.8 + Vector((0, 0.5, 0))), ln, 0.045 - 0.004 * i, mat="bone",
              bend=0.35, back=(0, 1, 0), name="forearm_spike")
    # spikes on the outer upper arm
    for t, ang in [(0.45, 35), (0.68, 30)]:
        p, nn = surf(up, t, ang, -0.02)
        spike(ctx, tuple(p), tuple(nn), 0.16, 0.045, mat="bone", bend=0.3, back=(0, 0, -1), name="arm_spike")
        ctx.sphere(tuple(p), 0.06, mat="scale2", dir=tuple(nn), hemi=True, name="spike_base")

    # ---------------- wrist: a collar of overlapping scale plates and small rear spurs
    for t, a0 in ((0.85, 0), (0.92, 22)):
        for k in range(8):
            p, nn = surf(fo, t, a0 + 45 * k, 0.005)
            scale(ctx, tuple(p), tuple(nn), tuple(fo.d), 0.12, mat="scale3" if k % 2 else "scale2", lift=0.3,
                  name="wrist_scale")
    for ang in (75, 105):
        p, nn = surf(fo, 0.97, ang, -0.01)
        spike(ctx, tuple(p), tuple(nn), 0.1, 0.03, mat="bone_dark", bend=0.3, back=(0, 1, 0), name="wrist_spur")

    # ---------------- scars (three parallel claw weals each)
    def weals(sg, t0, a0, t1, a1, ks):
        for k in ks:
            pts = [surf(sg, t0 + (t1 - t0) * f + k * 0.03, a0 + (a1 - a0) * f + k * 6, 0.045)[0]
                   for f in (0, 0.33, 0.66, 1.0)]
            for pa, pb in zip(pts, pts[1:]):
                ctx.between(tuple(pa), tuple(pb), 0.012, mat="bone_dark", name="scar")
    weals(fo, 0.30, 25, 0.62, -5, (-1, 0, 1))
    weals(up, 0.40, 70, 0.78, 100, (-1, 1))
    print("scales", n1, n2, "count", ctx.count)
