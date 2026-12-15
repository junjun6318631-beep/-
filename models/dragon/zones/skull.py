"""Zone: skull - upper head of the dragon (snout -Y)."""
import math
from mathutils import Vector
from shared import scale, spike

# (y, centre z, half width, half height)
CTRL = [(-3.25, 3.05, 0.35, 0.39), (-3.40, 3.10, 0.42, 0.41), (-3.60, 3.13, 0.43, 0.40),
        (-3.80, 3.10, 0.37, 0.34), (-4.00, 3.05, 0.27, 0.25), (-4.20, 3.00, 0.21, 0.20),
        (-4.40, 2.96, 0.16, 0.15)]
FLAT = 0.7


def sec(y):
    y = min(max(y, CTRL[0][0] - 1e-6 if False else -4.4), -3.25)
    for a, b in zip(CTRL, CTRL[1:]):
        if y >= b[0] - 1e-9 and y <= a[0] + 1e-9 or (b[0] <= y <= a[0]):
            pass
    for a, b in zip(CTRL, CTRL[1:]):
        if b[0] <= y <= a[0]:
            f = (a[0] - y) / (a[0] - b[0])
            f = f * f * (3 - 2 * f)
            return tuple(a[i] + (b[i] - a[i]) * f for i in (1, 2, 3))
    return CTRL[-1][1:]


def P(y, a, out=0.0):
    cz, rx, rz = sec(y)
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    k = FLAT if s < 0 else 1.0
    p = Vector((rx * c, y, cz + rz * s * k))
    n = Vector((c / rx, 0, s / (rz * k))).normalized()
    return p + n * out, n


def build(ctx):
    rng = ctx.rng
    # ---------------------------------------------------------------- primary
    ys = [-3.25 - 0.05 * i for i in range(24)]
    path, sc = [], []
    for y in ys:
        cz, rx, rz = sec(y)
        path.append((0, y, cz)); sc.append((rx, rz))
    prof = [(math.cos(math.radians(a)), math.sin(math.radians(a)) * (FLAT if a > 180 else 1.0))
            for a in range(0, 360, 20)]
    ctx.loft(path, prof, sc, mat="primary", up=(0, 0, 1), cap=True, name="skull_main")
    ctx.sphere((0, -3.31, 3.06), 0.33, mat="primary", name="occiput")
    # nose pad
    ctx.sphere((0, -4.36, 2.97), 0.14, mat="scale3", name="nose_pad")
    # palate / mouth roof (dark, just above the open mouth)
    pp = [(0, y, sec(y)[0] - sec(y)[2] * 0.62) for y in (-3.5, -3.8, -4.1, -4.35)]
    ctx.loft(pp, [(math.cos(math.radians(a)), 0.18 * math.sin(math.radians(a))) for a in range(0, 360, 45)],
             [(sec(p[1])[1] * 0.72, 0.5) for p in pp], mat="tongue", samples=3, name="palate")

    for s in ctx.sides():
        a_up = 0 if s > 0 else 180   # angle helper: left side uses a, right side mirrored via x
        def Q(y, a, out=0.0):
            p, n = P(y, a if s > 0 else 180 - a, out)
            p = Vector((abs(p.x) * s, p.y, p.z)) if True else p
            n = Vector((n.x * (1 if s > 0 else 1) * 1, n.y, n.z))
            n = Vector((abs(n.x) * s, n.y, n.z))
            return p, n
        # ---- eye
        pe, ne = Q(-3.86, 52)
        ctx.sphere(tuple(pe - ne * 0.02), 0.09, mat="dark", name="eye_socket")
        ctx.sphere(tuple(pe + ne * 0.03), 0.075, mat="glow", name="eye")
        f = ctx.frame(tuple(pe + ne * 0.105), dir=tuple(ne), w=0.03, h=0.08)
        ctx.box(tuple(pe + ne * 0.103), (0.022, 0.12, 0.02), mat="dark", orient=f, name="pupil")
        ctx.torus(tuple(pe + ne * 0.03), 0.095, 0.017, mat="bone", dir=tuple(ne), minor=6, name="eyelid")
        # ---- heavy brow ridge
        bp = [Q(y, 62 - 8 * abs(y + 3.85) / 0.3 * 0 + (4 if y < -3.85 else 0), 0.035)[0]
              for y in (-3.62, -3.72, -3.85, -3.97, -4.08)]
        ctx.loft([tuple(p) for p in bp], [(math.cos(math.radians(a)), math.sin(math.radians(a)))
                 for a in range(0, 360, 45)], [(0.05, 0.045), (0.07, 0.06), (0.075, 0.065), (0.06, 0.05), (0.03, 0.03)],
                 mat="scale2", samples=3, up=(0, 0, 1), name="brow")
        for y, h in ((-3.7, 0.1), (-3.88, 0.12), (-4.04, 0.07)):
            p, n = Q(y, 70, 0.04)
            spike(ctx, tuple(p), tuple(n + Vector((0, -0.2, 0.3))), h, 0.03, mat="bone", bend=0.4, back=(0, 1, 0),
                  segments=3, name="brow_spike")
        # ---- horn root boss
        hr = Vector(ctx.anchor("horn_root_L")); hr.x *= s
        ctx.sphere(tuple(hr), 0.14, mat="bone", name="horn_boss")
        ctx.torus(tuple(hr + Vector((0.01 * s, 0.03, 0.03))), 0.13, 0.03, mat="scale3",
                  dir=(0.4 * s, -0.5, 0.8), minor=6, name="horn_socket")
        # ---- jaw hinge knuckle
        jh = Vector(ctx.anchor("jaw_hinge_L")); jh.x *= s
        ctx.sphere(tuple(jh), 0.07, mat="bone", name="jaw_hinge_knuckle")
        # ---- cheek plates and spikes
        for y, a, r in ((-3.55, -8, 0.1), (-3.72, -12, 0.085)):
            p, n = Q(y, a, 0.0)
            ctx.sphere(tuple(p), r, mat="scale3", hemi=True, dir=tuple(n), name="cheek_plate")
        p, n = Q(-3.5, -5, 0.05)
        spike(ctx, tuple(p), tuple(n * 0.5 + Vector((0, 0.7, -0.2))), 0.16, 0.05, mat="bone", bend=0.3, back=(0, 1, 0),
              name="cheek_spike")
        p, n = Q(-3.7, -15, 0.05)
        spike(ctx, tuple(p), tuple(n * 0.5 + Vector((0, 0.6, -0.3))), 0.1, 0.035, mat="bone", bend=0.3, back=(0, 1, 0),
              name="cheek_spike")
        # ---- nostril
        pn, nn = Q(-4.3, 40)
        ctx.sphere(tuple(pn), 0.055, mat="scale2", name="nostril_flare")
        ctx.sphere(tuple(pn + nn * 0.035 + Vector((0, -0.02, 0))), 0.032, mat="dark", name="nostril_hole")
        p, n = Q(-4.18, 70, 0.0)
        spike(ctx, tuple(p), tuple(n + Vector((0, -0.2, 0.3))), 0.11, 0.035, mat="bone", bend=0.35, back=(0, 1, 0),
              segments=3, name="nose_horn_side")
        # ---- lip band + teeth
        lp = [tuple(Q(y, -22, 0.012)[0]) for y in (-3.55, -3.8, -4.05, -4.3, -4.4)]
        ctx.loft(lp, [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 60)],
                 [(0.04, 0.03)] * 5, mat="secondary", samples=3, up=(0, 0, 1), name="lip")
        ys_t = [-3.68 - 0.09 * i for i in range(8)]
        for i, y in enumerate(ys_t):
            p, n = Q(y, -34, 0.0)
            L = 0.05 + 0.025 * math.sin(i * 1.3)
            if i == 3:
                L = 0.17
            spike(ctx, tuple(p + Vector((0, 0, 0.01))), (0.1 * s, 0, -1), L, 0.02 + (0.025 if i == 3 else 0),
                  mat="bone", bend=0.1, back=(0, -1, 0), segments=3, name="fang" if i == 3 else "tooth")
        # ---- scale patches on the cheek
        for y in (-3.45, -3.6, -3.75, -3.9):
            for a in (-35, -20, -5):
                p, n = Q(y + rng.uniform(-0.02, 0.02), a + rng.uniform(-3, 3))
                scale(ctx, tuple(p), tuple(n), (0, 1, 0), 0.12 - (y + 3.45) * -0.05, mat=("scale3", "scale2", "primary")[int(abs(y * 7)) % 3])

    # ---------------------------------------------------------------- midline nose horns
    for i, y in enumerate((-3.95, -4.05, -4.15, -4.25, -4.33)):
        p, n = P(y, 90)
        spike(ctx, tuple(p), (0, -0.25, 1), 0.09 - 0.008 * i, 0.03 - 0.002 * i, mat="bone", bend=0.4,
              back=(0, 1, 0), segments=3, name="nose_horn")
    # ---------------------------------------------------------------- scales over the top
    rows = 15
    y0, y1 = -3.38, -4.34
    mats = ["primary", "scale2", "scale3"]
    for i in range(rows):
        y = y0 + (y1 - y0) * (i + 0.5) / rows
        size = 0.19 - 0.1 * (i / rows)
        per = max(4, int(11 - 6 * i / rows))
        off = 0.5 if i % 2 else 0.0
        for j in range(per):
            fa = (j + 0.5 + off * 0.0) / per
            if i % 2 and j == per - 1:
                continue
            a = 10 + 160 * (fa + (0.5 / per if i % 2 else 0))
            p, n = P(y + rng.uniform(-0.01, 0.01), a + rng.uniform(-3, 3))
            scale(ctx, tuple(p), tuple(n), (0, 1, 0), size * rng.uniform(0.9, 1.1), mat=mats[(i + j) % 3])
    # occipital row behind the brow, wrapping the neck join
    for r_i, (y, size) in enumerate(((-3.30, 0.2), (-3.22, 0.21))):
        for j in range(11 - r_i):
            a = 5 + 170 * (j + 0.5 + 0.5 * r_i * 0) / (11 - r_i)
            p, n = P(y, a)
            scale(ctx, tuple(p), tuple(n), (0, 1, 0), size, mat=mats[(j + r_i) % 3])
