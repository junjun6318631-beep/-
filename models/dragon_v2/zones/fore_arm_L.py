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


from hmlib.anatomy import Muscle, LimbSegment


class Seg(LimbSegment):
    """A limb segment with real muscles on it (anatomy.md): angle 0 = e1, 90 = e2."""

    def __init__(self, A, B, radii, e1, e2, emph, muscles=()):
        super().__init__(A, B, radii, e1, e2, muscles)
        self.r = radii
        self.emph = Vector(emph).normalized()                          # where plates grow bigger


def surf(sg, t, ang, extra=0.0):
    """Skin point/normal of segment sg at t (0..1) and angle, over its muscles."""
    return sg.point(t, ang, extra)


# upper arm (shoulder -> elbow): 0 = outside, 90 = front, 180 = inside, 270 = back
UPPER_M = [
    Muscle("deltoid", [(0.0, 40), (0.55, 10)], (0.62, 0.16), 0.12, "fan"),             # triangle over the shoulder
    Muscle("biceps", [(0.12, 92), (0.95, 88)], 0.26, 0.11, "fusiform", tendon=0.15),
    Muscle("triceps_long", [(0.0, 250), (1.0, 272)], 0.40, 0.14, "pennate", tendon=0.12),  # -> olecranon
    Muscle("triceps_lat", [(0.2, 318), (0.95, 290)], 0.22, 0.08, "fusiform"),
    Muscle("brachialis", [(0.4, 132), (0.98, 115)], 0.20, 0.06, "fusiform"),
]
# forearm (elbow -> wrist): 0 = outside, 90 = top; fleshy at the elbow, long tendons to the wrist
FORE_M = [
    Muscle("ext_carpi_radialis", [(0.02, 70), (0.78, 82)], 0.19, 0.08, "fusiform", tendon=0.32),
    Muscle("ext_digitorum", [(0.05, 22), (0.82, 30)], 0.16, 0.065, "fusiform", tendon=0.32),
    Muscle("flexor_carpi", [(0.03, 232), (0.72, 245)], 0.20, 0.08, "fusiform", tendon=0.32),
    Muscle("flexor_digitorum", [(0.05, 172), (0.74, 180)], 0.18, 0.07, "fusiform", tendon=0.32),
]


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
    up = Seg(S_, E_, R_UP, X, Vector((0, -1, 0)), X + Vector((0, -0.7, 0)), UPPER_M)
    fo = Seg(E_, W_, R_FO, X, UP, X + UP * 0.6, FORE_M)
    # keep e2 orientation: upper 90 = front, forearm 90 = top (back of the forearm)
    mid_u = (S_ + E_) / 2
    mid_f = (E_ + W_) / 2

    # ---------------- 1. primary forms
    up.build(ctx, mat="primary", name="upper_arm")
    fo.build(ctx, mat="primary", name="forearm")
    ctx.sphere(tuple(E_), 0.29, mat="primary", name="elbow")
    ctx.sphere(tuple(W_), 0.2, mat="scale2", name="wrist_joint")
    # muscles are in the limb skin (UPPER_M, FORE_M)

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
