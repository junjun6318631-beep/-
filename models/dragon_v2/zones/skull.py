"""Zone: skull (upper head). One wedge loft along the head's fwd axis, brow ridges over small ember
eyes, cheek plates, nostrils, a lip line with an upper tooth row over an open mouth, horn-root bosses,
a temporalis fan on each temple (ctx.muscle, scales and temple plates riding over it),
and small faceted scales (denser on the snout) over everything."""
import math
from mathutils import Vector
from hmlib import detail as D
from hmlib.ctx import Frame
from shared import *

FW, SD, UP = HEAD["fwd"], HEAD["side"], HEAD["up"]

# stations along the head: (fwd, half width, top up, bottom up)  (bottom = lip line / palate)
STN = [(-0.12, 0.29, 0.27, -0.27), (0.00, 0.315, 0.285, -0.235), (0.12, 0.34, 0.29, -0.20),
       (0.25, 0.345, 0.29, -0.18), (0.38, 0.31, 0.25, -0.15), (0.50, 0.28, 0.21, -0.12),
       (0.62, 0.245, 0.195, -0.10), (0.78, 0.185, 0.16, -0.08), (0.95, 0.125, 0.125, -0.065),
       (1.08, 0.088, 0.095, -0.055), (1.15, 0.07, 0.075, -0.05)]
PROF = [(0.55, 1), (-0.55, 1), (-1, 0.45), (-1, -0.3), (-0.8, -1), (0.8, -1), (1, -0.3), (1, 0.45)]
ARC = [(-0.8, -1), (-1, -0.3), (-1, 0.45), (-0.55, 1), (0.55, 1), (1, 0.45), (1, -0.3), (0.8, -1)]


def stn(f):
    f = min(max(f, STN[0][0]), STN[-1][0])
    for a, b in zip(STN, STN[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * k for i in (1, 2, 3))
    return STN[-1][1:]


def sp(f, xn, yn):
    w, top, bot = stn(f)
    return head_pt(f, w * xn, (top + bot) / 2 + (top - bot) / 2 * yn)


def arc_pt(f, t, out=0.0):
    """Point and outward normal on the skull surface at fwd f, fraction t (0..1) along ARC (left lower
    lip -> up over the top -> right lower lip)."""
    w, top, bot = stn(f)
    h = (top - bot) / 2
    lens = [math.hypot(w * (b[0] - a[0]), h * (b[1] - a[1])) for a, b in zip(ARC, ARC[1:])]
    tot = sum(lens)
    d = min(max(t, 0.0), 1.0) * tot
    for i, L in enumerate(lens):
        if d <= L + 1e-9 or i == len(lens) - 1:
            k = d / L if L else 0
            a, b = ARC[i], ARC[i + 1]
            xn, yn = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
            break
        d -= L
    p = sp(f, xn, yn)
    te = sp(f, b[0], b[1]) - sp(f, a[0], a[1])
    tf = sp(f + 0.02, xn, yn) - sp(f - 0.02, xn, yn)
    n = te.cross(tf)
    if n.length < 1e-9:
        n = Vector(UP)
    n.normalize()
    if n.dot(p - head_pt(f, 0, (top + bot) / 2)) < 0:
        n = -n
    return p + n * out, n


def lip(f, sd):
    w, top, bot = stn(f)
    return head_pt(f, sd * 0.8 * w, bot)


def plate(ctx, p, n, along, w, L, th, mat, name, pts=None):
    n = Vector(n).normalized()
    v = Vector(along) - n * Vector(along).dot(n)
    v.normalize()
    u = v.cross(n).normalized()
    f = Frame(Vector(p) + n * th * 0.3, u, v, n, w, L)
    prof = pts or [(-w * 0.5, -L * 0.5), (-w * 0.6, L * 0.1), (-w * 0.25, L * 0.45), (0, L * 0.6),
                   (w * 0.25, L * 0.45), (w * 0.6, L * 0.1), (w * 0.5, -L * 0.5), (0, -L * 0.62)]
    return ctx.prism(tuple(f.center), prof, th, mat=mat, orient=f, smooth=1, name=name)


def out_pt(f, xn, yn, d=0.03):
    """Point on the skull profile (xn, yn) at fwd f, pushed d outward from the section axis (so that
    ctx.muscle(onto=) projects it back onto the outside of the skull)."""
    w, top, bot = stn(f)
    p = sp(f, xn, yn)
    return p + (p - head_pt(f, 0, (top + bot) / 2)).normalized() * d


def muscle_tree(obs):
    """BVH of the muscle parts: plates and scales ride over them (anatomy.md: relief in the skin)."""
    from mathutils.bvhtree import BVHTree
    verts, polys = [], []
    for ob in obs:
        o = len(verts)
        verts += [ob.matrix_world @ v.co for v in ob.data.vertices]
        polys += [[o + i for i in pl.vertices] for pl in ob.data.polygons]
    return BVHTree.FromPolygons(verts, polys)


def ride(tree, p, n):
    """Lift a surface point p (normal n) onto the top of a muscle under it, if there is one."""
    p, n = Vector(p), Vector(n).normalized()
    hit, hn, _, _ = tree.ray_cast(p + n * 0.15, -n, 0.3)
    if hit is None or (hit - p).dot(n) <= 0.002:
        return p, n
    if hn.dot(n) < 0:
        hn = -hn
    return hit, (n + hn).normalized()


def build(ctx):
    rng = ctx.rng
    back = -FW
    avoid = []                                     # (world point, radius) kept free of scales

    # ------------------------------------------------------------------ main skull mass
    fs = [STN[0][0] + (STN[-1][0] - STN[0][0]) * i / 15 for i in range(16)]
    path, sc = [], []
    for f in fs:
        w, top, bot = stn(f)
        path.append(tuple(head_pt(f, 0, (top + bot) / 2)))
        sc.append((w, (top - bot) / 2))
    skull = ctx.loft(path, PROF, sc, mat="primary", up=tuple(UP), cap=True, samples=2, name="skull_mass")

    # ------------------------------------------------------------------ temporalis (jaw adductor), a fan
    # broad thin origin on the skull roof's shoulder below the horn root (the supratemporal fossa),
    # fibres converging forward-down over the side wall onto the coronoid area under the jugal ridge,
    # just in front of the jaw hinge. Low relief; the temple plates and scales lie over it.
    temporalis = []
    for sd in ctx.sides():
        # control points hug the surface (1 cm out) and one sits on the roof/wall corner, so the
        # nearest-point projection never piles several stations onto that edge (which twists the
        # section and lifts one rim off the skull)
        # It crosses that corner square to it (same fwd), so the flat section lies along the edge.
        o = out_pt(0.10, sd * 0.86, 0.62, 0.01)           # shoulder of the roof, under the temple plates
        c = out_pt(0.10, sd * 1.0, 0.45, 0.01)            # roof / side-wall corner
        c2 = out_pt(0.105, sd * 1.0, 0.3, 0.01)           # top of the side wall
        v = out_pt(0.16, sd * 1.0, 0.1, 0.01)             # side wall, turning forward
        i = out_pt(0.22, sd * 1.0, -0.03, 0.01)           # coronoid area, under the jugal ridge
        temporalis.append(ctx.muscle(tuple(o), tuple(i), (0.22, 0.075), 0.045, shape="fan",
                                     via=[tuple(c), tuple(c2), tuple(v)], onto=[skull], tendon=0.15, sink=0.4,
                                     mat="primary", stations=24, name="temporalis"))
    MT = muscle_tree(temporalis)

    # palate (gum) between the tooth rows, lip gum ridges, dark throat
    pp = [tuple(head_pt(f, 0, stn(f)[2] - 0.012)) for f in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.12)]
    ctx.loft(pp, [(-1, -0.15), (1, -0.15), (1, 0.5), (-1, 0.5)], [(stn(f)[0] * 0.62, 0.02) for f in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.12)],
             mat="gum", up=tuple(UP), samples=2, name="palate")
    for sd in ctx.sides():
        lp = [tuple(lip(f, sd) + UP * -0.004) for f in (0.12, 0.3, 0.5, 0.7, 0.9, 1.05, 1.13)]
        ctx.loft(lp, [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)],
                 [(0.026, 0.024)] * 3 + [(0.02, 0.02)] * 3 + [(0.014, 0.014)], mat="gum", up=tuple(UP),
                 samples=2, name="lip_gum")
    ctx.sphere(tuple(head_pt(0.08, 0, -0.2)), 0.17, mat="dark", dir=tuple(UP), hemi=True, name="throat_dark")
    for i, f in enumerate((0.35, 0.5, 0.65, 0.8, 0.92)):
        w = stn(f)[0]
        ctx.box(tuple(head_pt(f, 0, stn(f)[2] - 0.02)), (w * 0.9, 0.016, 0.014), mat="dark", dir=tuple(UP),
                spin=0, name="palate_ridge")

    # ------------------------------------------------------------------ upper teeth
    TEETH = [(1.13, 0.09, 0.016, 0), (1.07, 0.12, 0.02, 0), (1.0, 0.21, 0.034, 0), (0.92, 0.075, 0.018, 0),
             (0.85, 0.09, 0.02, 0), (0.78, 0.07, 0.018, 1), (0.70, 0.1, 0.022, 0), (0.60, 0.16, 0.03, 0),
             (0.50, 0.08, 0.02, 0), (0.42, 0.09, 0.02, 1), (0.34, 0.065, 0.02, 0), (0.27, 0.085, 0.022, 0),
             (0.2, 0.06, 0.02, 0)]
    for sd in ctx.sides():
        for k, (f, L, r, chip) in enumerate(TEETH):
            if sd < 0 and f in (1.0,):
                chip = 1 if False else chip
            if sd < 0 and f == 0.85:
                chip = 1
            base = lip(f, sd) + UP * 0.012
            d = -UP + FW * (0.18 if f > 0.9 else 0.05) + SD * sd * 0.07
            if chip and L < 0.12:
                ctx.cyl(tuple(base + d.normalized() * L * 0.45), r, L * 0.9, mat="teeth", r2=r * 0.35, verts=6,
                        dir=tuple(-d.normalized()), name="tooth_broken")
            else:
                if chip:
                    L *= 0.75
                spike(ctx, tuple(base), tuple(d), L, r, mat="teeth", bend=0.22, back=tuple(back), segments=3,
                      name="fang" if L > 0.15 else "tooth")
    for sd in (-1, 1):
        base = head_pt(1.145, sd * 0.022, stn(1.145)[2] - 0.005)
        spike(ctx, tuple(base), tuple(-UP + FW * 0.2), 0.075, 0.014, mat="teeth", bend=0.2, back=tuple(back),
              segments=3, name="incisor")

    # ------------------------------------------------------------------ brow, eyes
    EYE = {1: Vector(EYE_L), -1: Vector(EYE_L) - SD * 0.42}
    BROW = [(0.16, 0.14, 0.31, 0.05, 0.045), (0.3, 0.2, 0.30, 0.06, 0.055), (0.44, 0.235, 0.285, 0.07, 0.062),
            (0.56, 0.235, 0.268, 0.068, 0.06), (0.7, 0.19, 0.225, 0.055, 0.05), (0.85, 0.13, 0.18, 0.04, 0.036),
            (0.96, 0.08, 0.145, 0.026, 0.024)]
    for sd in ctx.sides():
        bp = [tuple(head_pt(f, sd * s, u)) for f, s, u, _, _ in BROW]
        ctx.loft(bp, [(math.cos(k * math.pi / 4), 0.8 * math.sin(k * math.pi / 4)) for k in range(8)],
                 [(a, b) for _, _, _, a, b in BROW], mat="bone_dark", up=tuple(UP), samples=3, name="brow_ridge")
        for i in range(12):
            q = Vector(bp[min(i // 2, 6)]).lerp(Vector(bp[min(i // 2 + 1, 6)]), 0.5 * (i % 2))
            avoid.append((q, 0.075))
        # brow plates on top of the ridge and brow spikes
        for i, (f, s, u, a, b) in enumerate(BROW[1:6]):
            p = head_pt(f, sd * s, u + b * 0.7)
            plate(ctx, p, UP + SD * sd * 0.3, back, a * 2.4, b * 3.2, 0.018, "scale3" if i % 2 else "bone",
                  "brow_plate")
        for f, s, u, a, b in (BROW[2], BROW[4], BROW[5]):
            spike(ctx, tuple(head_pt(f, sd * s, u + b * 0.5)), tuple(UP * 0.8 + SD * sd * 0.5 + FW * 0.2), 0.09 if f < 0.6 else 0.06,
                  0.022, mat="bone", bend=0.4, back=tuple(back), segments=3, name="brow_spike")
        # eye
        e = EYE[sd]
        eye_n = Vector(UP * 0.55 + SD * sd * 0.75 + FW * 0.35).normalized()
        avoid.append((e, 0.1))
        ctx.sphere(tuple(e - eye_n * 0.012), 0.05, mat="dark", dir=tuple(eye_n), name="eye_socket")
        ctx.torus(tuple(e + eye_n * 0.032), 0.052, 0.013, mat="bone_dark", dir=tuple(eye_n), minor=6, name="eye_rim")
        ctx.sphere(tuple(e + eye_n * 0.024), 0.045, mat="glow", dir=tuple(eye_n), name="eye_ember")
        ctx.box(tuple(e + eye_n * 0.066), (0.011, 0.01, 0.075), mat="dark", dir=tuple(UP), name="eye_pupil")
        ctx.sphere(tuple(e + eye_n * 0.03 + UP * 0.045), 0.04, mat="bone", dir=tuple(eye_n), name="eye_lid_top").scale = (1.1, 0.7, 0.55)
        ctx.sphere(tuple(e + eye_n * 0.03 - UP * 0.05), 0.03, mat="scale2", dir=tuple(eye_n), name="eye_lid_low").scale = (1.2, 0.6, 0.5)

    # ------------------------------------------------------------------ horn-root bosses (horns zone builds the horns)
    for sd in ctx.sides():
        hr = Vector(HORN_ROOT_L) + (-SD * 0.34 if sd < 0 else Vector((0, 0, 0)))
        n = (UP * 0.85 + SD * sd * 0.35 + back * 0.2).normalized()
        avoid.append((hr, 0.17))
        ctx.sphere(tuple(hr - n * 0.025), 0.13, mat="bone_dark", dir=tuple(n), hemi=True, name="horn_boss")
        ctx.torus(tuple(hr - n * 0.005), 0.125, 0.025, mat="bone", dir=tuple(n), minor=6, name="horn_boss_ring")
        for k in range(3):
            a = math.radians(70 + 110 * k) + (0 if sd > 0 else math.pi)
            t1 = n.orthogonal().normalized()
            t2 = n.cross(t1)
            q = hr + (t1 * math.cos(a) + t2 * math.sin(a)) * 0.115
            ctx.sphere(tuple(q), 0.028, mat="bone", dir=tuple(n), hemi=True, name="boss_knob")

    # ------------------------------------------------------------------ cheek: jugal ridge, plates, spikes
    for sd in ctx.sides():
        tc = 0.16 if sd > 0 else 0.84
        fl = [0.14, 0.28, 0.42, 0.56, 0.7]
        rp = [tuple(arc_pt(f, tc, 0.012)[0]) for f in fl]
        ctx.loft(rp, [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)],
                 [(0.034, 0.03), (0.032, 0.028), (0.028, 0.024), (0.022, 0.02), (0.014, 0.014)], mat="bone_dark",
                 up=tuple(UP), samples=2, name="jugal_ridge")
        for f in fl:
            avoid.append((arc_pt(f, tc)[0], 0.06))
        ch = [(0.17, 0.30, 0.19, "scale3"), (0.2, 0.46, 0.17, "primary"), (0.34, 0.33, 0.16, "scale2"),
              (0.36, 0.5, 0.14, "scale3"), (0.5, 0.4, 0.125, "scale2"), (0.64, 0.33, 0.11, "primary")]
        for f, t, size, mat in ch:
            tt = t if sd > 0 else 1 - t
            p, n = ride(MT, *arc_pt(f, tt, 0.01))
            avoid.append((p, size * 0.55))
            plate(ctx, p, n, back, size * 0.85, size, 0.03, mat, "cheek_plate")
        for f, t, ln in ((0.1, 0.1, 0.13), (0.26, 0.08, 0.1)):
            tt = t if sd > 0 else 1 - t
            p, n = arc_pt(f, tt, 0.0)
            spike(ctx, tuple(p), tuple(n * 0.6 + SD * sd * 0.5), ln, 0.026, mat="bone", bend=0.5, back=tuple(back),
                  segments=3, name="cheek_spike")
            avoid.append((p, 0.05))

    # ------------------------------------------------------------------ snout: nostrils, nose pad, ridge nubs
    for sd in ctx.sides():
        f = 1.0
        w, top, bot = stn(f)
        base = head_pt(f, sd * w * 0.5, top - 0.012)
        n = (UP * 0.8 + SD * sd * 0.5 + FW * 0.2).normalized()
        avoid.append((base, 0.065))
        ctx.torus(tuple(base + n * 0.006), 0.03, 0.01, mat="bone_dark", dir=tuple(n), minor=6, name="nostril_rim")
        ctx.sphere(tuple(base), 0.026, mat="dark", dir=tuple(n), hemi=True, name="nostril")
        plate(ctx, base + FW * 0.04 + n * 0.012, n, back, 0.06, 0.07, 0.014, "scale2", "nostril_flare")
    ctx.sphere(tuple(head_pt(1.135, 0, 0.005)), 0.07, mat="scale2", dir=tuple(FW), name="nose_pad").scale = (1.0, 0.8, 0.7)
    ctx.sphere(tuple(head_pt(1.1, 0, 0.03)), 0.05, mat="bone_dark", dir=tuple(UP), hemi=True, name="nose_knob")
    for i in range(7):
        f = 0.5 + 0.09 * i
        p, n = arc_pt(f, 0.5, 0.0)
        spike(ctx, tuple(p), tuple(n), 0.075 - 0.007 * i, 0.026 - 0.002 * i, mat="bone_dark", bend=0.35, back=tuple(back),
              segments=3, name="snout_nub")
        avoid.append((p, 0.045))
    for sd in ctx.sides():
        for i in range(4):
            f = 0.6 + 0.1 * i
            p, n = arc_pt(f, 0.5 - sd * 0.12 if False else (0.38 if sd > 0 else 0.62), 0.0)
            spike(ctx, tuple(p), tuple(n), 0.05 - 0.005 * i, 0.016, mat="bone_dark", bend=0.35, back=tuple(back),
                  segments=3, name="snout_nub_side")
            avoid.append((p, 0.035))

    # ------------------------------------------------------------------ nuchal collar over the neck end
    ctx.torus(tuple(head_pt(-0.07, 0, -0.0)), 0.27, 0.03, mat="scale3", dir=tuple(FW), minor=6, name="nuchal_collar").scale = (1.0, 1.0, 1.0)
    for sd in ctx.sides():
        for k, (f, s, u) in enumerate(((-0.06, 0.24, 0.1), (-0.04, 0.16, 0.2), (0.0, 0.3, -0.05))):
            spike(ctx, tuple(head_pt(f, sd * s, u)), tuple(back * 0.7 + SD * sd * 0.5 + UP * 0.3), 0.1, 0.03, mat="bone_dark",
                  bend=0.3, back=tuple(back), segments=3, name="occiput_nub")
            avoid.append((head_pt(f, sd * s, u), 0.05))

    # ------------------------------------------------------------------ scars: a groove with red inside, missing scales
    scars = [(0.78, 0.36, 40), (0.46, 0.7, -25), (0.3, 0.2, 70)]
    for f, t, ang in scars:
        p, n = arc_pt(f, t, 0.0)
        avoid.append((p, 0.1))
        tg = (back * math.cos(math.radians(ang)) + n.cross(back).normalized() * math.sin(math.radians(ang)))
        v = (tg - n * tg.dot(n)).normalized()
        u = v.cross(n).normalized()
        fr = Frame(p + n * 0.004, u, v, n, 0.02, 0.2)
        ctx.box(tuple(fr.center), (0.026, 0.2, 0.014), mat="belly", orient=fr, name="scar_wound")
        for sg in (-1, 1):
            fr2 = Frame(p + n * 0.012 + u * sg * 0.022, u, v, n, 0.02, 0.2)
            ctx.box(tuple(fr2.center), (0.018, 0.21, 0.018), mat="bone_dark", orient=fr2, name="scar_lip")

    # ------------------------------------------------------------------ lip plates along the lip line
    for sd in ctx.sides():
        for i in range(12):
            f = 0.2 + 0.075 * i
            p, n = arc_pt(f, 0.045 if sd > 0 else 0.955, 0.0)
            sz = 0.1 - 0.05 * (f - 0.2) / 0.9
            plate(ctx, p, n, back, sz * 0.8, sz, 0.02, "bone_dark" if i % 3 == 0 else "scale3", "lip_plate")
            avoid.append((p, sz * 0.55))

    # ------------------------------------------------------------------ temple plates, nasal bridge plates, snout side plates
    for sd in ctx.sides():
        for k, (f, t, sz) in enumerate(((0.06, 0.3, 0.16), (0.1, 0.42, 0.15), (0.2, 0.36, 0.14), (0.0, 0.46, 0.15),
                                        (0.3, 0.44, 0.12))):
            tt = t if sd > 0 else 1 - t
            p, n = ride(MT, *arc_pt(f, tt, 0.012))
            avoid.append((p, sz * 0.5))
            plate(ctx, p, n, back, sz * 0.85, sz, 0.026, "scale2" if k % 2 else "primary", "temple_plate")
        for k, f in enumerate((0.74, 0.86, 0.97)):
            tt = 0.27 if sd > 0 else 0.73
            p, n = arc_pt(f, tt, 0.01)
            avoid.append((p, 0.06))
            plate(ctx, p, n, back, 0.07, 0.085, 0.018, "scale3", "snout_plate")
    for i in range(6):
        f = 0.52 + 0.1 * i
        p, n = arc_pt(f, 0.5 + (0.0 if i % 2 == 0 else 0.0), 0.004)
        plate(ctx, p + SD * 0.0, n, back, 0.09 - 0.008 * i, 0.11 - 0.009 * i, 0.018, "bone_dark" if i % 2 else "scale2", "nasal_plate")
        avoid.append((p, 0.065))

    # ------------------------------------------------------------------ scales over the rest
    DENS = 0.56
    f = -0.09
    nscale = 0
    covered = []
    while f < 1.13:
        size = 0.115 if f < 0.35 else 0.115 - (0.115 - 0.058) * min((f - 0.35) / 0.6, 1.0)
        w, top, bot = stn(f)
        h = (top - bot) / 2
        lens = [math.hypot(w * (b[0] - a[0]), h * (b[1] - a[1])) for a, b in zip(ARC, ARC[1:])]
        tot = sum(lens)
        nper = max(2, int(tot / (size * 0.9 * DENS)))
        row = int((f + 0.1) / 0.05)
        off = 0.5 if row % 2 else 0.0
        for j in range(nper):
            t = (j + 0.5 + off) / nper
            if t > 1.0:
                continue
            ff = f + rng.uniform(-0.006, 0.006)
            p, n = arc_pt(ff, min(t, 1.0), 0.0)
            if any((p - c).length < r for c, r in avoid):
                continue
            p, n = ride(MT, p, n)
            m = SCALE_MATS[rng.randrange(3)]
            scale(ctx, p, n, back, size * rng.uniform(0.9, 1.1), mat=m, lift=0.3, name="head_scale")
            covered.append((p, size * 0.45))
            nscale += 1
        f += size * 0.8 * DENS

    # ------------------------------------------------------------------ close the gaps over the temporalis
    # (scales riding a convex muscle spread apart; fill bare spots on it with a few more)
    covered += [(c, r * 0.8) for c, r in avoid]
    for sd in ctx.sides():
        for f in (0.0, 0.04, 0.08, 0.12, 0.16, 0.2, 0.24):
            for yn in (-0.05, 0.08, 0.21, 0.34, 0.45, 0.56, 0.67, 0.78):
                xn = 1.0 if yn <= 0.45 else 1.0 - 0.45 * (yn - 0.45) / 0.55
                p0 = sp(f, sd * xn, yn)
                w, top, bot = stn(f)
                n0 = (p0 - head_pt(f, 0, (top + bot) / 2)).normalized()
                p, n = ride(MT, p0, n0)
                if (p - p0).length < 0.01 or any((p - c).length < r for c, r in covered):
                    continue
                scale(ctx, p, n, back, 0.1 * rng.uniform(0.9, 1.1), mat=SCALE_MATS[rng.randrange(3)], lift=0.3,
                      name="head_scale")
                covered.append((p, 0.045))
