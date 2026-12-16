"""Shared anatomy of the dark-fantasy dragon (written by the orchestrator; zone builders only
import it, never edit it).

Coordinates: metres, Z up, the dragon faces -Y, +X is its left (_L). Ground z = 0; the forefeet
grip a rock outcrop (zone `rocks`, top ~0.75 m).

PROPORTIONS are in head units H (snout tip to back of skull) = 1.25 m, see
hier-model/references/detailing.md "Creature proportions". Nose to tail ~10.8 H, neck 2.25 H,
torso 2.6 H, tail 4.9 H, wing arm 3.3 H, longest wing finger 3.6 H.

POSE: lunging. The head hangs low and forward below the shoulders (snout ~2.0 m up), jaws open
with ember light in the throat, the neck arched like a drawn bow; wings raised high and wide
behind; forefeet clutch the rock, hindfeet on the ground; the tail sweeps back and curls to the
dragon's left.

The body (skull base -> neck -> torso -> tail) follows ONE spine curve. Everything along it is
addressed by s = metres from the skull base (0 .. LENGTH). Zones own these s ranges (S_RANGE):
build your stretch of the body with `body_segment(ctx, s0, s1)` so neighbours meet exactly.

    from shared import *          # H, HEAD, head_pt, S_RANGE, spine, frame, radius, body_point,
                                  # body_segment, scale, scale_band, crest_height, crest_blade,
                                  # dorsal_crest, belly_plates, spike, horn, claw, limb, muscle,
                                  # FORE_L, HIND_L, WING_L, wing_bone_points, SCALE_MATS
"""
import math
from mathutils import Vector

H = 1.25                                      # head unit (m)

# ----------------------------------------------------------------------------- head frame
# skull base = where the neck enters the back-bottom of the skull. The head points forward and
# down 23 degrees. head_pt(fwd, side, up) is a point in the head's own frame (metres).
_HD = Vector((0.0, -1.0, -0.42)).normalized()
HEAD = {
    "skull_base": Vector((0.0, -4.55, 2.45)),
    "fwd": _HD,                                       # towards the snout
    "side": Vector((1.0, 0.0, 0.0)),                  # dragon's left
    "up": _HD.cross(Vector((1.0, 0.0, 0.0))).normalized(),
    "length": 1.15,                                   # skull base -> snout tip
    "half_width": 0.34,                               # at the jaw hinges (widest), > neck radius 0.27
    "half_height": 0.31,
    "mouth_open_deg": 34,                             # lower jaw rotated down about the hinge axis
}


def head_pt(fwd, side=0.0, up=0.0):
    """World point at (fwd, side, up) metres in the head frame from the skull base."""
    return HEAD["skull_base"] + HEAD["fwd"] * fwd + HEAD["side"] * side + HEAD["up"] * up


SNOUT_TIP = head_pt(1.15, 0.0, 0.02)
EYE_L = head_pt(0.50, 0.21, 0.17)                     # eye centre, under a heavy brow
JAW_HINGE_L = head_pt(0.12, 0.27, -0.16)              # under and behind the eye, inside the neck outline
HORN_ROOT_L = head_pt(0.22, 0.17, 0.27)


def jaw_dir():
    """Unit direction of the open lower jaw (from the hinges towards the chin)."""
    a = math.radians(HEAD["mouth_open_deg"])
    return (HEAD["fwd"] * math.cos(a) - HEAD["up"] * math.sin(a)).normalized()


CHIN = (JAW_HINGE_L - HEAD["side"] * 0.27) + jaw_dir() * 1.0

# ----------------------------------------------------------------------------- spine
SPINE_CTRL = [
    (0.00, -4.55, 2.45),   # skull base (s = 0)
    (0.00, -4.05, 2.95),
    (0.00, -3.40, 3.22),   # crest of the neck's arch
    (0.00, -2.75, 3.10),
    (0.00, -2.15, 2.75),   # neck base / chest
    (0.00, -1.45, 2.58),
    (0.00, -0.60, 2.48),
    (0.00, 0.30, 2.50),
    (0.00, 1.20, 2.45),    # hips
    (0.00, 1.85, 2.10),
    (0.15, 2.70, 1.50),
    (0.55, 3.45, 0.90),
    (1.20, 4.05, 0.45),
    (2.00, 4.40, 0.25),
    (2.75, 4.35, 0.17),
    (3.30, 3.95, 0.12),    # tail tip (curling forward on the dragon's left)
]


def _catmull(p0, p1, p2, p3, u):
    u2, u3 = u * u, u * u * u
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)


def _dense(n_per=24):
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
LENGTH = _L[-1]                                # ~12.3 m skull base -> tail tip

# stretches of the body each zone owns (metres from the skull base)
S_RANGE = {
    "neck_upper": (0.0, 1.4),
    "neck_lower": (1.4, 2.8),
    "chest": (2.8, 4.6),
    "torso_rear": (4.6, 6.6),
    "tail_base": (6.6, 8.6),
    "tail_mid": (8.6, 10.5),
    "tail_tip": (10.5, LENGTH),
}


def spine(s):
    """Point on the spine s metres from the skull base (clamped)."""
    s = min(max(s, 0.0), LENGTH)
    lo, hi = 0, len(_L) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _L[mid] < s:
            lo = mid
        else:
            hi = mid
    seg = _L[hi] - _L[lo] or 1.0
    return _D[lo].lerp(_D[hi], (s - _L[lo]) / seg)


def tangent(s):
    """Unit spine direction at s, pointing towards the tail."""
    a, b = spine(max(s - 0.03, 0)), spine(min(s + 0.03, LENGTH))
    return (b - a).normalized()


def frame(s):
    """(tangent, side, up) at s: side = dragon's left (+X), up = towards its back."""
    tg = tangent(s)
    side = tg.cross(Vector((0, 0, 1)))               # left of an animal facing -tg
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(tg).normalized()
    return tg, side, up


# half-width rx and half-height rz of the body along s (metres)
RADIUS = [
    (0.0, 0.27, 0.30),     # behind the skull: narrower than the head (half width 0.34)
    (1.0, 0.32, 0.36),
    (2.0, 0.45, 0.50),
    (2.8, 0.62, 0.66),     # neck base
    (3.4, 0.82, 0.78),
    (4.2, 0.90, 0.80),     # barrel chest (deepest)
    (5.2, 0.80, 0.72),     # waist
    (6.1, 0.74, 0.68),     # hips
    (6.9, 0.55, 0.50),     # tail root
    (8.0, 0.38, 0.34),
    (9.5, 0.24, 0.22),
    (11.0, 0.13, 0.12),
    (99.0, 0.04, 0.04),
]


def radius(s):
    """(rx, rz) of the body at s."""
    for (s0, x0, z0), (s1, x1, z1) in zip(RADIUS, RADIUS[1:]):
        if s <= s1:
            f = max(0.0, (s - s0) / (s1 - s0))
            f = f * f * (3 - 2 * f)
            r = x0 + (x1 - x0) * f, z0 + (z1 - z0) * f
            if s > LENGTH - 0.4:                      # round the very tip
                k = max(0.15, (LENGTH - s) / 0.4)
                r = (r[0] * k, r[1] * k)
            return r
    return RADIUS[-1][1], RADIUS[-1][2]


BELLY_FLAT = 0.85


def _body_base(s, a):
    """(point, normal) on the bare ellipse body (no muscles)."""
    tg, side, up = frame(s)
    rx, rz = radius(s)
    sn, cs = math.sin(math.radians(a)), math.cos(math.radians(a))
    kz = BELLY_FLAT if sn < 0 else 1.0
    p = spine(s) + side * (rx * cs) + up * (rz * sn * kz)
    n = (side * (cs / max(rx, 1e-4)) + up * (sn / max(rz * kz, 1e-4))).normalized()
    return p, n


def s_a_of(p):
    """(s, a) of the body surface point nearest world point p (its angle around the spine)."""
    p = Vector(p)
    best = min(range(0, int(LENGTH * 20) + 1), key=lambda i: (spine(i / 20) - p).length_squared) / 20
    lo, hi = max(0.0, best - 0.06), min(LENGTH, best + 0.06)
    for _ in range(30):                                   # (p - spine(s)) . tangent(s) = 0
        m = (lo + hi) / 2
        if (p - spine(m)).dot(tangent(m)) > 0:
            lo = m
        else:
            hi = m
    s = (lo + hi) / 2
    tg, side, up = frame(s)
    rx, rz = radius(s)
    d = p - spine(s)
    y = d.dot(up)
    a = math.degrees(math.atan2(y / (rz * (BELLY_FLAT if y < 0 else 1.0)), d.dot(side) / rx)) % 360
    return s, a


# ----------------------------------------------------------------------------- muscles
# Real muscle architecture (references/anatomy.md in the plugin): each muscle is a path on the
# body in (s, angle) with a shape, and the body surface (and every scale laid with body_point)
# rides over it. Left side listed; the right side mirrors (a -> 180 - a).
_FIELD = None


def muscle_field():
    global _FIELD
    if _FIELD is not None:
        return _FIELD
    from hmlib.anatomy import Muscle, MuscleField
    SH = s_a_of(FORE_L["shoulder"])
    WR = s_a_of(WING_L["root"])
    HP = s_a_of(HIND_L["hip"])
    WB = s_a_of(WING_L["body"])
    E = LENGTH - 0.6
    M = [
        # epaxials (longissimus + iliocostalis): the two long ridges either side of the crest,
        # head to tail tip, segmented by tendinous intersections like a crocodile's back
        Muscle("epaxial", [(0.05, 64), (1.4, 64), (2.8, 66), (4.2, 68), (5.6, 68), (6.8, 66),
                           (8.6, 64), (10.5, 62), (E, 60)],
               [0.20, 0.28, 0.40, 0.50, 0.50, 0.42, 0.30, 0.18, 0.08],
               [0.035, 0.045, 0.06, 0.07, 0.07, 0.06, 0.045, 0.03, 0.012], "strap", segments=0.38),
        # sternocleidomastoid: from the sternum obliquely across the side of the neck to behind
        # the skull; thick and narrow at the centre, broader and thinner at both ends
        Muscle("sternocleidomastoid", [(3.05, 282), (2.4, 302), (1.6, 330), (0.8, 358), (0.12, 26)],
               (0.30, 0.20), 0.075, "bicipital"),
        # cucullaris / trapezius: flat trapezium from the dorsal midline down to the scapula
        Muscle("trapezius", [(2.55, 86), (3.35, 42)], (1.3, 0.28), 0.035, "fan"),
        # wing elevator (upstroke muscles sit on the back, as in bats): crest -> wing root
        Muscle("wing_levator", [(3.85, 86), WR], (1.2, 0.30), 0.10, "fan"),
        # pectoralis (foreleg): from the keel of the sternum, converging on the shoulder
        Muscle("pectoralis", [(3.6, 272), (3.45, 300), SH], (1.1, 0.30), 0.11, "fan"),
        # pectoralis alaris (wing downstroke): lower chest side, over the shoulder, to the wing root
        Muscle("pectoralis_alaris", [(3.95, 300), (3.75, 345), WR], (0.9, 0.30), 0.09, "fan"),
        # latissimus dorsi: broad fan from the back, behind the shoulder, to the upper arm
        Muscle("latissimus", [(5.0, 86), (4.3, 30), SH], (1.3, 0.25), 0.045, "fan"),
        # external oblique: thin flat sheet in slanting slips over the ribs
        Muscle("external_oblique", [(4.3, 322), (6.0, 298)], 0.75, 0.022, "strap", segments=0.26),
        # gluteal mass (iliotibialis / gluteus): thick quadrilateral over the hip
        Muscle("gluteal", [(5.55, 60), HP], 0.75, 0.10, "quad"),
        # caudofemoralis: the big archosaur tail muscle, tail vertebrae -> femur (fourth trochanter)
        Muscle("caudofemoralis", [(8.5, 330), (7.3, 326), HP], 0.42, 0.13, "fusiform", tendon=0.12),
        # tail hypaxials: long segmented band low on the tail
        Muscle("tail_hypaxial", [(7.0, 300), (9.0, 300), (E, 302)], [0.40, 0.26, 0.08],
               [0.05, 0.035, 0.012], "strap", segments=0.34),
    ]
    # serratus: saw-tooth slips from the ribs up to the scapula's border
    for k in range(5):
        M.append(Muscle("serratus", [(3.25 + 0.24 * k, 335), (3.35 + 0.06 * k, 28)], 0.13, 0.03, "strap"))

    def metric(u, v):
        rx, rz = radius(u)
        return u, math.radians(v) * (rx + rz) / 2

    _FIELD = MuscleField(M, metric, v_period=360, mirror=lambda a: (180 - a) % 360,
                         is_right=lambda a: math.cos(math.radians(a)) < 0)
    return _FIELD


def body_point(s, a, out=0.0):
    """(point, normal) on the body surface at s, angle a in degrees (0 = left side, 90 = back,
    180 = right side, 270 = belly), muscles included; `out` lifts the point off the surface
    along the normal."""
    F = muscle_field()

    def q(s_, a_):
        p, n = _body_base(s_, a_)
        return p + n * F.lift(s_, a_ % 360), n

    p, n0 = q(s, a)
    ds, da = 0.025, 1.5
    p1, _ = q(min(s + ds, LENGTH), a)
    p2, _ = q(s, a + da)
    n = (p2 - p).cross(p1 - p)
    n = n.normalized() if n.length > 1e-9 else n0
    if n.dot(n0) < 0:
        n = -n
    return p + n * out, n


def body_segment(ctx, s0, s1, mat="primary", sides=24, step=0.12, name="body"):
    """The body tube from s0 to s1 with the muscle relief (one part). Neighbouring zones meet
    exactly."""
    sides, step = max(sides, 96), min(step, 0.06)
    n = max(6, int((s1 - s0) / step))
    path, profs = [], []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        o = spine(s)
        tg, side, up = frame(s)
        path.append(tuple(o))
        ring = []
        for j in range(sides):
            p, _ = body_point(s, 360.0 * j / sides)
            d = p - o
            ring.append((d.dot(side), d.dot(up)))
        profs.append(ring)
    return ctx.loft(path, profs, 1.0, mat=mat, up=(0, 0, 1), cap=True, name=name)


# ----------------------------------------------------------------------------- scales
SCALE_MATS = ["primary", "scale2", "scale3"]       # near-black, darker, worn grey-brown edges


def scale(ctx, p, n, along, size, mat="primary", lift=0.25, name="scale"):
    """One armoured scale: a thick, faceted, slightly domed plate lying on the surface at p
    (normal n), its point towards `along` (usually tailwards). size = length (m)."""
    from hmlib.ctx import Frame
    n = Vector(n).normalized()
    v = Vector(along) - n * Vector(along).dot(n)
    if v.length < 1e-6:
        v = n.orthogonal()
    v.normalize()
    u = v.cross(n).normalized()
    a = math.atan(lift * 0.5)
    v2 = (v * math.cos(a) + n * math.sin(a)).normalized()
    n2 = u.cross(v2).normalized()
    if n2.dot(n) < 0:
        n2 = -n2
    f = Frame(Vector(p) + n * (size * 0.05), u, v2, n2, size * 0.8, size)
    w, L = size * 0.44, size * 0.5
    prof = [(-w, -L * 0.55), (-w, L * 0.15), (-w * 0.5, L * 0.72), (0, L), (w * 0.5, L * 0.72),
            (w, L * 0.15), (w, -L * 0.55), (0, -L * 0.7)]
    return ctx.prism(tuple(f.center), prof, max(size * 0.16, 0.008), mat=mat, orient=f, smooth=1, name=name)


def scale_band(ctx, s0, s1, a0, a1, rows, per_row, size, mats=None, jitter=0.15, out=0.0, lift=0.25,
               name="scale"):
    """Staggered rows of scales over the body between s0..s1 and angles a0..a1 (degrees, see
    body_point). Size shrinks with the local body radius. Returns the parts."""
    mats = mats or SCALE_MATS
    parts = []
    rng = ctx.rng
    r_ref = max(radius((s0 + s1) / 2))
    for i in range(rows):
        s = s0 + (s1 - s0) * (i + 0.5) / rows
        off = 0.5 if i % 2 else 0.0
        tg = tangent(s)
        k = max(radius(s)) / max(r_ref, 1e-4)
        for j in range(per_row):
            fa = (j + off + 0.5) / per_row
            if fa > 1.0:
                continue
            a = a0 + (a1 - a0) * fa + rng.uniform(-jitter, jitter) * (a1 - a0) / per_row
            ss = s + rng.uniform(-jitter, jitter) * (s1 - s0) / rows
            p, nn = body_point(ss, a, out)
            m = mats[rng.randrange(len(mats))] if len(mats) > 1 else mats[0]
            parts.append(scale(ctx, p, nn, tg, size * k * rng.uniform(0.85, 1.12), mat=m, lift=lift, name=name))
    return parts


# ----------------------------------------------------------------------------- spikes, crest, horns, claws
def spike(ctx, base, direction, length, r, mat="bone", bend=0.25, back=None, segments=5, flat=1.0, name="spike"):
    """A tapered, curved spike from `base` along `direction`, bending towards `back`.
    flat < 1 squashes the section into a blade (flat = thickness / width)."""
    d = Vector(direction).normalized()
    bk = Vector(back).normalized() if back is not None else d.orthogonal()
    path, sc = [], []
    for i in range(segments + 1):
        f = i / segments
        p = Vector(base) + d * (length * f) + bk * (length * bend * f * f)
        path.append(tuple(p))
        rr = r * (1 - f) ** 0.85 + r * 0.03
        sc.append((rr * flat, rr))
    prof = [(math.cos(2 * math.pi * k / 8), math.sin(2 * math.pi * k / 8)) for k in range(8)]
    upv = bk if abs(bk.dot(d)) < 0.95 else d.orthogonal()
    return ctx.loft(path, prof, sc, mat=mat, up=tuple(upv), samples=2, name=name)


def crest_height(s):
    """Height of the dorsal crest blade at s (m): a crown behind the skull, tallest over the
    shoulders (0.55 m = 0.44 H), shrinking to 0.08 m at the tail tip."""
    pts = [(0.0, 0.22), (1.0, 0.34), (2.4, 0.45), (3.6, 0.55), (5.0, 0.46), (6.4, 0.36), (8.5, 0.24),
           (10.5, 0.14), (LENGTH, 0.07)]
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        if s <= b:
            f = (s - a) / (b - a)
            return ha + (hb - ha) * f
    return pts[-1][1]


def crest_blade(ctx, s, height=None, mat="bone", lean=0.45, name="crest"):
    """One dorsal crest blade on the spine's top line at s: flattened, swept back, with a dark
    socket plate at its root. Returns [blade, socket]."""
    h = height or crest_height(s)
    p, n = body_point(s, 90)
    tg = tangent(s)
    blade = spike(ctx, tuple(p - n * (h * 0.1)), tuple(n), h, h * 0.24, mat=mat, bend=lean, back=tuple(tg),
                  flat=0.35, segments=6, name=name)
    sock = ctx.sphere(tuple(p), h * 0.2, mat="scale2", dir=tuple(n), hemi=True, name=name + "_socket")
    return [blade, sock]


def dorsal_crest(ctx, s0, s1, spacing=None, mat="bone", side_rows=True, name="crest"):
    """The continuous crest along the back between s0 and s1: main blades every `spacing`
    (default 0.55 x local blade height) plus, if side_rows, a smaller blade each side at 70
    and 110 degrees between them. Returns the parts."""
    parts = []
    s = s0 + 0.05
    while s < s1 - 0.02:
        h = crest_height(s)
        parts += crest_blade(ctx, s, h * ctx.rng.uniform(0.9, 1.08), mat=mat, name=name)
        if side_rows and h > 0.12:
            for a in (68, 112):
                q, nn = body_point(s + h * 0.25, a)
                parts.append(spike(ctx, tuple(q - nn * 0.01), tuple(nn), h * 0.38, h * 0.1, mat=mat, bend=0.4,
                                   back=tuple(tangent(s)), flat=0.5, name=name + "_side"))
        s += (spacing or h * 0.55)
    return parts


def horn(ctx, base, direction, length, r, mat="bone", curl=0.4, back=(0, 1, 0.3), rings=0, name="horn"):
    """A big swept-back horn plus optional growth ridges (separate rings). Returns the parts."""
    parts = [spike(ctx, base, direction, length, r, mat=mat, bend=curl, back=back, segments=9, name=name)]
    d, bk = Vector(direction).normalized(), Vector(back).normalized()
    for k in range(rings):
        f = 0.08 + 0.55 * k / max(rings, 1)
        p = Vector(base) + d * (length * f) + bk * (length * curl * f * f)
        tdir = (d + bk * (2 * curl * f)).normalized()
        rr = r * (1 - f) ** 0.85 + r * 0.03
        parts.append(ctx.torus(tuple(p), rr * 1.0, rr * 0.13, mat="bone_dark", dir=tuple(tdir), minor=6,
                               name=name + "_ridge"))
    return parts


def claw(ctx, base, direction, length, r, mat="claw", down=(0, 0, -1), name="claw"):
    """A hooked black talon curling towards `down`."""
    return spike(ctx, base, direction, length, r, mat=mat, bend=0.6, back=down, segments=7, name=name)


def belly_plates(ctx, s0, s1, n, mat="belly", width=1.0, name="belly"):
    """Transverse armoured belly plates (dark crimson) from s0 to s1, overlapping tailwards.
    width: share of the underside they cover. Returns the parts."""
    parts = []
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n
        half = 55 * width
        path = [tuple(body_point(s, 270 - half + 2 * half * k / 8, out=0.012)[0]) for k in range(9)]
        seg = (s1 - s0) / n
        prof = [(-seg * 0.62, -0.012), (seg * 0.62, -0.012), (seg * 0.55, 0.035), (-seg * 0.55, 0.035)]
        parts.append(ctx.loft(path, prof, [(1.0, 1.0)] * len(path), mat=mat, up=tuple(body_point(s, 270)[1]),
                              samples=2, name=name))
    return parts


# ----------------------------------------------------------------------------- limbs (left side; right is mirrored)
FORE_L = {   # heavy forelimb reaching forward onto the rock
    "shoulder": Vector((0.62, -1.75, 2.25)), "elbow": Vector((0.98, -1.30, 1.28)),
    "wrist": Vector((1.05, -2.55, 0.98)), "palm": Vector((1.08, -2.85, 0.80)),
    "r": {"shoulder": 0.46, "elbow": 0.26, "wrist": 0.19, "palm": 0.2},
    "rock_top": 0.75,
}
HIND_L = {   # digitigrade hind leg on the ground
    "hip": Vector((0.62, 0.95, 2.18)), "knee": Vector((1.05, 0.12, 1.35)),
    "hock": Vector((1.05, 1.22, 0.62)), "ball": Vector((1.05, 0.78, 0.10)),
    "r": {"hip": 0.56, "knee": 0.3, "hock": 0.17, "ball": 0.17},
}


def limb(ctx, pts, radii, mat="primary", sides=16, name="limb"):
    """A smooth limb segment through points with radii (one tapered loft, round section)."""
    path = [tuple(p) for p in pts]
    prof = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    return ctx.loft(path, prof, [(r, r) for r in radii], mat=mat, up=(1, 0, 0), samples=4, name=name)


def muscle(ctx, a, b, r, mat="primary", flat=0.8, name="muscle"):
    """A small free muscle or tendon cord from a to b: a spindle (fusiform belly, tendon ends),
    not an ellipsoid. Big muscles belong in the body / limb skin (muscle_field, LimbSegment)."""
    from hmlib.anatomy import thickness_profile
    a, b = Vector(a), Vector(b)
    n = 12
    path = [tuple(a.lerp(b, i / (n - 1))) for i in range(n)]
    sc = []
    for i in range(n):
        k = max(0.12, thickness_profile("fusiform", i / (n - 1), 0.18)) ** 0.8
        sc.append((r * k, r * k * flat))
    d = (b - a).normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    prof = [(math.cos(2 * math.pi * j / 12), math.sin(2 * math.pi * j / 12)) for j in range(12)]
    return ctx.loft(path, prof, sc, mat=mat, up=tuple(up), name=name)


# ----------------------------------------------------------------------------- wing (left; right is mirrored)
WING_L = {
    "root": (0.55, -1.45, 3.05),
    "elbow": (1.80, -1.00, 4.50),
    "wrist": (3.00, -2.00, 6.00),
    # wrist -> knuckle -> tip, 1 = leading (highest) to 4 = rearmost
    "fingers": [
        [(3.00, -2.00, 6.00), (4.00, -1.90, 7.00), (4.95, -1.30, 7.55)],
        [(3.00, -2.00, 6.00), (4.70, -1.30, 6.70), (7.00, -0.10, 6.45)],
        [(3.00, -2.00, 6.00), (4.60, -0.60, 5.50), (6.50, 1.00, 4.30)],
        [(3.00, -2.00, 6.00), (3.90, -0.50, 4.60), (4.80, 1.20, 3.00)],
    ],
    "thumb": [(3.00, -2.00, 6.00), (3.15, -2.45, 6.05)],    # hooked thumb claw at the wrist
    "body": (0.58, 0.90, 2.90),                             # trailing edge meets the flank here
    "r_humerus": (0.17, 0.12), "r_forearm": (0.12, 0.08), "r_finger": (0.065, 0.02),
}


def wing_bone_points(name, n=8):
    """Points along a wing bone: 'humerus', 'forearm', 'finger1'..'finger4' (smooth curve)."""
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
