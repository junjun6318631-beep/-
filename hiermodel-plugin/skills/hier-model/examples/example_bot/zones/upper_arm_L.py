from hmlib import detail as D


def build(ctx):
    sh = ctx.anchor("shoulder_L")
    el = ctx.anchor("elbow_L")
    ctx.cyl((0.34, 0, sh[2]), 0.06, 0.05, dir=(1, 0, 0), mat="dark")          # shoulder joint
    paul = ctx.box((0.45, 0, 1.5), (0.2, 0.24, 0.18), mat="primary", taper=(0.8, 0.85))
    for side in ("+Z", "-Y", "+Y", "+X"):
        f = ctx.face(paul, side)
        D.panelize(ctx, f, 2, 2 if side == "+Z" else 1)
        D.bolt_border(ctx, f.sub(-0.45, -0.45, 0.45, 0.45), 3, 2)
    frame = ctx.box((0.46, 0, 1.3), (0.09, 0.1, 0.22), mat="dark")
    D.greebles(ctx, ctx.face(frame, "+X"), n=6)
    D.piston(ctx, (0.43, -0.07, 1.38), (0.44, -0.07, el[2] + 0.02), 0.014)
    D.piston(ctx, (0.49, 0.07, 1.38), (0.48, 0.07, el[2] + 0.02), 0.014)
    D.hinge(ctx, el, (0, 1, 0), 0.04, 0.12)
    D.cable_bundle(ctx, [(0.4, 0.06, 1.42), (0.42, 0.08, 1.3), (0.43, 0.06, 1.2)], n=3)
