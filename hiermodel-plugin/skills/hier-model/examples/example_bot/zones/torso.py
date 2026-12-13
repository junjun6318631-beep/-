"""Torso, detailed with references/detailing.md:
frame + layered armour (R5), panels with rest areas (R6/R7), joints (R9),
function clusters (R3), scale cues (R4), fasteners (R1); front-weighted (R11)."""
from hmlib import detail as D


def build(ctx):
    # --- primary: dark frame core (R2, R5)
    core = ctx.box((0, 0, 1.28), (0.44, 0.34, 0.5), mat="dark")
    ctx.cyl((0, 0, 1.02), 0.16, 0.05, mat="metal")                       # waist ring

    # --- chest: layered, chamfered armour over the frame, angled outwards
    for s in ctx.sides():
        p = ctx.box((0.13 * s, -0.19, 1.38), (0.25, 0.34, 0.05), mat="primary",
                    taper=(0.9, 0.85), rot=(90, 0, -12 * s))
        f = ctx.face(p, "+Z")
        D.layered_plates(ctx, f.sub(-0.42, -0.1, 0.42, 0.45), layers=2, shrink=0.72,
                         mats=("primary", "secondary"), chamfer=0.25)
        D.chamfer_plate(ctx, f, -0.42, -0.45, 0.42, -0.15, corners=(1, 1, 0, 0), mat="primary")
        D.bolt_border(ctx, f, 4, 4)
        D.indicator_row(ctx, f, n=3, fu0=-0.25, fu1=0.25, fv=-0.08)

    # centre keel with core light (focal point, R10)
    keel = ctx.box((0, -0.215, 1.3), (0.08, 0.05, 0.42), mat="secondary")
    kf = ctx.face(keel, "-Y")
    D.rivet_line(ctx, kf.at(-0.3, -0.45, 0), kf.at(-0.3, 0.2, 0), 6, r=0.005)
    D.rivet_line(ctx, kf.at(0.3, -0.45, 0), kf.at(0.3, 0.2, 0), 6, r=0.005)
    D.lens(ctx, (0, -0.24, 1.38), (0, -1, 0), 0.03, mat="glow")
    D.bolt_ring(ctx, (0, -0.245, 1.38), (0, -1, 0), 0.045, 8, r=0.004)

    # abdomen: exposed frame ribs + hazard band (R4 scale cue)
    D.ribs(ctx, (0, -0.15, 1.06), (0, -0.15, 1.18), 4, (0.3, 0.06, 0.022), mat="metal")
    belly = ctx.face(core, "-Y").sub(-0.45, -0.5, 0.45, -0.38)
    D.hazard_stripes(ctx, belly.offset(0.035), n=8)

    # --- sides: vent + hatch (function, R3) ; joints at the shoulders (R9)
    for s, side in ((1, "+X"), (-1, "-X")):
        sf = ctx.face(core, side)
        D.vent(ctx, sf.sub(-0.4, -0.35, 0.1, 0.15), slats=6)
        D.hatch(ctx, sf, fu=0.27, fv=-0.1, w=sf.w * 0.3, h=sf.h * 0.3)
        D.bolts(ctx, sf.sub(-0.4, 0.25, 0.4, 0.45), 4, 2)
        ctx.tube((0.3 * s, 0, 1.48), 0.07, 0.04, 0.05, dir=(1, 0, 0), mat="metal")
        ctx.sphere((0.31 * s, 0, 1.48), 0.045, mat="dark")
        D.bolt_ring(ctx, (0.325 * s, 0, 1.48), (s, 0, 0), 0.055, 6, r=0.005)
        D.cable_bundle(ctx, [(0.2 * s, 0.1, 1.5), (0.27 * s, 0.08, 1.52), (0.3 * s, 0.04, 1.5)], n=3, r=0.006)

    # --- back: power pack cluster (R3), lighter detail (R11)
    pack = ctx.box((0, 0.2, 1.35), (0.36, 0.1, 0.36), mat="secondary")
    bf = ctx.face(pack, "+Y")
    D.panelize(ctx, bf, 3, 2, skip={(1, 0)})
    D.kitbash(ctx, bf.sub(-0.15, -0.5, 0.15, 0), n=2)
    for s in ctx.sides():
        D.tank(ctx, (0.215 * s, 0.2, 1.36), (0, 0, 1), 0.035, 0.22, straps=2)
        D.pipe(ctx, [(0.215 * s, 0.2, 1.48), (0.215 * s, 0.2, 1.53), (0.16 * s, 0.15, 1.58)], 0.012)
        ctx.cyl((0.12 * s, 0.22, 1.17), 0.035, 0.06, r2=0.045, mat="dark")
    D.antenna(ctx, (0.15, 0.22, 1.53), (0.1, 0.2, 1), 0.06, segments=2, r=0.005)

    # --- neck collar (joint)
    ctx.tube((0, 0, 1.585), 0.09, 0.05, 0.03, mat="metal")
    D.bolt_ring(ctx, (0, 0, 1.6), (0, 0, 1), 0.07, 8)
    D.kitbash(ctx, ctx.face(core, "+Z").sub(-0.45, -0.45, -0.15, 0.45), n=2, seed=1)
    D.kitbash(ctx, ctx.face(core, "+Z").sub(0.15, -0.45, 0.45, 0.45), n=2, seed=2)
