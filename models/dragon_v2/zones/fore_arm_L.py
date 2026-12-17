"""Zone: fore_arm_L - heavy left foreleg: shoulder -> elbow -> wrist (wrist r~0.2 at wrist_L).
The elbow is a bent joint skin (Joint) with olecranon and epicondyles, scaled like the arm."""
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


def r_fore(t):
    """Forearm radius: fleshy at the elbow, narrowing over the tendons, then the carpals widen it
    again a little so the wrist is ~0.2 at wrist_L (no ball)."""
    t = min(max(t, 0.0), 1.0)
    if t < 0.5:
        return 0.27 - 0.04 * t
    if t < 0.86:
        return 0.25 - (0.25 - 0.183) * (t - 0.5) / 0.36
    k = (t - 0.86) / 0.14
    return 0.183 + 0.017 * (k * k * (3 - 2 * k))


from hmlib.anatomy import Muscle, LimbSegment, MuscleField, limb_fillet


class Seg(LimbSegment):
    """A limb segment with real muscles on it (anatomy.md): angle 0 = e1, 90 = e2."""

    def __init__(self, A, B, radii, e1, e2, emph, muscles=()):
        super().__init__(A, B, radii, e1, e2, muscles)
        self.r = radii
        self.emph = Vector(emph).normalized()                          # where plates grow bigger


def surf(sg, t, ang, extra=0.0):
    """Skin point/normal of segment sg at t (0..1) and angle, over its muscles."""
    return sg.point(t, ang, extra)


class Joint(LimbSegment):
    """A bent joint tube: the skin that carries the upper arm round the elbow into the forearm.
    Its centreline is a cubic curve P0 -> P2 that leaves along the upper arm axis and arrives
    along the forearm axis (P0 + d0 * h, P2 - d2 * h as control points), all in the plane of the
    bend, so the outside of the joint is one continuous bent surface (no ball). angle 0 = `lat` (outside,
    the hinge axis), 90 = the convex back of the bend (olecranon side), 270 = the crease."""

    def __init__(self, P0, d0, P2, d2, h, radius_fn, lat, back, emph, muscles=()):
        P0, P2 = Vector(P0), Vector(P2)
        self.P = (P0, P0 + Vector(d0) * h, P2 - Vector(d2) * h, P2)
        self.radii = radius_fn
        self.e1 = Vector(lat).normalized()
        pts = [self.c(i / 24) for i in range(25)]
        self.L = sum((b - a).length for a, b in zip(pts, pts[1:]))
        self.A, self.B = self.P[0], self.P[3]
        self.d = (self.P[3] - self.P[0]).normalized()
        self.sgn = 1.0 if self.T(0.5).cross(self.e1).dot(Vector(back)) > 0 else -1.0
        self.emph = Vector(emph).normalized()
        L = self.L
        self.field = MuscleField(list(muscles), lambda u, v: (u * L, math.radians(v) * self.radius(u)),
                                 v_period=360, overlap=0.35)

    def c(self, t):
        a, b, cc, d = self.P
        s = 1 - t
        return a * (s * s * s) + b * (3 * s * s * t) + cc * (3 * s * t * t) + d * (t * t * t)

    def T(self, t):
        a, b, cc, d = self.P
        s = 1 - t
        return ((b - a) * (3 * s * s) + (cc - b) * (6 * s * t) + (d - cc) * (3 * t * t)).normalized()

    def tangent(self, t):
        return self.T(min(max(t, 0.0), 1.0))

    def e2(self, t):
        return (self.T(t).cross(self.e1) * self.sgn).normalized()

    def dirn_t(self, t, ang):
        a = math.radians(ang)
        return self.e1 * math.cos(a) + self.e2(t) * math.sin(a)

    def _q(self, t, ang):
        n = self.dirn_t(t, ang)
        return self.c(t) + n * (self.radius(t) + self.field.lift(t, ang % 360)), n

    def build(self, ctx, mat="primary", sides=64, steps=18, name="joint"):
        C = [self.c(i / steps) for i in range(steps + 1)]
        profs = []
        for i in range(steps + 1):
            tt = (C[min(i + 1, steps)] - C[max(i - 1, 0)]).normalized()      # loft's own frame
            side = tt.cross(self.e1).normalized()
            nrm = side.cross(tt).normalized()
            ring = []
            for j in range(sides):
                p, _ = self._q(i / steps, 360.0 * j / sides)
                v = p - C[i]
                ring.append((v.dot(side), v.dot(nrm)))
            profs.append(ring)
        return ctx.loft([tuple(p) for p in C], profs, 1.0, mat=mat, up=tuple(self.e1), cap=True, name=name)


def inside(p, segs, margin=0.015):
    """True if p is buried in one of the straight segments' tubes (bare radius, no muscles)."""
    for sg in segs:
        if isinstance(sg, Joint):
            if any((p - sg.c(k / 16)).length < sg.radius(k / 16) - margin for k in range(17)):
                return True
            continue
        v = p - sg.A
        t = v.dot(sg.d) / sg.L
        if -0.02 <= t <= 1.02 and (v - sg.d * (t * sg.L)).length < sg.radius(t) - margin:
            return True
    return False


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
    # wrist: a low carpal pad under the palm side, and the extensor retinaculum band on top
    Muscle("carpal_pad", [(0.87, 262), (1.0, 270)], 0.20, 0.035, "quad"),
    Muscle("retinaculum", [(0.90, 20), (0.92, 150)], 0.05, 0.012, "strap"),
]
# elbow joint skin (t along the bend, 0 = upper arm side): 0 = outside, 90 = back of the bend,
# 180 = inside, 270 = crease. Epicondyles as low bony relief, the triceps tendon over the back.
JOINT_M = [
    Muscle("lat_epicondyle", [(0.30, 8), (0.55, 14)], 0.17, 0.05, "quad"),
    Muscle("med_epicondyle", [(0.30, 172), (0.52, 166)], 0.14, 0.04, "quad"),
    Muscle("triceps_tendon", [(0.0, 95), (0.42, 90)], 0.16, 0.035, "strap"),
    Muscle("anconeus", [(0.35, 45), (0.85, 60)], 0.11, 0.03, "fusiform"),
]


def bands(ctx, sg, t0, t1, base, spacing, name, hide=(), skip=None):
    """Staggered scale rows on sg's skin (sg.point, so they ride over the muscles). Scales whose
    point is buried in another segment of the limb (hide) are not made."""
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
            if skip and skip(tt, ang % 360):
                continue
            p, nn = surf(sg, tt, ang)
            if inside(p, hide):
                continue
            w = max(0.0, nn.dot(sg.emph))
            sz = base * (0.86 + 0.34 * w) * rng.uniform(0.92, 1.06) * (r / sg.radius(0.5)) ** 0.25
            m = SCALE_MATS[rng.randrange(3)] if w < 0.5 else ("primary" if rng.random() < 0.55 else "scale2")
            along = sg.tangent(tt) if hasattr(sg, "tangent") else sg.d
            scale(ctx, p, nn, along, sz, mat=m, name=name)
            cnt += 1
    return cnt


def build(ctx):
    up = Seg(S_, E_, R_UP, X, Vector((0, -1, 0)), X + Vector((0, -0.7, 0)), UPPER_M)
    fo = Seg(E_, W_, r_fore, X, UP, X + UP * 0.6, FORE_M)
    # keep e2 orientation: upper 90 = front, forearm 90 = top (back of the forearm)
    mid_u = (S_ + E_) / 2
    mid_f = (E_ + W_) / 2

    # ---------------- 1. primary forms: upper arm, a bent joint skin round the elbow, forearm
    up.build(ctx, mat="primary", t1=0.91, name="upper_arm")

    # shoulder: the chest skin flows into the arm (pectoral/deltoid web), no plugged-in tube
    def body(p):
        return body_point(*s_a_of(p))
    grid, rings = limb_fillet(up, body, t_max=0.55, reach=0.30, angles=48, rows=8, root_out=-0.02)
    ctx.sheet(grid, thickness=0.035, mat="primary", name="shoulder_skin")
    nsh, placed = 0, []
    for i in range(1, 9):
        for j, (p, n, along) in enumerate(rings[i]):
            if inside(p + n * 0.01, [up], margin=0.06) or any((p - q).length < 0.105 for q in placed):
                continue
            placed.append(p)
            scale(ctx, tuple(p), tuple(n), tuple(along), 0.15 * ctx.rng.uniform(0.9, 1.08),
                  mat=SCALE_MATS[ctx.rng.randrange(3)], name="scale_shoulder")
            nsh += 1
    fo.build(ctx, mat="primary", t0=0.08, t1=1.0, name="forearm")
    back = (up.d - fo.d).normalized()                  # convex back of the bend
    lat = up.d.cross(fo.d).normalized()
    if lat.x < 0:
        lat = -lat                                       # hinge axis, pointing outward (+X)
    a_u, a_f = 0.37, 0.37

    def r_joint(t):          # 0.31 -> 0.26 round the bend, sunk a little into the tubes at both ends
        t = min(max(t, 0.0), 1.0)
        k0, k1 = min(t / 0.2, 1.0), min((1 - t) / 0.2, 1.0)
        return 0.31 - 0.05 * t - 0.035 * (1 - k0 * k0 * (3 - 2 * k0)) - 0.035 * (1 - k1 * k1 * (3 - 2 * k1))
    jt = Joint(E_ - up.d * a_u, up.d, E_ + fo.d * a_f, fo.d, 0.45, r_joint, lat, back,
               lat + back * 0.6, JOINT_M)
    jt.build(ctx, mat="primary", name="elbow_joint")
    # muscles and epicondyles are in the skin (UPPER_M, FORE_M, JOINT_M)

    # ---------------- olecranon: the bony point of the ulna behind the elbow, along the forearm axis
    perp = (up.d - fo.d * up.d.dot(fo.d)).normalized()        # forearm side facing the bend
    o_path, o_sc = [], []
    for i in range(9):
        f = i / 8
        p = E_ + fo.d * (0.14 - 0.40 * f) + perp * (0.15 + 0.03 * f - 0.04 * f * f)
        o_path.append(tuple(p))
        if f < 0.75:
            r = 0.125 * (1 - 0.45 * f)
        else:                                            # blunt, rounded bony point
            r = 0.125 * 0.66 * math.sqrt(max(0.0, 1 - ((f - 0.75) / 0.25) ** 2)) + 0.012
        o_sc.append((r * 0.82, r))
    prof = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12)) for k in range(12)]
    ctx.loft(o_path, prof, o_sc, mat="bone_dark", up=tuple(perp), samples=2, name="olecranon")

    # ---------------- elbow spurs, rooted in the joint skin
    p, nn = surf(jt, 0.30, 100, -0.02)
    spike(ctx, tuple(p), (0.1, 0.4, 0.9), 0.4, 0.1, mat="bone", bend=0.2, back=(0, 0, 1), name="elbow_spur")
    p, nn = surf(jt, 0.45, 35, -0.015)
    spike(ctx, tuple(p), (0.5, 0.9, 0.5), 0.14, 0.05, mat="bone", bend=0.3, back=(0, 0, -1), name="elbow_spur_out")
    p, nn = surf(jt, 0.45, 150, -0.015)
    spike(ctx, tuple(p), (-0.3, 0.9, 0.5), 0.12, 0.045, mat="bone_dark", bend=0.3, back=(0, 0, -1),
          name="elbow_spur_in")

    # ---------------- 2. armour scales in staggered bands
    n1 = bands(ctx, up, 0.24, 0.97, 0.19, 0.125, "scale_up", hide=[jt])
    n2 = bands(ctx, fo, 0.05, 0.975, 0.135, 0.095, "scale_fo", hide=[jt])
    # the joint skin, except the deep crease inside the bend (buried in the two tubes)
    n3 = bands(ctx, jt, 0.06, 0.94, 0.16, 0.11, "scale_elbow", hide=[up, fo],
               skip=lambda t, a: math.cos(math.radians(a - 270)) > 0.85)

    # big outer plates over the muscles (bigger, bone-edged)
    for t, ang, sz in [(0.38, 20, 0.26), (0.55, -10, 0.25), (0.72, 25, 0.24), (0.5, 60, 0.23), (0.82, 5, 0.22), (0.3, 40, 0.24), (0.62, 55, 0.22)]:
        p, nn = surf(up, t, ang, 0.03)
        scale(ctx, p, nn, up.d, sz, mat="scale3", lift=0.4, name="plate_up")
    for t, ang, sz in [(0.22, 40, 0.17), (0.40, 25, 0.17), (0.58, 25, 0.17), (0.34, 45, 0.17), (0.17, 30, 0.16)]:
        p, nn = surf(fo, t, ang, 0.03)
        sz = min(sz, max(0.12, (ctx.bbox_max[0] - 0.012 - p.x) * 2.0))      # stay inside the zone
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
    print("scales", n1, n2, n3, "shoulder", nsh, "count", ctx.count)
