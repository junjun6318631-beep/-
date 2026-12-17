"""Zone: engines - rear block of the ore-hauler: backplate on the hull's rear face, three ribbed
engine cowls with big heat-stained thruster bells, coolant manifold, heat-sink fins, open panels."""
from hmlib import detail as D
from mathutils import Vector

YB = 2.95            # hull rear face
ZC = 2.25            # engine axis height
XS = (-1.7, 0.0, 1.7)


def engine(ctx, x, k):
    # cowl housing (primary mass) with a darker lower skirt and a rear shoulder
    hz0, hz1 = 1.35, 3.15
    ctx.box((x, 3.7, (hz0 + hz1) / 2), (1.55, 0.78, hz1 - hz0), mat="primary", bevel=0.04, name="cowl")
    ctx.box((x, 3.7, hz0 + 0.1), (1.62, 0.84, 0.2), mat="hull2", bevel=0.02, name="cowl_skirt")
    ctx.box((x, 4.0, ZC), (1.2, 0.2, 1.3), mat="secondary", bevel=0.03, name="cowl_shoulder")
    # ribbed cowl: heat-sink fins on top, ribs on the sides
    D.ribs(ctx, (x - 0.62, 3.7, hz1 + 0.07), (x + 0.62, 3.7, hz1 + 0.07), 7, (0.045, 0.7, 0.14), mat="metal")
    for s in (1, -1):
        D.ribs(ctx, (x + s * 0.8, 3.45, ZC + 0.2), (x + s * 0.8, 3.95, ZC + 0.2), 4, (0.04, 0.05, 1.2), mat="secondary")
    # bell: lathe along +Y, heat-stained rim
    prof = [(0.0, 0.0), (0.46, 0.0), (0.44, 0.15), (0.40, 0.3), (0.5, 0.55), (0.62, 0.8), (0.72, 1.0),
            (0.69, 1.0), (0.57, 0.8), (0.45, 0.55), (0.34, 0.3), (0.0, 0.3)]
    ctx.lathe((x, 3.58, ZC), prof, mat="metal", dir=(0, 1, 0), name="bell")
    ctx.tube((x, 4.54, ZC), 0.735, 0.66, 0.1, mat="grime", dir=(0, 1, 0), name="bell_rim_stain")
    ctx.tube((x, 4.33, ZC), 0.64, 0.585, 0.05, mat="dark", dir=(0, 1, 0), name="bell_ring")
    ctx.tube((x, 4.1, ZC), 0.545, 0.49, 0.05, mat="dark", dir=(0, 1, 0), name="bell_ring")
    ctx.cyl((x, 3.93, ZC), 0.3, 0.05, mat="dark", dir=(0, 1, 0), name="injector_plate")
    ctx.cyl((x, 3.97, ZC), 0.13, 0.05, mat="glow", dir=(0, 1, 0), name="nozzle_glow")
    ctx.torus((x, 3.97, ZC), 0.2, 0.02, mat="accent", dir=(0, 1, 0), name="injector_ring")
    # gimbal collar and flange bolts where the bell meets the cowl
    ctx.kit.joint((x, 3.68, ZC), axis=(0, 1, 0), r=0.52, length=0.18)
    D.bolt_ring(ctx, (x, 3.6, ZC), (0, 1, 0), 0.56, 8)
    # side faces get a maintenance panel (outer ones) -- the hinged-open panel is hand-made
    if k != 1:
        s = 1 if x > 0 else -1
        f = ctx.frame((x + s * 0.79, 3.62, ZC - 0.1), dir=(s, 0, 0), w=0.55, h=0.9)
        ctx.kit.dress(f, mat="hull2", inset="none", edge="none", split=(1, 1), fasteners=False)
        for a in (-0.4, 0.4):
            ctx.kit.fastener(f.at(a, 0.4, 0.03), f.n, size=0.025)
    # top access hatch hanging open on a hinge
    ctx.box((x, 3.55, hz1 + 0.025), (0.9, 0.02, 0.02), mat="dark", name="hatch_rim")
    ang = 55 if k == 0 else (-50 if k == 2 else 25)
    ctx.box((x + 0.3, 3.85, hz1 + 0.04), (0.4, 0.4, 0.04), mat="accent", rot=(0, ang, 0), name="open_hatch")
    ctx.kit.joint((x + 0.1, 3.85, hz1 + 0.04), axis=(0, 1, 0), r=0.03, length=0.4)
    # amber lamp and a small status block
    ctx.kit.light((x + (0.6 if k != 2 else -0.6), 4.1, hz0 + 0.12), normal=(0, 1, 0), r=0.04)
    ctx.box((x - 0.55, 4.1, hz0 + 0.12), (0.18, 0.04, 0.12), mat="stripe", name="engine_tag")


def build(ctx):
    # backplate across the rear of the hull, carrying all three engines
    back = ctx.box((0, 3.15, 2.3), (5.2, 0.4, 2.6), mat="hull2", bevel=0.03, name="backplate")
    ctx.box((0, 3.4, 1.12), (5.0, 0.5, 0.24), mat="dark", bevel=0.02, name="engine_sill")
    ctx.box((0, 3.3, 3.62), (5.0, 0.7, 0.12), mat="hull2", bevel=0.02, name="engine_cap")
    for x in XS:
        ctx.box((x, 3.5, 3.45), (1.7, 0.5, 0.3), mat="dark", bevel=0.02, name="mount_block")
    for k, x in enumerate(XS):
        engine(ctx, x, k)
    # dressed strip above the cowls and the outer cheeks of the backplate
    top = ctx.frame((0, 3.38, 3.38), dir=(0, 1, 0), w=4.6, h=0.4)
    ctx.kit.dress(top, mat="hull2", inset="vent", edge="none", split=(4, 1), fasteners=False)
    # coolant manifold: horizontal header with drops into each cowl
    ctx.kit.pipe([(-2.5, 3.5, 3.5), (2.5, 3.5, 3.5)], r=0.07)
    for x in XS:
        ctx.kit.pipe([(x - 0.3, 3.5, 3.5), (x - 0.3, 3.5, 3.2)], r=0.05)
    # side coolant tanks on the outer cheeks
    for s in (1, -1):
        D.tank(ctx, (s * 2.55, 3.4, 1.9), (0, 0, 1), 0.2, 1.4, straps=2)
        ctx.kit.pipe([(s * 2.55, 3.4, 2.6), (s * 2.55, 3.4, 3.5)], r=0.04)
        ctx.kit.pipe([(s * 2.35, 3.4, 1.4), (s * 1.9, 3.55, 1.5)], r=0.04)
        ctx.box((s * 2.55, 3.4, 1.15), (0.5, 0.5, 0.15), mat="dark", name="tank_foot")
    # hazard flash and numbering on the sill
    D.hazard_stripes(ctx, ctx.frame((0, 3.66, 1.12), dir=(0, 1, 0), w=4.2, h=0.16), n=14, mats=("hazard", "dark"))
    ctx.kit.emblem(ctx.frame((0, 3.66, 1.12), dir=(0, 1, 0), w=0.6, h=0.12))
