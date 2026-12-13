from hmlib import detail as D


def build(ctx):
    nx, ny, nz = ctx.anchor("neck")
    ctx.cyl((0, 0, 1.63), 0.05, 0.06, mat="dark")                       # neck
    helm = ctx.box((0, 0, 1.74), (0.2, 0.22, 0.2), mat="secondary", taper=(0.85, 0.8))
    crest = ctx.box((0, -0.01, 1.85), (0.05, 0.2, 0.05), mat="primary")
    D.panelize(ctx, ctx.face(crest, "+X"), 3, 1, mat="primary")
    face = ctx.face(helm, "-Y")
    ctx.box(face.at(0, 0.1, 0.01), (0.17, 0.05, 0.02), mat="glass", orient=face, name="visor")
    D.trim(ctx, face.sub(-0.45, 0.0, 0.45, 0.25), mat="dark")
    D.vent(ctx, face.sub(-0.3, -0.45, 0.3, -0.1), slats=4)
    for s in ctx.sides():
        side = ctx.face(helm, "+X" if s > 0 else "-X")
        D.lens(ctx, side.at(0.1, 0.05, 0), tuple(side.n), 0.025, mat="glow")
        D.bolt_border(ctx, side.sub(-0.4, -0.4, 0.4, 0.4), 3, 3)
        ctx.between((0.08 * s, 0.05, 1.82), (0.1 * s, 0.07, 1.88), 0.006, mat="metal")   # antenna
        ctx.sphere((0.1 * s, 0.07, 1.88), 0.01, mat="accent")
        ctx.box((0.105 * s, 0, 1.68), (0.02, 0.16, 0.08), mat="primary")         # cheek guard
    D.greebles(ctx, ctx.face(helm, "+Y"), n=8)
