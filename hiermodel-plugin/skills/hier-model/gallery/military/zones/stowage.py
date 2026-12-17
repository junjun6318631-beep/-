"""Zone: stowage - rear deck load of the APC (tarp roll, jerry cans, ammo boxes, spare track,
spare road wheel, tools on clips, cargo net, exhaust with heat shield)."""
import math
from hmlib import detail as D


def build(ctx):
    kit = ctx.kit
    hit = ctx.surface_top(0.0, 2.0)
    Z0 = hit[0][2] if hit else 1.875         # deck top
    Z = 1.95                                 # stowage floor: skid beams lift everything onto the zone floor
    for bx in (0.82, 0.22, -0.14, -0.87):
        ctx.box((bx, 2.2, Z0 + (Z - Z0) / 2), (0.08, 2.1, Z - Z0), mat="dark", bevel=0.005, name="skid_beam")

    # ---------------------------------------------------------------- jerry can (built once)
    def make_can(x, y, mat, rot_z=0):
        with ctx.group() as g:
            ctx.box((x, y, Z + 0.225), (0.16, 0.34, 0.44), mat=mat, bevel=0.012, name="jerrycan")
            # pressed X ribs on the big face
            for s_ in (1, -1):
                ctx.box((x + s_ * 0.083, y, Z + 0.225), (0.006, 0.30, 0.012), mat="dark", rot=(s_ * 38, 0, 0), bevel=0, name="can_rib")
            ctx.cyl((x, y - 0.1, Z + 0.49), 0.035, 0.05, mat="steel", name="can_spout")
            ctx.cyl((x, y - 0.1, Z + 0.52), 0.045, 0.02, mat="dark", name="can_cap")
            ctx.box((x, y + 0.08, Z + 0.485), (0.03, 0.12, 0.05), mat="steel", bevel=0, name="can_handle")
        return g

    # ---------------------------------------------------------------- left rack: 3 cans + spare wheel
    rx = 0.82
    for i, yy in enumerate((1.4, 1.78, 2.16)):
        make_can(rx, yy, "olive" if i != 1 else "secondary")
    # rack frame: floor rails, end posts, two retaining bars, strap
    for yy in (1.17, 2.39):
        ctx.box((rx, yy, Z + 0.25), (0.22, 0.04, 0.5), mat="olive2", name="rack_post")
        kit.fastener((rx + 0.115, yy, Z + 0.4), (1, 0, 0))
        kit.fastener((rx + 0.115, yy, Z + 0.1), (1, 0, 0))
    for xx in (rx - 0.1, rx + 0.1):
        ctx.box((xx, 1.78, Z + 0.025), (0.03, 1.24, 0.05), mat="dark", name="rack_rail")
    for zz in (Z + 0.12, Z + 0.4):
        ctx.between((rx + 0.1, 1.17, zz), (rx + 0.1, 2.39, zz), 0.012, mat="steel")
    ctx.box((rx, 1.78, Z + 0.5), (0.2, 1.26, 0.025), mat="olive2", name="rack_top")
    kit.joint((rx + 0.1, 1.17, Z + 0.46), axis=(0, 1, 0), r=0.014, length=0.09)
    # spare road wheel standing on the deck, held by chocks and a strap
    wy = 2.64
    D.wheel(ctx, (rx, wy, Z + 0.34), (1, 0, 0), 0.34, 0.18, spokes=6)
    ctx.cyl((rx + 0.1, wy, Z + 0.34), 0.08, 0.03, mat="steel", dir=(1, 0, 0), name="wheel_nut")
    for s_ in (1, -1):
        ctx.box((rx, wy + s_ * 0.2, Z + 0.04), (0.2, 0.09, 0.08), mat="olive2", rot=(s_ * -25, 0, 0), name="wheel_chock")
    ctx.torus((rx, wy, Z + 0.34), 0.345, 0.011, mat="dark", rot=(0, 90, 0), minor=6, name="wheel_strap")
    ctx.box((rx, wy - 0.34, Z + 0.34), (0.06, 0.03, 0.05), mat="steel", name="strap_buckle")

    # ---------------------------------------------------------------- ammo boxes (2 columns x 2 high)
    ax_ = 0.22
    for yy in (1.4, 1.85):
        for k in range(2):
            zc = Z + 0.15 + k * 0.3
            ctx.box((ax_, yy, zc), (0.44, 0.42, 0.3), mat="olive2" if k == 0 else "olive", bevel=0.008, name="ammo_box")
            if k == 1:
                lid = ctx.frame((ax_, yy, zc + 0.15), dir=(0, 0, 1), w=0.4, h=0.38)
                kit.panel(lid, form="slab", thick=0.012)
                kit.edge(lid, "weld")
            ctx.box((ax_ - 0.22, yy, zc), (0.012, 0.16, 0.04), mat="steel", bevel=0, name="box_hasp")
            ctx.box((ax_ + 0.22, yy, zc), (0.012, 0.16, 0.04), mat="steel", bevel=0, name="box_handle")
    kit.emblem(ctx.frame((ax_, 1.4, Z + 0.613), dir=(0, 0, 1), w=0.2, h=0.1))
    ctx.box((ax_ - 0.223, 1.85, Z + 0.45), (0.006, 0.2, 0.05), mat="mark", bevel=0, name="box_stencil")
    ctx.box((ax_ - 0.223, 1.4, Z + 0.15), (0.006, 0.2, 0.05), mat="accent", bevel=0, name="box_stencil")

    # cargo net over the ammo boxes: ropes along and across, hooks to the deck
    zt = Z + 0.6 + 0.018
    xs = [ax_ - 0.14, ax_, ax_ + 0.14]
    ys = [1.22, 1.4, 1.62, 1.85, 2.05]
    for xx in xs:
        ctx.between((xx, 1.18, zt), (xx, 2.08, zt), 0.007, mat="dark")
    for yy in ys:
        ctx.between((ax_ - 0.23, yy, zt), (ax_ + 0.23, yy, zt), 0.007, mat="dark")
    for yy in (1.18, 2.08):
        for sg in (1, -1):
            ctx.between((ax_ + sg * 0.23, yy, zt), (ax_ + sg * 0.26, yy, Z + 0.02), 0.007, mat="dark")
            ctx.torus((ax_ + sg * 0.26, yy, Z + 0.015), 0.025, 0.007, mat="steel", minor=5, name="net_ring")

    # ---------------------------------------------------------------- tools on clips (centre strip)
    tx = -0.2
    # shovel: long handle + D grip + blade
    ctx.between((tx, 1.25, Z + 0.07), (tx, 2.3, Z + 0.07), 0.016, mat="secondary", name="shovel_handle")
    ctx.torus((tx, 1.23, Z + 0.09), 0.04, 0.01, mat="steel", rot=(90, 0, 0), minor=5, name="shovel_grip")
    ctx.prism((tx, 2.47, Z + 0.07), [(-0.1, -0.16), (0.1, -0.16), (0.11, 0.08), (0, 0.16), (-0.11, 0.08)], 0.012, mat="steel", rot=(0, 0, 0), name="shovel_blade")
    ctx.box((tx, 2.31, Z + 0.07), (0.05, 0.05, 0.04), mat="steel", name="shovel_socket")
    # pickaxe: handle + double-pointed head
    px = tx + 0.14
    ctx.between((px, 1.35, Z + 0.07), (px, 2.4, Z + 0.07), 0.016, mat="secondary", name="pick_handle")
    ctx.box((px, 2.4, Z + 0.07), (0.05, 0.06, 0.05), mat="steel", name="pick_eye")
    ctx.cyl((px - 0.13, 2.4, Z + 0.07), 0.02, 0.2, mat="steel", r2=0.004, dir=(-1, 0, 0), name="pick_point")
    ctx.cyl((px + 0.13, 2.4, Z + 0.07), 0.02, 0.2, mat="steel", r2=0.004, dir=(1, 0, 0), name="pick_point")
    for yy in (1.6, 2.1):
        for xx in (tx, px):
            ctx.box((xx, yy, Z + 0.035), (0.05, 0.05, 0.07), mat="dark", name="tool_clip_base")
        ctx.box(((tx + px) / 2, yy, Z + 0.1), (0.2, 0.025, 0.025), mat="steel", name="tool_clip_strap")
        kit.joint((px + 0.1, yy, Z + 0.1), axis=(0, 1, 0), r=0.012, length=0.04)

    # ---------------------------------------------------------------- spare track section
    ty = 2.7
    with ctx.group() as link:
        ctx.box((-0.5, ty, Z + 0.06), (0.15, 0.22, 0.022), mat="track", name="track_link")
        ctx.box((-0.5, ty - 0.075, Z + 0.078), (0.14, 0.018, 0.016), mat="steel", bevel=0, name="track_grouser")
        ctx.cyl((-0.425, ty, Z + 0.06), 0.012, 0.24, mat="steel", dir=(0, 1, 0), name="track_pin")
    ctx.array(link, 7, move=(0.155, 0, 0))
    ctx.box((-0.55, ty, Z + 0.025), (0.08, 0.3, 0.05), mat="dark", name="track_chock")
    ctx.box((0.45, ty, Z + 0.025), (0.08, 0.3, 0.05), mat="dark", name="track_chock")
    ctx.torus((-0.05, ty, Z + 0.075), 0.12, 0.009, mat="dark", rot=(0, 90, 0), minor=5, name="track_strap")

    # ---------------------------------------------------------------- tarp roll across the rear
    tyy, tr = 3.1, 0.23
    ctx.cyl((0.0, tyy, Z + tr + 0.015), tr, 1.8, mat="secondary", dir=(1, 0, 0), verts=14, name="tarp_roll")
    for s_ in (1, -1):
        ctx.cyl((s_ * 0.905, tyy, Z + tr + 0.015), tr * 0.75, 0.02, mat="olive2", dir=(1, 0, 0), name="tarp_end")
    for xx in (-0.65, -0.22, 0.22, 0.65):
        ctx.torus((xx, tyy, Z + tr + 0.015), tr + 0.006, 0.011, mat="dark", rot=(0, 90, 0), minor=5, name="tarp_strap")
        ctx.box((xx, tyy - tr - 0.005, Z + tr + 0.015), (0.04, 0.02, 0.05), mat="steel", name="strap_buckle")
    # second, smaller rolled camo net lashed on top
    ctx.cyl((-0.1, tyy - 0.02, Z + 2 * tr + 0.12), 0.1, 1.2, mat="olive", dir=(1, 0, 0), verts=12, name="net_roll")
    for xx in (-0.55, -0.1, 0.35):
        ctx.torus((xx, tyy - 0.02, Z + 2 * tr + 0.12), 0.105, 0.008, mat="dark", rot=(0, 90, 0), minor=5, name="net_strap")

    # ---------------------------------------------------------------- exhaust with heat shield (right side)
    ex, ez = -0.87, Z + 0.2
    ctx.cyl((ex, 1.75, ez), 0.15, 0.85, mat="steel", dir=(0, 1, 0), verts=14, name="muffler")
    for yy in (1.38, 2.12):
        ctx.torus((ex, yy, ez), 0.153, 0.008, mat="dark", rot=(90, 0, 0), minor=5, name="muffler_band")
        ctx.box((ex, yy, Z + 0.04), (0.2, 0.05, 0.08), mat="dark", name="muffler_bracket")
    ctx.cyl((ex, 1.25, ez), 0.095, 0.2, mat="steel", r2=0.15, dir=(0, 1, 0), name="muffler_cone")
    # heat shield: curved perforated half-shell over the muffler
    arc_o = [(0.19 * math.cos(math.radians(a)), 0.19 * math.sin(math.radians(a))) for a in range(-20, 201, 20)]
    arc_i = [(0.176 * math.cos(math.radians(a)), 0.176 * math.sin(math.radians(a))) for a in range(200, -21, -20)]
    ctx.prism((ex, 1.46, ez), arc_o + arc_i, 0.6, mat="olive2", dir=(0, 1, 0), name="heat_shield")
    for yy in (1.62, 1.92):
        for a in (35, 90, 145):
            ar = math.radians(a)
            ctx.cyl((ex + 0.192 * math.cos(ar), yy, ez + 0.192 * math.sin(ar)), 0.014, 0.012, mat="dark",
                    dir=(math.cos(ar), 0, math.sin(ar)), verts=8, name="shield_hole")
    for yy in (1.5, 2.04):
        kit.fastener((ex, yy, ez + 0.19), (0, 0, 1))
    # tailpipe up to an outlet at the rear
    kit.pipe([(ex, 2.17, ez), (ex, 2.45, ez), (ex - 0.05, 2.55, ez + 0.08), (ex - 0.05, 2.55, ez + 0.4)], r=0.04)
    ctx.cyl((ex - 0.05, 2.55, ez + 0.43), 0.055, 0.05, mat="dark", r2=0.045, name="exhaust_tip")
    ctx.torus((ex - 0.05, 2.55, ez + 0.27), 0.045, 0.01, mat="steel", minor=5, name="pipe_clamp")

    # ---------------------------------------------------------------- tie-down rings on the deck edges
    for s_ in (1, -1):
        for yy in (1.15, 2.95):
            ctx.torus((s_ * 1.0, yy, Z + 0.02), 0.04, 0.009, mat="steel", minor=5, name="tie_ring")
            ctx.box((s_ * 1.0, yy, Z + 0.008), (0.06, 0.05, 0.016), mat="dark", name="ring_pad")
