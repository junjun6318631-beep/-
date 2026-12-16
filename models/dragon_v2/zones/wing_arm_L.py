"""Zone: wing_arm_L - raised left wing skeleton: humerus, forearm, 4 fingers, thumb claw."""
import math
from mathutils import Vector
from shared import *

Z = Vector((0, 0, 1))
V = Vector


def lerp(a, b, t):
    return a + (b - a) * t


def poly_at(pts, f):
    """Point and unit tangent at fraction f along a polyline."""
    pts = [V(p) for p in pts]
    ls = [(b - a).length for a, b in zip(pts, pts[1:])]
    tot = sum(ls)
    x = min(max(f, 0.0), 1.0) * tot
    for i, l in enumerate(ls):
        if x <= l or i == len(ls) - 1:
            u = min(x / l, 1.0)
            return pts[i].lerp(pts[i + 1], u), (pts[i + 1] - pts[i]).normalized()
        x -= l


class Seg:
    """A straight bone segment A->B with a swelling radius profile and ring angles."""

    def __init__(self, A, B, r0, r1):
        self.A, self.B = V(A), V(B)
        self.d = (self.B - self.A).normalized()
        self.L = (self.B - self.A).length
        self.r0, self.r1 = r0, r1
        self.top = (Z - self.d * Z.dot(self.d)).normalized()       # leading edge direction (angle 0)
        self.side = self.d.cross(self.top).normalized()            # angle +90
        self.muscles = []                                          # (t0, t1, r)

    def rb(self, t):
        return lerp(self.r0, self.r1, t) * (1 + 0.14 * (t ** 6 + (1 - t) ** 6))

    def reff(self, t):
        r = self.rb(t)
        for t0, t1, rm in self.muscles:
            if t0 < t < t1:
                u = (t - t0) / (t1 - t0)
                r = max(r, rm * math.sqrt(max(1 - (2 * u - 1) ** 2, 0.0)))
        return r

    def pt(self, t):
        return self.A + self.d * (self.L * t)

    def dirn(self, ang):
        a = math.radians(ang)
        return self.top * math.cos(a) + self.side * math.sin(a)

    def add_muscle(self, ctx, t0, t1, r, mat="primary", name="muscle"):
        self.muscles.append((t0, t1, r))
        return muscle(ctx, self.pt(t0), self.pt(t1), r, mat=mat, flat=1.0, name=name)


def armour(ctx, sg, t0, t1, size0, size1, a0, a1, name):
    """Staggered bands of overlapping scales on a segment (angle 0 = leading edge)."""
    t = t0
    row = 0
    out = 0
    rng = ctx.rng
    while t < t1:
        size = lerp(size0, size1, (t - t0) / max(t1 - t0, 1e-6))
        r = sg.reff(t)
        arc = r * math.radians(abs(a1 - a0))
        n = max(3, int(arc / (size * 0.82)))
        off = 0.5 if row % 2 else 0.0
        for j in range(n):
            fa = (j + 0.5 + off * 0.9) / (n + 0.5 * off)
            if fa > 1:
                continue
            ang = a0 + (a1 - a0) * fa + rng.uniform(-4, 4)
            tt = min(max(t + rng.uniform(-0.01, 0.01), 0), 1)
            nrm = sg.dirn(ang)
            p = sg.pt(tt) + nrm * sg.reff(tt)
            mat = SCALE_MATS[rng.randrange(3)]
            scale(ctx, p, nrm, sg.d, size * rng.uniform(0.88, 1.1), mat=mat, name=name)
            out += 1
        t += size * 0.74 / sg.L
        row += 1
    return out


def build(ctx):
    W = WING_L
    root, elbow, wrist = V(W["root"]), V(W["elbow"]), V(W["wrist"])

    # ------------------------------------------------------------------ humerus + forearm bones
    hp = wing_bone_points("humerus", 8)
    fp = wing_bone_points("forearm", 8)
    rh0, rh1 = W["r_humerus"]
    rf0, rf1 = W["r_forearm"]
    hum = Seg(hp[0], hp[-1], rh0, rh1)
    fore = Seg(fp[0], fp[-1], rf0, rf1)
    limb(ctx, hp, [hum.rb(i / 8) for i in range(9)], mat="primary", sides=14, name="humerus")
    limb(ctx, fp, [fore.rb(i / 8) for i in range(9)], mat="primary", sides=14, name="forearm")

    # ------------------------------------------------------------------ muscle masses
    hum.add_muscle(ctx, 0.02, 0.56, 0.30, name="flight_muscle")
    hum.add_muscle(ctx, 0.30, 0.82, 0.22, mat="scale2", name="humerus_belly")
    hum.add_muscle(ctx, 0.62, 0.97, 0.19, name="elbow_muscle")
    fore.add_muscle(ctx, 0.03, 0.50, 0.185, name="forearm_muscle")
    fore.add_muscle(ctx, 0.40, 0.88, 0.15, mat="scale2", name="forearm_belly")
    # sinews on the underside (membrane side): thin dark cords
    for seg, specs in ((hum, [(150, 0.07, 0.93), (210, 0.07, 0.93)]), (fore, [(165, 0.08, 0.92), (195, 0.08, 0.92)])):
        for ang, ta, tb in specs:
            pts = [tuple(seg.pt(t) + seg.dirn(ang) * (seg.reff(t) * 0.97)) for t in (ta, (ta + tb) / 2, tb)]
            limb(ctx, pts, [0.022, 0.03, 0.02], mat="dark", sides=6, name="sinew")

    # ------------------------------------------------------------------ joints
    ctx.sphere(tuple(root), 0.21, mat="primary", name="shoulder_ball")
    ctx.torus(tuple(hum.pt(0.10)), 0.34, 0.035, mat="bone_dark", dir=tuple(hum.d), minor=6, name="shoulder_ring")
    ctx.sphere(tuple(elbow), 0.22, mat="primary", name="elbow_joint")
    ctx.sphere(tuple(elbow + hum.top * 0.12), 0.13, mat="scale3", name="elbow_knob")
    ctx.torus(tuple(hum.pt(0.93)), 0.22, 0.03, mat="bone_dark", dir=tuple(hum.d), minor=6, name="elbow_ring")
    ctx.torus(tuple(fore.pt(0.07)), 0.19, 0.03, mat="bone_dark", dir=tuple(fore.d), minor=6, name="elbow_ring2")
    ctx.sphere(tuple(wrist), 0.17, mat="primary", name="wrist_joint")
    ctx.sphere(tuple(wrist + fore.top * 0.1), 0.1, mat="scale3", name="wrist_knob")
    ctx.torus(tuple(fore.pt(0.93)), 0.15, 0.028, mat="bone_dark", dir=tuple(fore.d), minor=6, name="wrist_ring")
    # elbow spur and wrist spikes
    spike(ctx, tuple(elbow + hum.side * 0.12 + hum.top * 0.1), tuple(hum.side * 0.5 + hum.top * 0.6 + Z * 0.2),
          0.34, 0.075, mat="bone", bend=0.5, back=tuple(Vector((0, 1, 0))), name="elbow_spur")
    spike(ctx, tuple(elbow + hum.top * 0.2), tuple(hum.top), 0.2, 0.05, mat="bone", bend=0.4,
          back=tuple(Vector((0, 1, 0))), name="elbow_spur2")
    for k, (da, dl) in enumerate([(-35, 0.16), (0, 0.2), (35, 0.14)]):
        dd = fore.dirn(da)
        spike(ctx, tuple(wrist + dd * 0.12), tuple(dd + fore.d * 0.5), dl, 0.04, mat="bone", bend=0.4,
              back=tuple(fore.d), name="wrist_spike")

    # ------------------------------------------------------------------ armour scale bands
    armour(ctx, hum, 0.06, 0.97, 0.19, 0.125, -150, 150, "hum_scale")
    armour(ctx, fore, 0.06, 0.95, 0.15, 0.115, -140, 140, "fore_scale")
    # ridge of small spikes along the leading edge of the forearm
    nsp = 13
    for i in range(nsp):
        t = 0.08 + 0.84 * i / (nsp - 1)
        nrm = fore.dirn(0)
        h = lerp(0.17, 0.09, t)
        spike(ctx, tuple(fore.pt(t) + nrm * (fore.reff(t) * 0.95)), tuple(nrm + fore.d * 0.35), h, 0.032,
              mat="bone", bend=0.35, back=tuple(fore.d), name="edge_spike")
    # a few on the humerus top too
    for i in range(5):
        t = 0.45 + 0.1 * i
        nrm = hum.dirn(0)
        spike(ctx, tuple(hum.pt(t) + nrm * (hum.reff(t) * 0.95)), tuple(nrm + hum.d * 0.3), 0.15, 0.04,
              mat="bone", bend=0.35, back=tuple(hum.d), name="hum_spike")

    # ------------------------------------------------------------------ fingers
    fing = []
    for fi in range(1, 5):
        pts = wing_bone_points("finger%d" % fi, 8)                  # 9 points, knuckle at index 4
        fing.append(pts)
        r0, r1 = W["r_finger"]
        k = 4
        rk = 0.045

        def rad(i):
            return lerp(r0, rk, i / k) if i <= k else lerp(rk, r1, (i - k) / (len(pts) - 1 - k))

        limb(ctx, pts[: k + 1], [rad(i) for i in range(k + 1)], mat="scale2", sides=10, name="finger%d_prox" % fi)
        limb(ctx, pts[k: k + 3], [rad(i) for i in range(k, k + 3)], mat="scale2", sides=10, name="finger%d_mid" % fi)
        limb(ctx, pts[k + 2:], [rad(i) * 0.95 for i in range(k + 2, len(pts))], mat="bone", sides=8,
             name="finger%d_tip" % fi)
        tend, ttan = poly_at(pts, 1.0)
        spike(ctx, tuple(V(pts[-1]) - ttan * 0.01), tuple(ttan), 0.2, 0.02, mat="bone", bend=0.15,
              back=(0, 0, -1), name="finger%d_point" % fi)
        # knuckle and phalanx joints
        ctx.sphere(tuple(pts[k]), 0.082, mat="scale3", name="knuckle%d" % fi)
        for t, rr in ((0.2, 0.074), (0.4, 0.07), (0.6, 0.065), (0.8, 0.058)):
            p, tg = poly_at(pts, t * 0.5)
            ctx.torus(tuple(p), rad(int(t * 4)) * 1.35, 0.016, mat="bone_dark", dir=tuple(tg), minor=6,
                      name="finger%d_ring" % fi)
        for t in (0.6, 0.72, 0.84):
            p, tg = poly_at(pts, t)
            ctx.torus(tuple(p), 0.04 * (1.05 - t) + 0.025, 0.012, mat="bone_dark", dir=tuple(tg), minor=6,
                      name="finger%d_ring" % fi)
        # joint bulges between ring pairs
        for t in (0.15, 0.33, 0.7):
            p, tg = poly_at(pts, t)
            ctx.sphere(tuple(p), 0.052 * (1.15 - t), mat="scale3", name="finger%d_node" % fi)

    # finger 1 (leading edge): small spikes along its top
    f1 = fing[0]
    for i in range(11):
        t = 0.1 + 0.8 * i / 10
        p, tg = poly_at(f1, t)
        up = (Z - tg * Z.dot(tg)).normalized()
        rr = lerp(0.065, 0.025, t)
        spike(ctx, tuple(p + up * rr * 0.8), tuple(up + tg * 0.4), lerp(0.12, 0.06, t), 0.022, mat="bone",
              bend=0.35, back=tuple(tg), name="f1_spike")
    # small claws at the knuckles (fingers 2-4) and spurs
    for fi in (1, 2, 3):
        p = V(fing[fi][4])
        tg = (V(fing[fi][5]) - V(fing[fi][3])).normalized()
        dd = (-Z * 0.6 + tg.cross(Z).normalized() * 0.5).normalized()
        claw(ctx, tuple(p + dd * 0.06), tuple(dd + tg * 0.3), 0.11, 0.028, name="knuckle_claw")

    # ------------------------------------------------------------------ old breaks (healed bone knots)
    for fi, t in ((2, 0.62), (1, 0.34)):
        p, tg = poly_at(fing[fi], t)
        n1 = (Z - tg * Z.dot(tg)).normalized()
        ctx.sphere(tuple(p + n1 * 0.01), 0.075, mat="bone_dark", name="bone_knot")
        ctx.sphere(tuple(p + tg * 0.07 - n1 * 0.02), 0.058, mat="bone", name="bone_knot2")
        ctx.torus(tuple(p - tg * 0.06), 0.065, 0.02, mat="bone", dir=tuple(tg), minor=6, name="callus")
        spike(ctx, tuple(p + n1 * 0.06), tuple(n1 + tg * 0.2), 0.09, 0.025, mat="bone", bend=0.3,
              back=tuple(tg), name="callus_spur")

    # ------------------------------------------------------------------ thumb and wrist claws
    th0, th1 = V(W["thumb"][0]), V(W["thumb"][1])
    td = (th1 - th0).normalized()
    limb(ctx, [tuple(th0), tuple(th0.lerp(th1, 0.5)), tuple(th1)], [0.075, 0.07, 0.06], mat="scale2", sides=10,
         name="thumb")
    ctx.sphere(tuple(th1), 0.08, mat="scale3", name="thumb_knuckle")
    claw(ctx, tuple(th1), tuple(V((0.35, -0.75, 0.25))), 0.3, 0.065, name="thumb_claw")
    for s_, dd in ((1, V((0.55, -0.7, 0.2))), (2, V((-0.4, -0.8, 0.1)))):
        base = wrist + V((0.0, -0.1, -0.1))
        claw(ctx, tuple(base + dd.normalized() * 0.12), tuple(dd.normalized()), 0.12, 0.032, name="wrist_claw")
