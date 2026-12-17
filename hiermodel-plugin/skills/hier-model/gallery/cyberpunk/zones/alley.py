"""Zone: alley - wet asphalt floor of the neon noodle alley.
Floor top is flat at Z=H from the stall/backwall footprint outwards; clutter sits on the sides/front."""
from hmlib import detail as D
from mathutils import Vector

H = 0.12  # asphalt top


def build(ctx):
    rng = ctx.rng
    P = lambda x, y, z=H: (x, y, z)

    # ---- 1. primary forms --------------------------------------------------------------
    slab = ctx.box((0, 0, H / 2), (7.2, 6.2, H), mat="asphalt", bevel=0, name="asphalt_slab")
    S = ctx.surface([slab])

    # kerb / raised pavement strip along the left edge, broken into cracked blocks
    kerb = []
    y = -3.05
    i = 0
    while y < 3.0:
        ln = 0.7 + 0.25 * rng.random()
        ln = min(ln, 3.05 - y)
        top = 0.2 + 0.015 * rng.random()
        kerb.append(ctx.box((-3.3, y + ln / 2, top / 2), (0.6, ln - 0.025, top), mat="wall", name="kerb"))
        y += ln
        i += 1
    # kerb edge: amber paint line on the street side
    ctx.box((-2.985, 0, H + 0.035), (0.03, 5.95, 0.07), mat="amber", bevel=0, name="kerb_paint")
    # kerb cracks
    for ky in (-1.9, 0.2, 1.7):
        ctx.box((-3.3, ky, 0.222), (0.5, 0.012, 0.004), mat="dark", bevel=0, name="kerb_crack")

    # repair patches and ground cracks (laid on the asphalt)
    for (px, py, sx, sy, rot) in [(1.6, -1.9, 0.9, 0.5, 15), (-1.2, -2.4, 0.7, 0.45, -10),
                                  (2.4, 0.8, 0.5, 0.8, 5), (0.3, 1.9, 0.8, 0.4, 0)]:
        ctx.lay_patch(S, P(px, py), 0.5, shape="square", scale=(sx / 0.5 * 0.7, sy / 0.5 * 0.7),
                      rot=rot, height=0.004, mat="wall", name="asphalt_patch")
    cracks = [
        [(-2.6, -2.8), (-2.0, -2.3), (-1.7, -1.6), (-1.1, -1.4), (-0.7, -0.7)],
        [(2.9, -2.6), (2.5, -2.0), (2.6, -1.3), (2.1, -0.9)],
        [(0.4, -3.0), (0.7, -2.5), (0.45, -2.1), (0.9, -1.7)],
        [(2.8, 1.5), (2.2, 1.9), (1.7, 2.0), (1.2, 2.5)],
        [(-1.9, 1.5), (-1.5, 1.9), (-1.7, 2.4)],
    ]
    for c in cracks:
        ctx.lay_curve(S, [P(*p) for p in c], 0.018, height=0.004, mat="dark", name="crack")
    # crack branches
    ctx.lay_curve(S, [P(-1.7, -1.6), P(-2.1, -1.2), P(-2.2, -0.7)], 0.012, height=0.004, mat="dark", name="crack")
    ctx.lay_curve(S, [P(2.5, -2.0), P(3.0, -1.8)], 0.012, height=0.004, mat="dark", name="crack")

    # puddles (water film) + neon reflections
    puddles = [(-1.5, -2.6, 0.75, 0.45, 10), (1.2, -2.7, 0.9, 0.4, -8), (2.5, -0.8, 0.45, 0.75, 4),
               (-2.5, -0.3, 0.35, 0.8, 0), (0.0, 2.2, 0.8, 0.35, 3), (-1.0, -1.2, 0.35, 0.25, 30),
               (2.2, 2.4, 0.5, 0.3, -20)]
    for (px, py, rx, ry, rot) in puddles:
        ctx.lay_patch(S, P(px, py), 0.5, shape="circle", scale=(rx / 0.5, ry / 0.5), rot=rot,
                      height=0.006, profile="flat", mat="puddle", name="puddle")
    # neon streak reflections in the puddles (thin, two hues)
    for (px, py, mat, ln) in [(-1.5, -2.6, "magenta", 0.5), (1.2, -2.7, "cyan", 0.6),
                              (2.5, -0.8, "magenta", 0.45), (-2.5, -0.3, "cyan", 0.5),
                              (0.0, 2.2, "cyan", 0.4)]:
        ctx.box((px, py, H + 0.0085), (0.035, ln, 0.002), mat=mat, bevel=0, name="reflection")
        ctx.box((px + 0.12, py + 0.03, H + 0.0085), (0.012, ln * 0.6, 0.002), mat=mat, bevel=0, name="reflection")

    # ---- 2. secondary forms ------------------------------------------------------------
    # manhole cover (front right, clear of the stall footprint x<2.3)
    mx, my = 2.7, -2.35
    ctx.tube(P(mx, my, H / 2), 0.36, 0.3, H, mat="metal", verts=24, name="manhole_frame")
    cover = ctx.cyl(P(mx, my, H + 0.0), 0.31, 0.02, mat="dark", verts=24, name="manhole_cover")
    cf = ctx.cyl(P(mx, my, H + 0.012), 0.25, 0.006, mat="metal", verts=24, name="manhole_disc")
    for k in range(6):
        ctx.box(P(mx, my, H + 0.016), (0.5, 0.025, 0.012), mat="dark", rot=(0, 0, k * 30), name="manhole_rib", bevel=0)
    ctx.box(P(mx + 0.15, my - 0.08, H + 0.024), (0.07, 0.025, 0.01), mat="metal", name="manhole_lift")
    ctx.torus(P(mx, my, H + 0.02), 0.17, 0.008, mat="amber", verts=20, minor=4, name="manhole_ring")

    # drain grate in a gutter along the front edge
    gx, gy = -0.6, -2.85
    ctx.box(P(gx, gy, H), (1.2, 0.34, 0.02), mat="dark", bevel=0, name="gutter")
    ctx.box(P(gx, gy - 0.18, H + 0.012), (1.28, 0.03, 0.03), mat="metal", name="grate_frame")
    ctx.box(P(gx, gy + 0.18, H + 0.012), (1.28, 0.03, 0.03), mat="metal", name="grate_frame")
    for e in (-0.62, 0.62):
        ctx.box(P(gx + e, gy, H + 0.012), (0.04, 0.4, 0.03), mat="metal", name="grate_frame")
    for k in range(11):
        ctx.box(P(gx - 0.5 + k * 0.1, gy, H + 0.014), (0.03, 0.32, 0.018), mat="metal", name="grate_bar")
    # neon glow seeping from the grate
    ctx.box(P(gx, gy, H + 0.03), (1.1, 0.02, 0.004), mat="magenta", bevel=0, name="grate_glow")

    # cables running over the floor: bundles from the stall's power to the wall
    cab = [
        [P(-0.4, 1.4, 0.15), P(-0.9, 0.9, 0.15), P(-1.5, 0.7, 0.15), P(-2.0, 0.9, 0.15), P(-2.6, 0.5, 0.15)],
        [P(1.2, 1.4, 0.15), P(1.5, 0.9, 0.15), P(2.1, 0.7, 0.15), P(2.6, 0.9, 0.15), P(3.0, 0.6, 0.15)],
        [P(0.2, -1.6, 0.15), P(0.8, -2.0, 0.15), P(1.6, -2.2, 0.15), P(2.0, -2.0, 0.15)],
    ]
    for c in cab:
        ctx.kit.pipe(c, r=0.022)
    for c, mat in (([P(-2.6, 0.5, 0.15), P(-2.9, 0.2, 0.15)], "cyan"),):
        pass
    # thin single cables
    ctx.lay_curve(S, [P(-2.0, 1.6), P(-1.6, 1.2), P(-1.4, 0.4), P(-1.9, -0.3), P(-1.9, -0.9)], 0.022,
                  height=0.018, profile="round", mat="rubber", name="cable")
    ctx.lay_curve(S, [P(2.9, 1.8), P(2.3, 1.2), P(2.55, 0.2), P(2.4, -0.5)], 0.02,
                  height=0.016, profile="round", mat="rubber", name="cable")
    ctx.lay_curve(S, [P(-0.3, -2.0), P(-0.9, -1.5), P(-1.3, -1.0), P(-1.2, -0.3)], 0.016,
                  height=0.014, profile="round", mat="magenta", name="neon_cable")
    # cable clips / junction box
    ctx.box(P(-2.6, 0.5, H + 0.05), (0.16, 0.14, 0.1), mat="dark", name="junction")
    ctx.kit.light(P(-2.6, 0.43, H + 0.07), normal=(0, -1, 0), r=0.012)
    ctx.box(P(3.0, 0.6, H + 0.05), (0.16, 0.14, 0.1), mat="dark", name="junction")
    ctx.kit.light(P(3.0, 0.53, H + 0.07), normal=(0, -1, 0), r=0.012)

    # crate stack, right side
    def crate(cx, cy, s, h, rot, mat="wood", base=H):
        parts = []
        parts.append(ctx.box(P(cx, cy, base + h / 2), (s, s, h), mat=mat, rot=(0, 0, rot), name="crate"))
        t = 0.018
        rv = Vector((1, 0, 0))
        import math
        c_, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for sx in (-1, 1):
            for sy in (-1, 1):
                px = cx + (sx * (s / 2 - t) * c_ - sy * (s / 2 - t) * s_)
                py = cy + (sx * (s / 2 - t) * s_ + sy * (s / 2 - t) * c_)
                parts.append(ctx.box(P(px, py, base + h / 2), (t * 2.2, t * 2.2, h + 0.01), mat="dark", rot=(0, 0, rot), name="crate_post"))
        for z in (h * 0.3, h * 0.7):
            parts.append(ctx.box(P(cx, cy, base + z), (s + 0.01, s + 0.01, 0.03), mat="metal", rot=(0, 0, rot), name="crate_band"))
        return parts

    crate(3.0, 0.95, 0.5, 0.22, 8)
    crate(2.95, 0.93, 0.44, 0.22, -12, base=H + 0.22)
    crate(2.9, 0.35, 0.42, 0.24, 20)
    # neon-lit label on the top crate
    ctx.box(P(2.95, 0.93 - 0.221, H + 0.22 + 0.11), (0.28, 0.01, 0.07), mat="magenta", bevel=0, name="crate_label")

    # oil drums, left back corner
    for (dx, dy) in ((-2.75, 1.0), (-2.45, 0.7)):
        ctx.cyl(P(dx, dy, H + 0.24), 0.17, 0.48, mat="secondary", verts=14, name="drum")
        for z in (0.12, 0.3, 0.42):
            ctx.torus(P(dx, dy, H + z), 0.17, 0.008, mat="metal", verts=14, minor=4, name="drum_ring")
        ctx.cyl(P(dx, dy, H + 0.49), 0.12, 0.012, mat="dark", verts=12, name="drum_lid")
    ctx.box(P(-2.75, 1.0 - 0.17, H + 0.25), (0.1, 0.01, 0.1), mat="amber", bevel=0, name="drum_hazard")

    # trash bags (smooth lathes) near the drums and the front-left
    def bag(bx, by, r, h, mat="rubber"):
        b = ctx.lathe(P(bx, by, H), [(0, 0), (r * 0.8, 0.0), (r, h * 0.35), (r * 0.9, h * 0.7), (r * 0.25, h * 0.95), (0, h)],
                      mat=mat, smooth=4, name="trash_bag")
        ctx.sphere(P(bx, by, H + h * 0.98), r * 0.18, mat=mat, verts=6, name="bag_knot")
        return b
    for (bx, by, r, h, m) in [(-2.1, 1.05, 0.22, 0.38, "rubber"), (-1.75, 0.8, 0.18, 0.3, "dark"),
                              (-3.0, -1.8, 0.2, 0.32, "rubber"), (-2.7, -2.2, 0.17, 0.26, "dark"),
                              (-2.65, -1.5, 0.16, 0.22, "rubber")]:
        bag(bx, by, r, h, m)

    # ---- 3. tertiary detail: cans, litter, bottles --------------------------------------
    cans = [(-3.0, -2.5, "red"), (-2.35, -2.8, "amber"), (1.9, -2.95, "metal"), (3.2, -1.4, "cyan"),
            (-1.1, 2.0, "magenta"), (0.8, 2.6, "metal"), (3.1, 2.3, "red")]
    for k, (cx, cy, m) in enumerate(cans):
        if k % 2 == 0:
            ctx.cyl(P(cx, cy, H + 0.04), 0.03, 0.08, mat=m, verts=10, name="can")
        else:
            ctx.cyl(P(cx, cy, H + 0.03), 0.03, 0.08, mat=m, verts=10, dir=(rng.random() - .5, 1, 0), name="can")
    # bottles (glass)
    for (bx, by) in ((-2.9, -0.9), (2.9, -2.0), (1.4, 2.4)):
        ctx.lathe(P(bx, by, H), [(0, 0), (0.03, 0.0), (0.032, 0.14), (0.015, 0.2), (0.012, 0.26), (0, 0.26)],
                  mat="glass", smooth=2, name="bottle")
    # noodle-bowl litter, flattened newspapers, wet cardboard
    for (px, py, rot) in ((1.4, -2.1, 25), (-0.2, 2.5, -15), (-2.4, -1.0, 70)):
        ctx.lay_patch(S, P(px, py), 0.2, shape="square", scale=(1.0, 1.4), rot=rot, height=0.005,
                      mat="secondary", name="paper")
    ctx.lay_patch(S, P(-1.9, 2.2), 0.15, shape="square", scale=(1.5, 1.0), rot=-30, height=0.01,
                  mat="wood", name="cardboard")
    # discarded kit pieces: a wrecked terminal/junk box, a steam vent plate with neon strip
    junk = ctx.box(P(0.8, 2.6, H + 0.13), (0.38, 0.26, 0.26), mat="dark", rot=(0, 0, 12), name="junk_box")
    ctx.kit.dress(ctx.face(junk, "-Y"), split=(1, 1), fasteners=False, inset="none", edge="glow")
    # ripples in the puddles
    for (px, py, r) in [(-1.6, -2.55, 0.1), (-1.6, -2.55, 0.18), (1.1, -2.75, 0.12), (1.1, -2.75, 0.2),
                        (2.5, -0.7, 0.1), (-2.5, -0.4, 0.09), (0.1, 2.2, 0.12), (0.1, 2.2, 0.2)]:
        ctx.torus(P(px, py, H + 0.009), r, 0.0025, mat="metal", verts=20, minor=3, name="ripple")
    # discarded noodle cups
    for (px, py, m) in [(1.7, -2.6, "red"), (-0.4, -2.3, "secondary"), (2.2, 1.9, "red"), (-1.3, 1.8, "secondary")]:
        ctx.cyl(P(px, py, H + 0.05), 0.045, 0.1, r2=0.06, mat=m, verts=10, rot=(80 if px > 0 else 0, 0, 0), name="noodle_cup")
        ctx.torus(P(px, py, H + 0.1), 0.06, 0.004, mat="metal", verts=10, minor=3, rot=(80 if px > 0 else 0, 0, 0), name="cup_rim")
    # wet-floor "sign" lights embedded in floor: little neon studs along the kerb
    for k in range(6):
        ctx.box(P(-2.97, -2.6 + k * 1.0, H + 0.004), (0.03, 0.2, 0.012), mat="cyan" if k % 2 else "magenta",
                bevel=0, name="kerb_stud")

    