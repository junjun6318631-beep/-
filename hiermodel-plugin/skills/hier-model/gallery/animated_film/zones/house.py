"""Zone: house - leaning, bulging half-timbered bakery cottage (animated_film).
Walls: one bulging loft (z 0.45..3.10), eave/top plate flat at z=3.10 for the roof."""
import math
from mathutils import Vector
from hmlib import detail as D

A, B, CY = 1.90, 1.65, 0.40           # wall half sizes and centre y
ZT = 3.10                              # eave height (wall top)
NODES = [(0.45, 0.97), (1.00, 1.00), (1.95, 1.03), (2.60, 1.02), (ZT, 1.00)]
EXP = 6.0


def S(z):
    z = max(NODES[0][0], min(NODES[-1][0], z))
    for (z0, s0), (z1, s1) in zip(NODES, NODES[1:]):
        if z <= z1:
            return s0 + (s1 - s0) * (z - z0) / (z1 - z0)
    return 1.0


def sq(a, b, n=40, e=EXP):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        pts.append((a * math.copysign(abs(c) ** (2 / e), c), b * math.copysign(abs(s) ** (2 / e), s)))
    return pts


def rr(w, h, r, n=3):
    r = min(r, w / 2, h / 2)
    pts = []
    for cx, cy, a0 in [(w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)]:
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def arch(w, hs, n=10):
    r = w / 2
    pts = [(-r, 0), (r, 0), (r, hs)]
    for k in range(1, n):
        a = math.pi * k / n
        pts.append((r * math.cos(a), hs + r * math.sin(a)))
    pts.append((-r, hs))
    return pts


NRM = {"F": (0, -1, 0), "B": (0, 1, 0), "R": (1, 0, 0), "L": (-1, 0, 0)}
ROT = {"F": (90, 0, 0), "B": (90, 0, 180), "R": (90, 0, 90), "L": (90, 0, -90)}


def surf(side, u, z):
    s = S(z)
    if side in "FB":
        k = max(0.0, 1 - abs(u / (A * s)) ** EXP) ** (1 / EXP)
        y = CY - B * s * k if side == "F" else CY + B * s * k
        return Vector((u, y, z))
    k = max(0.0, 1 - abs((u - CY) / (B * s)) ** EXP) ** (1 / EXP)
    x = A * s * k * (1 if side == "R" else -1)
    return Vector((x, u, z))


def wp(side, u, z, d, sink=0.02):
    return surf(side, u, z) + Vector(NRM[side]) * (d / 2 - sink)


def build(ctx):
    P = ctx.prism

    def plate(side, u, z, w, h, d, mat, sink=0.02, spin=0.0, r=0.0, name="plate", prof=None):
        pr = prof if prof else (rr(w, h, r) if r > 0 else
                                [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])
        return P(wp(side, u, z, d, sink), pr, d, mat=mat, rot=ROT[side], spin=spin, name=name)

    def stud(side, u, z0, z1, w=0.085, d=0.07):
        return plate(side, u, (z0 + z1) / 2, w, z1 - z0, d, "timber", sink=0.03, name="stud")

    def brace(side, u0, z0, u1, z1, w=0.075, d=0.065):
        L = math.hypot(u1 - u0, z1 - z0)
        ang = math.degrees(math.atan2(z1 - z0, u1 - u0))
        if side in "BL":
            ang = -ang
        return plate(side, (u0 + u1) / 2, (z0 + z1) / 2, L, w, d, "timber", sink=0.03, spin=ang, name="brace")

    # ================= 1. primary forms =================
    ctx.prism((0, CY, 0.36), sq(1.97, 1.72), 0.32, mat="stone", smooth=0, bevel=0.05, name="plinth")
    path = [(0, CY, z) for z, _ in NODES]
    ctx.loft(path, sq(A, B), scales=[(s, s) for _, s in NODES], mat="wall", name="walls")
    # jetty beam between the floors and flat top plate (the roof sits on this)
    s = S(1.95)
    ctx.prism((0, CY, 1.95), sq(A * s + 0.06, B * s + 0.06), 0.14, mat="timber", bevel=0.03, name="jetty")
    ctx.prism((0, CY, ZT - 0.05), sq(A + 0.03, B + 0.03), 0.10, mat="timber", bevel=0.025, name="top_plate")
    # round corner posts
    for sx in (1, -1):
        for fy in (-1, 1):
            z0, z1 = 0.45, ZT - 0.08
            k = 0.5 ** (1 / EXP)
            x = sx * (A * 1.0 * k + 0.0)
            y = CY + fy * B * k
            ctx.cyl((x * 1.01, y * 1.0 + (CY - CY * 1.0), (z0 + z1) / 2), 0.075, z1 - z0, mat="timber",
                    verts=10, name="corner_post")
    # stone cobbles around the plinth edge
    for i in range(22):
        t = 2 * math.pi * (i + 0.5) / 22
        c, sn = math.cos(t), math.sin(t)
        x = 1.97 * math.copysign(abs(c) ** (2 / EXP), c)
        y = CY + 1.72 * math.copysign(abs(sn) ** (2 / EXP), sn)
        ctx.sphere((x * 1.015, CY + (y - CY) * 1.015, 0.40), 0.12 + 0.02 * math.sin(i * 2.3), mat="stone",
                   verts=10, name="cobble")

    # ================= 2. front: door, step, lantern =================
    wy = surf("F", 0, 1.0).y
    ctx.box((0, -1.35, 0.34), (1.25, 0.30, 0.12), mat="stone", bevel=0.04, name="step")
    ctx.box((0, -1.40, 0.43), (0.62, 0.22, 0.03), mat="accent", bevel=0.012, name="door_mat")
    DB = 0.44                                   # door base z
    P(wp("F", 0, DB, 0.10, 0.03), arch(1.0, 0.93), 0.10, mat="timber", rot=ROT["F"], bevel=0.03, name="door_frame")
    P(wp("F", 0, DB, 0.08, -0.025), arch(0.80, 0.93), 0.08, mat="door", rot=ROT["F"], bevel=0.025, name="door")
    fy = wy - 0.065 - 0.04
    for dx in (-0.2, 0.0, 0.2):                 # plank grooves
        ctx.box((dx, fy + 0.02, DB + 0.55), (0.014, 0.012, 0.92), mat="dark", bevel=0, name="plank")
    for zz in (0.62, 1.12):                      # iron straps with hinges
        ctx.box((0.0, fy + 0.005, zz), (0.78, 0.022, 0.07), mat="metal", name="strap")
        for sx in (-1, 1):
            ctx.kit.joint((sx * 0.36, fy - 0.005, zz), axis=(0, 1, 0), r=0.04)
            ctx.kit.fastener((sx * 0.18, fy - 0.01, zz), (0, -1, 0), size=0.032)
    ctx.cyl((0, fy - 0.005, 1.55), 0.12, 0.03, mat="timber", dir=(0, -1, 0), name="peep_rim")
    ctx.cyl((0, fy - 0.02, 1.55), 0.085, 0.02, mat="window", dir=(0, -1, 0), name="peep_glass")
    ctx.sphere((0, fy - 0.02, 1.0), 0.07, mat="metal", hemi=True, dir=(0, -1, 0), name="knocker_boss")
    ctx.torus((0, fy - 0.06, 0.93), 0.085, 0.02, mat="metal", dir=(0, -1, 0), minor=8, name="knocker_ring")
    ctx.box((0, fy - 0.04, 1.03), (0.05, 0.05, 0.05), mat="metal", name="knocker_hasp")
    # lantern by the door
    ctx.box((0.66, wy - 0.07, 1.62), (0.05, 0.14, 0.04), mat="metal", name="lantern_arm")
    ctx.kit.light((0.66, wy - 0.17, 1.52), normal=(0, -1, 0), r=0.055)
    ctx.cyl((0.66, wy - 0.17, 1.63), 0.07, 0.05, mat="metal", r2=0.03, name="lantern_hood")

    # ================= 3. bay window full of bread =================
    bx0, bx1, fx0, fx1, by0, byf = 0.30, 1.72, 0.62, 1.40, -1.20, -1.47
    poly = [(bx0 - 1.0, by0), (bx1 - 1.0, by0), (fx1 - 1.0, byf), (fx0 - 1.0, byf)]
    ctx.prism((1.0, 0, 0.50), [(x, y) for x, y in poly], 0.40, mat="timber", bevel=0.03, name="bay_base")
    ctx.prism((1.0, 0, 1.66), poly, 0.12, mat="timber", bevel=0.03, name="bay_head")
    ctx.prism((1.0, 0, 1.78), [(x * 1.07, y * 1.0 + (-0.01 if y < -1.3 else 0)) for x, y in poly],
              0.12, mat="roof", smooth=0, bevel=0.04, name="bay_roof")
    ang = math.degrees(math.atan2(byf - by0, fx1 - bx1))   # side pane direction
    pz, ph = 1.28, 0.62
    ctx.box((1.0 + (fx0 + fx1) / 2 - 1.0 + 0.0, byf + 0.02, pz), (fx1 - fx0, 0.025, ph), mat="glass", bevel=0, name="bay_glass")
    for sx in (1, -1):
        cx = sx * ((bx1 - 1.0) + (fx1 - 1.0)) / 2
        cy_ = (by0 + byf) / 2
        L = math.hypot(fx1 - bx1, byf - by0)
        ctx.box((1.0 + cx, cy_, pz), (L, 0.025, ph), mat="glass", bevel=0, rot=(0, 0, sx * -abs(ang) if sx > 0 else abs(ang)), name="bay_glass_side")
    for (x, y) in [(fx0, byf), (fx1, byf), (bx0, by0 - 0.0), (bx1, by0)]:
        ctx.cyl((x, y, 1.28), 0.04, 0.72, mat="timber", verts=8, name="bay_post")
    ctx.box((1.0, byf + 0.01, 1.28), (0.045, 0.05, 0.66), mat="timber", name="bay_mullion")
    ctx.box((1.0, byf + 0.01, 1.58), (0.8, 0.05, 0.04), mat="timber", name="bay_transom")
    # shelves inside
    ctx.box((1.0, -1.33, 0.72 + 0.0), (1.0, 0.24, 0.05), mat="timber", bevel=0.015, name="shelf_low")
    ctx.box((1.0, -1.30, 1.18), (0.95, 0.20, 0.04), mat="timber", bevel=0.015, name="shelf_mid")
    # front panels of the bay (kit plates)
    f = ctx.frame((1.0, byf - 0.0, 0.62), dir=(0, -1, 0), w=0.7, h=0.30)
    ctx.kit.dress(f, mat="door", split=(1, 1), fasteners=False, inset="none")
    # loaves
    for i, x in enumerate((0.64, 0.86, 1.08, 1.30)):
        r = 0.095 + 0.012 * (i % 2)
        ctx.lathe((x, -1.34, 0.745), [(0, 0), (r * 0.9, 0.01), (r, 0.05), (r * 0.8, 0.10), (0.0, 0.125)],
                  mat="bread", smooth=4, name="loaf")
    for (x, tilt) in ((0.72, 14), (0.85, 4), (1.0, -8)):
        ctx.between((x - 0.07 * math.sin(math.radians(tilt)) * 0, -1.30, 1.20),
                    (x + 0.18 * math.sin(math.radians(tilt)) , -1.30 + 0.0, 1.20 + 0.01), 0.04, mat="bread", name="baguette")
    for x in (1.18, 1.34):
        ctx.sphere((x, -1.31, 1.255), 0.075, mat="bread", name="bun")
    # pretzel shelf-top basket: small loaf pile
    ctx.sphere((0.60, -1.31, 1.22), 0.06, mat="bread", name="bun")

    # ================= 4. bench by the door =================
    bxl = -1.2
    ctx.box((bxl, -1.35, 0.76), (0.98, 0.27, 0.07), mat="timber", bevel=0.025, name="bench_seat")
    for sx in (-1, 1):
        ctx.box((bxl + sx * 0.42, -1.35, 0.55), (0.07, 0.24, 0.40), mat="timber", bevel=0.02, name="bench_leg")
        ctx.box((bxl + sx * 0.45, -1.30, 1.06), (0.06, 0.06, 0.62), mat="timber", bevel=0.02, name="bench_post")
    for zz in (0.98, 1.15):
        ctx.box((bxl, -1.28, zz), (0.9, 0.04, 0.08), mat="timber", bevel=0.015, name="bench_rail")
    ctx.box((bxl - 0.15, -1.36, 0.83), (0.38, 0.2, 0.08), mat="flower", bevel=0.035, name="cushion")
    ctx.sphere((bxl + 0.25, -1.35, 0.86), 0.07, mat="bread", name="bench_loaf")

    # ================= 5. signboard with pretzel =================
    sx0, sz = -1.22, 1.58
    ctx.box((sx0, -1.40, sz + 0.0), (0.0 + 0.62, 0.05, 0.46), mat="door", bevel=0.03, name="sign_board")
    f = ctx.frame((sx0, -1.425, sz), dir=(0, -1, 0), w=0.5, h=0.34)
    ctx.kit.emblem(f)
    for sx in (-1, 1):
        ctx.between((sx0 + sx * 0.25, -1.40, sz + 0.23), (sx0 + sx * 0.25, -1.36, 1.89), 0.008, mat="metal", name="chain")
        ctx.box((sx0 + sx * 0.25, -1.30, sz + 0.12), (0.03, 0.2, 0.03), mat="metal", name="sign_arm")
    # pretzel on the board: two lobes + top arch + crossing strands
    pk = 0.30
    py = -1.47
    for sx in (-1, 1):
        ctx.torus((sx0 + sx * 0.55 * pk * 0.6, py, sz - 0.05), 0.30 * pk * 0.6 * 1.0, 0.032, mat="bread",
                  dir=(0, -1, 0), minor=8, name="pretzel_lobe")
    arc = [(sx0 + 0.52 * pk * math.cos(math.radians(a)), py, sz - 0.02 + 0.52 * pk * math.sin(math.radians(a)))
           for a in range(195, 346 - 180 + 360, 20) if True]
    arc = [(sx0 + 0.34 * math.cos(math.radians(a)) * 0.62, py, sz - 0.01 + 0.34 * math.sin(math.radians(a)) * 0.62)
           for a in range(10, 171, 20)]
    circ = [(0.05, 0.0), (0.035, 0.035), (0.0, 0.05), (-0.035, 0.035), (-0.05, 0.0), (-0.035, -0.035), (0.0, -0.05), (0.035, -0.035)]
    ctx.loft(arc, [(x * 0.65, y * 0.65) for x, y in circ], mat="bread", samples=2, name="pretzel_arch")
    ctx.between((sx0 - 0.07, py, sz - 0.08), (sx0 + 0.08, py, sz + 0.05), 0.026, mat="bread", name="pretzel_cross")
    ctx.between((sx0 + 0.07, py, sz - 0.08), (sx0 - 0.08, py, sz + 0.05), 0.026, mat="bread", name="pretzel_cross")

    # ================= 6. timber framing =================
    # front ground floor (left of door under the sign, and right of bay)
    for u in (-0.62, 0.62, -1.78 + 0.18):
        stud("F", u, 0.46, 1.90)
    stud("F", 1.72, 0.46, 1.90)
    brace("F", -0.62, 0.50, -1.60, 1.30)
    # upper floor front
    for u in (-1.62, -0.5, 0.0, 0.5, 1.62):
        stud("F", u, 2.02, ZT - 0.10)
    brace("F", -0.5, 2.05, -1.62, 2.95)
    brace("F", 0.5, 2.05, 1.62, 2.95)
    # back
    for u in (-1.5, -0.75, 0.0, 0.75, 1.5):
        stud("B", u, 0.46, 1.90)
        stud("B", u, 2.02, ZT - 0.10)
    brace("B", -1.5, 0.5, -0.75, 1.8)
    brace("B", 1.5, 0.5, 0.75, 1.8)
    # sides
    for side in "LR":
        for u in (CY - 1.2, CY + 1.2 - 0.0, CY + 0.0):
            stud(side, u, 2.02, ZT - 0.10)
        stud(side, CY - 0.95, 0.46, 1.90)
        stud(side, CY + 0.95, 0.46, 1.90)
        brace(side, CY - 0.95, 0.5, CY - 0.1, 1.70)
        brace(side, CY + 0.95, 0.5, CY + 0.1, 1.70)

    # ================= 7. windows =================
    def window(side, u, z, w=0.50, h=0.60, shut=True, box=True, tilt=(5, -3), round_=False):
        plate(side, u, z, w + 0.16, h + 0.16, 0.10, "timber", sink=0.03, r=0.06, name="win_frame")
        plate(side, u, z, w, h, 0.07, "window", sink=-0.0, r=0.04, name="win_glow")
        plate(side, u, z, 0.045, h, 0.095, "timber", sink=0.0, name="win_mullion_v")
        plate(side, u, z + h * 0.1, w, 0.045, 0.095, "timber", sink=0.0, name="win_mullion_h")
        plate(side, u, z - h / 2 - 0.12, w + 0.22, 0.06, 0.16, "timber", sink=0.03, r=0.02, name="win_sill")
        if shut:
            for k, sg in enumerate((-1, 1)):
                uu = u + sg * (w / 2 + 0.17)
                plate(side, uu, z, 0.27, h + 0.10, 0.045, "door", sink=0.0, spin=tilt[k], r=0.07, name="shutter")
                plate(side, uu, z - 0.12, 0.27, 0.05, 0.065, "timber", sink=0.0, spin=tilt[k], name="shutter_brace")
        if box:
            zb = z - h / 2 - 0.27
            plate(side, u, zb, w + 0.24, 0.17, 0.17, "timber", sink=0.04, r=0.03, name="window_box")
            n = Vector(NRM[side])
            tdir = Vector((-n.y, n.x, 0)) if side in "FB" else Vector((n.y * 0 - 0, 0, 0))
            base = surf(side, u, zb + 0.08) + n * 0.09
            tdir = Vector((1, 0, 0)) if side in "FB" else Vector((0, 1, 0))
            for k in range(5):
                off = (k - 2) * (w + 0.1) / 4
                p = base + tdir * off
                ctx.sphere((p.x, p.y, p.z + 0.03), 0.055 + 0.01 * (k % 2), mat="grass", hemi=True, name="box_leaf")
                ctx.sphere((p.x, p.y, p.z + 0.095 + 0.015 * (k % 2)), 0.042, mat="flower" if k % 2 == 0 else "accent",
                           name="box_flower")

    window("F", -1.10, 2.52)
    window("F", 1.10, 2.52, tilt=(-4, 6))
    # back windows (calm)
    window("B", -0.8, 1.20, shut=False, box=False)
    window("B", 0.8, 2.52, shut=True, box=False, tilt=(3, -5))
    # side windows: upper rectangular, lower round
    for side in "LR":
        window(side, CY, 2.50, shut=True, box=True, tilt=(-5, 4))
        zc = 1.20
        ux = CY
        dr = (NRM[side])
        p = surf(side, ux, zc)
        n = Vector(dr)
        ctx.torus(p + n * 0.05, 0.25, 0.045, mat="timber", dir=dr, minor=8, name="round_frame")
        ctx.cyl(p + n * 0.025, 0.25, 0.05, mat="window", dir=dr, name="round_glow")
        ctx.box(p + n * 0.06, (0.04, 0.04, 0.5) if side in "LR" and False else (0.04 if side in "FB" else 0.04, 0.04 if side in "FB" else 0.5, 0.5 if side in "FB" else 0.04), mat="timber", bevel=0.01, name="round_bar")
        ctx.box(p + n * 0.06, (0.5, 0.04, 0.04) if side in "FB" else (0.04, 0.04, 0.5), mat="timber", bevel=0.01, name="round_bar")

    # ================= 8. small functional detail =================
    # downpipe and bright attic vents
    ctx.kit.pipe([(1.80, -1.14, 2.9), (1.84, -1.12, 1.4), (1.84, -1.12, 0.55)], r=0.028)
    f = ctx.frame(surf("F", 0.0, 2.7) + Vector((0, -0.04, 0)), dir=(0, -1, 0), w=0.30, h=0.22)
    ctx.kit.vent(f)
    for side in "LR":
        p = surf(side, CY, 2.95)
        ctx.kit.joint((p.x, p.y, p.z - 0.2), axis=NRM[side], r=0.05)
