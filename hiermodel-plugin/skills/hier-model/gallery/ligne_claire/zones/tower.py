"""Zone: tower - whitewashed round tower, ligne claire: clean flat colour blocks, thin trim lines,
a few big readable forms (shaft, red band, stair, tank) plus neat small props."""
import math
from hmlib import detail as D

Z0, ZTOP = 0.30, 5.30          # shaft base (inside the sand), flat top = the dome's seat
R_BASE, R_TOP = 1.30, 1.10     # tapering shaft radii at 0.36 / 5.3


def R(z):
    return R_BASE - (R_BASE - R_TOP) * (z - 0.36) / (ZTOP - 0.36)


def P(a, r, z):
    t = math.radians(a)
    return (r * math.cos(t), r * math.sin(t), z)


def out(a):
    t = math.radians(a)
    return (math.cos(t), math.sin(t), 0.0)


def build(ctx):
    # ================= 1. primary forms ===========================================
    body = ctx.cyl((0, 0, (Z0 + 5.0) / 2), R_BASE + 0.003, 5.0 - Z0, r2=R(5.0), mat="wall", verts=48, bevel=0, name="shaft")
    # cornice: stepped lip, flat top at ZTOP stays clean for the dome
    ctx.cyl((0, 0, 5.04), R(5.0) + 0.1, 0.08, r2=R(5.0) + 0.17, mat="wall", verts=48, bevel=0, name="cornice_cove")
    ctx.cyl((0, 0, 5.16), 1.30, 0.16, mat="wall", verts=48, bevel=0.01, name="cornice")
    ctx.cyl((0, 0, 5.29), 1.24, 0.02, mat="metal", verts=48, bevel=0, name="top_slab")
    # red band + two thin keylines
    ctx.cyl((0, 0, 4.70), R(4.55) + 0.025, 0.30, r2=R(4.85) + 0.025, mat="red", verts=48, bevel=0, name="red_band")
    for z in (4.53, 4.87):
        ctx.cyl((0, 0, z), R(z) + 0.03, 0.03, mat="dark", verts=48, bevel=0, name="band_line")
    # thin courses (trim lines)
    for z in (1.15, 2.2, 3.3):
        ctx.cyl((0, 0, z), R(z) + 0.018, 0.04, mat="metal", verts=48, bevel=0, name="course_line")
    # stone footing: blocks round the foot, door gap kept
    for k in range(30):
        a = k * 12 + 3
        if abs(((a + 90 + 180) % 360) - 180) < 22:
            continue
        r = R(0.43) + 0.04
        ctx.box(P(a, r, 0.43), (0.12, 0.30, 0.14), mat="metal" if k % 3 else "rock", bevel=0.012,
                rot=(0, 0, a), name="foot_block")
    # corbels under the cornice
    for k in range(20):
        a = k * 18 + 9
        ctx.box(P(a, R(4.95) + 0.07, 4.93), (0.14, 0.08, 0.13), mat="wall", bevel=0.01, rot=(0, 0, a),
                taper=(0.8, 0.8), name="corbel")

    # ================= 2. door with awning (front, -Y) =============================
    zd = 0.48
    wy = -R(0.5)
    ctx.box((0, wy - 0.01, zd + 0.46), (0.5, 0.07, 0.92), mat="secondary", bevel=0.01, name="door_leaf")
    ctx.cyl((0, wy - 0.01, zd + 0.92), 0.25, 0.07, mat="secondary", dir=(0, -1, 0), verts=20, name="door_arch")
    ctx.tube((0, wy - 0.015, zd + 0.92), 0.32, 0.24, 0.09, mat="metal", dir=(0, -1, 0), verts=24, name="door_frame")
    for s in (-1, 1):
        ctx.box((s * 0.28, wy - 0.015, zd + 0.46), (0.07, 0.09, 0.92), mat="metal", bevel=0.008, name="door_jamb")
    ctx.box((0, wy - 0.02, zd + 0.02), (0.68, 0.1, 0.04), mat="metal", bevel=0.008, name="door_sill")
    fd = ctx.frame((0, wy - 0.05, zd + 0.45), dir=(0, -1, 0), w=0.4, h=0.8)
    ctx.kit.dress(fd, mat="secondary", split=(1, 3), fasteners=False)
    for s in (-1, 1):
        ctx.kit.joint((s * 0.24, wy - 0.06, zd + 0.2 + (0.5 if s > 0 else 0.5)), axis=(0, 0, 1), r=0.018, length=0.1)
    ctx.sphere((0.17, wy - 0.075, zd + 0.46), 0.03, mat="accent", verts=10, name="door_knob")
    ctx.box((0.17, wy - 0.065, zd + 0.46), (0.07, 0.015, 0.14), mat="dark", bevel=0, name="door_plate")
    ctx.kit.emblem(ctx.frame((0, wy - 0.045, zd + 1.40), dir=(0, -1, 0), w=0.14, h=0.14))
    # awning: sloped canvas, stripes, scalloped valance, two brackets
    ang = 30
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    c = (0, -1.52, 1.86)
    nrm = (0, -sa, ca)
    ctx.box(c, (1.0, 0.46, 0.03), mat="canvas", rot=(ang, 0, 0), bevel=0.006, name="awning")
    for k in range(5):
        x = -0.4 + 0.2 * k
        if k % 2 == 0:
            ctx.box((x, c[1] + nrm[1] * 0.018, c[2] + nrm[2] * 0.018), (0.2, 0.46, 0.012), mat="red",
                    rot=(ang, 0, 0), bevel=0, name="awning_stripe")
    fy, fz = c[1] - 0.2 * ca * 1.0 - 0.0, c[2] - 0.23 * sa
    fy, fz = c[1] - 0.23 * ca, c[2] - 0.23 * sa
    for k in range(5):
        x = -0.4 + 0.2 * k
        ctx.cyl((x, fy - 0.01, fz - 0.05), 0.1, 0.03, mat="red" if k % 2 == 0 else "canvas", dir=(0, 1, 0), bevel=0,
                verts=12, name="valance")
    for s in (-1, 1):
        ctx.between((s * 0.42, wy - 0.02, zd + 1.12), (s * 0.42, fy + 0.02, fz - 0.02), 0.014, mat="metal", name="awning_arm")
        ctx.kit.joint((s * 0.42, wy - 0.03, zd + 1.12), axis=(0, 1, 0), r=0.025, length=0.05)
    # wall lamp
    ctx.box((0.62, wy - 0.05, 1.28), (0.05, 0.1, 0.05), mat="metal", name="lamp_arm")
    ctx.kit.light((0.62, wy - 0.12, 1.26), normal=(0, -1, 0), r=0.04)

    # ================= 3. round windows with shutters ===============================
    wins = [(-90, 2.55), (-58, 1.65), (-122, 1.65), (180, 2.7), (150, 3.3), (90, 3.9), (30, 4.1), (-30, 4.0)]
    for n, (a, z) in enumerate(wins):
        r = R(z)
        d = out(a)
        c = P(a, r - 0.005, z)
        fr = ctx.frame(c, dir=d, w=0.34, h=0.34)
        ctx.tube(P(a, r + 0.015, z), 0.21, 0.15, 0.07, mat="metal", dir=d, verts=20, name="win_ring")
        ctx.cyl(P(a, r + 0.005, z), 0.155, 0.05, mat="glass", dir=d, verts=20, name="win_glass")
        ctx.box(P(a, r + 0.04, z), (0.3, 0.025, 0.02), orient=fr, mat="dark", bevel=0, name="mullion")
        ctx.box(P(a, r + 0.04, z), (0.025, 0.3, 0.02), orient=fr, mat="dark", bevel=0, name="mullion")
        ctx.box(P(a, r + 0.05, z - 0.25), (0.32, 0.05, 0.05), orient=fr, mat="metal", bevel=0.008, name="sill")
        for s in (-1, 1):
            t = math.radians(a + s * 0)
            tang = (-math.sin(t), math.cos(t), 0)
            p = (c[0] + tang[0] * s * 0.28 + d[0] * 0.03, c[1] + tang[1] * s * 0.28 + d[1] * 0.03, z)
            ctx.box(p, (0.12, 0.38, 0.03), orient=fr, mat="red" if n % 2 == 0 else "dome", bevel=0.006,
                    taper=None, name="shutter")
        ctx.box(P(a, r + 0.04, z + 0.25), (0.3, 0.06, 0.04), orient=fr, mat="wall", bevel=0.01, name="hood")
        if n in (0, 3, 5):
            pc = P(a, r + 0.11, z - 0.2)
            ctx.lathe(pc, [(0, 0), (0.035, 0), (0.05, 0.08), (0, 0.08)], mat="rock", verts=10, name="pot")
            ctx.sphere((pc[0], pc[1], pc[2] + 0.12), 0.06, mat="green", verts=8, name="plant")
    # peeled whitewash patches (flat ochre blocks on the wall)
    for a, z, rr in ((-20, 1.6, 0.13), (200, 3.6, 0.12), (110, 2.3, 0.14), (-160, 2.2, 0.11)):
        ctx.lay_patch([body], P(a, R(z), z), rr, shape="diamond", mat="sand", height=0.008, name="patch")
    # vent slats high on the back
    ctx.kit.vent(ctx.frame(P(65, R(3.6) + 0.02, 3.6), dir=out(65), w=0.3, h=0.2))

    # ================= 4. spiral stair (clockwise from front-left) ====================
    N, A0, DA = 30, 225, 15
    Z_first, dz = 0.5, 4.0 / 29
    pts_s, pts_r = [], []
    for i in range(N + 2):
        a = A0 - DA * i
        z = Z_first + dz * min(i, N - 1)
        land = i >= N
        ctx.box(P(a, 1.33, z - 0.03), (0.44 if not land else 0.52, 0.38, 0.06), rot=(0, 0, a), mat="canvas",
                bevel=0.008, name="tread")
    for i in range(N + 2):
        a = A0 - DA * i
        z = Z_first + dz * min(i, N - 1)
        pts_s.append(P(a, 1.5, z - 0.1))
        pts_r.append(P(a, 1.5, z + 0.72))
    ctx.loft(pts_s, [(-0.025, -0.07), (0.025, -0.07), (0.025, 0.07), (-0.025, 0.07)], mat="metal", name="stringer")
    ctx.loft(pts_r, [(-0.03, -0.02), (0.03, -0.02), (0.03, 0.02), (-0.03, 0.02)], mat="red", name="handrail")
    # balusters
    for i in range(0, N + 2, 2):
        a = A0 - DA * i
        z = Z_first + dz * min(i, N - 1)
        ctx.between(P(a, 1.5, z), P(a, 1.5, z + 0.72), 0.014, mat="metal", verts=8, name="baluster")
    # newel posts + caps at bottom and top
    for i in (0, N + 1):
        a = A0 - DA * i
        z = Z_first + dz * min(i, N - 1)
        ctx.between(P(a, 1.5, z), P(a, 1.5, z + 0.78), 0.03, mat="red", verts=8, name="newel")
        ctx.sphere(P(a, 1.5, z + 0.8), 0.04, mat="accent", verts=10, name="newel_cap")
    # supports: legs to the ground under the first treads, wall braces higher up
    for i in range(1, 11, 3):
        a = A0 - DA * i
        z = Z_first + dz * i
        ctx.between(P(a, 1.5, Z0 + 0.06), P(a, 1.5, z - 0.1), 0.03, mat="metal", verts=8, name="stair_leg")
        ctx.cyl(P(a, 1.5, Z0 + 0.08), 0.06, 0.04, mat="rock", verts=8, name="stair_foot")
    for i in range(12, N, 2):
        if 14 <= i <= 19:
            continue
        a = A0 - DA * i
        z = Z_first + dz * i
        ctx.between(P(a, R(z - 0.5) + 0.02, z - 0.55), P(a, 1.5, z - 0.1), 0.02, mat="metal", verts=8, name="stair_brace")
    # top landing door in the wall
    ad = A0 - DA * (N + 1) + 4
    zl = Z_first + dz * (N - 1)
    ctx.box(P(ad, R(zl + 0.4) + 0.01, zl + 0.38), (0.06, 0.4, 0.76), mat="secondary", rot=(0, 0, ad), bevel=0.008, name="roof_door")
    ctx.box(P(ad, R(zl + 0.4) + 0.025, zl + 0.78), (0.09, 0.5, 0.05), mat="metal", rot=(0, 0, ad), bevel=0.008, name="roof_door_lintel")
    ctx.sphere(P(ad + 6, R(zl + 0.4) + 0.05, zl + 0.38), 0.025, mat="accent", verts=8, name="roof_door_knob")

    # ================= 5. water tank on legs, beside the stair ==========================
    ta = -22
    tc = P(ta, 1.40, 0)
    tx, ty = tc[0], tc[1]
    zp = 1.45
    legs = []
    for k in range(4):
        t = math.radians(45 + 90 * k + ta)
        lx, ly = tx + 0.17 * math.cos(t), ty + 0.17 * math.sin(t)
        legs.append((lx, ly))
        ctx.between((lx, ly, Z0 + 0.05), (lx, ly, zp), 0.026, mat="metal", verts=8, name="tank_leg")
        ctx.cyl((lx, ly, Z0 + 0.07), 0.05, 0.04, mat="rock", verts=8, name="tank_foot")
    for zb in (0.85, 1.2):
        for k in range(4):
            a1, b1 = legs[k], legs[(k + 1) % 4]
            ctx.between((a1[0], a1[1], zb), (b1[0], b1[1], zb), 0.013, mat="metal", verts=6, name="tank_brace")
    ctx.cyl((tx, ty, zp + 0.025), 0.27, 0.05, mat="dark", verts=20, name="tank_deck")
    ctx.lathe((tx, ty, zp + 0.05), [(0, 0), (0.2, 0), (0.24, 0.05), (0.245, 0.5), (0.2, 0.56), (0, 0.58)],
              mat="canvas", verts=24, smooth=3, name="tank_body")
    for z in (0.14, 0.42):
        ctx.tube((tx, ty, zp + 0.05 + z), 0.255, 0.235, 0.035, mat="metal", verts=24, name="tank_hoop")
    ctx.cyl((tx, ty, zp + 0.05 + 0.58 + 0.09), 0.26, 0.16, r2=0.02, mat="red", verts=24, name="tank_roof")
    ctx.sphere((tx, ty, zp + 0.05 + 0.58 + 0.18), 0.03, mat="accent", verts=8, name="tank_finial")
    D.ladder(ctx, (tx - 0.13, ty - 0.27, Z0 + 0.04), (tx - 0.13, ty - 0.27, zp + 0.5), width=0.1, rungs=6, up=(-1, 0, 0))
    # outlet pipe + valve wheel, and a feed pipe to the tower wall
    px, py = tx + 0.1, ty + 0.17
    ctx.kit.pipe([(px, py, zp + 0.04), (px, py, zp - 0.3), (px + 0.06, py + 0.02, zp - 0.38)], r=0.016)
    ctx.kit.joint((px, py, zp - 0.2), axis=(1, 0, 0), r=0.03, length=0.04)
    wp = P(ta + 40, R(1.9), 1.9)
    ctx.kit.pipe([(tx, ty + 0.2, zp + 0.3), (tx - 0.1, ty + 0.4, zp + 0.3), (wp[0] + 0.0, wp[1] - 0.06, 1.9)], r=0.014)
    ctx.kit.joint((tx, ty + 0.22, zp + 0.3), axis=(0, 1, 0), r=0.025, length=0.05)
    ctx.kit.fastener((tx, ty - 0.245, zp + 0.3), (0, -1, 0), size=0.014)
