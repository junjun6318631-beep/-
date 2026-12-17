"""Zone: body - streamlined teardrop boiler shroud, valanced skirt, stack, sand domes."""
import math
from hmlib import detail as D

CZ = 3.0  # shroud path height
# (y, scale x, scale z)
STATIONS = [(-5.0, 0.76, 0.86), (-4.5, 0.84, 0.9), (-3.9, 0.93, 0.95), (-3.0, 0.99, 1.0),
            (-1.5, 1.0, 1.0), (0.5, 1.0, 1.0), (2.0, 0.98, 1.0), (3.2, 0.95, 1.0)]


def scale_at(y):
    for (y0, a0, b0), (y1, a1, b1) in zip(STATIONS, STATIONS[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
    return STATIONS[-1][1:]


def teardrop(n=24, w=1.5, up=1.02, down=1.03):
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n
        c, s = math.cos(th), math.sin(th)
        xx = w * math.copysign(abs(c) ** 0.7, c) * (1 - 0.22 * max(s, 0))
        yy = up * s if s > 0 else -down * abs(s) ** 0.7
        pts.append((xx, yy - 0.15 * (1 if s < 0 else 0) * 0))
    return pts


def build(ctx):
    prof = teardrop()
    # ---- 1. primary masses
    path = [(0, y, CZ) for y, _, _ in STATIONS]
    shroud = ctx.loft(path, prof, scales=[(a, b) for _, a, b in STATIONS], mat="body",
                      name="shroud")
    # dark underbody filling the proxy between the wheels (inside the wheel rims)
    ctx.box((0, -0.9, 1.55), (1.2, 7.6, 0.8), mat="body2", name="underbody")
    ctx.box((0, -4.3, 1.75), (1.3, 1.4, 0.7), mat="body2", name="underbody_nose")

    # ---- chrome girth bands round the boiler (same section, a hair larger)
    for y, m in [(-4.2, "chrome"), (-2.6, "accent"), (-0.9, "chrome"), (0.9, "accent"),
                 (2.4, "chrome"), (3.1, "accent")]:
        a, b = scale_at(y)
        ctx.loft([(0, y - 0.05, CZ), (0, y + 0.05, CZ)], prof,
                 scales=[(a * 1.015, b * 1.015)] * 2, mat=m, name="girth_band")

    # ---- valanced skirt: stepped deco plate per side over the driving wheels
    skirt_prof = [(0.85, -3.4), (0.85, 3.0), (0.6, 3.0), (0.6, 2.6), (0.4, 2.6), (0.4, 1.5),
                  (0.6, 1.5), (0.6, 1.1), (0.4, 1.1), (0.4, -0.7), (0.6, -0.7),
                  (0.6, -1.1), (0.4, -1.1), (0.4, -3.0), (0.6, -3.0), (0.6, -3.4)]
    # profile: (a, b) -> world z = 2.8 - a ... y = b ; plate lies in YZ plane
    for s in ctx.sides():
        ctx.prism((s * 1.5, -0.15, 2.8), [(a, b) for a, b in skirt_prof], 0.1, mat="body2",
                  rot=(0, 90, 0), name="skirt")
        ctx.box((s * 1.575, -0.15, 1.97), (0.06, 6.6, 0.05), mat="chrome", name="skirt_edge")
        ctx.box((s * 1.575, -0.15, 2.08), (0.05, 6.5, 0.02), mat="accent", name="skirt_gold")

    # ---- horizontal speed lines on both flanks (laid on the shroud)
    S = ctx.surface([shroud])
    for s in ctx.sides():
        for z, m, w in [(3.55, "chrome", 0.035), (3.3, "chrome", 0.035), (3.05, "accent", 0.03),
                        (2.5, "chrome", 0.035), (2.25, "chrome", 0.03)]:
            pts = [(s * 1.7, y, z) for y in (-4.4, -3.0, -1.0, 1.0, 3.0)]
            ctx.lay_curve(S, pts, w, mat=m, name="speed_line")
    S.free()

    # ---- front vertical flutes (deco fins) on each flank
    for s in ctx.sides():
        for i in range(5):
            y = -4.35 + i * 0.16
            a, b = scale_at(y)
            ctx.box((s * (1.38 * a + 0.04), y, 3.0), (0.07, 0.05, 1.3 * b), mat="chrome",
                    name="flute", bevel=0.01)

    # ---- top: stepped spine, stack, sand dome, steam dome
    ctx.box((0, -1.4, 4.03), (0.1, 5.0, 0.05), mat="chrome", name="spine")
    # smokestack faired into the top
    ctx.lathe((0, -3.3, 3.85), [(0, 0.0), (0.4, 0.0), (0.34, 0.1), (0.26, 0.22), (0.24, 0.3),
                                (0.3, 0.33), (0.0, 0.33)], mat="body2", smooth=3, name="stack")
    ctx.torus((0, -3.3, 4.18), 0.28, 0.025, mat="chrome", name="stack_rim")
    ctx.cyl((0, -3.3, 4.12), 0.22, 0.07, mat="dark", name="stack_mouth")
    # sand dome: smooth stepped hump
    ctx.lathe((0, -1.0, 3.95), [(0, 0.0), (0.55, 0.0), (0.55, 0.05), (0.45, 0.1), (0.42, 0.13),
                                (0.32, 0.17), (0.28, 0.22), (0.0, 0.25)], mat="body", smooth=2,
              name="sand_dome")
    ctx.torus((0, -1.0, 3.99), 0.5, 0.02, mat="chrome", name="dome_band")
    ctx.torus((0, -1.0, 4.07), 0.37, 0.015, mat="accent", name="dome_band2")
    ctx.lathe((0, 1.1, 3.95), [(0, 0.0), (0.42, 0.0), (0.42, 0.04), (0.34, 0.1), (0.2, 0.18),
                               (0.0, 0.2)], mat="body", smooth=2, name="steam_dome")
    ctx.torus((0, 1.1, 3.99), 0.38, 0.018, mat="chrome", name="steam_band")
    # whistle / chime pipe along the spine
    ctx.kit.pipe([(0, -0.2, 4.1), (0, 0.4, 4.12), (0, 0.8, 4.1)], r=0.015)

    # ---- number plates and emblem on the flanks
    for s in ctx.sides():
        a, b = scale_at(-1.9)
        # plate sits proud of the flank, which is x ~ 1.5 at z 2.85
        f = ctx.frame((s * 1.57, -0.3, 2.9), dir=(s, 0, 0), w=0.7, h=0.45)
        ctx.kit.dress(f, mat="cream", split=(1, 1), fasteners=False, inset="none")
        ctx.kit.emblem(ctx.frame((s * 1.6, -0.3, 2.9), dir=(s, 0, 0), w=0.3, h=0.3))
        # porthole lights along the skirt
        for y in (-3.4, -1.0, 1.4):
            ctx.kit.light((s * 1.56, y, 2.45), normal=(s, 0, 0), r=0.07)
        ctx.kit.vent(ctx.frame((s * 1.56, -2.8, 2.9), dir=(s, 0, 0), w=0.8, h=0.35))

    # ---- secondary: stepped deco panels (kit) on the skirt, nose cowl, top ziggurat
    for s in ctx.sides():
        f = ctx.frame((s * 1.62, -0.15, 2.17), dir=(s, 0, 0), w=6.2, h=0.26)
        ctx.kit.dress(f, mat="body", split=(8, 1), fasteners=False, inset="none")
        # handrail along the shoulder with stanchions
        ys = [-3.6, -2.0, -0.4, 1.2, 2.8]
        ctx.kit.pipe([(s * 1.02, y, 3.95) for y in (-3.8, 2.9)], r=0.018)
        for y in ys:
            ctx.cyl((s * 1.02, y, 3.9), 0.015, 0.1, mat="chrome", name="stanchion")
        # rear flutes
        for i in range(5):
            y = 2.45 + i * 0.1 - 0.15
            ctx.box((s * 1.5, y, 3.0), (0.06, 0.04, 1.2), mat="chrome", name="flute_rear", bevel=0.01)
        ctx.kit.vent(ctx.frame((s * 1.56, 1.0, 3.8), dir=(s, 0, 0), w=0.9, h=0.25))
    # ziggurat step block ahead of the stack
    zf = ctx.frame((0, -4.2, 3.98), dir=(0, 0, 1), w=1.0, h=0.7)
    ctx.kit.dress(zf, mat="body2", split=(1, 1), fasteners=False)
    ctx.kit.dress(ctx.frame((0, -4.75, 2.0), dir=(0, -1, 0), w=1.0, h=0.5), mat="body2",
                  split=(3, 1), fasteners=False, inset="none")
    ctx.kit.dress(ctx.frame((0, -0.9, 1.15), dir=(0, 0, -1), w=0.9, h=5.0), mat="chrome",
                  split=(1, 4), fasteners=False, inset="none")
