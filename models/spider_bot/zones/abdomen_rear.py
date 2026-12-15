"""Zone: abdomen_rear - tapering segmented shell, spinnerets, stinger, vents, warning lights."""
from hmlib import detail as D
import math

CZ = 0.95


def build(ctx):
    rng = ctx.rng
    # ---- 1. primary: joint collar, dark core, tapering segments ----
    ctx.cyl((0, 0.80, CZ), 0.40, 0.05, mat="dark", dir=(0, 1, 0), name="joint_collar")
    ctx.sphere((0, 0.79, CZ), 0.075, mat="metal", name="abd_joint_ball")
    ctx.cyl((0, 1.0, CZ), 0.30, 0.46, r2=0.09, mat="dark", dir=(0, 1, 0), name="core")
    radii = [0.45, 0.40, 0.35, 0.30, 0.25, 0.20, 0.15, 0.11]
    seg_len = 0.075
    segs = []
    for i in range(7):
        y0 = 0.79 + 0.068 * i
        r0, r1 = radii[i], radii[i + 1]
        s = ctx.cyl((0, y0 + seg_len / 2, CZ), r0, seg_len, r2=r1 * 0.98,
                    mat="primary", verts=10, dir=(0, 1, 0), name=f"seg{i}")
        segs.append((y0, r0, r1))
        # bone-coloured exposed rib ring between segments
        ctx.torus((0, y0 + seg_len, CZ), r1 * 1.0, 0.012 + 0.002 * (6 - i),
                  mat="secondary", dir=(0, 1, 0), name=f"bonering{i}")

    # ---- 2. secondary: dorsal ridge plates, side spikes, ventral plates ----
    for i, (y0, r0, r1) in enumerate(segs):
        ym = y0 + seg_len * 0.5
        rm = (r0 + r1) / 2
        # dorsal spike (cone) leaning backward
        h = 0.10 - 0.008 * i + rng.uniform(-0.01, 0.015)
        ctx.cyl((0, ym, CZ + rm + h * 0.35), 0.035 - 0.003 * i, h, r2=0.004, mat="secondary",
                dir=(0, 0.45, 1), verts=6, name=f"dorsal_spike{i}")
        # chamfered dorsal plate
        ctx.prism((0, ym, CZ + rm - 0.005),
                  [(-0.07, -0.032), (0.07, -0.032), (0.05, 0.032), (-0.05, 0.032)], 0.02,
                  mat="primary", orient=ctx.frame((0, ym, CZ + rm), dir=(0, 0, 1)), name=f"dorsal_plate{i}")
        for s in ctx.sides():
            ang = math.radians(48 + rng.uniform(-6, 6))
            nx, nz = math.sin(ang), math.cos(ang)
            p = (s * nx * rm * 0.97, ym, CZ + nz * rm * 0.97)
            L = 0.09 - 0.008 * i
            ctx.cyl(p, 0.02, L, r2=0.003, mat="secondary", dir=(s * nx, 0.5, nz),
                    verts=5, name=f"side_spike{i}")
            # armour side plate
            fr = ctx.frame((s * nx * rm * 0.99, ym - 0.003, CZ + nz * rm * 0.99),
                           dir=(s * nx, 0, nz), w=0.06, h=0.05)
            ctx.box(fr.at(0, 0, 0.01), (0.075, seg_len * 0.7, 0.02), orient=fr,
                    mat="primary", taper=(0.8, 0.85), name=f"side_plate{i}")
            # lower flank plate
            ang2 = math.radians(125)
            q = (s * math.sin(ang2) * rm, ym, CZ + math.cos(ang2) * rm)
            fr2 = ctx.frame(q, dir=(s * math.sin(ang2), 0, math.cos(ang2)), w=0.06, h=0.05)
            ctx.box(fr2.at(0, 0, 0.008), (0.07, seg_len * 0.7, 0.016), orient=fr2,
                    mat="dark", taper=(0.85, 0.85), name=f"flank_plate{i}")

    # ---- exhaust vents on the flanks (glowing red inside) ----
    for s in ctx.sides():
        for k, (y, z, w) in enumerate([(0.88, 1.12, 0.12), (0.95, 0.82, 0.1)]):
            r = 0.40 - 0.05 * k
            x = s * math.sqrt(max(r * r - (z - CZ) ** 2, 0.0)) * 0.97
            fr = ctx.frame((x, y, z), dir=(s, 0, 0), w=w, h=0.09)
            ctx.box(fr.at(0, 0, 0.002), (w * 1.1, 0.1, 0.012), orient=fr, mat="dark", name="vent_back")
            ctx.box(fr.at(0, 0, 0.012), (w * 0.9, 0.075, 0.006), orient=fr, mat="glow", name="vent_glow")
            D.vent(ctx, fr.offset(0.02), slats=4, angle=30)

    # ---- warning lights: eye-like cluster dorsal and flank lights ----
    for s in ctx.sides():
        for k in range(3):
            y = 1.0 + 0.045 * k
            r = 0.27 - 0.045 * k
            ang = math.radians(70)
            p = (s * r * math.sin(ang), y, CZ + r * math.cos(ang))
            D.lens(ctx, p, (s * math.sin(ang), 0, math.cos(ang)), 0.016, mat="glow")
    D.lens(ctx, (0, 0.93, CZ + 0.455), (0, 0, 1), 0.03, mat="glow")

    # ---- 3. spinneret cluster at the tail ----
    ty = 1.155
    ctx.cyl((0, ty, CZ), 0.10, 0.04, mat="dark", dir=(0, 1, 0), name="spinneret_mount")
    ctx.tube((0, ty + 0.025, CZ), 0.105, 0.08, 0.03, mat="metal", dir=(0, 1, 0), name="spinneret_collar")
    D.bolt_ring(ctx, (0, ty + 0.042, CZ), (0, 1, 0), 0.093, 8)
    prof = [(0.0, 0.0), (0.03, 0.0), (0.03, 0.025), (0.02, 0.05), (0.022, 0.09), (0.012, 0.11), (0.0, 0.115)]
    nozzles = []
    for k in range(6):
        a = k * math.tau / 6 + 0.3
        rr = 0.055
        px, pz = math.cos(a) * rr, math.sin(a) * rr
        d = (px * 1.6, 1.0, pz * 1.6)
        c = (px, ty + 0.02, CZ + pz)
        ctx.lathe(c, prof, mat="metal" if k % 2 else "dark", dir=d, name=f"nozzle{k}")
        ctx.cyl((px * 1.05, ty + 0.02, CZ + pz * 1.05), 0.016, 0.012, mat="glow", dir=d, name="nozzle_glow")
        nozzles.append((c, d))
    ctx.lathe((0, ty + 0.02, CZ), [(0, 0), (0.035, 0), (0.03, 0.06), (0.015, 0.14), (0.0, 0.16)],
              mat="metal", dir=(0, 1, 0), name="nozzle_center")
    # silk cables trailing from the nozzles
    for k, (c, d) in enumerate(nozzles[:4]):
        n = math.sqrt(sum(v * v for v in d))
        tip = (c[0] + d[0] / n * 0.115, c[1] + d[1] / n * 0.115, c[2] + d[2] / n * 0.115)
        pts = [tip, (tip[0] * 1.05, min(tip[1] + 0.03, 1.31), tip[2] - 0.03),
               (tip[0] * 1.1, 1.31, max(tip[2] - 0.12, 0.5))]
        D.cable_bundle(ctx, pts, n=2, r=0.006)
    # feed cables running along the shell to the nozzles
    for s in ctx.sides():
        D.cable_bundle(ctx, [(s * 0.17, 0.95, CZ + 0.3), (s * 0.15, 1.05, CZ + 0.2), (s * 0.1, 1.15, CZ + 0.1)],
                       n=2, r=0.008)

    # ---- stinger: curved spike back and down ----
    pts = [(0, 0.96, 0.66), (0, 1.04, 0.60), (0, 1.12, 0.57), (0, 1.20, 0.54),
           (0, 1.27, 0.50), (0, 1.31, 0.43)]
    rads = [0.05, 0.043, 0.036, 0.028, 0.018, 0.006]
    ctx.sphere(pts[0], 0.058, mat="dark", name="stinger_base")
    for i in range(len(pts) - 1):
        ctx.between(pts[i], pts[i + 1], rads[i], r2=rads[i + 1], mat="secondary" if i % 2 else "primary")
        if i < 4:
            ctx.torus(pts[i + 1], rads[i + 1] * 1.25, 0.008, mat="metal", dir=(0, 1, -0.3))
    # barbs
    for i in (1, 2, 3):
        for s in ctx.sides():
            p = pts[i]
            ctx.cyl((p[0] + s * rads[i], p[1], p[2] - 0.01), 0.01, 0.045, r2=0.002,
                    mat="secondary", dir=(s * 0.8, 0.5, -0.6), verts=5, name="barb")
    # venom gland glow
    ctx.sphere((0, 1.08, 0.72), 0.045, mat="glass", name="venom_sac")
    ctx.sphere((0, 1.08, 0.72), 0.028, mat="glow", name="venom_core")
    ctx.between((0, 1.08, 0.70), (0, 1.1, 0.6), 0.012, mat="metal")
    # stinger mount brackets
    for s in ctx.sides():
        ctx.between((s * 0.14, 0.9, 0.72), (s * 0.03, 0.97, 0.64), 0.014, mat="metal")
        ctx.between((s * 0.14, 0.9, 0.72), (s * 0.06, 1.01, 0.70), 0.01, mat="dark")

    # ---- fill: bolts on plates and kitbash on the flanks ----
    left = ctx.remaining
    if left > 0:
        for s in ctx.sides():
            fr = ctx.frame((s * 0.34, 1.0, 1.1), dir=(s, 0, 0.5), w=0.2, h=0.12)
            D.kitbash(ctx, fr, n=max(1, min(4, left // 8)), seed=3 if s > 0 else 4)
    if ctx.remaining > 0:
        for i in range(0, 7):
            y0, r0, r1 = segs[i]
            ym = y0 + seg_len
            n = min(ctx.remaining, 6)
            for k in range(n):
                a = math.radians(-70 + k * (140 / max(n - 1, 1)))
                rr = r1 * 1.03
                ctx.cyl((math.sin(a) * rr, ym, CZ + math.cos(a) * rr), 0.007, 0.012, mat="metal",
                        verts=6, dir=(math.sin(a), 0, math.cos(a)), name="seam_bolt")
