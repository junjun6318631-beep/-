"""Zone: wing_arm_L - left wing skeleton (bones, joints, claws, spurs, scales, tendons)."""
import math
from mathutils import Vector
from shared import WING_L, wing_bone_points, scale, spike, claw

PROF = [(math.cos(2 * math.pi * k / 10), math.sin(2 * math.pi * k / 10)) for k in range(10)]


def _bone(ctx, pts, r0, r1, mat, name, swell=0.0):
    n = len(pts) - 1
    sc = []
    for i in range(n + 1):
        f = i / n
        r = r0 + (r1 - r0) * f + swell * math.sin(math.pi * f)
        sc.append((r, r))
    return ctx.loft(pts, PROF, sc, mat=mat, up=(0, 0, 1), cap=True, samples=3, name=name)


def _at(pts, f):
    """point and tangent along a polyline at fraction f."""
    P = [Vector(p) for p in pts]
    n = len(P) - 1
    x = min(max(f, 0), 1) * n
    i = min(int(x), n - 1)
    a, b = P[i], P[i + 1]
    return a.lerp(b, x - i), (b - a).normalized()


def _ring_scales(ctx, pts, r0, r1, stations, per, size, mats, lo=0.1, hi=0.9, arc=(20, 200)):
    """Scales on the upper/outer side of a bone."""
    k = 0
    for i in range(stations):
        f = lo + (hi - lo) * i / max(stations - 1, 1)
        p, tg = _at(pts, f)
        r = r0 + (r1 - r0) * f
        side = tg.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = Vector((0, 1, 0))
        side.normalize()
        up = side.cross(tg).normalized()
        if up.z < 0:
            up = -up
        for j in range(per):
            a = math.radians(arc[0] + (arc[1] - arc[0]) * (j + 0.5 * (i % 2)) / per)
            nrm = up * math.sin(a) + side * math.cos(a)
            ctx.sphere  # no-op reference
            scale(ctx, tuple(p + nrm * r * 0.92), tuple(nrm), tuple(tg), size * (1 - 0.35 * f),
                  mat=mats[k % len(mats)], lift=0.45, name="wing_scale")
            k += 1


def build(ctx):
    W = WING_L
    root, elbow, wrist = Vector(W["root"]), Vector(W["elbow"]), Vector(W["wrist"])
    rh, rf = W["r_humerus"], W["r_forearm"]
    rf0, rf1 = W["r_finger"]

    hum = wing_bone_points("humerus", 8)
    fore = wing_bone_points("forearm", 8)

    # ---- 1. primary: arm bones
    # humerus starts inside the torso collar (slightly extended backwards into the body)
    hdir = (elbow - root).normalized()
    hum_ext = [tuple(root - hdir * 0.12)] + hum
    _bone(ctx, hum_ext, rh * 1.15, rh * 0.85, "primary", "humerus", swell=0.025)
    _bone(ctx, fore, rf * 1.2, rf * 0.8, "primary", "forearm", swell=0.02)
    # muscle bellies
    p, tg = _at(hum, 0.4)
    ctx.sphere(tuple(p + Vector((0, 0, 0.03))), rh * 1.45, mat="scale2", dir=tuple(tg), name="humerus_muscle")
    p, tg = _at(fore, 0.3)
    ctx.sphere(tuple(p), rf * 1.4, mat="scale2", dir=tuple(tg), name="forearm_muscle")

    # joints
    ctx.sphere(tuple(root), rh * 1.5, mat="scale3", name="shoulder_ball")
    ctx.sphere(tuple(elbow), rh * 1.35, mat="scale3", name="elbow_ball")
    ctx.sphere(tuple(wrist), rf * 1.6, mat="scale3", name="wrist_ball")
    for c, r in ((root, rh), (elbow, rh), (wrist, rf)):
        for k in range(5):
            a = 2 * math.pi * k / 5
            o = Vector((math.cos(a) * 0.3, 0.5 * math.sin(a), math.sin(a + 1) * 0.8)).normalized()
            ctx.sphere(tuple(c + o * r * 1.35), r * 0.38, mat="bone", name="joint_knob")
    ctx.torus(tuple(elbow), rh * 1.5, rh * 0.28, mat="bone", dir=tuple(hdir), minor=6, name="elbow_ring")
    ctx.torus(tuple(wrist), rf * 1.7, rf * 0.3, mat="bone", dir=tuple((wrist - elbow).normalized()), minor=6,
              name="wrist_ring")

    # ---- fingers
    fpts = []
    for i in range(4):
        pts = wing_bone_points("finger%d" % (i + 1), 8)
        fpts.append(pts)
        _bone(ctx, pts, rf0, rf1, "primary", "finger%d" % (i + 1), swell=0.006)
        # knuckle
        knuck = Vector(W["fingers"][i][1])
        ctx.sphere(tuple(knuck), rf0 * 1.35, mat="scale3", name="knuckle")
        tip = Vector(pts[-1])
        tdir = (tip - Vector(pts[-2])).normalized()
        ctx.sphere(tuple(tip), rf1 * 1.6, mat="bone", name="finger_tip")
        # hooked claw at the tip
        claw(ctx, tuple(tip), tuple(tdir), 0.24, 0.034, down=(0, 0, -1), name="finger_claw")
        # finger joint bands + scale rows
        for f in (0.2, 0.45, 0.7):
            p, tg = _at(pts, f)
            ctx.torus(tuple(p), (rf0 + (rf1 - rf0) * f) * 1.35, 0.012, mat="bone", dir=tuple(tg), minor=6,
                      name="finger_band")
        _ring_scales(ctx, pts, rf0, rf1, 4, 2, 0.11, ["scale2", "scale3"], lo=0.08, hi=0.75, arc=(40, 150))
        # spurs on the leading edge of finger 1, small ones on the rest
        if i == 0:
            for k in range(5):
                p, tg = _at(pts, 0.1 + 0.18 * k)
                spike(ctx, tuple(p), (0.1, -0.7, 0.9), 0.17 - 0.02 * k, 0.026, mat="bone", bend=0.4,
                      back=tuple(tg), name="spur")
        else:
            p, tg = _at(pts, 0.3)
            spike(ctx, tuple(p), (0, 0.2, 1), 0.09, 0.017, mat="bone", bend=0.4, back=tuple(tg), name="spur_small")

    # ---- thumb claw: big, at the wrist, pointing forward (-Y)
    ctx.sphere(tuple(wrist + Vector((0, -0.08, 0.0))), rf * 1.3, mat="bone", name="thumb_base")
    claw(ctx, tuple(wrist + Vector((0, -0.1, -0.02))), (0.12, -1.0, 0.1), 0.42, 0.065, down=(0, 0, -1),
         name="thumb_claw")
    ctx.torus(tuple(wrist + Vector((0, -0.13, -0.02))), rf * 1.1, 0.025, mat="secondary", dir=(0.12, -1, 0.1),
              minor=6, name="thumb_ring")

    # ---- scales on arm bones
    _ring_scales(ctx, hum, rh * 1.1, rh * 0.9, 11, 4, 0.3, ["primary", "scale2", "scale3"], lo=0.1, hi=0.92)
    _ring_scales(ctx, fore, rf * 1.1, rf * 0.85, 11, 4, 0.26, ["scale2", "primary", "scale3"], lo=0.08, hi=0.92)

    # spurs along forearm leading edge (front = -Y/up) and elbow
    for k in range(6):
        p, tg = _at(fore, 0.12 + 0.15 * k)
        spike(ctx, tuple(p + Vector((0, -rf * 0.6, rf * 0.5))), (0.1, -0.8, 0.8), 0.2 - 0.02 * k, 0.03,
              mat="bone", bend=0.4, back=tuple(tg), name="forearm_spur")
    spike(ctx, tuple(elbow + Vector((0, 0.05, 0.08))), (0, 0.5, 1), 0.3, 0.05, mat="bone", bend=0.4,
          back=(0.5, 0.3, 0), name="elbow_spike")
    p, tg = _at(hum, 0.5)
    for k in range(3):
        p, tg = _at(hum, 0.3 + 0.2 * k)
        spike(ctx, tuple(p + Vector((0, 0, rh * 0.8))), (0, -0.2, 1), 0.14, 0.03, mat="bone", bend=0.3,
              back=tuple(tg), name="humerus_spur")

    # ---- tendon cords along the forearm (thin lofts, bowed slightly) and fine ones from wrist to knuckles
    for off, mat in ((Vector((0, 0.07, -0.06)), "dark"), (Vector((0, 0.1, 0.0)), "secondary"),
                     (Vector((0, 0.04, 0.07)), "dark")):
        pts = [tuple(Vector(p) + off * (1 + 0.5 * math.sin(math.pi * i / 8))) for i, p in enumerate(fore)]
        _bone(ctx, pts, 0.016, 0.012, mat, "tendon")
    for i in range(4):
        pts = [tuple(Vector(p) + Vector((0, 0.03, -0.035))) for p in fpts[i][:9]]
        _bone(ctx, pts, 0.011, 0.008, "secondary", "finger_tendon")

    # ---- medium masses: bone armour plates on arm, finger root sleeves, knuckle hooks
    for pts, rr, n_, nm in ((hum, rh, 8, "humerus_plate"), (fore, rf, 8, "forearm_plate")):
        for k in range(n_):
            p, tg = _at(pts, 0.1 + 0.8 * k / (n_ - 1))
            sd = tg.cross(Vector((0, 0, 1))).normalized()
            up = sd.cross(tg).normalized()
            if up.z < 0:
                up = -up
            ctx.sphere(tuple(p + up * rr * 0.95), rr * 1.0, mat="bone", dir=tuple(up), hemi=True, name=nm)
    for i in range(4):
        pts = fpts[i]
        p, tg = _at(pts, 0.1)
        ctx.sphere(tuple(p), rf0 * 2.0, mat="scale2", dir=tuple(tg), name="finger_sleeve")
        kn = Vector(W["fingers"][i][1])
        claw(ctx, tuple(kn), (0, -0.4, 1.0), 0.2, 0.03, down=(0, 0, -1), name="knuckle_hook")
        ctx.sphere(tuple(kn), rf0 * 1.9, mat="scale3", name="knuckle_pad")
    # fill remaining budget with extra scales on finger 1-2 bases and arm underside
    k = 0
    for pts, mats in ((hum, ["scale3", "scale2"]), (fore, ["scale3", "primary"])):
        _ring_scales(ctx, pts, rh, rf, 6, 3, 0.1, mats, lo=0.15, hi=0.85, arc=(210, 330))
