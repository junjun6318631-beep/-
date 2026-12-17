"""Zone: turret - faceted welded two-man turret, autocannon with muzzle brake, smoke launchers."""
import math
from hmlib import detail as D

CX, CY = 0.0, -0.3          # turret ring centre
Z0 = 1.95                   # race ring top


def build(ctx):
    kit = ctx.kit
    # ---------- 1. primary forms ----------
    plan = [(-0.55, -1.2), (0.55, -1.2), (0.8, -0.72), (0.8, 0.4), (0.55, 0.65),
            (-0.55, 0.65), (-0.8, 0.4), (-0.8, -0.72)]
    ctx.tube((CX, CY, Z0 + 0.02), 0.93, 0.8, 0.07, mat="dark", name="turret_ring")
    lower = ctx.prism((0, 0, Z0 + 0.25), plan, 0.5, mat="olive2", name="shell_lower")
    upper_plan = [(-0.5, -1.05), (0.5, -1.05), (0.7, -0.62), (0.7, 0.35), (0.5, 0.55),
                  (-0.5, 0.55), (-0.7, 0.35), (-0.7, -0.62)]
    ctx.prism((0, 0, Z0 + 0.66), upper_plan, 0.32, mat="primary", name="shell_upper")
    # roof slab, slightly dished with weld edge
    roof = ctx.frame((0, -0.25, Z0 + 0.83), dir=(0, 0, 1), w=0.9, h=1.3)
    kit.panel(roof, form="slab", thick=0.03)
    kit.edge(roof, "weld")
    # rear bustle (ammo / radio box)
    ctx.box((0, 0.78, 2.3), (1.1, 0.34, 0.55), mat="olive2", taper=(0.96, 0.9), name="bustle")
    # gun mantlet: cast rounded mass in the front slope
    ctx.box((0, -1.32, 2.5), (0.78, 0.26, 0.42), mat="olive", taper=(0.9, 0.9), bevel=0.04, name="mantlet")
    ctx.sphere((0, -1.45, 2.5), 0.2, mat="olive", name="mantlet_boss")
    # autocannon barrel
    ctx.tube((0, -1.9, 2.5), 0.1, 0.07, 0.95, mat="steel", dir=(0, -1, 0), name="barrel_sleeve")
    ctx.cyl((0, -2.9, 2.5), 0.062, 2.0, mat="metal", dir=(0, -1, 0), name="barrel")
    # muzzle brake
    ctx.cyl((0, -4.08, 2.5), 0.105, 0.24, mat="dark", dir=(0, -1, 0), name="muzzle_brake")
    ctx.cyl((0, -3.93, 2.5), 0.08, 0.1, mat="steel", dir=(0, -1, 0), name="muzzle_neck")

    # ---------- 2. secondary forms ----------
    # front slab plates and side plates, dressed in the style
    fl = ctx.frame((-0.69, -0.95, 2.2), dir=(-0.5, -1, 0), w=0.45, h=0.42)
    fr = ctx.frame((0.69, -0.95, 2.2), dir=(0.5, -1, 0), w=0.45, h=0.42)
    kit.dress(fl, inset="none", fasteners=False)
    kit.dress(fr, inset="none", fasteners=False)
    for s in ctx.sides():
        fs = ctx.frame((s * 0.805, -0.15, 2.2), dir=(s, 0, 0), w=1.05, h=0.42)
        kit.dress(fs, inset="none", fasteners=False)
        fu = ctx.frame((s * 0.62, -0.1, 2.82), dir=(s * 0.4, 0, 1), w=0.9, h=0.25)
        kit.edge(ctx.frame((s * 0.72, -0.15, 2.58), dir=(s, 0, 0.3), w=1.0, h=0.2), "weld")
        # rear corner slabs
        rc = ctx.frame((s * 0.7, 0.55, 2.2), dir=(s * 0.7, 0.7, 0), w=0.35, h=0.42)
        kit.dress(rc, inset="none", fasteners=False)
    rear = ctx.frame((0, 0.96, 2.3), dir=(0, 1, 0), w=1.05, h=0.5)
    kit.dress(rear, inset="none", fasteners=False)
    # stencil number on the left side
    kit.emblem(ctx.frame((0.82, 0.18, 2.35), dir=(1, 0, 0), w=0.28, h=0.16))
    # mantlet seam, trunnion pins, canvas-less dust boot
    kit.edge(ctx.face(ctx.box((0, -1.2, 2.5), (0.82, 0.04, 0.46), mat="dark", bevel=0.005, name="mantlet_seat"), "-Y"), "weld")
    for s in ctx.sides():
        kit.joint((s * 0.42, -1.24, 2.5), axis=(1, 0, 0), r=0.04, length=0.12)
        # coaxial machine gun beside the cannon
    ctx.cyl((0.24, -1.8, 2.42), 0.03, 0.9, mat="steel", dir=(0, -1, 0), name="coax_gun")
    ctx.tube((0.24, -1.55, 2.42), 0.05, 0.03, 0.2, mat="dark", dir=(0, -1, 0), name="coax_jacket")
    # barrel details: clamp collars, bore evacuator, brake slots
    for y in (-2.4, -3.2, -3.6):
        ctx.tube((0, y, 2.5), 0.075, 0.06, 0.05, mat="dark", dir=(0, -1, 0), name="barrel_collar")
    ctx.cyl((0, -3.45, 2.5), 0.085, 0.2, mat="steel", dir=(0, -1, 0), name="evacuator")
    # smoke grenade launchers, 4 tubes per side on a bracket
    for s in ctx.sides():
        with ctx.group() as g:
            ctx.box((s * 0.77, -0.78, 2.5), (0.12, 0.38, 0.08), mat="dark", name="smoke_rail")
            for i in range(4):
                ctx.cyl((s * 0.79, -0.66 - i * 0.075, 2.62), 0.03, 0.22, mat="steel",
                        dir=(s * 0.3, -0.25, 1), name="smoke_tube")
        for y in (-0.66, -0.9):
            kit.fastener((s * 0.84, y, 2.5), (s, 0, 0))
    # commander hatch (right side, rear) with periscopes
    hx, hy, hz = -0.35, 0.1, 2.8
    ctx.tube((hx, hy, hz + 0.06), 0.27, 0.21, 0.12, mat="olive", name="hatch_coaming")
    ctx.cyl((hx, hy, hz + 0.14), 0.22, 0.04, mat="primary", name="hatch_lid")
    kit.joint((hx, hy + 0.24, hz + 0.15), axis=(1, 0, 0), r=0.025, length=0.26)
    ctx.cyl((hx, hy, hz + 0.19), 0.04, 0.03, mat="metal", name="lid_handle")
    for k in range(6):
        a = math.radians(-100 + k * 40)
        p = (hx + 0.27 * math.sin(a), hy - 0.27 * math.cos(a), hz + 0.07)
        ctx.box(p, (0.1, 0.05, 0.08), mat="dark", rot=(0, 0, -math.degrees(a)), name="periscope")
        ctx.box((p[0] - 0.026 * math.sin(a), p[1] - 0.026 * math.cos(a), hz + 0.08), (0.07, 0.01, 0.04),
                mat="glass", rot=(0, 0, -math.degrees(a)), bevel=0, name="peri_glass")
    # pintle machine gun at the hatch
    ctx.cyl((hx + 0.3, hy - 0.2, hz + 0.1), 0.02, 0.2, mat="metal", name="mg_post")
    ctx.box((hx + 0.3, hy - 0.5, hz + 0.28), (0.06, 0.5, 0.07), mat="dark", name="mg_body")
    ctx.cyl((hx + 0.3, hy - 0.95, hz + 0.28), 0.018, 0.4, mat="steel", dir=(0, -1, 0), name="mg_barrel")
    # gunner sight head with glass, left front of roof
    ctx.box((0.38, -0.7, 2.93), (0.34, 0.26, 0.2), mat="olive2", taper=(0.9, 0.9), name="sight_box")
    ctx.box((0.38, -0.835, 2.95), (0.2, 0.02, 0.1), mat="glass", bevel=0, name="sight_glass")
    ctx.box((0.38, -0.835, 2.88), (0.12, 0.02, 0.05), mat="glass", bevel=0, name="sight_glass2")
    for s in (1, -1):
        ctx.cyl((s * 0.14 + 0.38, -0.85, 2.95), 0.03, 0.04, mat="dark", dir=(0, -1, 0), name="sight_hood")
    # laser rangefinder housing above the mantlet
    ctx.box((0, -1.1, 2.82), (0.3, 0.2, 0.12), mat="olive2", taper=(0.9, 0.9), name="laser_box")
    ctx.cyl((0, -1.22, 2.82), 0.04, 0.04, mat="glass", dir=(0, -1, 0), name="laser_lens")
    # antenna bases and whips
    for s, h in ((1, 0.55), (-1, 0.45)):
        bx, by = s * 0.55, 0.45
        ctx.cyl((bx, by, 2.84), 0.08, 0.06, mat="dark", name="ant_base")
        ctx.cyl((bx, by, 2.9), 0.04, 0.07, mat="steel", name="ant_mount")
        kit.joint((bx, by, 2.9), axis=(1, 0, 0), r=0.025, length=0.1)
        ctx.between((bx, by, 2.92), (bx, by, 2.92 + h * 0.6), 0.012, mat="steel", name="whip_lower")
        ctx.between((bx, by, 2.92 + h * 0.6), (bx + 0.03 * s, by, 3.28 if h > 0.5 else 3.18), 0.006, mat="steel", name="whip_tip")
    # roof fittings: vents, lifting eyes, exhaust hatch
    kit.vent(ctx.frame((0.4, 0.3, 2.84), dir=(0, 0, 1), w=0.4, h=0.2))
    for s in ctx.sides():
        for y in (-0.8, 0.45):
            ctx.torus((s * 0.6, y, 2.86), 0.045, 0.01, mat="steel", name="lift_eye")
    # tertiary: grab rails, tie-down rings, stowage rail on bustle
    for s in ctx.sides():
        ctx.between((s * 0.83, 0.1, 2.55), (s * 0.83, 0.42, 2.55), 0.012, mat="steel", name="grab_rail")
    D.bolt_ring(ctx, (CX, CY, Z0 + 0.09), (0, 0, 1), 0.87, 8)
    # medium masses: composite cheek blocks, stowage bins, cupola skirt
    for s in ctx.sides():
        ctx.box((s * 0.74, -0.98, 2.2), (0.16, 0.34, 0.4), mat="olive", taper=(0.9, 0.9), rot=(0, 0, s * -28), name="cheek_block")
        ctx.box((s * 0.88, -0.15, 2.2), (0.1, 0.5, 0.36), mat="primary", name="side_applique")
        ctx.box((s * 0.88, 0.32, 2.2), (0.1, 0.4, 0.36), mat="secondary", name="side_applique2")
        ctx.box((s * 0.52, 0.86, 2.62), (0.34, 0.2, 0.26), mat="secondary", name="stowage_bin")
    ctx.box((0, -0.25, 2.55), (0.55, 0.12, 0.1), mat="dark", name="roof_ridge") if False else None
    ctx.box((0.0, 0.9, 2.1), (0.9, 0.1, 0.12), mat="dark", name="bustle_skirt")
    # larger masses: roof armour wedge ahead of the hatches, cast gun shroud, cupola base
    ctx.box((0, -0.82, 2.86), (0.96, 0.5, 0.1), mat="olive2", taper=(0.94, 0.9), name="roof_front_slab")
    ctx.box((0, 0.2, 2.82), (1.1, 0.8, 0.07), mat="primary", name="roof_rear_deck")
    ctx.box((0, -1.5, 2.5), (0.6, 0.3, 0.36), mat="olive2", taper=(0.8, 0.8), name="gun_shroud")
    ctx.cyl((-0.35, 0.1, 2.78), 0.36, 0.1, mat="olive2", name="cupola_base")
    ctx.box((0, -0.3, 2.1), (1.75, 1.0, 0.24), mat="olive2", taper=(0.96, 0.96), name="shell_skirt")

    # panel splits and hatches on the large roof / bustle surfaces
    rd = ctx.frame((0, 0.2, 2.86), dir=(0, 0, 1), w=1.0, h=0.7)
    D.panelize(ctx, rd, 3, 2, mat="olive2", skip={(0, 0), (0, 1)})
    D.hatch(ctx, ctx.frame((0.32, 0.38, 2.88), dir=(0, 0, 1), w=0.36, h=0.3), 0, 0, 0.8, 0.8)
    bt = ctx.frame((0, 0.78, 2.58), dir=(0, 0, 1), w=1.0, h=0.3)
    D.panelize(ctx, bt, 3, 1, mat="primary")
    fs_ = ctx.frame((0, -0.82, 2.915), dir=(0, 0, 1), w=0.8, h=0.4)
    D.panelize(ctx, fs_, 3, 2, mat="primary", skip={(1, 0), (1, 1)})
    for s_ in ctx.sides():
        # straps over the stowage bins
        for dy in (-0.05, 0.05):
            ctx.box((s_ * 0.52, 0.86 + dy, 2.63), (0.36, 0.02, 0.28), mat="dark", bevel=0, name="bin_strap")
        kit.edge(ctx.frame((s_ * 0.52, 0.97, 2.62), dir=(0, 1, 0), w=0.34, h=0.26), "weld")
        kit.vent(ctx.frame((s_ * 0.805, 0.36, 2.2), dir=(s_, 0, 0), w=0.3, h=0.2).offset(0.05))
