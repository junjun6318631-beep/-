"""Zone: jaw. Open lower jaw (34 deg) in its own frame: origin at the hinge midpoint, forward = jaw_dir(),
side = head side, up = F x S. V-shaped mandible, gum floor with forked tongue, ember glow in the throat,
interleaving lower teeth (fangs at 0.45 and 0.82), ridged throat plates, a back-swept spike fringe, scales."""
import math
from mathutils import Vector
from hmlib import detail as D
from shared import *

F = jaw_dir()
S = Vector(HEAD["side"])
U = F.cross(S).normalized()
if U.z < 0:
    U = -U
O = JAW_HINGE_L - S * 0.27
BACK = -F

# upper lip half width (skull): 0.8*w(f), f measured from the skull base (hinge sits at f ~0.12)
_W = [(0.12, 0.34), (0.38, 0.31), (0.5, 0.28), (0.62, 0.245), (0.78, 0.185), (0.95, 0.125), (1.08, 0.088), (1.15, 0.07)]


def skw(f):
    f = min(max(f, _W[0][0]), _W[-1][0])
    for (a, wa), (b, wb) in zip(_W, _W[1:]):
        if f <= b:
            return wa + (wb - wa) * (f - a) / (b - a)
    return _W[-1][1]


def J(d, s=0.0, u=0.0):
    return O + F * d + S * s + U * u


def wj(d):                      # half width of the jaw body
    return 0.9 * skw(0.12 + d)


def hj(d):                      # half height of the jaw body
    return 0.115 - 0.07 * min(d, 1.0)


def uc(d):                      # centre height of the jaw body
    return -0.045 + 0.02 * min(d, 1.0)


def body_pt(d, a, out=0.0, sd=1):
    """point + normal on the jaw body ellipse; a in degrees: 0 = outer side, 90 = top, -90 = underside"""
    w, h = wj(d), hj(d)
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    p = J(d, sd * w * ca, uc(d) + h * sa)
    n = (S * sd * (ca / w) + U * (sa / h)).normalized()
    return p + n * out, n


def tooth_base(d, sd):
    return J(d, sd * 0.76 * skw(0.12 + d), uc(d) + 0.5 * hj(d) + 0.035)


def build(ctx):
    rng = ctx.rng
    ELL = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12)) for k in range(12)]
    ds = [-0.03 + 1.04 * i / 14 for i in range(15)]

    # ------------------------------------------------------------------ primary masses
    ctx.loft([tuple(J(d, 0, uc(d))) for d in ds], ELL, [(wj(d), hj(d)) for d in ds], mat="primary", up=tuple(U),
             cap=True, samples=2, name="jaw_body")
    # chin cap
    ctx.sphere(tuple(J(1.02, 0, uc(1.0))), 0.075, mat="scale2", dir=tuple(F), name="chin_cap").scale = (1.0, 0.8, 0.75)
    # gum floor of the mouth
    dg = [0.0 + 0.97 * i / 8 for i in range(9)]
    ctx.loft([tuple(J(d, 0, uc(d) + hj(d) * 0.88)) for d in dg],
             [(-1, -0.2), (1, -0.2), (1, 0.5), (-1, 0.5)], [(wj(d) * 0.78, 0.025) for d in dg],
             mat="gum", up=tuple(U), samples=2, name="gum_floor")
    for sd in ctx.sides():
        # mandible bar (bone) and the gum ridge that carries the teeth
        dd = [0.02 + 0.96 * i / 9 for i in range(10)]
        bp = [tuple(J(d, sd * 0.78 * skw(0.12 + d), uc(d) + 0.42 * hj(d) + 0.01)) for d in dd]
        ctx.loft(bp, [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)],
                 [(0.045 - 0.025 * d, 0.04 - 0.02 * d) for d in dd], mat="bone_dark", up=tuple(U), samples=2,
                 name="mandible_bar")
        gp = [tuple(J(d, sd * 0.74 * skw(0.12 + d), uc(d) + 0.42 * hj(d) + 0.045)) for d in dd]
        ctx.loft(gp, [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)],
                 [(0.028 - 0.012 * d, 0.02) for d in dd], mat="gum", up=tuple(U), samples=2, name="tooth_gum")
        # inner wall of the mouth (dark) and the hinge boss + ring + knobs
        hp = J(0.0, sd * wj(0.0) * 0.95, uc(0))
        n = (S * sd + U * 0.2).normalized()
        ctx.sphere(tuple(hp), 0.085, mat="bone_dark", dir=tuple(n), name="hinge_boss")
        ctx.torus(tuple(hp + n * 0.05), 0.07, 0.016, mat="bone", dir=tuple(n), minor=6, name="hinge_ring")
        for k in range(3):
            a = math.radians(40 + 100 * k)
            t1 = n.orthogonal().normalized()
            t2 = n.cross(t1)
            ctx.sphere(tuple(hp + n * 0.05 + (t1 * math.cos(a) + t2 * math.sin(a)) * 0.075), 0.018, mat="bone",
                       dir=tuple(n), hemi=True, name="hinge_knob")

    # ------------------------------------------------------------------ throat: dark cavity and ember glow
    ctx.sphere(tuple(J(0.08, 0, uc(0) + 0.07)), 0.15, mat="dark", dir=tuple(U), hemi=True, name="throat_dark")
    dc = [0.0, 0.07, 0.14, 0.22, 0.3, 0.36]
    ctx.loft([tuple(J(d, 0, uc(d) + hj(d) * 0.9 + 0.01)) for d in dc], ELL,
             [(0.13, 0.05), (0.15, 0.075), (0.14, 0.085), (0.11, 0.07), (0.075, 0.045), (0.04, 0.02)],
             mat="glow", up=tuple(U), samples=3, name="throat_core")
    for k, (d, s, u, r) in enumerate([(0.12, 0.0, 0.13, 0.055), (0.2, 0.06, 0.12, 0.04), (0.2, -0.06, 0.12, 0.04),
                                      (0.27, 0.0, 0.13, 0.045), (0.16, 0.1, 0.1, 0.03), (0.16, -0.1, 0.1, 0.03),
                                      (0.3, 0.05, 0.1, 0.028), (0.3, -0.05, 0.1, 0.028), (0.08, 0.04, 0.17, 0.035),
                                      (0.08, -0.04, 0.17, 0.035)]):
        ctx.sphere(tuple(J(d, s, u)), r, mat="glow", name="ember")
    for sd in ctx.sides():
        ctx.sphere(tuple(J(0.14, sd * 0.17, 0.06)), 0.032, mat="glow", name="ember_side")
        ctx.sphere(tuple(J(0.24, sd * 0.12, 0.05)), 0.024, mat="glow", name="ember_side")
    # dark rim of the throat opening
    ctx.torus(tuple(J(0.33, 0, uc(0.33) + 0.09)), 0.1, 0.02, mat="dark", dir=tuple(F), minor=6, name="throat_rim")

    # ------------------------------------------------------------------ tongue (forked, curling up)
    tp = [(0.14, 0.0, 0.085), (0.3, 0.0, 0.10), (0.46, 0.005, 0.115), (0.6, 0.0, 0.16), (0.7, -0.005, 0.24),
          (0.74, 0.0, 0.29)]
    tw = [(0.07, 0.022), (0.075, 0.02), (0.065, 0.018), (0.055, 0.016), (0.045, 0.014), (0.036, 0.012)]
    ctx.loft([tuple(J(*p)) for p in tp], [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)],
             tw, mat="tongue", up=tuple(U), samples=3, name="tongue")
    tip = J(*tp[-1])
    for sd in (-1, 1):
        spike(ctx, tuple(tip), tuple(U * 0.3 + F * 0.6 + S * sd * 0.5), 0.1, 0.022, mat="tongue", bend=0.35,
              back=tuple(F), segments=4, flat=0.5, name="tongue_fork")
    for i, (p, w) in enumerate(zip(tp[:5], [0.05, 0.05, 0.045, 0.04, 0.03])):
        ctx.sphere(tuple(J(p[0], p[1], p[2] + 0.02)), 0.014, mat="belly", name="tongue_nub")
        for sd in (-1, 1):
            ctx.sphere(tuple(J(p[0] + 0.02, p[1] + sd * w * 0.7, p[2] + 0.008)), 0.011, mat="belly", name="tongue_nub")

    # ------------------------------------------------------------------ lower teeth (fangs at 0.45 and 0.82)
    TEETH = [(0.06, 0.07, 0.022, 0), (0.12, 0.08, 0.024, 0), (0.19, 0.06, 0.02, 1), (0.26, 0.09, 0.024, 0),
             (0.33, 0.07, 0.022, 0), (0.39, 0.075, 0.022, 1), (0.45, 0.16, 0.034, 0), (0.52, 0.06, 0.02, 0),
             (0.58, 0.085, 0.022, 0), (0.64, 0.065, 0.02, 1), (0.70, 0.08, 0.021, 0), (0.76, 0.06, 0.018, 0),
             (0.82, 0.18, 0.036, 0), (0.88, 0.065, 0.018, 0), (0.93, 0.07, 0.018, 0), (0.97, 0.06, 0.016, 0)]
    for sd in ctx.sides():
        for k, (d, L, r, chip) in enumerate(TEETH):
            if sd < 0 and k in (2, 5):
                chip = 0
            if sd < 0 and k in (8, 10):
                chip = 1
            base = tooth_base(d, sd)
            if d > 0.86:
                base = base + S * sd * 0.0
            dirv = (U + F * 0.1 + S * sd * -0.05).normalized()
            if chip and L < 0.12:
                ctx.cyl(tuple(base + dirv * L * 0.45), r, L * 0.9, mat="teeth", r2=r * 0.35, verts=6,
                        dir=tuple(dirv), name="tooth_broken")
            else:
                if chip:
                    L *= 0.8
                spike(ctx, tuple(base), tuple(dirv), L, r, mat="teeth", bend=0.2, back=tuple(F), segments=3,
                      name="fang" if L > 0.14 else "tooth")
    for sd in (-1, 1):
        spike(ctx, tuple(J(1.03, sd * 0.02, uc(1.0) + 0.045)), tuple(U + F * 0.3), 0.07, 0.014, mat="teeth",
              bend=0.2, back=tuple(F), segments=3, name="incisor")

    # ------------------------------------------------------------------ throat plates (transverse, overlapping, ridged)
    NP = 17
    for i in range(NP):
        d = 0.1 + 0.85 * i / (NP - 1)
        seg = 0.85 / NP
        half = 62
        path = [tuple(body_pt(d, -90 - half + 2 * half * k / 8, 0.012)[0]) for k in range(9)]
        prof = [(-seg * 0.72, -0.01), (seg * 0.72, -0.01), (seg * 0.6, 0.03), (-seg * 0.6, 0.03)]
        ctx.loft(path, prof, [(1.0, 1.0)] * 9, mat="belly", up=tuple(body_pt(d, -90)[1]), samples=2,
                 name="throat_plate")
        rpath = [tuple(body_pt(d, -90 - half * 0.8 + 1.6 * half * k / 6, 0.04)[0]) for k in range(7)]
        ctx.loft(rpath, [(-0.012, 0), (0, 0.016), (0.012, 0), (0, -0.01)], [(1.0, 1.0)] * 7, mat="bone_dark",
                 up=tuple(body_pt(d, -90)[1]), samples=2, name="plate_ridge")

    # ------------------------------------------------------------------ fringe of back-swept bone spikes
    for sd in ctx.sides():
        for i in range(15):
            d = 0.05 + 0.9 * i / 14
            a = -52 if i % 2 == 0 else -68
            p, n = body_pt(d, a, -0.01, sd)
            L = (0.23 - 0.18 * d) * (1.0 if i % 2 == 0 else 0.8)
            r = 0.026 - 0.012 * d
            dv = (BACK * 0.85 + n * 0.5 + U * -0.05).normalized()
            spike(ctx, tuple(p), tuple(dv), L, r, mat="bone", bend=0.3, back=tuple(BACK), segments=4,
                  name="jaw_spike")

    # ------------------------------------------------------------------ lip plates along the upper edge of the jaw
    for sd in ctx.sides():
        for i in range(11):
            d = 0.06 + 0.9 * i / 10
            p, n = body_pt(d, 38, 0.0, sd)
            sz = 0.1 - 0.045 * d
            _plate(ctx, p, n, BACK, sz * 0.8, sz, 0.018, "bone_dark" if i % 3 == 0 else "scale3")

    # ------------------------------------------------------------------ scales on the outer sides
    for sd in ctx.sides():
        d = 0.04
        row = 0
        while d < 0.97:
            size = 0.11 - 0.05 * d
            cols = (-38, -14, 10, 28) if row % 2 == 0 else (-26, -2, 20)
            for a in cols:
                p, n = body_pt(d + rng.uniform(-0.008, 0.008), a, 0.0, sd)
                m = SCALE_MATS[rng.randrange(3)]
                scale(ctx, p, n, BACK, size * rng.uniform(0.9, 1.1) * (0.85 if a > 20 else 1.0), mat=m, lift=0.3,
                      name="jaw_scale")
            row += 1
            d += size * 0.62
    # ------------------------------------------------------------------ chin: bosses, spikes, scar
    for k, (dd, s, ln) in enumerate([(0.99, 0.0, 0.11), (0.93, 0.06, 0.08), (0.93, -0.06, 0.08)]):
        p, n = body_pt(dd, -75, 0.0, 1)
        p = J(dd, s, uc(dd) - hj(dd) * 0.95)
        spike(ctx, tuple(p), tuple(-U * 0.7 + F * 0.4), ln, 0.026, mat="bone", bend=0.4, back=tuple(BACK),
              segments=4, name="chin_spike")
    ctx.box(tuple(J(0.55, 0.12, uc(0.55) + 0.03)), (0.02, 0.2, 0.012), mat="belly", dir=tuple(U),
            spin=25, name="jaw_scar")
    # jugal ridge with knobs along the side, fang gum cups, small under-jaw barbs
    for sd in ctx.sides():
        dr = [0.08 + 0.84 * i / 7 for i in range(8)]
        ctx.loft([tuple(body_pt(d, 22, 0.012, sd)[0]) for d in dr],
                 [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)],
                 [(0.024 - 0.012 * d, 0.02 - 0.01 * d) for d in dr], mat="bone_dark", up=tuple(U), samples=2,
                 name="jaw_ridge")
        for i in range(8):
            d = 0.12 + 0.8 * i / 7
            p, n = body_pt(d, 22, 0.02, sd)
            ctx.sphere(tuple(p), 0.02 - 0.009 * d, mat="bone", dir=tuple(n), hemi=True, name="ridge_knob")
        for d in (0.45, 0.82):
            ctx.sphere(tuple(tooth_base(d, sd) - U * 0.01), 0.04, mat="gum", dir=tuple(U), hemi=True, name="fang_gum")
        for i in range(10):
            d = 0.1 + 0.85 * i / 9
            p, n = body_pt(d, -82, 0.0, sd)
            spike(ctx, tuple(p), tuple((BACK * 0.7 - U * 0.5 + S * sd * 0.2).normalized()), 0.085 - 0.05 * d, 0.014,
                  mat="bone_dark", bend=0.3, back=tuple(BACK), segments=3, name="jaw_barb")


def _plate(ctx, p, n, along, w, L, th, mat):
    from hmlib.ctx import Frame
    n = Vector(n).normalized()
    v = Vector(along) - n * Vector(along).dot(n)
    v.normalize()
    u = v.cross(n).normalized()
    f = Frame(Vector(p) + n * th * 0.3, u, v, n, w, L)
    prof = [(-w * 0.5, -L * 0.5), (-w * 0.6, L * 0.1), (-w * 0.25, L * 0.45), (0, L * 0.6),
            (w * 0.25, L * 0.45), (w * 0.6, L * 0.1), (w * 0.5, -L * 0.5), (0, -L * 0.62)]
    return ctx.prism(tuple(f.center), prof, th, mat=mat, orient=f, smooth=1, name="lip_plate")
