"""Zone: backpack - back unit, red V of swept-up wing blades with yellow edges, two exhaust nozzles."""
import math
from hmlib import detail as D

# wing outline on the +X side in (x, z); y is the thickness axis
WING = [(0.3, 4.0), (1.5, 4.45), (2.35, 5.0), (2.3, 6.55), (1.6, 5.95), (0.9, 5.4), (0.3, 4.85)]
WY = 1.1


def inset(poly, k):
    cx = sum(p[0] for p in poly) / len(poly)
    cz = sum(p[1] for p in poly) / len(poly)
    return [(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in poly]


def build(ctx):
    cx = sum(p[0] for p in WING) / len(WING)
    cz = sum(p[1] for p in WING) / len(WING)
    # ---------- 1. primary ----------
    unit = ctx.box((0, 0.85, 4.1), (1.0, 0.7, 0.9), mat="blue", name="back_unit")
    cap = ctx.box((0, 0.85, 4.62), (0.8, 0.56, 0.16), mat="yellow", taper=(0.85, 0.85), name="unit_cap")
    base = ctx.box((0, 0.85, 3.6), (0.84, 0.6, 0.14), mat="yellow", name="unit_base")
    ctx.kit.joint(ctx.anchor("back"), axis=(0, 1, 0), r=0.1)
    ctx.cyl((0, 0.62, 4.1), 0.3, 0.12, mat="chrome", dir=(0, 1, 0), name="mount_collar")
    wings = []
    for s in ctx.sides():
        pe = [(s * x, z) for x, z in WING]
        if s < 0:
            pe = pe[::-1]
        edge = ctx.prism((0, WY, 0), pe, 0.14, mat="yellow", rot=(90, 0, 0), name="wing_edge")
        pr = inset(pe, 0.86)
        blade = ctx.prism((0, WY, 0), pr, 0.2, mat="red", rot=(90, 0, 0), name="wing_blade")
        wings.append(blade)
    # ---------- 2. secondary ----------
    for s in ctx.sides():
        # root joint and struts to the unit
        ctx.sphere((0.62 * s, 1.0, 4.3), 0.17, mat="chrome", name="wing_ball")
        ctx.kit.joint((0.62 * s, 1.0, 4.3), axis=(0, 1, 0), r=0.12)
        ctx.between((0.5 * s, 0.9, 4.0), (0.85 * s, 1.1, 4.3), 0.08, mat="yellow", name="wing_strut")
        ctx.between((0.5 * s, 0.9, 4.4), (0.8 * s, 1.1, 4.55), 0.06, mat="chrome", name="wing_strut2")
        # tip fin and cap
        tip = [(s * 2.1, 6.25), (s * 2.3, 6.55), (s * 2.0, 6.0)]
        tip = tip if s > 0 else tip[::-1]
        ctx.prism((0, 1.22, 0), tip, 0.06, mat="yellow", rot=(90, 0, 0), name="tip_fin")
        ctx.sphere((2.12 * s, 1.2, 6.3), 0.07, mat="chrome", name="tip_ball")
        for FY, FN in ((1.21, 1), (0.99, -1)):
            # inner yellow stripes on the blade (speed lines)
            for k, (a, b) in enumerate([((0.7, 4.45), (2.0, 5.5)), ((1.0, 4.4), (2.15, 5.25)), ((1.7, 5.55), (2.18, 6.2))]):
                ctx.between((a[0] * s, FY, a[1]), (b[0] * s, FY, b[1]), 0.035 if k < 2 else 0.03,
                            mat="yellow", name="wing_stripe")
            # chrome spine on the blade face
            ctx.between((0.55 * s, FY, 4.55), (2.2 * s, FY, 6.3), 0.03, mat="chrome", name="wing_spine")
            # leading-edge bulbs along the lower edge
            for k in range(5):
                t = 0.12 + 0.18 * k
                x = 0.3 + (2.35 - 0.3) * t
                z = 3.95 + (5.3 - 3.95) * t ** 1.3 * 0.9
                ctx.kit.light((x * s, FY, z + 0.12), normal=(0, FN, 0), r=0.04)
            # panel seams on the blade
            ctx.between((1.0 * s, FY, 4.9), (1.9 * s, FY, 5.9), 0.012, mat="black", name="wing_seam")
            ctx.between((0.8 * s, FY, 4.75), (1.55 * s, FY, 4.95), 0.012, mat="black", name="wing_seam")
        # wing ribs along the back face
        for k in range(3):
            t = 0.25 + 0.25 * k
            x0, z0 = 0.5 + 1.5 * t, 4.3 + 1.2 * t
            ctx.box((x0 * s, 1.16, z0 + 0.2), (0.08, 0.06, 0.38), mat="chrome", rot=(0, -30 * s, 0), name="wing_rib")
        # exhaust nozzles
        np_ = (0.3 * s, 1.15, 3.78)
        d = (0, 1, -0.35)
        ctx.cyl((0.3 * s, 1.05, 3.8), 0.17, 0.2, mat="yellow", dir=d, name="nozzle_collar")
        ctx.lathe((0.3 * s, 1.2, 3.75), [(0.0, 0.0), (0.14, 0.0), (0.2, 0.2), (0.25, 0.42), (0.21, 0.42), (0.0, 0.3)],
                  mat="chrome", smooth=2, dir=d, name="nozzle_bell")
        ctx.cyl((0.3 * s, 1.58, 3.62), 0.17, 0.03, mat="glow", dir=d, name="nozzle_glow")
        ctx.tube((0.3 * s, 1.5, 3.65), 0.27, 0.22, 0.05, mat="red", dir=d, name="nozzle_ring")
        for k in range(4):
            a = math.pi / 2 * k + math.pi / 4
            ctx.box((0.3 * s + 0.16 * math.cos(a), 1.3, 3.72 + 0.16 * math.sin(a)), (0.04, 0.2, 0.04),
                    mat="chrome", name="nozzle_rib")
        # unit side lights
        ctx.kit.light((0.51 * s, 0.85, 4.2), normal=(s, 0, 0), r=0.04)
        ctx.kit.light((0.51 * s, 0.85, 3.95), normal=(s, 0, 0), r=0.04)
    # unit back face: dress + vent + emblem
    f = ctx.frame((0, 1.2, 4.1), dir=(0, 1, 0), w=0.96, h=0.86)
    ctx.kit.dress(f.sub(-0.5, 0.0, 0.5, 0.5), mat="red", fasteners=False)
    ctx.kit.vent(ctx.frame((0, 1.21, 3.85), dir=(0, 1, 0), w=0.6, h=0.2))
    ctx.kit.emblem(ctx.frame((0, 1.22, 4.3), dir=(0, 1, 0), w=0.3, h=0.3))
    ctx.kit.dress(ctx.frame((-0.505, 0.85, 4.1), dir=(-1, 0, 0), w=0.6, h=0.7), mat="yellow", fasteners=False)
    ctx.kit.dress(ctx.frame((0.505, 0.85, 4.1), dir=(1, 0, 0), w=0.6, h=0.7), mat="yellow", fasteners=False)
