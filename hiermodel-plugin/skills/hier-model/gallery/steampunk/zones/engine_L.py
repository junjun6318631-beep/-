"""Zone: engine_L - left steam engine pod on an outrigger truss arm (steampunk)."""
import math
from hmlib import detail as D

CX, CZ = 4.0, 2.9          # nacelle axis (runs along Y)
Y0, Y1 = -0.8, 2.0         # nacelle extent
R = 0.55


def build(ctx):
    kit = ctx.kit
    # ---------------- 1. primary forms ----------------
    # nacelle: brass boiler hull, lathed along Y with a rounded nose and a tapered tail
    ctx.lathe((CX, 0.35, CZ), [(0, -1.65), (0.2, -1.62), (0.38, -1.5), (0.5, -1.32), (R, -1.05),
                               (R, 1.4), (0.5, 1.5), (0.4, 1.6), (0, 1.65)],
              mat="brass", dir=(0, 1, 0), smooth=3, name="nacelle")
    # rear gear housing and prop shaft
    ctx.cyl((CX, 2.15, CZ), 0.26, 0.3, mat="iron", dir=(0, 1, 0), name="gearbox")
    ctx.cyl((CX, 2.4, CZ), 0.07, 0.4, mat="metal", dir=(0, 1, 0), name="prop_shaft")

    # outrigger truss arm: two lattice girders (upper and lower) from the gondola to the nacelle
    for z in (2.74, 3.06):
        D.truss(ctx, (1.55, 0.5, z), (3.5, 0.5, z), width=0.5, n=5, r=0.035, mat="iron", up=(0, 0, 1))
    # nacelle saddle: wooden cradle blocks plus a leather-padded strap
    ctx.box((3.45, 0.5, CZ), (0.3, 0.7, 0.55), mat="wood", name="cradle")
    ctx.box((2.5, 0.5, CZ), (1.9, 0.34, 0.16), mat="iron", name="arm_spine")
    for sz in (1, -1):
        ctx.prism((3.35, 0.5, CZ + sz * 0.3), [(0, 0), (-0.55, 0), (0, sz * 0.3)], 0.3, mat="iron",
                  dir=(0, 1, 0), name="gusset")
    # gondola-end bracket plate with its corner bolts
    f = ctx.frame((1.6, 0.5, CZ), dir=(-1, 0, 0), w=0.72, h=0.6)
    kit.panel(f, mat="copper")
    for du in (-0.3, 0.3):
        for dv in (-0.24, 0.24):
            kit.fastener(f.at_abs(du, dv, 0.03), f.n, size=0.03)
    ctx.box((1.75, 0.5, CZ), (0.3, 0.64, 0.5), mat="iron", name="arm_root")

    # ---------------- propeller (faces aft, +Y) ----------------
    PY = 2.5
    ctx.sphere((CX, PY - 0.15, CZ), 0.17, mat="brass", hemi=True, dir=(0, -1, 0), name="hub_back")
    kit.joint((CX, PY, CZ), axis=(0, 1, 0), r=0.19, length=0.16)
    ctx.sphere((CX, PY + 0.06, CZ), 0.14, mat="brass", hemi=True, dir=(0, 1, 0), name="spinner")
    blade = [(-0.07, 0.17), (-0.13, 0.5), (-0.155, 0.9), (-0.1, 1.17), (0.1, 1.17), (0.155, 0.9),
             (0.13, 0.5), (0.07, 0.17)]
    with ctx.group() as g:
        ctx.prism((CX, PY, CZ), blade, 0.12, mat="wood", dir=(0, 1, 0), name="blade")
        ctx.box((CX, PY, CZ + 1.14), (0.22, 0.14, 0.1), mat="brass", name="tip_cap")
        ctx.box((CX, PY, CZ + 0.3), (0.2, 0.15, 0.08), mat="brass", name="root_clamp")
        ctx.box((CX, PY, CZ + 0.68), (0.27, 0.13, 0.04), mat="copper", name="blade_band")
        ctx.cyl((CX, PY + 0.08, CZ + 0.3), 0.015, 0.02, mat="brass", dir=(0, 1, 0), name="clamp_bolt")
    ctx.radial(g, 4, axis=(0, 1, 0), center=(CX, PY, CZ))

    # ---------------- 2. secondary forms ----------------
    # rivet bands (brass) round the nacelle, leather straps between them
    bands = [-0.35, 0.3, 0.95]
    for y in bands:
        ctx.torus((CX, y, CZ), R + 0.01, 0.028, mat="copper", dir=(0, 1, 0), name="band")
        with ctx.group() as g:
            kit.fastener((CX, y, CZ + R + 0.035), (0, 0, 1), size=0.02)
        ctx.radial(g, 6, axis=(0, 1, 0), center=(CX, y, CZ))
    for y in (0.0, 0.62):
        ctx.torus((CX, y, CZ), R + 0.012, 0.018, mat="leather", dir=(0, 1, 0), name="strap")
    # nose: brass collar, glass headlamp
    ctx.torus((CX, -1.02, CZ), 0.47, 0.03, mat="brass", dir=(0, 1, 0), name="nose_ring")
    kit.light((CX, -1.3, CZ), normal=(0, -1, 0), r=0.12)
    ctx.torus((CX, -1.25, CZ), 0.15, 0.015, mat="copper", dir=(0, 1, 0), name="lamp_rim")
    # riveted access panel (full kit dress) on the inboard flank, gear emblem behind it
    kit.dress(ctx.frame((CX - 0.525, -0.1, CZ), dir=(-1, 0, 0), w=0.5, h=0.34), mat="copper", edge="none", fasteners=False)
    kit.emblem(ctx.frame((CX - 0.535, 1.0, CZ), dir=(-1, 0, 0), w=0.36, h=0.36))
    kit.panel(ctx.frame((CX + 0.525, 1.55, CZ), dir=(1, 0, 0), w=0.4, h=0.3), mat="copper")
    # pistons on the outboard side: three cylinders on a steam chest, rods to a flywheel
    xo = CX + 0.66
    ctx.box((xo - 0.08, -0.1, CZ), (0.2, 1.05, 0.62), mat="iron", name="steam_chest")
    for z in (CZ - 0.15, CZ + 0.15):
        D.piston(ctx, (xo + 0.04, -0.56, z), (xo + 0.04, 0.5, z), 0.05, mat="brass", rod_mat="metal")
    ctx.box((xo + 0.04, 0.52, CZ), (0.08, 0.1, 0.5), mat="iron", name="crosshead")
    # flywheel with crank (axis along X)
    fx = xo + 0.12
    ctx.torus((fx, 0.95, CZ), 0.26, 0.035, mat="iron", dir=(1, 0, 0), name="flywheel_rim")
    ctx.cyl((fx, 0.95, CZ), 0.05, 0.1, mat="brass", dir=(1, 0, 0), name="flywheel_hub")
    for k in range(4):
        a = k * math.pi / 4 + 0.3
        ctx.between((fx, 0.95, CZ), (fx, 0.95 + 0.26 * math.cos(a), CZ + 0.26 * math.sin(a)), 0.012,
                    mat="iron", name="spoke")
    ctx.between((fx, 0.52, CZ), (fx, 0.95 + 0.17, CZ + 0.0), 0.014, mat="metal", name="crank_rod")

    # ---------------- exhaust pipes and cooling coil ----------------
    for x, y in ((CX - 0.18, 0.2), (CX + 0.28, 1.0)):
        kit.pipe([(x, y, CZ + R - 0.04), (x, y, CZ + R + 0.4), (x + 0.05, y + 0.12, CZ + R + 0.62)], r=0.05)
        ctx.cyl((x + 0.06, y + 0.14, CZ + R + 0.67), 0.075, 0.1, mat="iron", r2=0.05, dir=(0.4, 0.4, 1),
                name="exhaust_cap")
    # side exhaust manifold along the nacelle bottom
    kit.pipe([(CX + 0.2, -0.5, CZ - R + 0.02), (CX + 0.2, -0.5, CZ - R - 0.18), (CX + 0.2, 1.3, CZ - R - 0.18),
              (CX + 0.2, 1.6, CZ - R - 0.05)], r=0.045)
    # cooling coil: one lofted copper helix round the tail of the nacelle
    path = []
    turns, n = 6, 6 * 10
    for i in range(n + 1):
        t = i / n
        a = t * turns * 2 * math.pi
        path.append((CX + (R + 0.07) * math.cos(a), 1.25 + 0.65 * t, CZ + (R + 0.07) * math.sin(a)))
    circ = [(0.03 * math.cos(k * math.pi / 4), 0.03 * math.sin(k * math.pi / 4)) for k in range(8)]
    ctx.loft(path, circ, mat="copper", samples=1, name="cooling_coil")
    kit.pipe([(CX + R + 0.07, 1.25, CZ), (CX + R + 0.2, 1.1, CZ + 0.1), (CX + R + 0.2, 0.7, CZ + 0.3)], r=0.025)

    # ---------------- 3. tertiary detail ----------------
    # gauges on the front of the arm side and top of the hull
    for k, (gx, gy, gz) in enumerate(((CX - 0.33, -0.45, CZ + 0.42), (CX + 0.12, -0.45, CZ + 0.5))):
        n = (gx - CX, 0.0, gz - CZ)
        ctx.cyl((gx, gy, gz), 0.09, 0.05, mat="brass", dir=n, name="gauge_body")
        ctx.cyl((gx + n[0] * 0.07, gy, gz + n[2] * 0.07), 0.07, 0.01, mat="glass", dir=n, name="gauge_face")
        ctx.torus((gx + n[0] * 0.075, gy, gz + n[2] * 0.075), 0.08, 0.008, mat="copper", dir=n, name="gauge_bezel")
    # steam valves with hand wheels on the pipes
    for x, y in ((CX - 0.18, 0.2), (CX + 0.28, 1.0)):
        ctx.cyl((x, y, CZ + R + 0.22), 0.07, 0.07, mat="brass", name="valve_body")
        ctx.torus((x, y, CZ + R + 0.3), 0.06, 0.01, mat="iron", name="valve_wheel")
    # steam vents on the hull
    ctx.cyl((CX, 0.6, CZ + R + 0.02), 0.2, 0.14, mat="brass", name="steam_dome")
    ctx.sphere((CX, 0.6, CZ + R + 0.09), 0.2, mat="copper", hemi=True, name="steam_dome_cap")
    ctx.torus((CX, 0.6, CZ + R + 0.03), 0.205, 0.02, mat="copper", name="dome_ring")
    fv = ctx.frame((CX + 0.525, 1.55, CZ), dir=(1, 0, 0), w=0.34, h=0.24)
    kit.vent(fv.offset(kit.thick(fv)))
    kit.vent(ctx.frame((CX + 0.52, 2.15, CZ + 0.0), dir=(1, 0, 0), w=0.0 + 0.2, h=0.2)) if False else None
    # bracing stays between arm and nacelle
    ctx.between((1.75, 0.5, 3.3), (3.55, 0.5, 3.12), 0.03, mat="iron", name="stay")
    ctx.between((1.75, 0.5, 2.5), (3.55, 0.5, 2.68), 0.03, mat="iron", name="stay")
    # rivet row along the arm girders and flange bolts at the nacelle collar
    for z in (2.74, 3.06):
        D.rivet_line(ctx, (1.7, 0.25, z + 0.03), (3.4, 0.25, z + 0.03), 6, r=0.012, normal=(0, -1, 0), mat="brass")
    # nav lamp on the nose side, steam whistle
    ctx.sphere((CX + 0.0, -0.3, CZ - R - 0.02), 0.04, mat="lamp", name="nav_lamp")
    ctx.cyl((CX - 0.3, 0.1, CZ + R + 0.05), 0.04, 0.2, mat="brass", name="whistle")
