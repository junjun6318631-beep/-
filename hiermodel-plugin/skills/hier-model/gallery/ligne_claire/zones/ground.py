"""Zone: ground - sandy mesa top, ligne claire: flat colour blocks, clear steps, no noise."""
import math
from hmlib import detail as D

TOP = 0.36          # height of the flat mesa top (tower / props rest on it)


def blob(rng, r, n=9, jit=0.12, sx=1.0, sy=1.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + rng.uniform(-jit, jit)
        pts.append((math.cos(a) * r * k * sx, math.sin(a) * r * k * sy))
    return pts


def dune(ctx, cx, cy, length, w, h, ang=0.0, ridge=True):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    n = 7
    path, sc = [], []
    for i in range(n):
        t = i / (n - 1) - 0.5
        path.append((cx + ca * t * length, cy + sa * t * length, TOP - 0.02))
        s = math.cos(t * math.pi) ** 0.7
        sc.append((max(s, 0.08), max(s, 0.08)))
    prof = [(-w, 0), (-0.82 * w, 0.45 * h), (-0.45 * w, 0.85 * h), (0, h),
            (0.45 * w, 0.85 * h), (0.82 * w, 0.45 * h), (w, 0)]
    d = ctx.loft(path, prof, scales=sc, mat="sand", up=(0, 0, 1), samples=3, smooth_profile=0, name="dune")
    return d


def rock(ctx, cx, cy, r, layers, mats, flat=0.9, seed=0):
    z = TOP - 0.02
    out = []
    for i, (th, mat) in enumerate(zip(layers, mats)):
        shrink = 1 - 0.09 * i
        prof = blob(ctx.rng, r * shrink, 9, 0.1, 1.0, flat)
        out.append(ctx.prism((cx, cy, z), prof, th, mat=mat, smooth=3, bevel=0.01, name="rock_layer"))
        z += th
    return out, z


def cactus(ctx, x, y, h, arms):
    ctx.lathe((x, y, TOP - 0.02), [(0, 0), (0.09, 0), (0.1, 0.05), (0.095, h * 0.8), (0.07, h * 0.95), (0, h)],
              mat="green", smooth=4, name="cactus")
    # rib lines
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        ctx.box((x + math.cos(a) * 0.097, y + math.sin(a) * 0.097, TOP + h * 0.45), (0.012, 0.012, h * 0.75),
                mat="dark", bevel=0, rot=(0, 0, math.degrees(a)), name="cactus_rib")
    for (side, zh, ln) in arms:
        zz = TOP + zh
        ax = x + side * (0.09 + ln)
        ctx.between((x + side * 0.05, y, zz), (ax, y, zz), 0.055, mat="green")
        ctx.sphere((ax, y, zz), 0.055, mat="green", verts=8)
        ctx.between((ax, y, zz), (ax, y, zz + 0.12 + 0.1 * ln), 0.05, mat="green")
        ctx.sphere((ax, y, zz + 0.12 + 0.1 * ln), 0.05, mat="green", verts=8)
    ctx.sphere((x, y, TOP + h + 0.01), 0.03, mat="red", verts=6, name="cactus_flower")


def build(ctx):
    rng = ctx.rng
    # ---- 1. primary: mesa body, clear strata skirt, flat top ------------------------------
    ctx.box((0, 0, 0.1), (6.1, 6.1, 0.2), mat="rock", bevel=0.02, name="mesa_base")
    ctx.box((0, 0, 0.2 + (TOP - 0.2) / 2 - 0.0), (6.02, 6.02, TOP - 0.2), mat="sand", bevel=0.015, name="mesa_top")
    # strata bands on the cliff faces (thin, slightly proud, evenly spaced lines)
    for s in (-1, 1):
        for z, t in ((0.065, 0.02), (0.135, 0.02)):
            ctx.box((0, s * 3.05, z), (6.1, 0.03, t), mat="dark", bevel=0, name="strata_line")
            ctx.box((s * 3.05, 0, z), (0.03, 6.1, t), mat="dark", bevel=0, name="strata_line")
    # chunky cliff-edge blocks breaking the straight skirt line
    for s in (-1, 1):
        for i in range(5):
            u = -2.4 + i * 1.2 + rng.uniform(-0.15, 0.15)
            ctx.box((u, s * 3.0, 0.2), (0.55 + 0.1 * (i % 2), 0.14, 0.07), mat="rock", bevel=0.015, name="edge_block")
            ctx.box((s * 3.0, u, 0.2), (0.14, 0.55 + 0.1 * (i % 2), 0.07), mat="rock", bevel=0.015, name="edge_block")

    # ---- dunes (back and sides, the front stays flat for the props) -----------------------
    dune(ctx, 0.2, 2.55, 3.4, 0.75, 0.42, 4)
    dune(ctx, 1.3, 1.0, 1.6, 0.4, 0.2, 60)
    dune(ctx, -1.6, 1.75, 1.4, 0.4, 0.22, -25)
    dune(ctx, -2.35, 1.0, 2.0, 0.55, 0.34, 80)
    dune(ctx, 2.5, 0.9, 1.8, 0.45, 0.22, 100)
    dune(ctx, -0.9, 2.95, 1.6, 0.35, 0.22, -5)
    # ---- flat-topped rocks with simple strata -----------------------------------------------
    rock(ctx, -2.25, 2.1, 0.6, [0.14, 0.08, 0.1, 0.06, 0.08, 0.05], ["rock", "sand", "rock", "sand", "rock", "sand"])
    rock(ctx, 2.35, 2.25, 0.4, [0.16, 0.1, 0.12], ["rock", "sand", "rock"])
    rock(ctx, -1.3, 2.7, 0.27, [0.12, 0.08, 0.08], ["rock", "sand", "rock"])
    rock(ctx, 2.55, 0.35, 0.26, [0.1, 0.07, 0.08], ["rock", "sand", "rock"])
    rock(ctx, 1.0, 2.75, 0.3, [0.14, 0.09, 0.1], ["rock", "sand", "rock"])
    rock(ctx, -2.75, 1.55, 0.3, [0.12, 0.1, 0.1], ["sand", "rock", "sand"])
    rock(ctx, 1.75, 0.25, 0.22, [0.1, 0.08], ["rock", "sand"])
    rock(ctx, -1.75, 0.45, 0.2, [0.08, 0.07], ["rock", "sand"])
    # a long butte against the back edge, and a row of terrace slabs stepping up to it
    rock(ctx, -0.25, 2.75, 0.45, [0.14, 0.08, 0.1, 0.08], ["rock", "sand", "rock", "sand"], flat=0.5)
    # cracks / gaps drawn as thin dark lines on the big rock
    for a in (20, 110, 200, 290):
        r = math.radians(a)
        ctx.box((-2.25 + math.cos(r) * 0.5, 2.1 + math.sin(r) * 0.5, TOP + 0.2), (0.012, 0.09, 0.3),
                mat="dark", bevel=0, rot=(0, 0, a - 90), name="crack")
    # pebbles
    for (px, py, pr) in ((-1.8, 1.4, 0.06), (1.7, 1.3, 0.05), (2.0, -0.2, 0.05), (-2.2, 0.1, 0.05)):
        ctx.prism((px, py, TOP - 0.01), blob(rng, pr, 7, 0.15), 0.04, mat="rock", smooth=2, bevel=0, name="pebble")

    # ---- stone path: curved from the front edge to the door at the tower's -Y side -----------
    pts = []
    for i in range(9):
        t = i / 8
        y = -2.9 + t * 1.65
        x = 0.35 * math.sin(t * math.pi * 1.2) * (1 - t * 0.6)
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        w = 0.36 + 0.04 * (i % 2)
        ctx.prism((x + (0.0 if i % 2 else 0.04), y, TOP - 0.01), blob(rng, w, 8, 0.08, 1.0, 0.4), 0.045,
                  mat="metal", smooth=3, bevel=0.006, name="path_stone")
        # small flat accent in the corner of each second stone
        if i % 3 == 5:
            ctx.prism((x + 0.1, y - 0.1, TOP + 0.03), blob(rng, 0.06, 6, 0.1), 0.012, mat="wall",
                      smooth=2, bevel=0, name="path_chip")
    # door step: two stacked slabs where the path meets the tower
    ctx.box((0.0, -1.38, TOP + 0.02), (0.95, 0.36, 0.05), mat="metal", bevel=0.012, name="door_step")
    ctx.box((0.0, -1.3, TOP + 0.06), (0.7, 0.24, 0.04), mat="wall", bevel=0.01, name="door_step")
    # border pebbles along the path
    for i in range(1, 9, 2):
        x, y = pts[i]
        for s in (-1, 1):
            ctx.prism((x + s * 0.42, y + 0.05, TOP - 0.01), blob(rng, 0.05, 6, 0.2), 0.05, mat="rock",
                      smooth=2, bevel=0, name="path_border")

    # ---- cacti -------------------------------------------------------------------------------
    cactus(ctx, -2.55, 0.35, 0.46, [(-1, 0.2, 0.15), (1, 0.28, 0.12)])
    cactus(ctx, 1.55, 1.95, 0.34, [(1, 0.15, 0.1)])
    # grass tufts
    for (gx, gy) in ((-2.6, 0.7), (1.35, 1.8), (-0.4, 2.2), (2.2, 1.7)):
        for k in range(2):
            ctx.leaf((gx + 0.03 * k, gy, TOP - 0.01), (gx + 0.06 * (k - 1), gy, TOP + 0.14 + 0.02 * k), 0.035,
                     mat="green", curl=0.1, droop=0.1, segments=4, name="tuft")

    # ---- low stone wall segment (back right) --------------------------------------------------
    x0, y0 = 0.55, 1.55
    n = 7
    bw = 0.34
    for course in range(3):
        for i in range(n):
            off = 0.0 if course == 0 else bw / 2
            ctx.box((x0 + i * (bw + 0.015) + off, y0, TOP + 0.075 + course * 0.15 - 0.01),
                    (bw if not (course == 1 and (i == 0)) else bw * 0.6, 0.2, 0.14),
                    mat="wall" if (i * 2 + course) % 5 else "metal", bevel=0.012, name="wall_block")
    # cap slab and end post
    ctx.box((x0 + (n - 1) * (bw + 0.015) / 2 + bw / 4, y0, TOP + 0.46), (n * (bw + 0.015) + 0.1, 0.26, 0.05),
            mat="rock", bevel=0.015, name="wall_cap")
    ctx.box((x0 + n * (bw + 0.015) + 0.05, y0, TOP + 0.25), (0.2, 0.26, 0.5), mat="wall", bevel=0.02, name="wall_post")
    ctx.box((x0 + n * (bw + 0.015) + 0.05, y0, TOP + 0.52), (0.24, 0.3, 0.04), mat="rock", bevel=0.01, name="wall_post_cap")

    # ---- wall return (corner of a ruined enclosure), same blocks, two courses ---------------
    wx = x0 + n * (bw + 0.015) + 0.05
    for course in range(2):
        for i in range(4):
            ctx.box((wx, y0 - 0.3 - i * (bw + 0.015) - (bw / 2 if course else 0), TOP + 0.065 + course * 0.15),
                    (0.2, bw, 0.14), mat="wall" if (i + course) % 3 else "metal", bevel=0.012, name="wall_return")
    ctx.box((wx, y0 - 0.3 - 1.5 * (bw + 0.015) - 0.07, TOP + 0.33), (0.26, 4 * (bw + 0.015) + 0.2, 0.05),
            mat="rock", bevel=0.015, name="wall_return_cap")

    # ---- fire ring on the left side + round barrel cactus + shrubs -----------------------------
    fx, fy = -2.1, -0.55
    for k in range(7):
        a = k * 2 * math.pi / 7
        ctx.prism((fx + math.cos(a) * 0.2, fy + math.sin(a) * 0.2, TOP - 0.01), blob(rng, 0.075, 7, 0.1), 0.09,
                  mat="metal" if k % 2 else "wall", smooth=2, bevel=0.01, name="fire_stone")
    ctx.cyl((fx, fy, TOP - 0.005), 0.15, 0.02, mat="dark", name="ash")
    ctx.lathe((1.1, 0.65, TOP - 0.02), [(0, 0), (0.16, 0.0), (0.2, 0.1), (0.17, 0.2), (0.08, 0.26), (0, 0.27)],
              mat="green", smooth=4, name="barrel_cactus")
    ctx.sphere((1.1, 0.65, TOP + 0.29), 0.03, mat="red", verts=6, name="barrel_flower")
    for (bx, by, br) in ((-0.9, 1.95, 0.2), (2.0, 1.05, 0.17), (-2.7, -0.4, 0.15), (0.45, 1.55, 0.14)):
        ctx.lathe((bx, by, TOP - 0.02), [(0, 0), (br, 0), (br * 1.05, br * 0.5), (br * 0.6, br * 1.0), (0, br * 1.1)],
                  mat="green", smooth=4, name="shrub")

    # stepping stones from the path to the fire ring
    for k in range(5):
        t = k / 4
        sx, sy = -0.55 - t * 1.0, -2.0 + t * 1.25
        ctx.prism((sx, sy, TOP - 0.01), blob(rng, 0.17, 8, 0.1), 0.04, mat="metal" if k % 2 else "wall",
                  smooth=3, bevel=0.006, name="step_stone")
    # a dead log with two stubs
    ctx.cyl((2.2, -0.85, TOP + 0.07), 0.07, 0.7, mat="rock", dir=(1, 0.25, 0), name="log")
    ctx.cyl((2.35, -0.82, TOP + 0.07), 0.04, 0.22, mat="rock", dir=(0, 0.3, 1), name="log_stub")
    ctx.cyl((2.0, -0.9, TOP + 0.07), 0.035, 0.18, mat="sand", dir=(1, 0.25, 0), name="log_end")
    for (bx, by, br) in ((-2.9, 0.9, 0.13), (2.75, -0.5, 0.15), (0.15, 2.0, 0.16)):
        ctx.lathe((bx, by, TOP - 0.02), [(0, 0), (br, 0), (br * 1.05, br * 0.5), (br * 0.6, br * 1.0), (0, br * 1.1)],
                  mat="green", smooth=4, name="shrub")
    for (gx, gy) in ((-1.0, 1.2), (2.7, 1.5), (0.9, -2.2)):
        for k in range(3):
            ctx.leaf((gx + 0.03 * k, gy, TOP - 0.01), (gx + 0.07 * (k - 1), gy, TOP + 0.15 + 0.02 * k), 0.035,
                     mat="green", curl=0.1, droop=0.1, segments=4, name="tuft")
