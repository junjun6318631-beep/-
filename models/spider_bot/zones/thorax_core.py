from hmlib import detail as D


def build(ctx):
    rng = ctx.rng
    A = ctx.anchor
    # ---- primary: dark chassis frame
    ctx.box((0, -0.07, 0.8), (0.62, 0.62, 0.16), mat="dark", taper=(0.9, 0.95), name="chassis")
    ctx.box((0, -0.07, 0.69), (0.34, 0.6, 0.07), mat="primary", taper=(0.7, 0.9), name="keel")
    ctx.box((0, -0.07, 0.62), (0.2, 0.5, 0.04), mat="dark", name="keel_low")
    # spine rails
    for s in ctx.sides():
        ctx.box((0.18 * s, -0.07, 0.9), (0.05, 0.64, 0.05), mat="primary", name="rail")
        ctx.box((0.31 * s, -0.07, 0.74), (0.04, 0.6, 0.05), mat="dark", name="side_rail")
    # ---- bone ribs underneath (exposed ribcage)
    for i in range(7):
        y = -0.33 + i * 0.1
        for s in ctx.sides():
            a = (0.05 * s, y, 0.62)
            b = (0.3 * s, y + rng.uniform(-0.01, 0.01), 0.72)
            ctx.between(a, b, 0.016, mat="secondary", r2=0.011)
        ctx.box((0, y, 0.6), (0.12, 0.022, 0.02), mat="secondary", name="rib_cross")
    # ---- reactor core, visible from below
    c = (0, -0.07, 0.585)
    ctx.tube(c, 0.11, 0.075, 0.04, mat="metal", verts=10, name="reactor_ring")
    ctx.sphere((0, -0.07, 0.6), 0.07, mat="glow", name="reactor_core")
    D.bolt_ring(ctx, c, (0, 0, -1), 0.098, 6)
    for k in range(3):
        ctx.between((0.0, -0.07, 0.6), (0.1 * (k - 1), -0.07 + 0.12 * (k - 1) * 0, 0.66), 0.012, mat="glow")
    for s in ctx.sides():
        ctx.box((0.13 * s, -0.07, 0.585), (0.03, 0.2, 0.025), mat="accent", name="reactor_brace")
        ctx.prism((0.1 * s, -0.07, 0.6), [(-0.05, -0.12), (0.05, -0.12), (0.03, 0.12), (-0.03, 0.12)], 0.02, mat="dark")
    # ---- hips: ball-and-socket, bolts, actuator
    for s in ctx.sides():
        for n in (1, 2, 3, 4):
            p = A("hip%d_%s" % (n, "L" if s == 1 else "R"))
            ctx.sphere(p, 0.06, mat="metal", name="hip_ball")
            ctx.tube((p[0] - 0.04 * s, p[1], p[2]), 0.082, 0.062, 0.05, mat="primary", dir=(s, 0, 0), verts=8, name="hip_socket")
            D.bolt_ring(ctx, (p[0] - 0.015 * s, p[1], p[2]), (s, 0, 0), 0.075, 4)
            # actuator from chassis up to socket
            D.piston(ctx, (p[0] - 0.12 * s, p[1], p[2] - 0.1), (p[0] - 0.01 * s, p[1], p[2] - 0.05), 0.014)
        # cable bundles along the side
        pts = [(0.3 * s, -0.36, 0.8), (0.34 * s, -0.13, 0.72), (0.34 * s, 0.06, 0.72), (0.3 * s, 0.24, 0.8)]
        D.cable_bundle(ctx, pts, n=2, r=0.008)
    # ---- neck and waist collars
    for nm, p, d, r in (("neck", A("neck"), (0, 1, 0), 0.1), ("waist", A("waist"), (0, -1, 0), 0.062)):
        ctx.tube((p[0], p[1] + 0.03 * d[1], p[2]), r, r * 0.68, 0.05, mat="metal", dir=d, verts=10, name=nm + "_collar")
        D.bolt_ring(ctx, (p[0], p[1] + 0.003 * d[1], p[2]), d, r * 0.88, 6)
        ctx.torus((p[0], p[1] + 0.05 * d[1], p[2]), r * 0.8, 0.012, mat="secondary", dir=d, name=nm + "_seal")
        ctx.tube((p[0], p[1] + 0.09 * d[1], p[2]), r * 0.78, r * 0.6, 0.04, mat="dark", dir=d, verts=10)
    # ---- top deck frame supports (under carapace) and spikes
    for s in ctx.sides():
        for y in (-0.25, -0.05, 0.15):
            ctx.prism((0.28 * s, y, 0.93), [(-0.05, 0), (0.05, 0), (0.03, 0.04), (-0.03, 0.04)], 0.04, mat="primary", dir=(0, 0, 1))
        ctx.cyl((0.4 * s, 0.1, 0.62), 0.02, 0.1, r2=0.003, mat="secondary", dir=(0.5 * s, 0, -1), name="spike")
