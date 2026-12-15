"""Zone: head_jaws - chelicerae, mouth recess, pedipalps."""
from hmlib import detail as D


def build(ctx):
    hx, hy, hz = ctx.anchor("jaw_hinge")
    # --- cross-bar hinge
    ctx.cyl((hx, hy, hz), 0.032, 0.60, mat="metal", dir=(1, 0, 0), name="hinge_bar")
    ctx.box((hx, hy + 0.02, hz - 0.04), (0.5, 0.07, 0.05), mat="dark", name="hinge_cradle")
    for s in ctx.sides():
        ctx.tube((hx + 0.15 * s, hy, hz), 0.045, 0.03, 0.09, mat="secondary", dir=(1, 0, 0), name="hinge_collar")
        ctx.cyl((hx + 0.31 * s, hy, hz), 0.04, 0.03, mat="metal", dir=(1, 0, 0), verts=6, name="bar_cap")
        D.bolt_ring(ctx, (hx + 0.2 * s, hy, hz), (s, 0, 0), 0.045, 3)

    # --- mouth recess
    ctx.box((0, -0.88, 0.67), (0.20, 0.30, 0.12), mat="dark", name="mouth_recess")
    ctx.box((0, -0.9, 0.665), (0.15, 0.22, 0.07), mat="glow", name="mouth_glow")
    ctx.box((0, -0.83, 0.755), (0.2, 0.2, 0.03), mat="primary", taper=(0.8, 0.9), name="palate")
    # teeth rows: upper and lower, blades pointing inward
    for i in range(5):
        y = -0.97 + i * 0.05
        for s in ctx.sides():
            ctx.cyl((0.075 * s, y, 0.725), 0.011, 0.07, r2=0.001, mat="secondary", dir=(-0.3 * s, 0, -1), verts=4, name="tooth_up")
            ctx.cyl((0.075 * s, y, 0.615), 0.011, 0.06, r2=0.001, mat="secondary", dir=(-0.3 * s, 0, 1), verts=4, name="tooth_lo")
    for i in range(5):
        y = -0.97 + i * 0.05
        ctx.cyl((0, y, 0.61), 0.012, 0.05, r2=0.001, mat="metal", dir=(0, 0, 1), verts=4, name="tooth_mid")
    ctx.box((0, -1.0, 0.585), (0.2, 0.05, 0.03), mat="primary", taper=(0.85, 0.7), name="lower_lip")

    # --- mandibles
    for s in ctx.sides():
        P = [(0.17, -0.82, 0.78), (0.16, -0.90, 0.69), (0.14, -0.98, 0.62),
             (0.115, -1.04, 0.575), (0.085, -1.075, 0.535)]
        rr = [0.065, 0.052, 0.04, 0.028, 0.016, 0.004]
        base = ctx.box((0.17 * s, -0.82, 0.77), (0.14, 0.18, 0.15), mat="primary", taper=(0.8, 0.85), name="mandible_base")
        f = ctx.face(base, "+X" if s > 0 else "-X")
        D.chamfer_plate(ctx, f, -0.4, -0.4, 0.4, 0.4, chamfer=0.25)
        ctx.sphere((0.17 * s, -0.8, 0.82), 0.034, mat="metal", name="knuckle")
        for k in range(4):
            a = P[k]; b = P[k + 1]
            jit = (ctx.rng.random() - 0.5) * 0.006
            A = (a[0] * s + jit, a[1], a[2]); B = (b[0] * s, b[1], b[2])
            ctx.between(A, B, rr[k], r2=rr[k + 1], mat="primary", name="fang_seg")
            ctx.sphere(B, rr[k + 1] * 1.15, mat="dark", name="fang_joint")
            # armour wedge on outer side
            mid = tuple((A[i] + B[i]) / 2 for i in range(3))
            ctx.box((mid[0] + 0.03 * s, mid[1] - 0.005, mid[2] + 0.015), (0.025, 0.05, 0.07),
                    mat="secondary", taper=(0.5, 0.8), rot=(0, 0, 0), name="seg_plate")
        # hooked tip
        ctx.cyl((0.075 * s, -1.075, 0.535), 0.016, 0.07, r2=0.002, mat="secondary", dir=(-0.35 * s, -0.2, 0.9), name="fang_tip")
        # secondary fangs/spurs along the inner edge
        for k in range(2):
            a = P[1 + k]
            ctx.cyl((a[0] * s - 0.04 * s, a[1] - 0.01, a[2] - 0.02), 0.009, 0.06, r2=0.001, mat="secondary",
                    dir=(-s * 0.7, -0.1, -0.5), verts=4, name="spur")
        # piston from upper rear to mandible mid
        D.piston(ctx, (0.21 * s, -0.66, 0.83), (0.19 * s, -0.9, 0.70), 0.018)
        ctx.box((0.215 * s, -0.66, 0.83), (0.04, 0.06, 0.06), mat="dark", name="piston_mount")
        D.cable_bundle(ctx, [(0.12 * s, -0.7, 0.82), (0.13 * s, -0.8, 0.74), (0.14 * s, -0.9, 0.66)], n=2, r=0.006)

        # --- pedipalp
        Q = [(0.275, -0.64, 0.80), (0.29, -0.76, 0.76), (0.30, -0.88, 0.68), (0.29, -0.96, 0.60)]
        ctx.sphere((Q[0][0] * s, Q[0][1], Q[0][2]), 0.032, mat="metal", name="palp_joint")
        for k in range(3):
            A = (Q[k][0] * s, Q[k][1], Q[k][2]); B = (Q[k + 1][0] * s, Q[k + 1][1], Q[k + 1][2])
            ctx.between(A, B, 0.022 - 0.005 * k, r2=0.017 - 0.005 * k, mat="secondary", name="palp_seg")
            ctx.sphere(B, 0.02 - 0.004 * k, mat="dark", name="palp_knuckle")
        ctx.cyl((0.29 * s, -0.96, 0.60), 0.012, 0.07, r2=0.001, mat="metal", dir=(0, -0.3, -1), name="palp_claw")
        for k in range(0):
            ctx.cyl((0.305 * s, -0.84 - 0.05 * k, 0.70 - 0.05 * k), 0.007, 0.04, r2=0.001, mat="secondary",
                    dir=(s, -0.2, -0.3), verts=4, name="palp_bristle")
        D.ribs(ctx, (0.275 * s, -0.7, 0.78), (0.295 * s, -0.84, 0.70), 2, (0.03, 0.015, 0.03), "dark")
        # cheek armour plate holding pedipalp to the face
        ctx.box((0.25 * s, -0.7, 0.78), (0.08, 0.1, 0.1), mat="primary", taper=(0.7, 0.8), name="cheek_plate")
