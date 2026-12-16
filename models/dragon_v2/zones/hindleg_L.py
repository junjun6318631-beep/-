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


from hmlib.anatomy import Muscle, LimbSegment


class Seg(LimbSegment):
    """A leg segment: axis A->B, base radius profile ts/rs, real muscles on it (anatomy.md).
    phi 0 = outside, 90 = front, 180 = inside, 270 = back."""

    def __init__(self, A, B, ts, rs, muscles=()):
        self.ts, self.rs = ts, rs
        super().__init__(A, B, self._r, Vector((1, 0, 0)), Vector((0, -1, 0)), muscles)
        self.e, self.o, self.f = self.d, self.e1, self.e2
        self.masses = []

    def _r(self, t):
        t = min(max(t, self.ts[0]), self.ts[-1])
        for (t0, r0), (t1, r1) in zip(zip(self.ts, self.rs), zip(self.ts[1:], self.rs[1:])):
            if t <= t1:
                return r0 + (r1 - r0) * (t - t0) / (t1 - t0)
        return self.rs[-1]

    def P(self, t):
        return self.A + self.d * (self.L * t)

    def surf(self, t, phi):
        return self.point(t, phi)


# thigh (hip -> knee): archosaur hind-limb muscles
THIGH_M = [
    Muscle("iliotibialis", [(0.04, 80), (0.95, 90)], 0.42, 0.13, "pennate", tendon=0.12),   # front, -> knee
    Muscle("femorotibialis", [(0.12, 35), (0.9, 50)], 0.34, 0.11, "fusiform"),             # outer front
    Muscle("iliofibularis", [(0.02, 330), (0.95, 300)], 0.36, 0.10, "fusiform"),           # outer back
    Muscle("flexor_tibialis", [(0.02, 262), (0.96, 255)], 0.40, 0.13, "fusiform", tendon=0.16),  # hamstring
    Muscle("adductor", [(0.05, 182), (0.8, 175)], (0.46, 0.20), 0.08, "fan"),
    # caudofemoralis and gluteal carry up into the hip (t < 0: inside the torso's hip mass)
    Muscle("caudofemoralis", [(-0.34, 226), (0.0, 230), (0.38, 215)], 0.32, 0.10, "fusiform", tendon=0.2),
    Muscle("gluteal", [(-0.32, 35), (0.0, 22), (0.3, 10)], 0.54, 0.10, "quad"),
    # femoral condyles: low knobs either side of the knee
    Muscle("condyle_lat", [(0.90, 12), (1.08, 2)], 0.24, 0.045, "quad"),
    Muscle("condyle_med", [(0.90, 172), (1.08, 182)], 0.22, 0.04, "quad"),
]
# thigh radius profile: tapers into the torso above the hip (t < 0), rounds off past the knee
T_TS = [-0.34, -0.26, -0.14, 0, 1 / 3, 2 / 3, 1.0, 1.08, 1.15, 1.2]
T_RS = [0.22, 0.37, 0.50, 0.56, 0.50, 0.40, 0.30, 0.27, 0.20, 0.11]
S_TS = [-0.14, -0.06, 0, 1 / 3, 2 / 3, 1.0, 1.06]
S_RS = [0.16, 0.27, 0.30, 0.25, 0.20, 0.17, 0.14]
# shin (knee -> hock)
SHIN_M = [
    Muscle("gastrocnemius_lat", [(0.03, 302), (0.62, 276)], 0.21, 0.10, "fusiform", tendon=0.22),
    Muscle("gastrocnemius_med", [(0.03, 238), (0.62, 264)], 0.21, 0.10, "fusiform", tendon=0.22),
    Muscle("tibialis_cranialis", [(0.05, 70), (0.85, 86)], 0.16, 0.06, "fusiform", tendon=0.35),
    Muscle("fibularis", [(0.08, 15), (0.82, 8)], 0.14, 0.05, "fusiform", tendon=0.35),
    # tibial condyle under the knee and the malleoli either side of the hock (low bone relief)
    Muscle("tibial_crest", [(-0.04, 95), (0.16, 90)], 0.20, 0.04, "quad"),
    Muscle("malleolus_lat", [(0.86, 4), (1.03, 0)], 0.15, 0.035, "quad"),
    Muscle("malleolus_med", [(0.86, 176), (1.03, 180)], 0.13, 0.03, "quad"),
]


def _scales(ctx, seg, t0, t1, step_t, phis, size_fn, jitter=0.2, ymax=1.5, mats=None, name="scale",
            rref=None, skip=None):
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
            if skip and skip(p):
                continue
            size = size_fn(phi) * rng.uniform(0.9, 1.1)
            if rref:
                size *= min(1.0, max(0.55, seg.radius(tt) / rref))
            scale(ctx, p, n, seg.e, size, mat=mats[rng.randrange(len(mats))], name=name)
            cnt += 1
    return cnt


def _in_body(p, margin=0.03):
    """True if p lies inside the torso skin (shared body surface with its muscles)."""
    s_, a_ = s_a_of(p)
    c = spine(s_)
    bp, _ = body_point(s_, a_)
    return (p - c).length < (bp - c).length - margin


def _in_seg(seg, p, t0, t1, margin=0.02):
    """True if p lies inside the skin of segment seg (built from t0 to t1)."""
    t = (p - seg.A).dot(seg.d) / seg.L
    if t < t0 or t > t1:
        return False
    q = p - seg.P(t)
    ph = math.degrees(math.atan2(q.dot(seg.e2), q.dot(seg.e1)))
    sp, _ = seg._q(t, ph)
    return q.length < (sp - seg.P(t)).length - margin


def _frange(a, b, n):
    return [a + (b - a) * i / n for i in range(n)]


def build(ctx):
    # ------------------------------------------------------------------ thigh: primary forms
    # The thigh segment runs on up and inward past the hip (t < 0) into the torso's hip mass, so
    # the leg vanishes into the body; gluteal and caudofemoralis relief carry through. Past the
    # knee (t > 1) it rounds off into the front of the knee, blending with the shin.
    T = Seg(HIP, KNEE, T_TS, T_RS, THIGH_M)
    T.build(ctx, mat="primary", t0=-0.34, t1=1.2, name="thigh")
    o, f, e = T.o, T.f, T.e

    # ------------------------------------------------------------------ shin: primary forms
    # starts back inside the knee (t < 0) and runs a little past the hock into the hind foot
    S = Seg(KNEE, HOCK, S_TS, S_RS, SHIN_M)
    S.build(ctx, mat="primary", t0=-0.14, t1=1.06, name="shin")
    so, sf, se = S.o, S.f, S.e

    # knee cap: a patella-like bone plate on the point of the knee (the outer corner of the bend)
    kdir = (T.d - S.d).normalized()
    best = None
    for i in range(21):
        tt = 0.96 + 0.012 * i
        for j in range(-6, 7):
            ph = math.degrees(math.atan2(kdir.dot(T.e2), kdir.dot(T.e1))) + 6 * j
            pp, nn = T.point(tt, ph)
            sc_ = (pp - KNEE).dot(kdir)
            if best is None or sc_ > best[0]:
                best = (sc_, pp, nn)
    _, pk, nk = best
    up_k = _perp(T.d, nk)                      # the patella's long axis runs down the thigh
    side_k = up_k.cross(nk).normalized()
    fr = Frame(pk + nk * 0.015, side_k, up_k, nk, 0.24, 0.30)
    w_, l_ = 0.12, 0.16
    ctx.prism(tuple(fr.center), [(-w_ * 0.55, l_ * 0.9), (-w_, l_ * 0.3), (-w_ * 0.8, -l_ * 0.45), (0, -l_),
                                 (w_ * 0.8, -l_ * 0.45), (w_, l_ * 0.3), (w_ * 0.55, l_ * 0.9), (0, l_)],
              0.05, mat="bone_dark", orient=fr, smooth=1, name="patella")
    # patellar tendon: from the kneecap down onto the tibial crest
    pt0 = pk + nk * 0.01 - up_k * 0.0
    pt1, nt1 = S.point(0.14, 90)
    limb(ctx, [tuple(pt0 - nk * 0.04), tuple((pt0 + pt1) / 2), tuple(pt1 - nt1 * 0.01)], [0.06, 0.05, 0.04],
         mat="dark", sides=10, name="patellar_tendon")

    # ------------------------------------------------------------------ hock: calcaneus
    # the heel bone: a tapered knob along the foot line, its tuber pointing up and back behind
    # the hock; the back tendon (gastrocnemius -> Achilles) inserts on its top
    fd = (Vector(HIND_L["ball"]) - HOCK).normalized()
    corner = (se - fd).normalized()             # outer corner of the hock bend
    cb = (corner - fd).normalized()             # tuber direction: back and up
    lat = Vector((1, 0, 0))
    cup = lat.cross(cb).normalized()
    if cup.z < 0:
        cup = -cup
    C_ST = [(-0.10, 0.12, 0.10), (0.0, 0.16, 0.135), (0.10, 0.135, 0.11), (0.19, 0.10, 0.08),
            (0.26, 0.07, 0.055), (0.30, 0.035, 0.03)]    # (along cb, half height, half width)
    ctx.loft([tuple(HOCK + cb * a) for a, _, _ in C_ST],
             [(math.cos(2 * math.pi * k / 14), math.sin(2 * math.pi * k / 14)) for k in range(14)],
             [(hh, ww) for _, hh, ww in C_ST], mat="primary", up=tuple(lat), samples=3, name="calcaneus")

    def calc_pt(a, ang):
        """Point and normal on the calcaneus at distance a along cb, angle ang (0 = outside, 90 = top)."""
        for (a0, h0, w0), (a1, h1, w1) in zip(C_ST, C_ST[1:]):
            if a <= a1:
                k = (a - a0) / (a1 - a0)
                hh, ww = h0 + (h1 - h0) * k, w0 + (w1 - w0) * k
                break
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        p = HOCK + cb * a + lat * (ww * c) + cup * (hh * s_)
        n = (lat * (c / ww) + cup * (s_ / hh)).normalized()
        return p, n

    def in_calc(p, margin=0.01):
        a = (p - HOCK).dot(cb)
        if a < C_ST[0][0] or a > C_ST[-1][0]:
            return False
        q = p - HOCK - cb * a
        sp, _ = calc_pt(a, math.degrees(math.atan2(q.dot(cup), q.dot(lat))))
        return q.length < (sp - HOCK - cb * a).length - margin

    # tendon running down the back of the shin and inserting on the calcaneal tuber
    tin, tn = calc_pt(0.22, 90)
    limb(ctx, [tuple(S.P(0.5) - sf * 0.18), tuple(S.P(0.8) - sf * 0.14), tuple(tin + tn * 0.01 - cb * 0.06),
               tuple(tin - tn * 0.01)], [0.10, 0.07, 0.06, 0.045], mat="dark", sides=10, name="tendon")
    # bone point of the heel
    scale(ctx, HOCK + cb * 0.29 + cup * 0.01, cb, -cup, 0.10, mat="bone_dark", lift=0.3, name="heel_cap")

    # ------------------------------------------------------------------ thigh scales (0.18-0.22 m)
    def thigh_size(phi):
        k = 1.0 + 0.1 * math.cos(math.radians(phi))
        return 0.20 * k * 0.97
    phis = [p for p in _frange(-110, 250, 20) if not (150 <= (p % 360) <= 210)]       # skip the inner face
    # hidden scales (inside the torso's hip or inside the shin at the knee) are not made
    in_T = lambda p: _in_seg(T, p, -0.34, 1.2)
    in_S = lambda p: _in_seg(S, p, -0.14, 1.06)
    _scales(ctx, T, -0.36, 1.17, 0.14 / T.L, phis, thigh_size, name="thigh_scale", rref=0.40,
            skip=lambda p: in_S(p) or _in_body(p))
    # a second, smaller row of worn scales on the inner face
    _scales(ctx, T, 0.04, 0.95, 0.20 / T.L, [160, 185, 210], lambda phi: 0.15, name="thigh_scale_in")

    # ------------------------------------------------------------------ shin scales (0.12-0.16, bigger outside/front)
    def shin_size(phi):
        ph = phi % 360
        big = max(0.0, math.cos(math.radians(ph - 45)))         # outside-front biggest
        return 0.12 + 0.07 * big
    sphis = _frange(0, 360, 10)
    _scales(ctx, S, -0.12, 1.05, 0.11 / S.L, sphis, shin_size, name="shin_scale", rref=0.22,
            skip=lambda p: in_T(p) or in_calc(p))
    # scales on the calcaneus (heel), small, pointing to the heel tip
    for i, a in enumerate((0.05, 0.13, 0.21)):
        for k in range(8):
            ang = 45 * k + 22.5 * (i % 2)
            p, n = calc_pt(a, ang)
            if in_S(p):
                continue
            scale(ctx, p, n, cb, 0.10 - 0.015 * i, mat=SCALE_MATS[(i + k) % 3], lift=0.3, name="heel_scale")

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

    # hock spur (bone) rising from the calcaneal tuber, and a smaller second spur below it
    sp0, sn0 = calc_pt(0.16, 80)
    spike(ctx, tuple(sp0 - sn0 * 0.03), tuple((cb * 0.55 + cup * 0.85).normalized()), 0.32, 0.075, mat="bone",
          bend=0.3, back=tuple(cb), segments=6, name="hock_spur")
    sp1, sn1 = calc_pt(0.12, 10)
    spike(ctx, tuple(sp1 - sn1 * 0.02), tuple((sn1 + cb * 0.6).normalized()), 0.18, 0.045, mat="bone_dark",
          bend=0.3, back=(0, 0, -1), segments=5, name="hock_spur2")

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
