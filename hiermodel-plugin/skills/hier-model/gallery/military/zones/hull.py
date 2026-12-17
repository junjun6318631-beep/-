"""Zone: hull - welded APC hull."""
from hmlib import detail as D

YZ = (90, 0, 90)  # prism profile (world y, world z), extruded along +X


def side_prism(ctx, prof, width, mat, x=0.0, name=None):
    return ctx.prism((x, 0, 0), prof, width, mat=mat, rot=YZ, name=name)


def seg(ctx, ox, oy, oz, w, h, sx, mat="mark"):
    """one 7-segment bar on the side (x normal) at (oy,oz)"""
    return ctx.box((ox, oy, oz), (0.012, w, h), mat=mat, bevel=0)


DIGITS = {  # segments a..g
    "2": "abged", "4": "fgbc",
}


def digit(ctx, ox, y0, z0, ch, s, sg=1.0):
    # y0 = left edge (towards -Y is front); size: width 0.16, height 0.3
    W, H, T = 0.16, 0.30, 0.03
    pos = {
        "a": (W / 2, H, W - T, T), "g": (W / 2, H / 2, W - T, T), "d": (W / 2, 0, W - T, T),
        "f": (0, H * 0.75, T, H / 2 - T), "b": (W, H * 0.75, T, H / 2 - T),
        "e": (0, H * 0.25, T, H / 2 - T), "c": (W, H * 0.25, T, H / 2 - T),
    }
    out = []
    for k in DIGITS[ch]:
        px, pz, w, h = pos[k]
        out.append(ctx.box((ox, y0 + sg * px, z0 + pz), (0.01, w, h), mat="mark", bevel=0))
    return out


def build(ctx):
    kit = ctx.kit
    # ---------- 1. primary forms ----------
    core_prof = [(-3.3, 0.4), (-3.7, 0.85), (-2.5, 1.85), (3.3, 1.85), (3.6, 1.75), (3.6, 0.55), (3.3, 0.4)]
    side_prism(ctx, core_prof, 2.3, "olive2", name="hull_core")
    ctx.box((0, 0.1, 0.42), (2.0, 6.4, 0.1), mat="dark", name="belly")
    for s in ctx.sides():
        # sponson: upper side armour over the tracks (dark core + light-top slab)
        ctx.box((s * 1.1, 0.52, 1.55), (0.2, 6.1, 0.6), mat="olive2", bevel=0.01, name="sponson_core")
        ctx.box((s * 1.15, 0.55, 1.78), (0.14, 6.0, 0.14), mat="primary", bevel=0.01, name="sponson_top")
        # fender lip along the lower edge
        ctx.box((s * 1.31, 0.55, 1.255), (0.18, 6.0, 0.03), mat="dark", bevel=0.005, name="fender_line")
        # sloped sponson front
        fr = ctx.frame((s * 1.17, -2.52, 1.55), dir=(0, -1, 0), w=0.2, h=0.6)

    # ---------- 2. secondary forms ----------
    # glacis plate (sloped), the focal point
    gn = (0, -1.0, 1.2)
    kit.dress(ctx.frame((0, -3.1, 1.35), dir=gn, w=2.2, h=1.5))
    # lower nose plate
    nose = ctx.frame((0, -3.49, 0.62), dir=(0, -1.0, -0.35), w=2.0, h=0.5)
    kit.panel(nose, form="slab", thick=0.025)
    kit.edge(nose, "weld")
    # roof: thin welded plates (front for the driver, engine deck behind the turret)
    for fr_ in (ctx.frame((0, -1.95, 1.855), dir=(0, 0, 1), w=2.2, h=0.9),
                ctx.frame((0, 2.1, 1.855), dir=(0, 0, 1), w=2.1, h=2.5)):
        kit.panel(fr_, form="slab", thick=0.02)
        kit.edge(fr_, "weld")
    # side armour: three welded panels each side
    for s in ctx.sides():
        for i, (y0, y1) in enumerate([(-2.4, -0.6), (-0.55, 1.4), (1.45, 3.45)]):
            fs = ctx.frame((s * 1.2, (y0 + y1) / 2, 1.55), dir=(s, 0, 0), w=y1 - y0 - 0.05, h=0.5)
            kit.dress(fs, inset="none")
    # rear plate with troop door
    rp = ctx.frame((0, 3.6, 1.1), dir=(0, 1, 0), w=2.2, h=1.2)
    kit.panel(rp, form="slab", thick=0.02)
    kit.edge(rp, "weld")
    door = ctx.frame((0, 3.62, 1.1), dir=(0, 1, 0), w=1.2, h=1.0)
    kit.panel(door, form="slab", thick=0.025)
    kit.edge(door, "weld")
    # vision block + handle on the door
    ctx.box(door.at(0.1, 0.22, 0.03), (0.28, 0.14, 0.04), mat="dark", orient=door, name="vision_frame")
    ctx.box(door.at(0.1, 0.22, 0.06), (0.22, 0.09, 0.02), mat="glass", orient=door, name="vision_glass")
    ctx.between(door.at(-0.3, -0.05, 0.06), door.at(-0.3, 0.15, 0.06), 0.015, mat="metal")
    for s in (1, -1):
        for fv in (-0.3, 0.3):
            kit.joint(door.at(s * 0.5, fv, 0.03), axis=(0, 0, 1), r=0.025, length=0.12)
    # rear lights and towing eyes
    for s in (1, -1):
        kit.light((s * 1.0, 3.62, 1.55), normal=(0, 1, 0), r=0.04)
        kit.light((s * 1.0, 3.62, 0.85), normal=(0, 1, 0), r=0.025)
        ctx.torus((s * 0.9, 3.66, 0.6), 0.07, 0.014, mat="steel", rot=(90, 0, 0), name="tow_eye")
        ctx.box((s * 0.9, 3.62, 0.62), (0.1, 0.08, 0.1), mat="olive2")
    # pintle hook
    ctx.cyl((0, 3.7, 0.85), 0.04, 0.12, mat="steel", dir=(0, 1, 0), name="pintle")
    # front tow hooks + tie-down rings on glacis
    for s in (1, -1):
        ctx.box((s * 0.8, -3.58, 0.8), (0.14, 0.12, 0.2), mat="steel", name="hook_base")
        ctx.torus((s * 0.8, -3.7, 0.78), 0.065, 0.018, mat="steel", rot=(90, 0, 0), name="tow_hook")
        kit.joint((s * 0.8, -3.64, 0.88), axis=(1, 0, 0), r=0.03, length=0.2)
        ctx.torus((s * 0.55, -3.0, 1.42), 0.05, 0.01, mat="steel", rot=(60, 0, 0), name="tie_ring")
    # headlights in guards on the sponson fronts
    for s in (1, -1):
        p = (s * 1.17, -2.56, 1.55)
        ctx.box((s * 1.17, -2.54, 1.55), (0.2, 0.04, 0.2), mat="dark", name="lamp_mount")
        kit.light((s * 1.17, -2.58, 1.55), normal=(0, -1, 0), r=0.07)
        for dz in (-1, 1):
            ctx.box((s * 1.17, -2.66, 1.55 + dz * 0.1), (0.22, 0.02, 0.016), mat="steel", bevel=0)
        for dx in (-1, 1):
            ctx.box((s * 1.17 + dx * 0.1, -2.66, 1.55), (0.016, 0.02, 0.22), mat="steel", bevel=0)
        # convoy light on the top
        kit.light((s * 1.2, -2.4, 1.87), normal=(0, 0, 1), r=0.025)

    # driver hatch with periscopes (left of centre)
    hx, hy = 0.55, -1.95
    ctx.tube((hx, hy, 1.93), 0.3, 0.24, 0.14, mat="olive", name="hatch_coaming")
    ctx.cyl((hx, hy, 1.97), 0.255, 0.03, mat="primary", name="hatch_lid")
    ctx.cyl((hx, hy, 2.0), 0.05, 0.02, mat="metal", name="lid_handle")
    kit.joint((hx, hy + 0.3, 1.97), axis=(1, 0, 0), r=0.025, length=0.3)
    import math
    for a in (-50, 0, 50):
        ar = math.radians(a)
        p = (hx + 0.3 * math.sin(ar), hy - 0.3 * math.cos(ar), 1.94)
        ctx.box(p, (0.16, 0.07, 0.1), mat="dark", rot=(0, 0, -a), name="periscope")
        ctx.box((p[0] - 0.036 * math.sin(ar), p[1] - 0.036 * math.cos(ar), 1.95), (0.12, 0.012, 0.045), mat="glass", rot=(0, 0, -a), name="peri_glass")
    # vision block right
    ctx.box((-0.55, -2.2, 1.9), (0.4, 0.1, 0.08), mat="dark", name="vision_slot")
    ctx.box((-0.55, -2.256, 1.9), (0.34, 0.012, 0.04), mat="glass")
    # turret race pad
    ctx.tube((0, -0.3, 1.9), 0.95, 0.84, 0.1, mat="dark", name="ring_race")
    # engine grilles on the deck, front of stowage and rear
    g1 = ctx.frame((0.55, 0.85, 1.93), dir=(0, 0, 1), w=0.8, h=0.35)
    g2 = ctx.frame((-0.55, 0.85, 1.93), dir=(0, 0, 1), w=0.8, h=0.35)
    for g in (g1, g2):
        D.honeycomb(ctx, g, cols=5, rows=2)
    # lifting eyes at roof corners
    for s in (1, -1):
        for y in (-2.3, 3.3):
            ctx.torus((s * 1.1, y, 1.9), 0.05, 0.011, mat="steel", name="lift_eye")
    # side louvres, tool boxes, towing cable, numbers
    for s in ctx.sides():
        kit.vent(ctx.frame((s * 1.23, 0.2, 1.55), dir=(s, 0, 0), w=1.0, h=0.28))
        for y in (-1.5, 2.3):
            b = ctx.box((s * 1.34, y, 1.5), (0.12, 0.5, 0.26), mat="primary", name="tool_box")
            tf = ctx.frame((s * 1.4, y, 1.5), dir=(s, 0, 0), w=0.46, h=0.22)
            kit.edge(tf, "weld")
            kit.fastener(tf.at(0.4, 0.3), tf.n)
            kit.fastener(tf.at(-0.4, 0.3), tf.n)
            kit.joint((s * 1.4, y - 0.2, 1.5), axis=(0, 0, 1), r=0.015, length=0.15)
        kit.pipe([(s * 1.4, -2.3, 1.72), (s * 1.41, -1.0, 1.74), (s * 1.41, 0.8, 1.72), (s * 1.4, 2.0, 1.74)], r=0.02)
        # grab handles along the sponson top
        for y in (-0.6, 0.8, 2.1):
            ctx.between((s * 1.35, y - 0.12, 1.72), (s * 1.35, y + 0.12, 1.72), 0.012, mat="steel")
        # unit number "24" (white stencil)
        ox = s * 1.36
        sg = -1.0 if s == 1 else 1.0
        digit(ctx, ox, -2.05 if s == 1 else -2.05, 1.39, "2", s, 1.0)
        digit(ctx, ox, -1.8 if s == 1 else -1.8, 1.39, "4", s, 1.0)
    # white stencil: unit marking on glacis, bumper numbers
    kit.emblem(ctx.frame((-0.55, -3.1, 1.35), dir=gn, w=0.4, h=0.3))
    ctx.box((0.55, -3.12, 1.38), (0.5, 0.04, 0.08), mat="mark", orient=ctx.frame((0.55, -3.12, 1.38), dir=gn, w=0.5, h=0.08), name="unit_bar")
