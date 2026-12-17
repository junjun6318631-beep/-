"""Zone: envelope - steampunk airship gasbag: canvas gores, brass ribs, girders, rope net, keel."""
import math
from mathutils import Vector
from hmlib import detail as D

CZ = 6.1          # axis height
L = 7.6           # half length of the bag
RMAX = 2.04


def R(y):
    t = max(-1.0, min(1.0, y / L))
    return RMAX * (1 - t * t) ** 0.42


def P(y, th, k=1.0):
    """point on the bag; th measured from the belly (0) round to the top (pi), side = +x."""
    r = R(y) * k
    return (r * math.sin(th), y, CZ - r * math.cos(th))


def build(ctx):
    # ---------------- 1. primary forms ----------------
    prof = []
    n = 40
    for i in range(n + 1):
        y = -L + 2 * L * i / n
        prof.append((max(R(y), 0.0), y))
    prof[0] = (0.0, -L)
    prof[-1] = (0.0, L)
    hull = ctx.lathe((0, 0, CZ), [(r, y) for r, y in prof], mat="canvas", verts=32,
                     smooth=0, dir=(0, 1, 0), name="gasbag")
    S = ctx.surface([hull])

    # nose cap (brass), spike and collar
    nose = ctx.lathe((0, -L + 0.15, CZ), [(0, 0.0), (0.55, 0.0), (0.62, 0.15), (0.5, 0.5),
                                          (0.28, 0.72), (0.12, 0.82), (0, 0.85)],
                     mat="brass", dir=(0, -1, 0), name="nose_cap")
    ctx.cyl((0, -L - 0.62, CZ), 0.07, 0.5, mat="iron", r2=0.02, dir=(0, -1, 0), name="nose_spike_base")
    ctx.cyl((0, -L - 0.85, CZ), 0.05, 0.7, mat="brass", r2=0.0, dir=(0, -1, 0), name="nose_spike")
    ctx.torus((0, -L - 0.1, CZ), 0.5, 0.05, mat="copper", dir=(0, 1, 0), name="nose_band")
    # tail cap
    ctx.lathe((0, L - 0.2, CZ), [(0, 0.0), (0.5, 0.0), (0.55, 0.12), (0.35, 0.4), (0.14, 0.6), (0, 0.65)],
              mat="brass", dir=(0, 1, 0), name="tail_cap")
    ctx.torus((0, L - 0.35, CZ), 0.5, 0.05, mat="copper", dir=(0, 1, 0), name="tail_band")

    # ---------------- 2. secondary forms ----------------
    # brass ribs (hoops)
    ring_ys = [-6.6, -5.6, -4.5, -3.4, -2.3, -1.15, 0.0, 1.15, 2.3, 3.4, 4.5, 5.6, 6.6]
    for y in ring_ys:
        r = R(y)
        ctx.torus((0, y, CZ), r * 1.008 + 0.012, 0.045, mat="brass", dir=(0, 1, 0), minor=6, verts=36,
                  name="rib")
    # every other rib gets a copper rim hoop beside it
    for y in ring_ys[1::2]:
        ctx.torus((0, y + 0.1, CZ), R(y + 0.1) * 1.006 + 0.01, 0.022, mat="copper", dir=(0, 1, 0),
                  minor=5, verts=36, name="rib_rim")

    ys = [-7.0 + 14.0 * i / 34 for i in range(35)]
    # canvas gores: alternate lighter strips between the 8 girders
    # meridian angles are measured round the circumference: use phi (0 = belly), both sides
    phis = [i * math.pi / 4 for i in range(8)]          # girders every 45 deg (full circle)

    def pt(y, phi, k=1.0):
        r = R(y) * k
        return (r * math.sin(phi), y, CZ - r * math.cos(phi))

    for g in range(8):
        phi = (g + 0.5) * math.pi / 4
        if g % 2 == 0:
            pts = [pt(y, phi, 1.0) for y in ys]
            ctx.lay_curve([hull], pts, 0.7, height=0.02, profile="flat",
                          mat="canvas2", taper=(0.1, 0.1), fade=0.05, name="gore")
    for g in range(8):
        phi = g * math.pi / 4
        w = 0.2 if g else 0.3
        pts = [pt(y, phi, 1.0) for y in ys]
        ctx.lay_curve([hull], pts, w, height=0.05, profile="round",
                      mat="brass" if g else "copper", taper=(0.3, 0.3), fade=0.05, name="girder")
    # stitch lines along the gore centres (odd gores)
    for g in range(8):
        phi = (g + 0.5) * math.pi / 4
        for dphi in (-0.13, 0.13):
            if g % 2:
                pts = [pt(y, phi + dphi, 1.0) for y in ys[2:-2:2]]
                ctx.lay_curve([hull], pts, 0.018, height=0.012, profile="round", mat="dark",
                              taper=(0.5, 0.5), name="stitch")
    # rope netting over the top (diamonds)
    for s in (1, -1):
        for j in range(5):
            pts = []
            for i in range(14):
                y = -5.2 + 10.4 * i / 13
                # diagonal: sweep across from one side to the other while advancing in y
                a0 = math.pi - 1.35 + j * 0.54
                ph = a0 + s * (i / 13 - 0.5) * 1.2
                pts.append(pt(y, ph, 1.0))
            ctx.lay_curve([hull], pts, 0.035, height=0.03, profile="round", mat="leather",
                          taper=(0.6, 0.6), name="net_rope")
    # keel walkway along the belly
    kys = [-5.6 + 11.2 * i / 20 for i in range(21)]
    kpts = [pt(y, 0.0, 1.0) for y in kys]
    ctx.lay_curve([hull], kpts, 0.62, height=0.12, profile="flat", mat="wood", taper=(0.7, 0.7),
                  fade=0.1, name="keel_deck")
    for sgn in (1, -1):
        ctx.lay_curve([hull], [(sgn * 0.33, y, Vector(pt(y, 0.0))[2] - 0.05) for y in kys], 0.06, height=0.08,
                      profile="round", mat="brass", taper=(0.6, 0.6), fade=0.1, name="keel_rail")
    for i, y in enumerate(kys[1:-1]):
        if i % 2 == 0:
            z = pt(y, 0.0)[2]
            ctx.lay_patch([hull], (0, y, z), 0.3, shape="square", scale=(1.0, 0.08), height=0.03,
                          profile="flat", mat="dark", name="keel_batten")

    # ---------------- 3. tertiary: kit rivets, emblems, lights, rigging ----------------
    # rivets along the keel edges
    for sgn in (1, -1):
        for y in kys[2:-2:2]:
            z = pt(y, 0.0)[2]
            ctx.kit.fastener((sgn * 0.3, y, z - 0.06), (0, 0, -1), size=0.022)
    # rivet belts on rope-free ribs: a few at belly sides
    for y in ring_ys[1:-1:3]:
        for phi in (0.5, 1.1, 1.7):
            for sgn in (1, -1):
                x, yy, z = pt(y, phi, 1.0)
                ctx.kit.fastener((sgn * x * 1.03, y, z), (sgn * math.sin(phi), 0, -math.cos(phi)), size=0.026)
    # canvas repair patches on the gores
    for y, phi in ((-3.0, 2.2), (2.6, 1.3), (4.6, 2.5), (-5.0, 1.5)):
        for sgn in (1, -1):
            x, yy, z = pt(y, phi)
            ctx.lay_patch([hull], (sgn * x, y, z), 0.45, shape="square", rot=8, height=0.02,
                          mat="canvas2", name="repair_patch")
    # gear emblems on both flanks
    for sgn in (1, -1):
        c = (sgn * (R(-1.0) + 0.02), -1.0, CZ + 0.15)
        f = ctx.frame(c, dir=(sgn, 0, 0), w=0.9, h=0.9)
        ctx.kit.emblem(f)
    # portholes / valves on the flanks and a gas valve on top
    for sgn in (1, -1):
        for y in (-3.4, 3.4):
            c = (sgn * (R(y) + 0.03), y, CZ - 0.5)
            ctx.kit.light(c, (sgn, 0, 0), r=0.12)
    ctx.kit.joint((0, 0.0, CZ + R(0.0) + 0.05), axis=(0, 0, 1), r=0.22)
    # rigging down to the gondola
    for sgn in (1, -1):
        for y in (-3.6, -1.2, 1.2, 3.6):
            a = pt(y, 1.0 * 1.0, 1.0)
            a = (sgn * a[0], a[1], a[2])
            b = (sgn * 0.55, y, 4.02)
            ctx.between(a, b, 0.018, mat="leather")
            ctx.kit.joint(a, axis=(0, 1, 0), r=0.06)
    # pennant at the nose
    px, py = 0.0, -6.7
    ztop = CZ + R(py) - 0.05
    ctx.cyl((px, py, ztop + 0.55), 0.035, 1.1, mat="iron", dir=(0, 0, 1), name="pennant_pole")
    ctx.kit.joint((px, py, ztop + 0.1), axis=(0, 1, 0), r=0.09)
    ctx.sphere((px, py, ztop + 1.12), 0.06, mat="brass", name="pole_finial")
    grid = []
    for i in range(9):
        t = i / 8
        row = []
        for j in range(3):
            v = j / 2
            row.append((px + 0.12 * math.sin(t * 7), py + 0.04 + t * 1.9,
                        ztop + 0.85 - 0.2 * t + (v - 0.5) * 0.7 * (1 - t) + 0.05 * math.sin(t * 6)))
        grid.append(row)
    ctx.sheet(grid, thickness=0.015, mat="accent", name="pennant")
    S.free()
