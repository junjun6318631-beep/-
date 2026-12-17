"""Zone: cockpit - blunt nose: lower snout, raised cockpit block with square windows, wipers,
floodlights, sensor dish, bumper with tow hooks, antennas, grab rails."""
from hmlib import detail as D

HY = -2.55            # hull front face
NY = -4.75            # snout front
CY = -4.5             # cockpit front
ZL, ZM, ZT = 1.15, 2.05, 2.9
WZ = 2.47


def pnl(ctx, f, mat=None, inset="none", bolts=True):
    r = ctx.kit.dress(f, mat=mat, inset=inset, edge="none", fasteners=False, split=(1, 1))
    if bolts:
        for a in (-0.42, 0.42):
            for b in (-0.38, 0.38):
                ctx.kit.fastener(f.at(a, b, 0.03), f.n, size=0.028)
    return r


def build(ctx):
    # ---------- 1. primary masses ----------
    snout = ctx.box((0, (HY + NY) / 2 - 0.02, (ZL + ZM) / 2), (2.8, HY - NY + 0.04, ZM - ZL), mat="hull2", bevel=0.04, name="snout")
    cab = ctx.box((0, (HY + CY) / 2 - 0.02, (ZM + ZT) / 2 - 0.02), (2.6, HY - CY + 0.04, ZT - ZM + 0.04), mat="hull", bevel=0.04, name="cab")
    ctx.box((0, (HY + CY) / 2 - 0.1, ZT + 0.04), (2.7, HY - CY - 0.1, 0.1), mat="hull2", bevel=0.02, name="cab_roof")   # roof slab
    ctx.box((0, (HY + NY) / 2, ZL - 0.04), (2.5, HY - NY, 0.1), mat="dark", bevel=0.02, name="snout_belly")
    for s in (1, -1):
        ctx.box((s * 1.2, -3.3, 1.55), (0.5, 1.5, 0.5), mat="hull2", bevel=0.03, taper=(0.9, 0.9), name="snout_shoulder")
    ctx.box((0, CY + 0.02, ZM + 0.02), (2.75, 0.55, 0.08), mat="hull2", bevel=0.02, name="cab_sill")      # shelf under windshield
    ctx.box((0, NY + 0.4, ZM + 0.1), (2.4, 0.04, 0.2), mat="stripe", bevel=0.004, name="nose_stripe_top")

    # ---------- 2. secondary: windshield row, panels, bumper ----------
    wf = ctx.frame((0, CY - 0.001, WZ), dir=(0, -1, 0), w=2.5, h=0.62)
    D.trim(ctx, wf, width=0.07, height=0.08, mat="dark")
    for i in range(5):
        x = (i - 2) * 0.46
        fr = ctx.frame((x, CY - 0.04, WZ), dir=(0, -1, 0), w=0.42, h=0.5)
        D.trim(ctx, fr, width=0.045, height=0.06, mat="metal")
        ctx.box((x, CY - 0.03, WZ), (0.34, 0.04, 0.42), mat="glass", bevel=0.01, name="windshield_pane")
    for x in (-0.69, 0.23, 0.69 + 0.46 - 0.69 - 0.46 + 0.0):
        pass
    for x in (-0.69, -0.23, 0.23, 0.69):                                  # mullions
        ctx.box((x, CY - 0.05, WZ), (0.06, 0.07, 0.56), mat="dark", name="mullion")
    # side windows
    for s in (1, -1):
        for y in (-3.95, -3.3):
            sf = ctx.frame((s * 1.3, y, WZ), dir=(s, 0, 0), w=0.4, h=0.42)
            D.trim(ctx, sf, width=0.04, height=0.05, mat="metal")
            ctx.box((s * 1.31, y, WZ), (0.04, 0.32, 0.34), mat="glass", bevel=0.01, name="side_pane")
    # wipers
    for x, a in ((-0.5, 28), (0.35, -28)):
        ctx.box((x, CY - 0.1, 2.24), (0.03, 0.03, 0.44), mat="dark", rot=(0, 0, 0), spin=0, name="wiper_arm")
        ctx.box((x + 0.05 * (1 if a > 0 else -1), CY - 0.13, 2.32), (0.02, 0.025, 0.4), mat="metal", rot=(0, a, 0), name="wiper_blade")
        ctx.cyl((x, CY - 0.07, 2.12), 0.04, 0.06, mat="metal", dir=(0, -1, 0), verts=8, name="wiper_pivot")
    # lower front panels on snout
    pnl(ctx, ctx.frame((-0.7, NY - 0.0, 1.6), dir=(0, -1, 0), w=1.2, h=0.7), mat="hull", inset="grime")
    pnl(ctx, ctx.frame((0.7, NY - 0.0, 1.6), dir=(0, -1, 0), w=1.2, h=0.7), mat="primary", inset="vent")
    # panels on cab sides and snout sides
    for s in (1, -1):
        pnl(ctx, ctx.frame((s * 1.41, -3.2, 1.6), dir=(s, 0, 0), w=1.9, h=0.6), mat="hull", inset="grime")
        pnl(ctx, ctx.frame((s * 1.31, -3.3, 2.15), dir=(s, 0, 0), w=1.4, h=0.18), mat="primary", bolts=False)
        ctx.box((s * 1.41, -3.3, 1.98), (0.04, 1.9, 0.1), mat="stripe", bevel=0.004, name="side_stripe")
    # cab roof panel
    pnl(ctx, ctx.frame((0, -3.4, ZT + 0.1), dir=(0, 0, 1), w=1.6, h=1.0), mat="primary", inset="grime")
    # status lights and emblem on the snout
    ctx.kit.emblem(ctx.frame((0, NY - 0.01, 1.9), dir=(0, -1, 0), w=0.9, h=0.14))
    for x in (-1.2, 1.2):
        ctx.kit.light((x, NY - 0.02, 1.9), normal=(0, -1, 0), r=0.05)

    # ---------- bumper + tow hooks ----------
    ctx.box((0, NY - 0.13, 1.45), (3.0, 0.2, 0.28), mat="dark", bevel=0.03, name="bumper")
    for x in (-1.0, 0.0, 1.0):
        ctx.box((x, NY - 0.24, 1.45), (0.18, 0.04, 0.3), mat="hazard", bevel=0.004, name="bumper_stripe")
    for x in (-1.0, 1.0):
        ctx.box((x, NY - 0.1, 1.45), (0.22, 0.26, 0.34), mat="metal", name="bumper_post")
    for s in (1, -1):
        ctx.tube((s * 0.62, NY - 0.3, 1.42), 0.09, 0.05, 0.08, mat="metal", dir=(0, -1, 0), name="tow_eye")
        ctx.box((s * 0.62, NY - 0.2, 1.42), (0.1, 0.18, 0.1), mat="metal", name="tow_hook_shank")
        ctx.kit.fastener((s * 0.9, NY - 0.23, 1.55), (0, -1, 0), size=0.035)
        ctx.kit.fastener((s * 0.9, NY - 0.23, 1.35), (0, -1, 0), size=0.035)
        ctx.kit.fastener((s * 1.4, NY - 0.23, 1.55), (0, -1, 0), size=0.035)
        ctx.kit.fastener((s * 1.4, NY - 0.23, 1.35), (0, -1, 0), size=0.035)
    # winch
    ctx.cyl((0, NY - 0.24, 1.45), 0.12, 0.1, mat="secondary", dir=(0, -1, 0), verts=10, name="winch_drum")
    # grill vent under bumper
    ctx.kit.vent(ctx.frame((0, NY + 0.0, 1.22), dir=(0, -1, 0), w=1.0, h=0.1).offset(0.01))

    # ---------- floodlights (roof front + snout) ----------
    for x in (-0.85, -0.3, 0.3, 0.85):
        ctx.box((x, CY + 0.15, ZT + 0.12), (0.26, 0.28, 0.18), mat="dark", bevel=0.02, name="flood_housing")
        ctx.cyl((x, CY + 0.0, ZT + 0.13), 0.1, 0.1, mat="metal", dir=(0, -1, 0), verts=10, name="flood_bezel")
        ctx.box((x, CY - 0.06, ZT + 0.13), (0.14, 0.03, 0.14), mat="lamp", name="flood_lens")
    for s in (1, -1):
        ctx.box((s * 1.45, NY + 0.3, 1.75), (0.14, 0.3, 0.3), mat="dark", bevel=0.02, name="headlamp_housing")
        ctx.box((s * 1.45, NY + 0.14, 1.75), (0.1, 0.03, 0.2), mat="lamp", name="headlamp_lens")

    # ---------- sensor dish ----------
    bx, by = -0.75, -3.0
    ctx.cyl((bx, by, ZT + 0.1), 0.17, 0.1, mat="dark", verts=8, name="dish_base")
    ctx.cyl((bx, by, ZT + 0.17), 0.05, 0.14, mat="metal", verts=8, name="dish_mast")
    ctx.box((bx, by, ZT + 0.24), (0.16, 0.12, 0.07), mat="dark", name="dish_yoke")
    ctx.sphere((bx, by - 0.06, ZT + 0.25), 0.15, hemi=True, mat="primary", dir=(0, -1, 0.35), verts=14, name="dish_bowl")
    ctx.cyl((bx, by - 0.05, ZT + 0.27), 0.015, 0.2, mat="metal", dir=(0, -1, 0.35), verts=6, name="dish_feed")
    ctx.sphere((bx, by - 0.22, ZT + 0.31), 0.03, mat="accent", name="dish_feedhorn")
    ctx.box((bx + 0.38, by, ZT + 0.1), (0.3, 0.3, 0.12), mat="secondary", bevel=0.02, name="sensor_box")
    ctx.kit.vent(ctx.frame((bx + 0.38, by - 0.151, ZT + 0.1), dir=(0, -1, 0), w=0.22, h=0.07))
    # beacon
    ctx.cyl((0.9, -3.0, ZT + 0.16), 0.09, 0.1, mat="dark", verts=8, name="beacon_base")
    ctx.cyl((0.9, -3.0, ZT + 0.24), 0.075, 0.1, mat="glow", verts=8, name="beacon_lens")
    # junction box + hatch
    D.hatch(ctx, ctx.frame((0.3, -3.2, ZT + 0.11), dir=(0, 0, 1), w=0.5, h=0.4), 0, 0, 0.5, 0.4)

    # ---------- antennas (leaning out and back, under the zone ceiling) ----------
    ctx.cyl((1.1, -3.1, ZT + 0.1), 0.05, 0.08, mat="dark", verts=8, name="whip_base")
    ctx.between((1.1, -3.1, ZT + 0.1), (1.6, -2.55, ZT + 0.38), 0.012, mat="metal", name="whip_antenna")
    ctx.sphere((1.6, -2.55, ZT + 0.38), 0.02, mat="accent", name="whip_tip")
    ctx.cyl((-1.15, -2.8, ZT + 0.1), 0.04, 0.08, mat="dark", verts=8, name="whip2_base")
    ctx.between((-1.15, -2.8, ZT + 0.1), (-1.6, -2.4, ZT + 0.38), 0.01, mat="metal", name="whip2")
    D.antenna(ctx, (0.5, -2.75, ZT + 0.08), (0.3, 0.6, 1), length=0.3, segments=3)

    # ---------- grab rails + handholds ----------
    for s in (1, -1):
        for y in (-3.7, -2.7):
            ctx.box((s * 1.47, y, 2.05), (0.1, 0.06, 0.06), mat="metal", name="rail_post")
        ctx.box((s * 1.52, -3.2, 2.05), (0.05, 1.1, 0.05), mat="accent", name="side_grab_rail")
        ctx.between((s * 1.52, -3.7, 2.05), (s * 1.52, -3.7, 2.05), 0.001, mat="metal", name="x") if False else None
    for x in (-0.9, 0.9):
        ctx.box((x, CY - 0.1, 2.05), (0.06, 0.1, 0.06), mat="metal", name="step_post")
    ctx.box((0, CY - 0.18, 2.05), (2.0, 0.05, 0.05), mat="accent", name="front_rail")
    # boarding steps on snout side
    for z in (1.4, 1.7):
        ctx.box((1.46, -2.9, z), (0.12, 0.35, 0.05), mat="metal", name="foot_step")
        ctx.box((-1.46, -2.9, z), (0.12, 0.35, 0.05), mat="metal", name="foot_step")
    # pipe runs along the snout sides and roof
    for s in (1, -1):
        ctx.kit.pipe([(s * 1.47, -2.65, 1.3), (s * 1.47, -4.2, 1.3), (s * 1.47, -4.4, 1.4)], r=0.035)
    ctx.kit.pipe([(-0.2, -2.65, ZT + 0.12), (-0.2, -3.0, ZT + 0.12), (0.0, -3.0, ZT + 0.12)], r=0.03)
    ctx.kit.pipe([(0.6, -3.3, ZT + 0.12), (0.6, -3.8, ZT + 0.12)], r=0.025)
