"""Zone: wheels_L - art deco streamliner left running gear."""
import math
from mathutils import Vector
from hmlib import detail as D

X = 1.2            # wheel centre line (rail centre)
TREAD = 0.343      # rail head top, 4 mm sunk for contact
AX = (1, 0, 0)


def wheel(ctx, y, r, spokes, w=0.15, crank=None, counter=False, big=False, tag="drv"):
    """One spoked wheel with its centre on the rail; returns nothing (parts collected by caller)."""
    cz = TREAD + r
    c = (X, y, cz)
    # tyre, chrome rim band, inner web and hub
    ctx.tube(c, r, r - 0.07, w, mat="dark", dir=AX, verts=48, name=tag + "_tyre")
    ctx.tube((X + w * 0.28, y, cz), r - 0.01, r - 0.09, w * 0.46, mat="chrome", dir=AX,
             verts=48, name=tag + "_rim")
    if big:
        ctx.cyl((X, y, cz), r - 0.08, 0.04, mat="body2", dir=AX, verts=40, name=tag + "_web")
    hub = ctx.cyl((X, y, cz), r * 0.27, w * 0.9, mat="metal", dir=AX, verts=24, name=tag + "_hub")
    if big:
        ctx.cyl((X + w * 0.5, y, cz), r * 0.17, 0.03, mat="chrome", dir=AX, verts=24,
                name=tag + "_cap")
    # spokes: tapered gold blades
    with ctx.group() as sp:
        L = r - 0.09 - r * 0.2
        ctx.box((X + 0.015, y, cz + r * 0.2 + L / 2), (0.05, 0.06 if r > 0.5 else 0.045, L),
                mat="accent", taper=(0.7, 0.7), name=tag + "_spoke")
    ctx.radial(sp, spokes, axis=AX, center=c)
    if counter:
        # crescent counterweight on the opposite side to the crank
        a = math.radians(crank + 180)
        p = (X + 0.04, y + math.cos(a) * r * 0.55, cz + math.sin(a) * r * 0.55)
        ctx.prism(p, [(-0.2, -0.05), (-0.12, 0.09), (0.12, 0.09), (0.2, -0.05)],
                  0.03, mat="chrome", dir=AX, spin=crank + 90 - 90, name=tag + "_counterweight")


def build(ctx):
    DRV_R, PONY_R, TRL_R = 0.8, 0.38, 0.46
    drv_y = [-2.0, 0.25, 2.5]
    pony_y = [-5.0, -3.95]
    trl_y = [4.1, 5.0]
    cz = TREAD + DRV_R
    ROD_X = 1.42
    CR = 0.27
    ang = 35.0

    # --- 1. primary: driving wheels (built once, copied)
    with ctx.group() as dw:
        wheel(ctx, drv_y[0], DRV_R, 10, crank=ang, counter=True, big=True)
    ctx.copy(dw, move=(0, drv_y[1] - drv_y[0], 0))
    ctx.copy(dw, move=(0, drv_y[2] - drv_y[0], 0))
    # pony truck and trailing wheels
    with ctx.group() as pw:
        wheel(ctx, pony_y[0], PONY_R, 6, w=0.13, tag="pony")
    ctx.copy(pw, move=(0, pony_y[1] - pony_y[0], 0))
    with ctx.group() as tw:
        wheel(ctx, trl_y[0], TRL_R, 8, w=0.13, tag="trail")
    ctx.copy(tw, move=(0, trl_y[1] - trl_y[0], 0))

    # axle stubs toward the frame
    for y in drv_y:
        ctx.cyl((0.85, y, TREAD + DRV_R), 0.06, 0.3, mat="metal", dir=AX, name="axle")

    # --- 2. frame bars behind the wheels, chrome speed line along the frame
    ctx.box((1.0, 0.0, 1.0), (0.1, 9.4, 0.3), mat="body2", name="frame_bar")
    ctx.box((1.055, 0.0, 1.1), (0.012, 9.4, 0.025), mat="chrome", name="frame_line")
    ctx.box((1.055, 0.0, 0.93), (0.012, 9.4, 0.02), mat="accent", name="frame_line_gold")
    for y0, y1, z in [(pony_y[0], pony_y[1], TREAD + PONY_R), (trl_y[0], trl_y[1], TREAD + TRL_R)]:
        ym = (y0 + y1) / 2
        ctx.box((1.0, ym, z + 0.12), (0.08, abs(y1 - y0) + 0.6, 0.12), mat="body2", name="truck_frame")
        ctx.box((1.045, ym, z + 0.12), (0.012, abs(y1 - y0) + 0.6, 0.02), mat="chrome", name="truck_line")
        for y in (y0, y1):
            ctx.between((0.9, y, z), (1.0, y, z + 0.12), 0.03, mat="chrome", name="spring_hanger")
    # dressed cheek plates in the gaps between the drivers, stepped with flutes in the kit
    for yc in ((drv_y[0] + drv_y[1]) / 2, (drv_y[1] + drv_y[2]) / 2):
        pl = ctx.frame((1.06, yc, 1.0), dir=(1, 0, 0), w=0.45, h=0.34)
        ctx.kit.dress(pl, inset="none")

    # --- crank pins, side rods, main rod
    a = math.radians(ang)
    pins = []
    for y in drv_y:
        p = Vector((ROD_X, y + math.cos(a) * CR, cz + math.sin(a) * CR))
        pins.append(p)
        ctx.cyl(p, 0.06, 0.06, mat="chrome", dir=AX, name="crank_boss")
        ctx.cyl((ROD_X - 0.05, p.y, p.z), 0.035, 0.1, mat="metal", dir=AX, name="crank_pin")
    for i in range(2):
        p, q = pins[i], pins[i + 1]
        mid = (p + q) / 2
        ctx.box(mid + Vector((0.02, 0, 0)), (0.03, 0.07, (q - p).length - 0.08), mat="chrome",
                dir=(q - p), name="side_rod")
        ctx.box(mid + Vector((0.045, 0, 0)), (0.012, 0.025, (q - p).length - 0.2),
                mat="accent", dir=(q - p), name="rod_flute")
    # cylinder, crosshead, guides
    cy = -3.0
    ctx.cyl((1.5, cy - 0.15, cz), 0.19, 0.62, mat="body", dir=(0, 1, 0), name="cylinder")
    for dy in (-0.45, -0.13):
        ctx.tube((1.5, cy + dy + 0.0, cz), 0.2, 0.16, 0.05, mat="chrome", dir=(0, 1, 0), name="cyl_band")
    ctx.cyl((1.5, cy - 0.5, cz), 0.2, 0.06, mat="accent", dir=(0, 1, 0), r2=0.12, name="cyl_cap")
    ctx.cyl((1.5, cy - 0.58, cz), 0.07, 0.1, mat="chrome", dir=(0, 1, 0), r2=0.03, name="cyl_nose")
    ctx.between((1.5, cy + 0.15, cz), (1.5, -2.55, cz), 0.045, mat="chrome", name="piston_rod")
    for dz in (-0.07, 0.07):
        ctx.box((1.5, -2.8, cz + dz), (0.03, 0.55, 0.025), mat="metal", name="guide_bar")
    cross = ctx.box((1.5, -2.55, cz), (0.07, 0.12, 0.2), mat="chrome", name="crosshead")
    ctx.box((1.5, -2.8, cz), (0.07, 0.04, 0.2), mat="body2", name="guide_yoke")
    pm = pins[1]
    ctx.box(Vector((1.46, (-2.55 + pm.y) / 2, (cz + pm.z) / 2)),
            (0.035, 0.09, (pm - Vector((1.46, -2.55, cz))).length - 0.08), mat="chrome",
            dir=(pm - Vector((1.46, -2.55, cz))), name="main_rod")
    ctx.cyl((1.48, pm.y, pm.z), 0.045, 0.05, mat="accent", dir=AX, name="main_rod_boss")

    ctx.kit.dress(ctx.frame((1.4, cy - 0.15, cz + 0.28 - 0.0), dir=(1, 0, 0), w=0.5, h=0.18))
    ctx.kit.emblem(ctx.frame((X + 0.09, drv_y[1], cz), dir=(1, 0, 0), w=0.3, h=0.3))
    # valve gear: eccentric crank, radius rod, combination lever
    ecc = Vector((1.46, drv_y[1] + 0.08, cz - 0.2))
    ctx.cyl(ecc, 0.05, 0.03, mat="accent", dir=AX, name="eccentric")
    ctx.between(ecc, (1.46, -1.1, cz + 0.42), 0.014, mat="chrome", name="eccentric_rod")
    ctx.between((1.46, -1.1, cz + 0.42), (1.46, -2.5, cz + 0.28), 0.014, mat="chrome", name="radius_rod")
    ctx.between((1.5, -2.55, cz + 0.1), (1.5, -2.55, cz + 0.5), 0.012, mat="chrome", name="comb_lever")
    ctx.kit.joint((1.46, -1.1, cz + 0.42), axis=AX, r=0.035)
    ctx.kit.joint((1.5, -2.55, cz + 0.5), axis=AX, r=0.03)
    ctx.kit.pipe([(1.62, cy - 0.1, cz + 0.17), (1.66, cy + 0.0, cz + 0.45),
                  (1.66, cy + 0.5, cz + 0.62)], r=0.02)

    # brake shoes and hangers, behind each driver
    a2 = math.radians(215)
    d = Vector((0, math.cos(a2), math.sin(a2)))
    for y in drv_y:
        pos = Vector((X - 0.02, y, cz)) + d * (DRV_R + 0.05)
        ctx.box(pos, (0.1, 0.22, 0.05), mat="dark", dir=d, name="brake_shoe")
        ctx.between(pos + d * 0.03, Vector((1.0, y - 0.2, cz - 0.25)), 0.015, mat="metal",
                    name="brake_hanger")
