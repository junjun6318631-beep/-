"""Zone: horns - two ridged, twisted bone horns (left tip broken), a crown of swept spikes behind them
and a frill of flat blade spikes behind each jaw hinge."""
import math
from mathutils import Vector
from hmlib import detail as D
from shared import *

FW, SD, UP = HEAD["fwd"], HEAD["side"], HEAD["up"]
BACK = -FW
ROOT = Vector(HORN_ROOT_L)
TIP = Vector((0.733, -3.812, 3.257))
CTRL = (ROOT + TIP) * 0.5 + Vector((0.0, 0.0, -0.07))
R0 = 0.128
N_SEG = 12


def mx(v, sx):
    return Vector((v.x * sx, v.y, v.z))


def cpt(t):
    A = ROOT - (TIP - ROOT).normalized() * 0.03
    return A * (1 - t) ** 2 + CTRL * 2 * t * (1 - t) + TIP * t * t


def ctan(t):
    return (cpt(min(t + 0.01, 1.0)) - cpt(max(t - 0.01, 0.0))).normalized()


def hr(t):
    return R0 * (1 - t) ** 0.8 + 0.012


def perp(tg):
    a = tg.orthogonal().normalized()
    return a, tg.cross(a).normalized()


def surf(t, phi, k=0.97):
    c, tg = cpt(t), ctan(t)
    a, b = perp(tg)
    return c + (a * math.cos(phi) + b * math.sin(phi)) * hr(t) * k


def horn_side(ctx, sx, broken):
    rng = ctx.rng
    t_end = 0.79 if broken else 1.0
    nseg = int(N_SEG * t_end)
    prof = [(math.cos(2 * math.pi * k / 40), math.sin(2 * math.pi * k / 40)) for k in range(40)]
    ts = [t_end * i / nseg for i in range(nseg + 1)]
    jit = [rng.uniform(-0.07, 0.07) for _ in ts]
    # shaft: stacked slightly twisted segments, rough outline
    for i in range(nseg):
        t0, t1 = ts[i], min(ts[i + 1] + 0.025, 1.0)
        tm = (t0 + t1) / 2
        pts = [mx(cpt(t), sx) for t in (t0, tm, t1)]
        sc = [(hr(t0) * (1 + jit[i]), hr(t0) * (1 - jit[i] * 0.7)),
              (hr(tm) * (1 + (jit[i] + jit[i + 1]) / 2 + 0.03), hr(tm) * (1 - (jit[i] + jit[i + 1]) * 0.3)),
              (hr(t1) * (1 + jit[i + 1]), hr(t1) * (1 - jit[i + 1] * 0.7))]
        ctx.loft([tuple(p) for p in pts], prof, sc, mat="bone", up=(0, 0, 1), cap=True,
                 twist=14, samples=5, name="horn_seg")
    # growth ridges: 10 dark bands, thicker towards the root
    for k in range(6):
        t = 0.1 + 0.115 * k
        if t > t_end - 0.03:
            continue
        r = hr(t)
        ctx.torus(tuple(mx(cpt(t), sx)), r * 1.0, max(r * 0.075, 0.006), mat="bone_dark",
                  dir=tuple(mx(ctan(t), sx)), minor=6, name="horn_ridge")
    # twisted grooves: three spiral strips of short bars
    for s_i in range(1):
        phi0 = 2 * math.pi * s_i / 3 + 0.4
        n = int(9 * t_end)
        for j in range(n):
            ta, tb = 0.04 + (t_end - 0.1) * j / n, 0.04 + (t_end - 0.1) * (j + 0.7) / n
            pa = surf(ta, phi0 + 4.0 * ta)
            pb = surf(tb, phi0 + 4.0 * tb)
            ctx.between(tuple(mx(pa, sx)), tuple(mx(pb, sx)), max(hr(ta) * 0.1, 0.005), mat="bone_dark",
                        name="horn_groove")
    # knobs and pits
    for j in range(7):
        t = rng.uniform(0.03, t_end - 0.08)
        phi = rng.uniform(0, 2 * math.pi)
        p = surf(t, phi, 1.0)
        n = (p - cpt(t)).normalized()
        ctx.sphere(tuple(mx(p, sx)), max(hr(t) * rng.uniform(0.1, 0.17), 0.006), mat="bone" if j % 3 else "bone_dark",
                   dir=tuple(mx(n, sx)), hemi=True, name="horn_knob")
    # keratin flakes: overlapping plates lifting off the shaft, pointing tipwards
    nfl = int(8 * t_end)
    for j in range(nfl):
        t = 0.06 + (t_end - 0.16) * (j + rng.uniform(0, 0.6)) / nfl
        phi = 2.4 * j + rng.uniform(-0.3, 0.3)
        p = surf(t, phi, 1.0)
        n = (p - cpt(t)).normalized()
        sz = max(hr(t) * 0.55, 0.02)
        ctx.prism(tuple(mx(p, sx)), [(-sz * 0.4, -sz * 0.5), (-sz * 0.45, 0.1 * sz), (0, sz * 0.6), (sz * 0.45, 0.1 * sz),
                                      (sz * 0.4, -sz * 0.5)], max(sz * 0.12, 0.005),
                  mat="bone_dark" if j % 4 == 0 else "bone", orient=_frame(mx(p, sx), mx(n, sx), mx(ctan(t), sx)),
                  smooth=2, name="horn_flake")
    # root collar: overlapping plates round the base, over the skull boss
    for j in range(10):
        phi = 2 * math.pi * j / 10 + (0.26 if j % 2 else 0)
        t = 0.0 if j % 2 else 0.035
        p = surf(t, phi, 1.12)
        n = (p - cpt(t)).normalized()
        tg = ctan(t)
        ctx.prism(tuple(mx(p, sx)), [(-0.035, -0.045), (-0.04, 0.02), (0, 0.06), (0.04, 0.02), (0.035, -0.045)], 0.014,
                  mat="scale3" if j % 3 == 0 else "scale2",
                  orient=_frame(mx(p, sx), mx(n, sx), mx(tg, sx)), smooth=1, name="horn_collar")
    # cracks along the shaft and chipped edges
    for j in range(6):
        t = rng.uniform(0.1, t_end - 0.12)
        phi = rng.uniform(0, 2 * math.pi)
        t2 = t + rng.uniform(0.04, 0.09)
        ctx.between(tuple(mx(surf(t, phi, 0.99), sx)), tuple(mx(surf(t2, phi + rng.uniform(-0.3, 0.3), 0.99), sx)),
                    max(hr(t) * 0.04, 0.003), mat="dark", name="horn_crack")
    for j in range(5):
        t = rng.uniform(0.08, t_end - 0.1)
        phi = rng.uniform(0, 2 * math.pi)
        p = surf(t, phi, 1.0)
        n = (p - cpt(t)).normalized()
        sz = hr(t) * 0.3
        ctx.prism(tuple(mx(p, sx)), [(-sz, -sz * 0.6), (-sz * 0.4, sz * 0.7), (sz * 0.3, sz * 0.4), (sz, -sz * 0.5)], max(sz * 0.2, 0.004),
                  mat="bone_dark", orient=_frame(mx(p, sx), mx(n, sx), mx(ctan(t), sx)), smooth=0, name="horn_chip")
    if broken:
        # jagged splintered stump
        tc = t_end
        c, tg = cpt(tc), ctan(tc)
        a, b = perp(tg)
        r = hr(tc)
        ctx.cyl(tuple(mx(c + tg * 0.004, sx)), r * 0.78, 0.012, mat="bone_dark", dir=tuple(mx(tg, sx)), name="stump_core")
        for j in range(9):
            phi = 2 * math.pi * j / 9 + 0.3
            base = c + (a * math.cos(phi) + b * math.sin(phi)) * r * 0.7
            ln = rng.choice([0.03, 0.05, 0.09, 0.04, 0.12, 0.06, 0.02, 0.08, 0.05])
            d = (tg + (a * math.cos(phi) + b * math.sin(phi)) * rng.uniform(-0.25, 0.35)).normalized()
            spike(ctx, tuple(mx(base, sx)), tuple(mx(d, sx)), ln, r * 0.2, mat="bone", bend=0.2,
                  back=tuple(mx(a, sx)), segments=3, flat=0.6, name="horn_splinter")
    else:
        t = 0.985
        ctx.sphere(tuple(mx(cpt(t), sx)), 0.014, mat="bone_dark", dir=tuple(mx(ctan(t), sx)), hemi=True, name="horn_tip")


def _frame(p, n, along):
    from hmlib.ctx import Frame
    n = Vector(n).normalized()
    v = Vector(along) - n * Vector(along).dot(n)
    if v.length < 1e-6:
        v = n.orthogonal()
    v.normalize()
    u = v.cross(n).normalized()
    return Frame(Vector(p), u, v, n, 0.1, 0.1)


def crown_side(ctx, sx):
    rng = ctx.rng
    # (fwd, side, up, length, outward bias)
    spec = [(0.07, 0.24, 0.20, 0.40, 0.75), (0.02, 0.22, 0.24, 0.30, 0.7), (-0.02, 0.19, 0.26, 0.36, 0.55),
            (-0.06, 0.16, 0.27, 0.25, 0.5), (-0.09, 0.12, 0.27, 0.32, 0.4), (-0.12, 0.08, 0.26, 0.20, 0.3),
            (-0.14, 0.04, 0.25, 0.15, 0.2)]
    # small thorns between crown spikes
    for i in range(5):
        a_, b_ = spec[i], spec[i + 1]
        base = head_pt((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 * sx, (a_[2] + b_[2]) / 2 - 0.01)
        d = (UP * 0.8 + BACK * 0.4 + SD * sx * 0.2).normalized()
        spike(ctx, tuple(base), tuple(d), 0.09 + 0.01 * i, 0.02, mat="bone_dark", bend=0.4, back=tuple(BACK),
              segments=3, flat=0.8, name="crown_thorn")
    # small secondary horns along the brow line behind the main horn
    for i, (f, s_, u, ln) in enumerate([(0.12, 0.31, 0.12, 0.30), (0.03, 0.31, 0.08, 0.24), (-0.05, 0.29, 0.04, 0.18)]):
        base = head_pt(f, s_ * sx, u)
        d = (BACK * 0.65 + SD * sx * 0.6 + UP * 0.35).normalized()
        r = 0.032 + 0.02 * ln / 0.3
        ctx.sphere(tuple(base), r * 1.4, mat="bone_dark", dir=tuple(SD * sx), hemi=True, verts=8, name="brow_boss")
        spike(ctx, tuple(base - d * 0.02), tuple(d), ln, r, mat="bone", bend=0.35, back=tuple(BACK + UP * 0.25),
              segments=5, flat=0.85, name="brow_horn")
        for k in range(2):
            ff = 0.25 + 0.25 * k
            q = base + d * ln * ff + (BACK + UP * 0.25).normalized() * ln * 0.35 * ff * ff
            rr = r * (1 - ff) ** 0.85
            ctx.torus(tuple(q), rr, max(rr * 0.12, 0.004), mat="bone_dark", dir=tuple(d), minor=4, verts=8, name="brow_ring")
    for i, (f, s, u, ln, ob) in enumerate(spec):
        base = head_pt(f, s * sx, u)
        d = (UP * 0.55 + BACK * 0.35 + SD * sx * ob).normalized()
        n = (UP + SD * sx * 0.4).normalized()
        r = 0.045 * (ln / 0.4) ** 0.6 + 0.012
        ctx.sphere(tuple(base), r * 1.5, mat="scale2", dir=tuple(UP), hemi=True, verts=8, name="crown_socket")
        spike(ctx, tuple(base - d * 0.02), tuple(d), ln, r, mat="bone", bend=0.45, back=tuple(BACK + UP * 0.1),
              segments=6, flat=0.8, name="crown_spike")
        for k in range(2):
            ff = 0.2 + 0.3 * k
            q = base + d * ln * ff + (BACK + UP * 0.1).normalized() * ln * 0.45 * ff * ff
            rr = r * (1 - ff) ** 0.85 * 1.08
            ctx.torus(tuple(q), rr, max(rr * 0.14, 0.005), mat="bone_dark", dir=tuple(d), minor=4, verts=8, name="crown_ring")
        # armour scale at the root of each spike
        ctx.prism(tuple(base + UP * 0.012), [(-0.04, -0.05), (-0.05, 0.02), (0, 0.07), (0.05, 0.02), (0.04, -0.05)], 0.014,
                  mat="scale3", orient=_frame(base + UP * 0.012, UP, BACK), smooth=0, name="crown_scale")
        # webbing scales behind the spike
        for k in range(2):
            q = base + BACK * (0.05 + 0.04 * k) + SD * sx * (0.012 * (k + 1)) + UP * 0.005
            ctx.prism(tuple(q), [(-0.025, -0.03), (-0.03, 0.01), (0, 0.04), (0.03, 0.01), (0.025, -0.03)], 0.01,
                      mat="scale2" if k else "primary", orient=_frame(q, UP, BACK), smooth=0, name="crown_plate")


def frill_side(ctx, sx):
    hinge = JAW_HINGE_L
    hinge = Vector((hinge.x * sx, hinge.y, hinge.z))
    spec = [(-0.02, 0.0, 0.42), (-0.06, 0.04, 0.38), (-0.10, 0.07, 0.34), (-0.14, 0.10, 0.29),
            (-0.17, 0.13, 0.24), (-0.20, 0.155, 0.19), (-0.04, 0.085, 0.25), (-0.12, 0.12, 0.2), (-0.08, 0.02, 0.3), (-0.16, 0.06, 0.22), (-0.22, 0.1, 0.15)]
    prev = None
    for i, (df, du, ln) in enumerate(spec):
        base = head_pt(0.12 + df, 0.30 * sx, -0.15 + du)
        fan = i / (len(spec) - 1)
        d = (BACK * (0.8 - 0.1 * fan) + SD * sx * 0.55 + UP * (0.05 + 0.35 * fan)).normalized()
        bk = (BACK + UP * (0.15 + 0.3 * fan) + SD * sx * 0.2).normalized()
        r = 0.07 * (ln / 0.42) ** 0.6 + 0.01
        ctx.sphere(tuple(base), r * 0.8, mat="scale2", dir=tuple(SD * sx), hemi=True, verts=8, name="frill_socket")
        spike(ctx, tuple(base - d * 0.02), tuple(d), ln, r, mat="bone", bend=0.3, back=tuple(bk), segments=6,
              flat=0.35, name="frill_blade")
        # dark vein ridge down the blade's spine
        q0 = base + d * ln * 0.12
        q1 = base + d * ln * 0.62 + bk * ln * 0.3 * 0.62 ** 2
        ctx.between(tuple(q0), tuple(q1), max(r * 0.09, 0.004), mat="bone_dark", name="frill_vein")
        # dark rings
        for k in range(2):
            ff = 0.25 + 0.25 * k
            q = base + d * ln * ff + bk * ln * 0.3 * ff * ff
            rr = r * (1 - ff) ** 0.85
            ctx.torus(tuple(q), rr * 0.9, max(rr * 0.1, 0.004), mat="bone_dark", dir=tuple(d), minor=4, verts=8, name="frill_ring")
        if i < 5:
            c = base + SD * sx * 0.015 + BACK * 0.02
            w = 0.07 - 0.008 * i
            ctx.prism(tuple(c), [(-w * 0.5, -w), (-w * 0.6, 0.0), (0, w * 1.3), (w * 0.6, 0.0), (w * 0.5, -w)], 0.012,
                      mat="bone", orient=_frame(c, SD * sx, bk), smooth=0, name="frill_plate")
        # skin web between this and previous blade, at the root
        if prev is not None:
            m = (prev + base) / 2 + BACK * 0.07 + SD * sx * 0.03
            ctx.prism(tuple(m), [(-0.035, -0.05), (-0.04, 0.0), (0, 0.07), (0.04, 0.0), (0.035, -0.05)], 0.008,
                      mat="membrane", orient=_frame(m, SD * sx, BACK), smooth=0, name="frill_web")
        prev = base


def build(ctx):
    for sx in (1, -1):
        horn_side(ctx, sx, broken=(sx == 1))
        crown_side(ctx, sx)
        frill_side(ctx, sx)
