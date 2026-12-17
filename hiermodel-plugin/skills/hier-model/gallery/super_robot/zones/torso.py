"""Zone: torso - barrel red chest, yellow V plate + emblem, blue waist, pelvis + belt buckle, sockets."""
import math
from hmlib import detail as D


def ell(n, rx, ry):
    return [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def build(ctx):
    # ---------- 1. primary forms ----------
    # barrel chest: lofted ellipse, widest at the pecs
    zs = [3.55, 3.8, 4.1, 4.4, 4.7, 4.88]
    rx = [0.62, 0.95, 1.12, 1.10, 0.80, 0.52]
    ry = [0.42, 0.58, 0.68, 0.66, 0.52, 0.38]
    path = [(0, 0.05, z) for z in zs]
    chest = ctx.loft(path, ell(24, 1.0, 1.0), scales=list(zip(rx, ry)), mat="red", name="chest")
    # narrow blue waist
    waist = ctx.loft([(0, 0, 3.0), (0, 0, 3.35), (0, 0, 3.7)], ell(16, 1.0, 1.0),
                     scales=[(0.5, 0.4), (0.4, 0.33), (0.5, 0.4)], mat="blue", name="waist")
    # pelvis block
    pelvis = ctx.box((0, 0, 2.85), (1.25, 0.9, 0.5), mat="blue", name="pelvis")
    # collar ring and neck socket
    collar = ctx.lathe((0, 0, 4.7), [(0.0, 0.0), (0.62, 0.0), (0.66, 0.08), (0.5, 0.2), (0.34, 0.24), (0.0, 0.24)],
                       mat="red", smooth=3, name="collar")
    neck = ctx.cyl((0, 0, 4.88), 0.26, 0.14, mat="chrome", name="neck_ring")
    neck2 = ctx.tube((0, 0, 4.93), 0.3, 0.2, 0.04, mat="yellow", name="neck_rim")
    # back mount
    back = ctx.box((0, 0.52, 4.1), (0.8, 0.22, 0.7), mat="dark", name="back_mount")
    ctx.kit.dress(ctx.face(back, "+Y"), mat="secondary", fasteners=False)

    # ---------- sockets: chrome balls and rings ----------
    for s in ctx.sides():
        sh = (1.0 * s, 0.0, 4.35)
        ctx.sphere((0.9 * s, 0, 4.35), 0.28, mat="chrome", name="shoulder_ball")
        ctx.tube((1.08 * s, 0, 4.35), 0.36, 0.28, 0.07, mat="yellow", dir=(s, 0, 0), name="shoulder_ring")
        ctx.cyl((0.98 * s, 0, 4.35), 0.42, 0.3, r2=0.36, mat="red", dir=(s, 0, 0), name="shoulder_boss")
        ctx.kit.joint((1.08 * s, 0, 4.35), axis=(1, 0, 0), r=0.17)
        hp = (0.48 * s, 0, 2.85)
        ctx.sphere(hp, 0.3, mat="chrome", name="hip_ball")
        ctx.kit.joint(hp, axis=(1, 0, 0), r=0.16)
        ctx.tube((0.48 * s, 0, 2.78), 0.36, 0.28, 0.1, mat="yellow", name="hip_ring")

    # ---------- 2. secondary: V chest plate, emblem, belt, skirts ----------
    S = ctx.surface([chest])
    V = [(-0.98, 0.52), (-0.5, 0.56), (0, -0.02), (0.5, 0.56), (0.98, 0.52), (0.62, 0.1), (0, -0.62), (-0.62, 0.1)]
    V = [(0.0, -0.62), (0.62, 0.1), (0.98, 0.52), (0.5, 0.56), (0, -0.02), (-0.5, 0.56), (-0.98, 0.52), (-0.62, 0.1)]
    ctx.lay_patch(S, (0, -0.6, 4.2), 1.0, shape=V, height=0.05, profile="flat", mat="yellow",
                  dir=(1, 0, 0), up=(0, -1, 0), name="v_plate")
    for s in ctx.sides():
        # chrome trim along both edges of each V arm
        ctx.lay_curve(S, [(0.04 * s, -0.66, 3.6), (0.6 * s, -0.55, 4.3), (0.97 * s, -0.36, 4.72)], 0.035,
                      mat="chrome", up=(0, -1, 0), name="v_trim_out")
        ctx.lay_curve(S, [(0.04 * s, -0.64, 4.2), (0.5 * s, -0.62, 4.76), (0.97 * s, -0.36, 4.74)], 0.035,
                      mat="chrome", up=(0, -1, 0), name="v_trim_in")
        # bulbs along the arm
        for k in range(4):
            t = 0.2 + 0.2 * k
            x, z = 0.04 + (0.97 - 0.04) * t, 3.88 + 0.8 * t
            ctx.kit.light((x * s, -0.62 + 0.3 * t * t, z), normal=(0.3 * s, -0.85, 0.15), r=0.035)
        # pec panel seam + side vents
        # shoulder yoke seams on the red chest
        ctx.lay_curve(S, [(0.98 * s, -0.33, 4.0), (1.02 * s, -0.1, 4.2), (0.98 * s, 0.2, 4.4)], 0.025,
                      mat="black", name="yoke_seam")
        ctx.lay_curve(S, [(0.8 * s, -0.42, 3.78), (0.95 * s, -0.3, 4.0)], 0.025, mat="black", name="pec_seam")
        # lower chest bulbs
        for k in range(5):
            ctx.kit.light(((0.2 + 0.16 * k) * s, -0.55 + 0.01 * k * k, 3.74 + 0.0), normal=(0.2 * s, -0.8, -0.2), r=0.028)
    # round chest emblem: chrome disc, red ring, kit v_crest
    ctx.lay_patch(S, (0, -0.64, 4.0), 0.27, shape="circle", height=0.05, profile="dome", mat="chrome", name="emblem_disc")
    ctx.torus((0, -0.67, 4.0), 0.27, 0.035, mat="red", dir=(0, -1, 0), name="emblem_ring")
    ctx.kit.emblem(ctx.frame((0, -0.7, 4.0), dir=(0, -1, 0), w=0.36, h=0.36))
    ctx.lay_curve(S, [(-1.0, -0.2, 3.72), (-0.5, -0.5, 3.66), (0.5, -0.5, 3.66), (1.0, -0.2, 3.72)], 0.025,
                  mat="black", up=(0, -1, 0), name="chest_seam")
    # collar: yellow petals round the neck
    with ctx.group() as g:
        ctx.prism((0.0, -0.5, 4.78), [(-0.1, 0), (0.1, 0), (0.07, 0.17), (-0.07, 0.17)], 0.05, mat="yellow",
                  dir=(0, 0.3, 1), name="collar_petal")
    ctx.radial(g, 10, axis=(0, 0, 1), center=(0, 0, 4.7))
    for k in range(14):
        a = 2 * math.pi * k / 14
        ctx.box((0.3 * math.cos(a), 0.3 * math.sin(a), 4.96), (0.07, 0.05, 0.05), mat="chrome",
                rot=(0, 0, math.degrees(a)), name="neck_rib")
    # shoulder sockets: ring of bulbs, spokes
    for s in ctx.sides():
        for k in range(6):
            a = 2 * math.pi * k / 6
            ctx.kit.light((1.12 * s, 0.31 * math.cos(a), 4.35 + 0.31 * math.sin(a)), normal=(s, 0, 0), r=0.03)
        with ctx.group() as g:
            ctx.box((1.06 * s, 0.0, 4.35 + 0.355), (0.12, 0.05, 0.07), mat="chrome", name="socket_rib")
        ctx.radial(g, 14, axis=(1, 0, 0), center=(1.06 * s, 0, 4.35))
        for k in range(3):
            ctx.box((1.04 * s, 0, 4.35), (0.1, 0.62, 0.06), mat="yellow", rot=(60 * k, 0, 0), name="socket_spoke")
    # back plates and exhaust vents
    for s in ctx.sides():
        pf = ctx.frame((0.55 * s, 0.6, 4.25), dir=(0, 1, 0), w=0.7, h=0.7)
        ctx.kit.dress(pf, mat="yellow")
        ctx.kit.vent(ctx.frame((0.55 * s, 0.68, 3.75), dir=(0, 1, 0), w=0.5, h=0.2))
    ctx.kit.joint((0, 0.55, 4.1), axis=(0, 1, 0), r=0.2)
    ctx.kit.dress(ctx.face(back, "+Y"), mat="secondary", fasteners=False)
    # waist: rings, ab plates, chrome pipes
    for z in (3.15, 3.35, 3.55):
        ctx.torus((0, 0, z), 0.42, 0.035, mat="chrome", name="waist_ring")
    with ctx.group() as g:
        ctx.box((0, -0.4, 3.35), (0.16, 0.08, 0.2), mat="blue", taper=(0.9, 0.9), name="ab_plate")
    ctx.radial(g, 8, axis=(0, 0, 1), center=(0, 0, 3.35))
    for s in ctx.sides():
        ctx.kit.pipe([(0.4 * s, -0.12, 3.0), (0.46 * s, -0.16, 3.3), (0.4 * s, -0.12, 3.64)], r=0.03)
    # belt + buckle
    ctx.box((0, 0, 3.02), (1.3, 0.96, 0.14), mat="yellow", name="belt")
    ctx.box((0, -0.5, 3.02), (0.36, 0.1, 0.3), mat="yellow", name="buckle", taper=(0.9, 0.9))
    ctx.kit.emblem(ctx.frame((0, -0.58, 3.02), dir=(0, -1, 0), w=0.26, h=0.26))
    ctx.tube((0, -0.54, 3.02), 0.18, 0.13, 0.05, mat="chrome", dir=(0, -1, 0), name="buckle_ring")
    for s in ctx.sides():
        for k in range(3):
            ctx.kit.light(((0.2 + 0.18 * k) * s + 0.1 * s, -0.49, 3.02), normal=(0, -1, 0), r=0.03)
    # pelvis dress
    ctx.kit.dress(ctx.face(pelvis, "-Y").sub(-0.5, -0.5, 0.5, 0.1), mat="blue")
    ctx.kit.dress(ctx.face(pelvis, "+Y").sub(-0.5, -0.5, 0.5, 0.1), mat="blue")
    # hip skirts
    for s in ctx.sides():
        for i, (y, w, d) in enumerate(((-0.4, 0.46, 0.36), (0.0, 0.3, 0.5), (0.4, 0.46, 0.36))):
            pl = ctx.box((0.72 * s, y, 2.7), (w, 0.3, d), mat="red", taper=(0.85, 0.85), name="skirt")
            if i != 1:
                ctx.kit.dress(ctx.face(pl, "-Y" if i == 0 else "+Y"), mat="yellow", fasteners=False)
        ctx.kit.joint((0.48 * s, 0, 2.62), axis=(1, 0, 0), r=0.1)
        for y in (-0.4, 0.0, 0.4):
            ctx.kit.joint((0.72 * s, y, 2.93), axis=(0, 1, 0), r=0.05)
            ctx.box((0.72 * s, y, 2.46), (0.36 if y else 0.24, 0.24, 0.04), mat="chrome", name="skirt_hem")
        ctx.kit.dress(ctx.face(pelvis, "+X" if s > 0 else "-X").sub(-0.4, -0.4, 0.4, 0.4), mat="yellow", fasteners=False)
        # back exhaust sockets
        ctx.tube((0.45 * s, 0.6, 4.1), 0.2, 0.13, 0.08, mat="chrome", dir=(0, 1, 0), name="exhaust_ring")
        for k in range(5):
            a = 2 * math.pi * k / 5
            ctx.kit.light((0.45 * s + 0.16 * math.cos(a), 0.66, 4.1 + 0.16 * math.sin(a)), normal=(0, 1, 0), r=0.022)
        ctx.kit.pipe([(0.45 * s, 0.6, 3.9), (0.4 * s, 0.7, 3.4), (0.3 * s, 0.5, 3.1)], r=0.035)
        for k in range(4):
            ctx.kit.light(((0.15 + 0.16 * k) * s, 0.49, 3.02), normal=(0, 1, 0), r=0.028)
        ctx.box((0.3 * s, 0.4, 3.35), (0.3, 0.1, 0.5), mat="blue", taper=(0.85, 0.85), name="lumbar_plate")
        ctx.lay_curve(S, [(0.5 * s, 0.4, 4.7), (0.8 * s, 0.35, 4.4), (0.95 * s, 0.25, 4.1)], 0.03, mat="chrome",
                      up=(0, 1, 0), name="back_trim")
    # codpiece
    cod = ctx.box((0, -0.45, 2.68), (0.3, 0.12, 0.34), mat="yellow", taper=(0.85, 0.85), name="codpiece")
    ctx.kit.dress(ctx.face(cod, "+Z"), mat="red", fasteners=False)
