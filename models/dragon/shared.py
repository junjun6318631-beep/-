"""Shared dragon anatomy (written by the orchestrator; zone builders only import it).

Coordinates: metres, Z up, the dragon faces -Y, +X is its left (_L).

The body (head base -> neck -> torso -> tail) follows ONE spine curve, parameter t in [0, 1]
(arc length). Every zone that covers part of the body builds its segment with `body_segment`,
so segments meet without seams. Surface positions come from `body_point`.

    from shared import T, spine, body_point, body_segment, scale_band, dorsal_spikes, belly_plates, \
        horn, claw, spike
"""
import math
from mathutils import Vector

# ----------------------------------------------------------------------------- spine
# control points from the back of the skull to the tail tip
SPINE_CTRL = [
    (0.0, -3.30, 3.05),   # 0 back of skull (head zones own everything in front)
    (0.0, -2.95, 2.95),
    (0.0, -2.45, 2.62),
    (0.0, -1.85, 2.20),
    (0.0, -1.25, 1.88),   # shoulders / chest
    (0.0, -0.40, 1.80),
    (0.0, 0.50, 1.78),
    (0.0, 1.15, 1.70),    # hips
    (0.0, 1.85, 1.35),
    (0.25, 2.75, 0.85),
    (0.85, 3.65, 0.50),
    (1.55, 4.45, 0.34),
    (2.05, 5.05, 0.30),
    (2.30, 5.45, 0.30),   # tail tip (the spade is built by tail_tip on top of this)
]

# zone ranges along t (see model.json)
T = {
    "neck_upper": (0.0, 0.11),
    "neck_lower": (0.11, 0.215),
    "torso_front": (0.215, 0.37),
    "torso_rear": (0.37, 0.52),
    "tail_base": (0.52, 0.76),
    "tail_tip": (0.76, 1.0),
}

# body half-widths (x) and half-heights (z) along t: (t, rx, rz)
RADIUS = [
    (0.00, 0.33, 0.37),
    (0.10, 0.38, 0.42),
    (0.21, 0.58, 0.62),
    (0.28, 0.84, 0.82),
    (0.37, 0.92, 0.86),
    (0.46, 0.80, 0.76),
    (0.52, 0.62, 0.58),
    (0.64, 0.40, 0.37),
    (0.76, 0.24, 0.22),
    (0.90, 0.13, 0.12),
    (1.00, 0.05, 0.05),
]


def _catmull(p0, p1, p2, p3, s):
    s2, s3 = s * s, s * s * s
    return 0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s2 + (-p0 + 3 * p1 - 3 * p2 + p3) * s3)


def _dense(n_per=16):
    P = [Vector(p) for p in SPINE_CTRL]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        for k in range(n_per):
            out.append(_catmull(P[i - 1], P[i], P[i + 1], P[i + 2], k / n_per))
    out.append(P[-2])
    return out


_D = _dense()
_L = [0.0]
for _a, _b in zip(_D, _D[1:]):
    _L.append(_L[-1] + (_b - _a).length)
LENGTH = _L[-1]


def spine(t):
    """Point on the spine at t (0 = back of skull, 1 = tail tip)."""
    t = min(max(t, 0.0), 1.0)
    target = t * LENGTH
    lo, hi = 0, len(_L) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _L[mid] < target:
            lo = mid
        else:
            hi = mid
    seg = _L[hi] - _L[lo] or 1.0
    f = (target - _L[lo]) / seg
    return _D[lo].lerp(_D[hi], f)


def tangent(t):
    """Unit direction of the spine at t, pointing towards the tail."""
    a, b = spine(max(t - 0.004, 0)), spine(min(t + 0.004, 1))
    return (b - a).normalized()


def frame(t):
    """(tangent, side, up) at t: side points to the dragon's left (+X), up to its back."""
    tg = tangent(t)
    side = Vector((0, 0, 1)).cross(tg)
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    side.normalize()
    # tg points tailwards (+Y), so Z x tg is -X; flip to keep side = dragon's left (+X)
    if side.x < 0 or (abs(side.x) < 1e-6 and side.y > 0):
        side = -side
    up = tg.cross(side).normalized()
    if up.z < 0:
        up = -up
    return tg, side, up


def radius(t):
    """(rx, rz): half-width and half-height of the body at t."""
    t = min(max(t, 0.0), 1.0)
    for (t0, x0, z0), (t1, x1, z1) in zip(RADIUS, RADIUS[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            f = f * f * (3 - 2 * f)
            return x0 + (x1 - x0) * f, z0 + (z1 - z0) * f
    return RADIUS[-1][1], RADIUS[-1][2]


def _section(t, a):
    """Body cross-section offset at angle a (0 = left side, 90 = top, 180 = right, 270 = belly).
    The belly is a little flatter than the back."""
    rx, rz = radius(t)
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    z = rz * s * (0.82 if s < 0 else 1.0)
    return rx * c, z


def body_point(t, a, out=0.0):
    """(point, normal) on the body surface at spine t and angle a (degrees, see _section);
    `out` pushes the point outwards along the normal (m)."""
    tg, side, up = frame(t)
    x, z = _section(t, a)
    p = spine(t) + side * x + up * z
    # normal of the ellipse
    rx, rz = radius(t)
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    n = (side * (c / max(rx, 1e-4)) + up * (s / max(rz * (0.82 if s < 0 else 1.0), 1e-4))).normalized()
    return p + n * out, n


def body_segment(ctx, t0, t1, mat="primary", n=None, sides=20, name="body"):
    """The smooth body tube between t0 and t1 (one part). Neighbouring zones meet exactly."""
    n = n or max(6, int((t1 - t0) * 90))
    path, scales = [], []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        path.append(tuple(spine(t)))
        rx, rz = radius(t)
        scales.append((rx, rz))
    prof = []
    for j in range(sides):
        a = 360.0 * j / sides
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        prof.append((c, s * (0.82 if s < 0 else 1.0)))
    return ctx.loft(path, prof, scales, mat=mat, up=(0, 0, 1), cap=True, name=name)


# ----------------------------------------------------------------------------- surface pieces
def scale(ctx, p, n, along, size, mat="primary", lift=0.35, name="scale"):
    """One chunky overlapping scale: a rounded shield lying on the surface at p (normal n),
    its tip pointing `along` (usually tailwards). size = length (m). Hand-painted: thick, soft."""
    n = Vector(n).normalized()
    v = (Vector(along) - n * Vector(along).dot(n))
    if v.length < 1e-6:
        v = n.orthogonal()
    v.normalize()
    u = v.cross(n).normalized()
    from hmlib.ctx import Frame
    f = Frame(Vector(p) + n * (size * 0.06), u, v, n, size * 0.8, size)
    w, L = size * 0.42, size * 0.5
    prof = [(-w, -L * 0.6), (-w * 0.95, L * 0.1), (-w * 0.55, L * 0.7), (0, L), (w * 0.55, L * 0.7),
            (w * 0.95, L * 0.1), (w, -L * 0.6), (0, -L * 0.75)]
    return ctx.prism(tuple(f.center), prof, max(size * 0.14, 0.006), mat=mat, orient=_tilt(f, lift),
                     smooth=3, name=name)


def _tilt(f, lift):
    """Frame tipped so the scale's tip lifts off the surface by `lift` (fraction)."""
    from hmlib.ctx import Frame
    a = math.atan(lift * 0.5)
    v = (f.v * math.cos(a) + f.n * math.sin(a)).normalized()
    n = f.u.cross(v).normalized()
    if n.dot(f.n) < 0:
        n = -n
    return Frame(f.center, f.u, v, n, f.w, f.h)


def scale_band(ctx, t0, t1, a0, a1, rows, per_row, size, mat="primary", jitter=0.15, stagger=True,
               mats=None, out=0.0):
    """Rows of overlapping scales over the body between spine t0..t1 and angles a0..a1.
    rows along the spine, per_row around it. mats: optional list cycled for colour variation.
    Returns the parts."""
    parts = []
    rng = ctx.rng
    for i in range(rows):
        t = t0 + (t1 - t0) * (i + 0.5) / rows
        off = 0.5 if (stagger and i % 2) else 0.0
        tg = tangent(t)
        for j in range(per_row):
            fa = (j + off + 0.5) / per_row
            if fa > 1.0:
                continue
            a = a0 + (a1 - a0) * fa + rng.uniform(-jitter, jitter) * (a1 - a0) / per_row
            tt = t + rng.uniform(-jitter, jitter) * (t1 - t0) / rows
            p, n = body_point(tt, a, out)
            m = mats[(i + j) % len(mats)] if mats else mat
            s = size * rng.uniform(0.88, 1.1)
            parts.append(scale(ctx, p, n, tg, s, mat=m))
    return parts


def spike(ctx, base, direction, length, r, mat="bone", bend=0.25, back=None, segments=5, name="spike"):
    """A curved horn-like spike: tapered loft from base along direction, bending towards `back`."""
    d = Vector(direction).normalized()
    bk = Vector(back).normalized() if back is not None else d.orthogonal()
    path, sc = [], []
    for i in range(segments + 1):
        f = i / segments
        p = Vector(base) + d * (length * f) + bk * (length * bend * f * f)
        path.append(tuple(p))
        rr = r * (1 - f) ** 0.9 + r * 0.04
        sc.append((rr, rr))
    prof = [(math.cos(2 * math.pi * k / 8), math.sin(2 * math.pi * k / 8)) for k in range(8)]
    return ctx.loft(path, prof, sc, mat=mat, up=tuple(bk if abs(bk.dot(d)) < 0.95 else d.orthogonal()),
                    samples=2, name=name)


def horn(ctx, base, direction, length, r, mat="bone", curl=0.45, back=(0, 1, 0), rings=0, ring_mat=None,
         name="horn"):
    """A big curved horn (spike with more curl) plus optional growth rings (separate parts)."""
    parts = [spike(ctx, base, direction, length, r, mat=mat, bend=curl, back=back, segments=7, name=name)]
    d, bk = Vector(direction).normalized(), Vector(back).normalized()
    for k in range(rings):
        f = 0.12 + 0.5 * k / max(rings, 1)
        p = Vector(base) + d * (length * f) + bk * (length * curl * f * f)
        tdir = (d + bk * (2 * curl * f)).normalized()
        rr = r * (1 - f) ** 0.9 + r * 0.04
        parts.append(ctx.torus(tuple(p), rr * 1.02, rr * 0.16, mat=ring_mat or mat, dir=tuple(tdir), minor=6,
                               name=name + "_ring"))
    return parts


def claw(ctx, base, direction, length, r, mat="claw", down=(0, 0, -1), name="claw"):
    """A hooked claw/talon curling towards `down`."""
    return spike(ctx, base, direction, length, r, mat=mat, bend=0.55, back=down, segments=6, name=name)


def dorsal_spikes(ctx, t0, t1, n, h0, h1, mat="bone", plate_mat="secondary", name="dorsal"):
    """A row of back spikes along the top of the body (angle 90) from t0 to t1, heights h0 -> h1,
    each on a small base plate. Returns the parts."""
    parts = []
    for i in range(n):
        f = (i + 0.5) / n
        t = t0 + (t1 - t0) * f
        p, nn = body_point(t, 90)
        tg = tangent(t)
        h = h0 + (h1 - h0) * f
        parts.append(spike(ctx, tuple(p - nn * (h * 0.08)), tuple(nn), h, h * 0.28, mat=mat, bend=0.35,
                           back=tuple(tg), name=name))
        if plate_mat:
            parts.append(ctx.sphere(tuple(p), h * 0.22, mat=plate_mat, dir=tuple(nn), hemi=True, name=name + "_base"))
    return parts


def belly_plates(ctx, t0, t1, n, mat="secondary", width=1.0, a_mid=270, name="belly"):
    """Transverse belly plates (the cream ventral bands) from t0 to t1, overlapping tailwards.
    width: fraction of the body width they cover. Returns the parts."""
    parts = []
    for i in range(n):
        t = t0 + (t1 - t0) * (i + 0.5) / n
        rx, rz = radius(t)
        half = 55 * width
        path, sc = [], []
        for k in range(7):
            a = a_mid - half + 2 * half * k / 6
            p, nn = body_point(t, a, out=0.012)
            path.append(tuple(p))
            sc.append((1.0, 1.0))
        seg_len = LENGTH * (t1 - t0) / n
        prof = [(-seg_len * 0.62, -0.012), (seg_len * 0.62, -0.012), (seg_len * 0.55, 0.03), (-seg_len * 0.55, 0.03)]
        parts.append(ctx.loft(path, prof, sc, mat=mat, up=tuple(body_point(t, a_mid)[1]), samples=2,
                              name=name))
    return parts


# ----------------------------------------------------------------------------- wing (left; right is mirrored)
# bone line shared by wing_arm_L (bones, claws) and wing_membrane_L (skin between them)
WING_L = {
    "root": (0.40, -0.75, 2.38),
    "elbow": (1.50, -0.30, 3.30),
    "wrist": (2.60, -0.80, 3.95),
    # each finger: wrist -> knuckle -> tip (finger 1 is the leading edge, 4 the rearmost)
    "fingers": [
        [(2.60, -0.80, 3.95), (3.50, -0.75, 4.55), (4.35, -0.55, 4.95)],
        [(2.60, -0.80, 3.95), (3.85, -0.25, 4.35), (5.05, 0.30, 4.20)],
        [(2.60, -0.80, 3.95), (3.75, 0.35, 3.55), (4.80, 1.20, 3.00)],
        [(2.60, -0.80, 3.95), (3.20, 0.75, 2.85), (3.60, 1.60, 2.10)],
    ],
    # where the membrane's trailing edge meets the body (flank above the hind leg)
    "body": (0.45, 1.00, 2.15),
    # bone radii: arm bones taper, fingers are thin
    "r_humerus": 0.12, "r_forearm": 0.09, "r_finger": (0.055, 0.02),
}


def wing_bone_points(name, n=8):
    """Points along a wing bone: 'humerus', 'forearm' or 'finger1'..'finger4' (smooth curve)."""
    W = WING_L
    if name == "humerus":
        ctrl = [W["root"], W["elbow"]]
    elif name == "forearm":
        ctrl = [W["elbow"], W["wrist"]]
    else:
        ctrl = W["fingers"][int(name[-1]) - 1]
    P = [Vector(p) for p in ctrl]
    if len(P) == 2:
        return [tuple(P[0].lerp(P[1], i / n)) for i in range(n + 1)]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    per = max(2, n // (len(P) - 3))
    for i in range(1, len(P) - 2):
        for k in range(per):
            out.append(tuple(_catmull(P[i - 1], P[i], P[i + 1], P[i + 2], k / per)))
    out.append(tuple(P[-2]))
    return out
