"""Zone: pad - scuffed steel landing pad, hazard border, floor lights, rings, hose reel, trolley, 4 landing legs."""
from hmlib import detail as D
from mathutils import Vector

PX, PY0, PY1 = 3.2, -5.0, 4.5   # pad half width, rear/front extent
TOP = 0.3


def leg(ctx, x, y):
    """One hydraulic landing leg: big foot, telescoping strut, side brace, hull mount."""
    s = 1 if x > 0 else -1
    top = 1.0
    foot = ctx.box((x, y, TOP + 0.08), (1.1, 1.1, 0.16), mat="hull2", taper=(0.85, 0.85), name="leg_foot")
    ctx.box((x, y, TOP + 0.185), (0.7, 0.7, 0.05), mat="dark", name="leg_foot_seat")
    for dx in (-1, 1):
        ctx.kit.fastener((x + dx * 0.36, y + dx * 0.36, TOP + 0.16), (0, 0, 1), size=0.035)
    ctx.cyl((x, y, TOP + 0.04), 0.5, 0.05, mat="rubber", verts=12, name="leg_foot_skirt")
    ctx.cyl((x, y, 0.62), 0.2, 0.4, mat="hull", verts=10, name="leg_lower")
    ctx.tube((x, y, 0.46), 0.25, 0.19, 0.07, mat="dark", name="leg_collar")
    ctx.cyl((x, y, 0.78), 0.12, 0.3, mat="metal", verts=10, name="leg_ram")
    ctx.tube((x, y, 0.93), 0.22, 0.14, 0.13, mat="hull2", name="leg_cylinder")
    ctx.box((x, y, top - 0.03), (0.75, 0.75, 0.08), mat="dark", name="leg_mount")
    ctx.kit.joint((x, y, 0.88), axis=(1, 0, 0), r=0.075, length=0.1)
    # side brace pointing toward the hull centre
    bx = x - s * 0.55
    ctx.between((x, y, 0.5), (bx, y, 0.96), 0.045, mat="metal")
    ctx.box((bx, y, 0.97), (0.14, 0.2, 0.08), mat="dark", name="leg_brace_top")
    ctx.box((x - s * 0.12, y, 0.52), (0.1, 0.16, 0.07), mat="dark", name="leg_brace_foot")
    # hydraulic hose with bundle
    ctx.between((x + s * 0.24, y, 0.92), (x + s * 0.24, y, 0.5), 0.015, mat="rubber")
    # warning stripe on lower leg
    ctx.box((x, y, 0.6), (0.42, 0.42, 0.05), mat="hazard", bevel=0, name="leg_stripe")


def build(ctx):
    cx, cy = 0.0, -0.25
    # ---- primary: base slab, plates
    base = ctx.box((cx, cy, 0.14), (6.4, 9.5, 0.28), mat="dark", name="pad_base")
    top = ctx.box((cx, cy, 0.29), (6.3, 9.4, 0.02), mat="pad", bevel=0, name="pad_deck")
    # steel plates 4 x 6 with seams
    cols, rows = 4, 6
    x0, x1 = -2.9, 2.9
    y0, y1 = -4.7, 4.2
    pw, ph = (x1 - x0) / cols, (y1 - y0) / rows
    plates = []
    for i in range(cols):
        for j in range(rows):
            px = x0 + pw * (i + 0.5)
            py = y0 + ph * (j + 0.5)
            m = "pad" if (i + j) % 3 else "metal"
            plates.append(ctx.box((px, py, TOP + 0.01), (pw - 0.05, ph - 0.05, 0.02), mat=m, bevel=0.004, name="pad_plate"))
    # plate bolts at plate corners (kit fasteners) on every second plate
    for i in range(cols):
        for j in range(rows):
            if (i + j) % 4 == 0:
                px = x0 + pw * (i + 0.5)
                py = y0 + ph * (j + 0.5)
                for dx in (-1, 1):
                    for dy in (dx,):
                        ctx.kit.fastener((px + dx * (pw / 2 - 0.1), py + dy * (ph / 2 - 0.1), TOP + 0.02), (0, 0, 1), size=0.03)
    # ---- hazard border: yellow frame strips with dark diagonal stripes
    bw = 0.28
    ex0, ex1 = -3.18, 3.18
    ey0, ey1 = -4.93, 4.43
    edges = [
        ((0, ey0 + bw / 2), (ex1 - ex0, bw)),
        ((0, ey1 - bw / 2), (ex1 - ex0, bw)),
        ((ex0 + bw / 2, (ey0 + ey1) / 2), (bw, ey1 - ey0 - 2 * bw)),
        ((ex1 - bw / 2, (ey0 + ey1) / 2), (bw, ey1 - ey0 - 2 * bw)),
    ]
    for (c, sz) in edges:
        ctx.box((c[0], c[1], TOP + 0.018), (sz[0], sz[1], 0.024), mat="hazard", bevel=0.003, name="hazard_strip")
    # dark diagonal bars on the long edges
    for sx in (-1, 1):
        n = 7
        for k in range(n):
            yy = ey0 + bw + 0.2 + k * (ey1 - ey0 - 2 * bw - 0.4) / (n - 1)
            ctx.box((sx * (ex1 - bw / 2), yy, TOP + 0.034), (bw * 0.95, 0.15, 0.012), mat="dark", bevel=0, rot=(0, 0, 40), name="hazard_bar")
    for yy in (ey0 + bw / 2, ey1 - bw / 2):
        for k in range(6):
            xx = ex0 + 0.45 + k * (ex1 - ex0 - 0.9) / 5
            ctx.box((xx, yy, TOP + 0.034), (0.15, bw * 0.95, 0.012), mat="dark", bevel=0, rot=(0, 0, 40), name="hazard_bar")
    # ---- scorch marks under the engines (rear, +Y) and a few elsewhere
    for (sx, sy, r) in [(-1.4, 3.7, 0.7), (0.0, 3.9, 0.85), (1.4, 3.6, 0.65), (0.6, 3.1, 0.5), (-0.7, 3.2, 0.45)]:
        ctx.cyl((sx, sy, TOP + 0.024), r, 0.006, mat="grime", verts=16, bevel=0, name="scorch")
    ctx.cyl((-1.9, -1.0, TOP + 0.024), 0.3, 0.006, mat="grime", verts=12, bevel=0, name="scuff")
    ctx.cyl((2.2, 1.2, TOP + 0.024), 0.38, 0.006, mat="grime", verts=12, bevel=0, name="scuff")
    ctx.box((0.5, -3.0, TOP + 0.024), (1.6, 0.18, 0.006), mat="grime", bevel=0, rot=(0, 0, 8), name="tyre_streak")
    # stencilled pad number
    ctx.kit.emblem(ctx.frame((-2.0, -4.35, TOP + 0.03), dir=(0, 0, 1), w=0.7, h=0.5))
    ctx.kit.emblem(ctx.frame((2.0, 3.0, TOP + 0.03), dir=(0, 0, 1), w=0.5, h=0.4))
    # ---- floor lights along the inside of the border
    for sx in (-1, 1):
        for yy in (-3.6, -2.0, -0.4, 1.2, 2.8):
            ctx.kit.light((sx * 2.78, yy, TOP + 0.03), normal=(0, 0, 1), r=0.07)
    for xx in (-1.8, 0, 1.8):
        ctx.kit.light((xx, 4.05, TOP + 0.03), normal=(0, 0, 1), r=0.07)
    # ---- tie-down rings
    for (rx, ry) in [(-2.6, -2.0), (2.6, -2.0), (-2.6, 1.5), (2.6, 1.5), (-2.6, 3.6), (2.6, 3.6)]:
        ctx.cyl((rx, ry, TOP + 0.04), 0.1, 0.06, mat="dark", verts=8, name="ring_base")
        ctx.torus((rx, ry + 0.02, TOP + 0.1), 0.075, 0.012, mat="metal", rot=(70, 0, 0), name="tie_ring")
        ctx.kit.fastener((rx, ry, TOP + 0.07), (0, 0, 1), size=0.025)
    # ---- landing legs (one built, copied)
    with ctx.group() as g:
        leg(ctx, 1.9, -1.9)
    ctx.copy(g, mirror="x")
    with ctx.group() as g2:
        leg(ctx, 1.9, -1.9)
    ctx.copy(g2, move=(0, 4.2, 0))
    ctx.copy(g2, move=(0, 4.2, 0), mirror="x")
    # ---- landing-gear cradle: skid rails and cross beams tying the legs together
    for sx in (-1, 1):
        r = ctx.box((sx * 1.9, 0.2, 0.52), (0.22, 4.2, 0.2), mat="hull2", name="skid_rail")
        ctx.box((sx * 1.9, 0.2, 0.64), (0.24, 4.0, 0.04), mat="dark", name="skid_cap")
    for yy in (-1.9, 0.2, 2.3):
        ctx.box((0, yy, 0.42), (3.6, 0.18, 0.16), mat="dark", name="cross_beam")
    ctx.box((0, 0.2, 0.54), (3.4, 0.14, 0.1), mat="secondary", name="cross_brace")
    ctx.box((0, 0.2, 0.58), (1.0, 1.4, 0.1), mat="hull2", name="belly_cradle")
    # ---- fuel hose reel (front left)
    rx, ry = -2.45, -3.7
    ctx.box((rx, ry, TOP + 0.05), (0.8, 1.0, 0.08), mat="dark", name="reel_skid")
    for dy in (-0.38, 0.38):
        ctx.box((rx, ry + dy, TOP + 0.38), (0.55, 0.06, 0.6), mat="hull2", taper=(0.7, 1), name="reel_frame")
    ctx.cyl((rx, ry, TOP + 0.5), 0.3, 0.55, mat="secondary", dir=(0, 1, 0), verts=14, name="reel_drum")
    for dy in (-0.3, 0.3):
        ctx.cyl((rx, ry + dy, TOP + 0.5), 0.36, 0.04, mat="metal", dir=(0, 1, 0), verts=14, name="reel_flange")
    ctx.cyl((rx, ry, TOP + 0.5), 0.33, 0.4, mat="rubber", dir=(0, 1, 0), verts=14, name="reel_hose_coil")
    ctx.cyl((rx, ry - 0.45, TOP + 0.5), 0.06, 0.1, mat="metal", dir=(0, 1, 0), name="reel_axle")
    ctx.between((rx, ry - 0.5, TOP + 0.5), (rx + 0.18, ry - 0.5, TOP + 0.7), 0.02, mat="metal")
    ctx.cyl((rx + 0.18, ry - 0.5, TOP + 0.72), 0.04, 0.1, mat="accent", dir=(1, 0, 0), name="reel_crank")
    ctx.box((rx - 0.3, ry, TOP + 0.76), (0.18, 0.4, 0.14), mat="dark", name="reel_gauge")
    ctx.kit.light((rx - 0.3, ry - 0.21, TOP + 0.76), normal=(0, -1, 0), r=0.025)
    ctx.kit.vent(ctx.frame((rx, ry - 0.42, TOP + 0.2), dir=(0, -1, 0), w=0.4, h=0.2))
    ctx.kit.pipe([(rx + 0.3, ry + 0.3, TOP + 0.35), (rx + 0.65, ry + 0.6, TOP + 0.08), (rx + 1.2, ry + 0.9, TOP + 0.045),
                  (rx + 1.6, ry + 0.85, TOP + 0.045)], r=0.035)
    ctx.cyl((rx + 1.7, ry + 0.85, TOP + 0.07), 0.05, 0.12, mat="hazard", dir=(1, 0, 0), name="hose_nozzle")
    # ---- cargo trolley (front right)
    tx, ty = 2.2, -3.5
    ctx.box((tx, ty, TOP + 0.2), (0.9, 1.4, 0.08), mat="hull2", name="trolley_bed")
    ctx.box((tx, ty, TOP + 0.255), (0.82, 1.32, 0.03), mat="metal", name="trolley_deck")
    for sx in (-1, 1):
        for sy in (-1, 1):
            ctx.cyl((tx + sx * 0.42, ty + sy * 0.5, TOP + 0.1), 0.1, 0.07, mat="rubber", dir=(1, 0, 0), verts=12, name="trolley_wheel")
            ctx.cyl((tx + sx * 0.42, ty + sy * 0.5, TOP + 0.1), 0.045, 0.09, mat="metal", dir=(1, 0, 0), verts=8, name="trolley_hub")
    ctx.between((tx - 0.35, ty + 0.7, TOP + 0.22), (tx - 0.3, ty + 0.95, TOP + 0.7), 0.025, mat="metal")
    ctx.between((tx + 0.35, ty + 0.7, TOP + 0.22), (tx + 0.3, ty + 0.95, TOP + 0.7), 0.025, mat="metal")
    ctx.cyl((tx, ty + 0.95, TOP + 0.7), 0.025, 0.7, mat="dark", dir=(1, 0, 0), name="trolley_handle")
    for (cx2, cy2, w, d, h, m) in [(tx - 0.12, ty - 0.2, 0.55, 0.6, 0.4, "primary"), (tx + 0.18, ty + 0.35, 0.4, 0.4, 0.28, "secondary")]:
        c = ctx.box((cx2, cy2, TOP + 0.27 + h / 2), (w, d, h), mat=m, name="crate")
        f = ctx.face(c, "+Z")
        ctx.kit.fastener(f.at(0.38, 0.38), f.n, size=0.03); ctx.kit.fastener(f.at(-0.38, -0.38), f.n, size=0.03)
        ctx.box((cx2, cy2 - d / 2 - 0.005, TOP + 0.27 + h / 2), (w * 0.98, 0.012, 0.04), mat="stripe", bevel=0, name="crate_band")
    ctx.between((tx - 0.5, ty - 0.55, TOP + 0.3), (tx + 0.4, ty + 0.1, TOP + 0.62), 0.008, mat="rubber")
    ctx.kit.light((tx + 0.45, ty - 0.7, TOP + 0.24), normal=(0, -1, 0), r=0.03)
