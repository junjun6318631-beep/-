"""Zone: cab - art deco streamliner cab and tender."""
import math
from mathutils import Vector
from hmlib import detail as D

X = 1.2
TREAD = 0.343
AX = (1, 0, 0)
W = 1.45          # half width of the shell
CY0, CY1 = 3.1, 4.6      # cab y range
TY0, TY1 = 4.62, 7.0    # tender y range


def rrect(hw, hh, r, n=3):
    """rounded rectangle profile (x, y) centred at 0, same vertex count always."""
    pts = []
    for cx, cy, a0 in ((hw - r, hh - r, 0), (-hw + r, hh - r, 90), (-hw + r, -hh + r, 180), (hw - r, -hh + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def small_wheel(ctx, y, r=0.3, w=0.1):
    cz = TREAD + r
    ctx.tube((X, y, cz), r, r - 0.05, w, mat="dark", dir=AX, verts=32, name="tw_tyre")
    ctx.tube((X + 0.03, y, cz), r - 0.01, r - 0.07, w * 0.5, mat="chrome", dir=AX, verts=32, name="tw_rim")
    ctx.cyl((X, y, cz), r * 0.3, w * 0.9, mat="metal", dir=AX, verts=16, name="tw_hub")
    with ctx.group() as sp:
        L = r - 0.07 - r * 0.25
        ctx.box((X + 0.01, y, cz + r * 0.25 + L / 2), (0.04, 0.04, L), mat="accent", name="tw_spoke")
    ctx.radial(sp, 4, axis=AX, center=(X, y, cz))


def build(ctx):
    # ---------- 1. primary forms
    # cab: one rounded-rectangle section, z 1.15 .. 4.0
    cab_h, cab_c = 2.85, 2.575
    prof = rrect(W, cab_h / 2, 0.45)
    cab = ctx.loft([(0, CY0, cab_c), (0, CY1, cab_c)], prof, scales=1.0, mat="body",
                   smooth_profile=0, name="cab_shell")
    # tender: lower, teardrop tapering to the rear
    t_h, t_c = 2.0, 2.0
    tprof = rrect(W, t_h / 2, 0.38)
    tender = ctx.loft([(0, TY0, t_c), (0, 6.2, t_c), (0, TY1, t_c - 0.05)], tprof,
                      scales=[(1, 1), (1, 1), (0.9, 0.9)], mat="body", name="tender_shell")
    # skirt valance over the small wheels, dark underside
    for s in ctx.sides():
        ctx.box((s * 1.43, 5.9, 0.82), (0.08, 2.45, 0.42), mat="body2", taper=(1, 1), name="skirt")
        ctx.box((s * 1.475, 5.9, 0.97), (0.02, 2.45, 0.04), mat="chrome", name="skirt_chrome")
        ctx.box((s * 1.475, 5.9, 0.64), (0.02, 2.45, 0.03), mat="accent", name="skirt_gold")
    ctx.box((0, 5.9, 0.95), (2.7, 2.4, 0.1), mat="dark", name="tender_floor")
    # cab floor/frame behind the trailing wheels
    ctx.box((0, 3.9, 1.0), (2.7, 1.5, 0.2), mat="dark", name="cab_floor")
    for s in ctx.sides():
        ctx.box((s * 1.43, 3.85, 0.9), (0.08, 1.45, 0.42), mat="body2", name="cab_skirt")
        ctx.box((s * 1.475, 3.85, 1.05), (0.02, 1.45, 0.04), mat="chrome", name="cab_skirt_chrome")

    # ---------- tender small wheels
    with ctx.group() as g:
        small_wheel(ctx, 5.45)
    ctx.copy(g, move=(0, 0.85, 0))
    ctx.copy(g, mirror="x")
    ctx.copy(g, move=(0, 0.85, 0), mirror="x")
    for y in (5.45, 6.3, 7.0 - 0.15):
        pass
    for y in (5.45, 6.3):
        ctx.between((-1.2, y, 0.643), (1.2, y, 0.643), 0.045, mat="metal", name="tw_axle")
    for y in (5.45, 6.3, 7.15):
        pass

    # ---------- 2. secondary: stepped roof, fin, speed lines
    # ziggurat roof: three stacked steps along the ridge
    for i, (w, h, ln) in enumerate([(2.2, 0.1, 1.4), (1.6, 0.1, 1.25), (1.0, 0.1, 1.1)]):
        ctx.box((0, 3.85, 4.0 + 0.05 + i * 0.1), (w, ln, h), mat="chrome" if i == 1 else "body2",
                name="roof_step")
    # vertical chrome fin along the roof ridge (rear raked)
    ctx.prism((0.0, 3.85, 4.4), [(-0.7, 0.0), (0.7, 0.0), (0.5, 0.18), (-0.45, 0.28)], 0.04,
              mat="chrome", dir=(1, 0, 0), spin=0, name="roof_fin") if False else None
    fin = ctx.prism((0, 3.85, 4.33), [(-0.65, 0), (0.7, 0), (0.45, 0.22), (-0.55, 0.12)], 0.05,
                    mat="chrome", rot=(90, 0, 90), name="roof_fin")
    ctx.box((0, 3.85, 4.015), (2.6, 1.3, 0.04), mat="accent", name="roof_gold_base")

    # cab side panels: dressed stepped plate under the windows, kit speed lines
    for s in ctx.sides():
        d = (s, 0, 0)
        low = ctx.frame((s * W, 3.85, 1.85), dir=d, w=1.2, h=0.8)
        ctx.kit.dress(low, split=(1, 1), fasteners=False, inset="flute")
        # chrome belt line and gold line along the cab side, continuing on the tender
        ctx.box((s * (W + 0.008), 3.85, 2.35), (0.02, 1.45, 0.05), mat="chrome", name="cab_belt")
        ctx.box((s * (W + 0.008), 3.85, 2.27), (0.02, 1.45, 0.025), mat="accent", name="cab_belt_gold")
        # porthole windows: bezel torus, glass, centre bar
        for y in (3.52, 4.18):
            c = (s * (W + 0.005), y, 3.2)
            ctx.torus(c, 0.28, 0.035, mat="chrome", dir=d, name="porthole_bezel")
            ctx.cyl((s * (W - 0.01), y, 3.2), 0.265, 0.04, mat="glass", dir=d, name="porthole_glass")
            ctx.torus((s * (W + 0.0), y, 3.2), 0.17, 0.012, mat="accent", dir=d, name="porthole_ring")
        # cab step back rear corner pillar chrome
        ctx.box((s * (W + 0.01), CY1 - 0.04, 2.6), (0.04, 0.05, 2.0), mat="chrome", name="cab_pillar")
        ctx.box((s * (W + 0.01), CY0 + 0.04, 2.6), (0.04, 0.05, 2.0), mat="chrome", name="cab_pillar")

    # cab rear face: door, dressed
    rear = ctx.frame((0, CY1, 2.6), dir=(0, 1, 0), w=1.9, h=2.0)
    door = ctx.frame((0, CY1 + 0.03, 2.35), dir=(0, 1, 0), w=0.75, h=1.5)
    ctx.kit.dress(door, split=(1, 1), fasteners=False, inset="none")
    ctx.torus((0, CY1 + 0.08, 3.3), 0.2, 0.03, mat="chrome", dir=(0, 1, 0), name="door_porthole_bezel")
    ctx.cyl((0, CY1 + 0.04, 3.3), 0.19, 0.03, mat="glass", dir=(0, 1, 0), name="door_porthole_glass")

    # tender: speed lines along sides
    for s in ctx.sides():
        x = s * (W + 0.008)
        for z, mat, h in ((2.55, "chrome", 0.05), (2.42, "accent", 0.025), (2.2, "chrome", 0.03),
                          (2.1, "chrome", 0.03), (1.55, "chrome", 0.05), (1.45, "accent", 0.025)):
            ctx.box((x, 5.85, z), (0.02, 2.4, h), mat=mat, name="tender_line")
        # dressed panels on the tender side
        for yc in (5.85,):
            pf = ctx.frame((s * W, yc, 1.9), dir=(s, 0, 0), w=1.6, h=0.4)
            ctx.kit.dress(pf, split=(1, 1), fasteners=False, inset="none")
        # tender rear corner chrome, side number-lamp
        ctx.box((s * (W + 0.01), TY1 - 0.15, 2.0), (0.04, 0.05, 1.6), mat="chrome", name="tender_corner")
        ctx.kit.emblem(ctx.frame((s * (W + 0.02), 5.85, 2.5), dir=(s, 0, 0), w=0.42, h=0.42))

    # coal bunker: stepped ziggurat rim and a heaped load
    ctx.box((0, 5.85, 3.0), (2.4, 2.3, 0.05), mat="chrome", name="bunker_deck")
    for i, (w, ln, z) in enumerate([(2.5, 2.45, 3.07), (2.2, 2.15, 3.2)]):
        ctx.box((0, 5.85, z), (w, ln, 0.18), mat="body2" if i == 0 else "body", name="bunker_step")
    for i, (w, ln, z) in enumerate([(2.5, 2.45, 3.17), (2.2, 2.15, 3.3)]):
        ctx.box((0, 5.85, z), (w + 0.02, ln + 0.02, 0.03), mat="chrome" if i == 0 else "accent",
                name="bunker_rim")
    coal = ctx.loft([(0, 4.95, 3.3), (0, 5.85, 3.3), (0, 6.75, 3.3)], rrect(0.95, 0.12, 0.1),
                    scales=[(0.6, 0.6), (1, 1), (0.6, 0.6)], mat="dark", name="coal_heap")
    for k in range(10):
        a = ctx.rng.uniform(-0.8, 0.8)
        b = ctx.rng.uniform(5.2, 6.5)
        ctx.box((a, b, 3.44 + ctx.rng.uniform(0, 0.04)), (ctx.rng.uniform(0.15, 0.28), ctx.rng.uniform(0.15, 0.25), 0.1),
                mat="dark", rot=(ctx.rng.uniform(-20, 20), ctx.rng.uniform(-20, 20), ctx.rng.uniform(0, 90)),
                name="coal")
    # water hatch and hand-wheel on the bunker
    ctx.cyl((0, 6.6, 3.31), 0.22, 0.05, mat="metal", name="water_hatch")
    ctx.tube((0, 6.6, 3.34), 0.22, 0.17, 0.03, mat="chrome", name="hatch_ring")

    # ---------- 3. tertiary: handrails, lamps, coupler, emblem
    # cab handrails: chrome grab bars either side of the door line and along the tender
    for s in ctx.sides():
        x = s * (W + 0.1)
        for y in (3.2, 4.55):
            ctx.between((x - s * 0.1, y, 1.5), (x, y, 1.5), 0.012, mat="chrome", name="rail_post")
            ctx.between((x - s * 0.1, y, 2.2), (x, y, 2.2), 0.012, mat="chrome", name="rail_post")
        ctx.kit.pipe([(x, 3.2, 1.5), (x, 3.2, 2.2)], r=0.016)
        ctx.kit.pipe([(x, 4.55, 1.5), (x, 4.55, 2.2)], r=0.016)
        ctx.kit.pipe([(x, 6.4, 3.0), (x, 6.9, 3.0)], r=0.014) if False else None
        # tender top handrail along the rim
        ctx.kit.pipe([(s * 1.2, TY0 + 0.1, 3.5), (s * 1.2, 5.0, 3.55), (s * 1.2, 6.7, 3.55)], r=0.016)
        for y in (5.0, 6.0, 6.7):
            ctx.between((s * 1.2, y, 3.55), (s * 1.2, y, 3.3), 0.012, mat="chrome", name="rim_post")
        # ladder rungs at tender rear corner
        for z in (1.4, 1.65, 1.9, 2.15, 2.4):
            ctx.between((s * 1.28, TY1 + 0.07, z), (s * 1.28 + s * 0.0, TY1 + 0.07, z + 0.001), 0.001, mat="chrome") if False else None
    # tender rear: dressed plate, lamps, emblem, coupler
    rb = ctx.frame((0, TY1, 2.0), dir=(0, 1, 0), w=2.1, h=1.3)
    ctx.kit.dress(rb, split=(1, 1), fasteners=False, inset="none")
    ctx.kit.emblem(ctx.frame((0, TY1 + 0.08, 2.35), dir=(0, 1, 0), w=0.6, h=0.6))
    for s in ctx.sides():
        ctx.kit.light((s * 0.95, TY1 + 0.07, 1.55), normal=(0, 1, 0), r=0.12)
        ctx.kit.light((s * 0.95, TY1 + 0.07, 2.55), normal=(0, 1, 0), r=0.07) if False else None
        ctx.box((s * 0.95, TY1 + 0.04, 1.55), (0.3, 0.04, 0.3), mat="chrome", name="lamp_plate")
        ctx.box((s * 0.95, TY1 + 0.04, 1.85), (0.16, 0.03, 0.04), mat="red", name="lamp_cap")
    ctx.box((0, TY1 + 0.07, 1.2), (0.2, 0.14, 0.14), mat="metal", name="coupler_box")
    ctx.between((0, TY1 + 0.1, 1.2), (0, TY1 + 0.19, 1.2), 0.05, mat="chrome", name="coupler_knuckle")
    ctx.box((0, TY1 + 0.04, 1.3), (1.4, 0.06, 0.1), mat="chrome", name="buffer_beam")
    # cab-tender bellows gangway
    ctx.box((0, 4.61, 2.35), (1.5, 0.08, 1.9), mat="rubber", name="gangway")
    ctx.tube((0, 4.61, 2.35), 0.95, 0.9, 0.1, mat="chrome", dir=(0, 1, 0), verts=4, name="gangway_frame") if False else None
    # cab roof vents and lamp
    for s in ctx.sides():
        ctx.kit.light((s * 0.5, CY1 - 0.1, 4.2), normal=(0, 0, 1), r=0.07) if False else None
    ctx.kit.light((0, CY0 + 0.05, 3.85), normal=(0, -1, 0), r=0.08)
