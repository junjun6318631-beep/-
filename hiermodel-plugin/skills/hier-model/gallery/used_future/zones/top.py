"""Zone: top - roof of the ore-hauler: radiator banks, comms mast, small dish, strapped crates,
top hatch, kitbashed greebles. Rests on the hull roof deck (flat at z=3.5)."""
from hmlib import detail as D

ZR = 3.8          # top of the roof superstructure; items stand on it
Z0 = 3.5          # hull roof deck


def build(ctx):
    # ---------- 1. primary masses ----------
    # raised walkway plate down the middle (non-slip deck) the items stand on
    ctx.box((0, 0.2, Z0 + 0.15), (3.9, 5.2, 0.3), mat="hull2", bevel=0.03, taper=(0.97, 0.97), name="roof_superstructure")
    ctx.box((0, 0.2, ZR + 0.01), (1.5, 5.0, 0.04), mat="dark", bevel=0.01, name="roof_walk")

    # radiator banks: finned boxes at the rear, one each side
    for s in (1, -1):
        x = s * 1.38
        ctx.box((x, 1.95, ZR + 0.08), (0.95, 1.9, 0.16), mat="secondary", bevel=0.02, name="rad_base")
        with ctx.group() as fin:
            ctx.box((x, 1.3, ZR + 0.31), (0.84, 0.05, 0.46), mat="hull2", bevel=0.005, name="rad_fin")
        ctx.array(fin, 7, move=(0, 0.23, 0))
        ctx.box((x, 1.12, ZR + 0.28), (0.95, 0.1, 0.5), mat="dark", bevel=0.01, name="rad_header_f")
        ctx.box((x, 2.7, ZR + 0.28), (0.95, 0.1, 0.5), mat="dark", bevel=0.01, name="rad_header_r")
        ctx.between((x, 1.07, ZR + 0.25), (x, 0.55, ZR + 0.25), 0.045, mat="metal", name="coolant_line")
    ctx.kit.emblem(ctx.frame((1.38, 1.95, ZR + 0.56), dir=(0, 0, 1), w=0.8, h=0.16))

    # comms mast on the front right, bolted to a base plate
    mx, my = -1.5, -0.9
    ctx.box((mx, my, ZR + 0.05), (0.6, 0.6, 0.1), mat="metal", bevel=0.02, name="mast_plate")
    ctx.kit.joint((mx, my, ZR + 0.16), axis=(0, 0, 1), r=0.12, length=0.2)
    ctx.cyl((mx, my, ZR + 0.3), 0.06, 0.5, mat="metal", name="mast_pole")
    ctx.cyl((mx, my, ZR + 0.45), 0.045, 0.3, mat="secondary", name="mast_upper")
    ctx.box((mx, my, ZR + 0.5), (0.5, 0.05, 0.05), mat="dark", name="mast_yard")
    ctx.box((mx, my, ZR + 0.4), (0.34, 0.05, 0.04), mat="dark", name="mast_yard2")
    ctx.box((mx, my, ZR + 0.3), (0.14, 0.14, 0.1), mat="accent", name="mast_junction")
    ctx.kit.light((mx, my, ZR + 0.62), normal=(0, 0, 1), r=0.03)

    # small dish on the left, forward
    dx0, dy0 = 1.3, -1.35
    ctx.cyl((dx0, dy0, ZR + 0.08), 0.2, 0.16, mat="dark", name="dish_pedestal")
    ctx.kit.joint((dx0, dy0, ZR + 0.2), axis=(0, 0, 1), r=0.09, length=0.18)
    ctx.box((dx0, dy0, ZR + 0.28), (0.1, 0.26, 0.1), mat="metal", name="dish_yoke")
    d = (0.0, -0.55, 0.83)
    ctx.sphere((dx0, dy0, ZR + 0.3), 0.26, mat="hull", hemi=True, dir=d, verts=12, name="dish_bowl")
    ctx.between((dx0, dy0, ZR + 0.3), (dx0, dy0 - 0.26, ZR + 0.54), 0.012, mat="metal")
    ctx.cyl((dx0, dy0 - 0.26, ZR + 0.54), 0.035, 0.07, mat="accent", dir=d, name="dish_feed")

    # ---------- 2. secondary: strapped crates and top hatch ----------
    crates = [((-1.3, 1.0), (0.8, 0.7, 0.5), "secondary"), ((-1.45, 2.15), (0.55, 0.9, 0.4), "primary"),
              ((-0.75, 2.5), (0.5, 0.5, 0.58), "accent")]
    for (cx, cy), (w, l, h), m in crates:
        c = ctx.box((cx, cy, ZR + h / 2), (w, l, h), mat=m, bevel=0.025, name="crate")
        for off in (-0.2, 0.2):
            ctx.box((cx, cy + off * l / 0.9, ZR + h / 2), (w + 0.03, 0.06, h + 0.03), mat="dark", bevel=0.005, name="crate_strap")
    ctx.kit.emblem(ctx.frame((-1.3, 1.0, ZR + 0.52), dir=(0, 0, 1), w=0.6, h=0.14))
    ctx.box((-0.35, 1.9, ZR + 0.14), (0.3, 0.3, 0.28), mat="rubber", bevel=0.02, name="drum_pad")
    ctx.cyl((-0.35, 1.9, ZR + 0.36), 0.14, 0.4, mat="hazard", name="fuel_drum")
    ctx.tube((-0.35, 1.9, ZR + 0.48), 0.15, 0.13, 0.04, mat="dark", name="drum_band")

    # top hatch: raised coaming, door, wheel handle
    hx, hy = 0.0, 0.1
    hf = ctx.frame((hx, hy, ZR + 0.18), dir=(0, 0, 1), w=0.9, h=0.9)
    ctx.box((hx, hy, ZR + 0.1), (1.0, 1.0, 0.2), mat="hull2", bevel=0.03, name="hatch_coaming")
    ctx.kit.dress(hf, mat="primary", inset="hatch", edge="none", split=(1, 1), fasteners=False)
    ctx.cyl((hx, hy, ZR + 0.28), 0.13, 0.05, mat="accent", name="hatch_wheel_hub")
    ctx.box((hx, hy, ZR + 0.31), (0.3, 0.04, 0.03), mat="metal", name="hatch_wheel_a")
    ctx.box((hx, hy, ZR + 0.31), (0.04, 0.3, 0.03), mat="metal", name="hatch_wheel_b")
    for sx in (1, -1):
        ctx.box((hx + sx * 0.52, hy + 0.35, ZR + 0.22), (0.06, 0.16, 0.06), mat="metal", name="hatch_hinge")
    ctx.box((hx, hy - 0.62, ZR + 0.16), (0.5, 0.05, 0.06), mat="stripe", name="hatch_stripe")
    D.hazard_stripes(ctx, ctx.frame((hx, hy + 0.62, ZR + 0.07), dir=(0, 0, 1), w=1.0, h=0.12), n=7, mats=("hazard", "dark"))

    # ---------- 3. tertiary: greebles, vents, cable runs ----------
    ctx.kit.vent(ctx.frame((0.5, -1.9, ZR + 0.07), dir=(0, 0, 1), w=0.6, h=0.5))
    # kitbash cluster boxes
    for (px, py, w, l, h), seed in zip([(0.7, -2.2, 0.5, 0.45, 0.22), (0.3, 2.7, 0.5, 0.4, 0.2), (-0.1, 1.2, 0.4, 0.4, 0.18)], (3, 5, 7)):
        b = ctx.box((px, py, ZR + h / 2), (w, l, h), mat="secondary", bevel=0.02, name="kitbash_box")
        D.kitbash(ctx, ctx.face(b, "+Z"), n=1, seed=seed)
    # cable runs along the roof edges and to the hatch
    ctx.kit.pipe([(0.9, 2.9, ZR + 0.06), (0.35, 2.9, ZR + 0.06), (0.3, 1.2, ZR + 0.06), (0.4, 0.6, ZR + 0.06)], r=0.03)
    ctx.kit.pipe([(-1.2, -0.9, ZR + 0.06), (-0.6, -0.9, ZR + 0.06), (-0.5, -0.4, ZR + 0.07)], r=0.025)
    for y in (-2.0, 0.9, 2.6):                       # roof lights near the edges
        ctx.kit.light((1.95, y, ZR + 0.12), normal=(0, 0, 1), r=0.07)
    ctx.kit.greeble(ctx.frame((0.9, 0.5, ZR + 0.01), dir=(0, 0, 1), w=0.5, h=0.9), n=3)
    ctx.kit.greeble(ctx.frame((-0.2, -1.5, ZR + 0.01), dir=(0, 0, 1), w=0.9, h=0.7), n=3)
