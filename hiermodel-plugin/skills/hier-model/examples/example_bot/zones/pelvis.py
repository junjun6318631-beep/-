from hmlib import detail as D


def build(ctx):
    hip = ctx.box((0, 0, 0.93), (0.26, 0.24, 0.12), mat="dark")
    ctx.cyl((0, 0, 0.98), 0.14, 0.04, mat="metal")
    belt = ctx.box((0, -0.125, 0.95), (0.3, 0.03, 0.06), mat="secondary")
    D.bolts(ctx, ctx.face(belt, "-Y"), 6, 1)
    D.lens(ctx, (0, -0.145, 0.95), (0, -1, 0), 0.02, mat="glow")
    for s in ctx.sides():
        ctx.tube((0.15 * s, 0, 0.88), 0.05, 0.025, 0.06, dir=(1, 0, 0), mat="metal")      # hip socket
        skirt = ctx.box((0.19 * s, -0.02, 0.92), (0.04, 0.3, 0.12), mat="primary", rot=(0, 12 * s, 0))
        f = ctx.face(skirt, "+X" if s > 0 else "-X")
        D.panelize(ctx, f, 2, 1)
        D.bolt_border(ctx, f, 3, 2)
    back = ctx.box((0, 0.13, 0.92), (0.2, 0.03, 0.1), mat="primary")
    D.vent(ctx, ctx.face(back, "+Y"), slats=4)
    D.greebles(ctx, ctx.face(hip, "-Z"), n=6)
