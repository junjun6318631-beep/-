"""Zone: head_face - wedge armoured spider head, eye cluster, brow spikes, neck cable bundle."""
from hmlib import detail as D


def build(ctx):
    rng = ctx.rng
    # ---- 1. primary forms
    # underside / jaw mount block (dark frame)
    ctx.box((0, -0.70, 0.88), (0.50, 0.56, 0.08), mat="dark", name="under_frame")
    # bone inner frame cheeks showing through
    for s in ctx.sides():
        ctx.box((0.27 * s, -0.72, 0.98), (0.07, 0.50, 0.20), mat="secondary", name="bone_cheek")
    # main carapace wedge: tall at the back (+Y), sloping to the front (-Y)
    shell = ctx.wedge((0, -0.70, 1.03), (0.54, 0.56, 0.36), mat="primary", rot=(0, 0, 180), name="carapace")
    # rear skull block
    ctx.box((0, -0.50, 1.02), (0.62, 0.16, 0.34), mat="primary", taper=(0.95, 0.95), name="rear_skull")
    # snout / front nose wedge
    ctx.box((0, -0.95, 0.93), (0.34, 0.14, 0.18), mat="dark", taper=(0.6, 0.8), name="snout")
    # neck mount ring
    ctx.cyl(ctx.anchor("neck"), 0.10, 0.06, mat="metal", dir=(0, 1, 0), name="neck_ring")
    ctx.tube(ctx.anchor("neck"), 0.12, 0.08, 0.04, mat="dark", dir=(0, 1, 0), name="neck_collar")

    # ---- jaw hinge mount (underside)
    jh = ctx.anchor("jaw_hinge")
    ctx.cyl(jh, 0.045, 0.52, mat="metal", dir=(1, 0, 0), name="jaw_hinge_pin")
    for s in ctx.sides():
        ctx.box((0.19 * s, -0.80, 0.865), (0.06, 0.12, 0.07), mat="dark", name="hinge_lug")
        ctx.cyl((0.225 * s, -0.80, 0.84), 0.055, 0.05, mat="metal", dir=(1, 0, 0), name="hinge_cap")
        ctx.cyl((0.245 * s, -0.80, 0.84), 0.025, 0.02, mat="accent", dir=(1, 0, 0), name="hinge_boss")
        D.bolt_ring(ctx, (0.25 * s, -0.80, 0.84), (s, 0, 0), 0.04, 5)
    ctx.box((0, -0.80, 0.865), (0.2, 0.10, 0.06), mat="dark", name="hinge_bridge")

    # ---- 2. secondary: armour plates
    # slope plates on the carapace top
    top = ctx.frame((0, -0.72, 1.12), dir=(0, -0.55, 0.83), w=0.46, h=0.5)
    pl = D.layered_plates(ctx, top.offset(0.0), layers=2, shrink=0.8, mats=("primary", "dark"))
    # lower-front forehead plate above eyes
    brow = ctx.frame((0, -0.93, 1.02), dir=(0, -0.9, 0.45), w=0.40, h=0.12)
    D.chamfer_plate(ctx, brow, -0.5, -0.5, 0.5, 0.5, chamfer=0.25)
    D.bolt_border(ctx, brow.offset(0.01), 6, 2, margin=0.08)
    # side armour panels
    for s in ctx.sides():
        sf = ctx.frame((0.30 * s, -0.72, 1.02), dir=(s, 0, 0), w=0.50, h=0.30)
        D.chamfer_plate(ctx, sf, -0.45, -0.45, 0.45, 0.45, chamfer=0.22)
        D.panelize(ctx, sf.sub(-0.4, -0.35, 0.4, 0.4), 3, 2, mat="primary")
        D.bolt_border(ctx, sf.offset(0.02), 5, 3, margin=0.06)
    # rear panel with vents glowing
    rf = ctx.frame((0, -0.415, 1.04), dir=(0, 1, 0), w=0.5, h=0.28)
    D.panelize(ctx, rf, 3, 2, mat="primary", gap=0.03)
    # cheek vents with red glow
    for s in ctx.sides():
        vf = ctx.frame((0.31 * s, -0.55, 1.00), dir=(s, 0, 0), w=0.14, h=0.12)
        D.vent(ctx, vf, slats=2)
        D.light(ctx, ctx.frame((0.315 * s, -0.55, 0.90), dir=(s, 0, 0), w=0.12, h=0.02), 0, 0, 0.08, 0.012)

    # ---- eye cluster, asymmetric: 2 big + 6 small, with dark socket housings
    eyes = [  # (x, y, z, r) on slanted front face
        (0.09, -0.985, 1.02, 0.050), (-0.10, -0.975, 1.02, 0.052),   # big pair
        (0.20, -0.93, 1.08, 0.026), (-0.21, -0.935, 1.09, 0.030),
        (0.05, -0.93, 1.10, 0.022), (-0.04, -0.925, 1.11, 0.020),
        (0.27, -0.86, 1.02, 0.024), (-0.28, -0.865, 1.00, 0.022),
    ]
    for (x, y, z, r) in eyes:
        n = (x * 0.4, -1.0, 0.45)
        ctx.cyl((x, y + 0.012, z - 0.004), r * 1.55, 0.04, r2=r * 1.2, mat="dark", dir=n, name="eye_socket")
        D.lens(ctx, (x, y - 0.006, z), n, r, mat="glass")

    # sensor antennae / spikes on the brow
    for s in ctx.sides():
        for k, (x, y, z, L) in enumerate([(0.10, -0.90, 1.11, 0.18), (0.20, -0.84, 1.13, 0.13), (0.28, -0.76, 1.08, 0.10)]):
            L *= 1 + rng.uniform(-0.12, 0.12)
            ang = rng.uniform(-0.1, 0.1)
            ctx.cyl((x * s, y, z), 0.016, L, r2=0.002, mat="metal", dir=(0.5 * s + ang, -0.9, 0.7), bevel=0, name="brow_spike")
            ctx.sphere((x * s, y, z), 0.020, mat="dark", name="spike_base")
    for s in ctx.sides():
        D.antenna(ctx, (0.13 * s, -0.90, 1.12), (0.3 * s, -0.8, 0.5), length=0.12, segments=2)
    # crest blade along the top
    ctx.prism((0, -0.62, 1.20), [(-0.16, 0), (0.16, 0), (0.10, 0.06), (-0.12, 0.05)], 0.02,
              mat="dark", dir=(1, 0, 0), name="crest")

    # ---- 3. tertiary: cable bundle to neck, greebles, bolts
    D.cable_bundle(ctx, [(0.12, -0.80, 1.14), (0.12, -0.62, 1.16), (0.06, -0.48, 1.00), (0.04, -0.43, 0.90)], n=3, r=0.011)
    D.cable_bundle(ctx, [(-0.12, -0.80, 1.14), (-0.12, -0.62, 1.16), (-0.06, -0.48, 1.00), (-0.04, -0.43, 0.90)], n=3, r=0.011)
    D.kitbash(ctx, ctx.frame((0.20, -0.52, 1.20), dir=(0, 0, 1), w=0.2, h=0.1), n=2, seed=2)
    D.kitbash(ctx, ctx.frame((-0.20, -0.52, 1.20), dir=(0, 0, 1), w=0.2, h=0.1), n=2, seed=5)
    uf = ctx.frame((0, -0.65, 0.835), dir=(0, 0, -1), w=0.4, h=0.28)
    D.panelize(ctx, uf, 3, 2, mat="dark")
    D.rivet_line(ctx, (-0.2, -0.95, 0.96), (0.2, -0.95, 0.96), 8, normal=(0, -1, 0.3))
