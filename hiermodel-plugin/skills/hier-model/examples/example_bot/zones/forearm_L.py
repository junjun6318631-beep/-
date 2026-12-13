from hmlib import detail as D


def build(ctx):
    el = ctx.anchor("elbow_L")
    arm = ctx.box((0.46, 0, 1.0), (0.13, 0.15, 0.24), mat="secondary", taper=(1.1, 1.05))
    for side in ("+X", "-Y", "+Y"):
        f = ctx.face(arm, side)
        D.panelize(ctx, f, 1, 3, mat="secondary")
        D.bolt_border(ctx, f.sub(-0.45, -0.45, 0.45, 0.45), 2, 3)
    ctx.box((0.53, 0, 1.0), (0.03, 0.1, 0.18), mat="primary")              # outer blade
    D.vent(ctx, ctx.face(arm, "-X").sub(-0.35, -0.3, 0.35, 0.3), slats=4)
    ctx.sphere((0.46, 0, 0.86), 0.045, mat="dark")                         # wrist
    palm = ctx.box((0.46, 0, 0.82), (0.08, 0.1, 0.06), mat="dark")
    # three claw fingers: 3 segments each
    for k, (dy, dx) in enumerate(((-0.035, 0), (0.035, 0), (0, 0.03))):
        base = (0.46 + dx, dy, 0.79)
        mid = (0.46 + dx * 1.6, dy * 1.3, 0.74)
        tip = (0.46 + dx * 1.2, dy * 1.1, 0.77 - 0.01)
        ctx.between(base, mid, 0.012, mat="metal")
        ctx.sphere(mid, 0.016, mat="dark")
        ctx.between(mid, (mid[0], mid[1], 0.755), 0.01, r2=0.003, mat="accent")
