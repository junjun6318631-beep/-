"""Zone: head - red helmet, yellow crest + swept horn fins, glowing eyes, grill mouth, ear discs, neck."""
import math


def ell(n, rx, ry):
    return [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def build(ctx):
    # ---------- 1. primary forms ----------
    neck = ctx.cyl((0, 0, 4.82), 0.2, 0.26, mat="chrome", name="neck")
    ctx.tube((0, 0, 4.96), 0.27, 0.2, 0.06, mat="yellow", name="neck_collar")
    ctx.tube((0, 0, 4.82), 0.22, 0.17, 0.05, mat="dark", name="neck_gap")
    # helmet shell
    zs = [4.9, 5.0, 5.15, 5.3, 5.42, 5.5]
    rx = [0.24, 0.30, 0.31, 0.29, 0.22, 0.12]
    ry = [0.27, 0.34, 0.35, 0.33, 0.26, 0.15]
    helmet = ctx.loft([(0, -0.02, z) for z in zs], ell(24, 1, 1), scales=list(zip(rx, ry)),
                      mat="red", name="helmet")
    # face mask: blue front block under the brow
    mask = ctx.box((0, -0.27, 5.06), (0.42, 0.2, 0.3), mat="blue", taper=(0.92, 0.92), name="face_mask")
    jaw = ctx.box((0, -0.25, 4.93), (0.34, 0.2, 0.12), mat="white", taper=(0.9, 0.9), name="chin_guard")
    # brow visor: yellow bar across the forehead
    brow = ctx.box((0, -0.3, 5.24), (0.5, 0.14, 0.08), mat="yellow", name="brow")
    # back of helmet
    nape = ctx.box((0, 0.27, 5.0), (0.4, 0.14, 0.2), mat="blue", name="nape")

    # ---------- eyes ----------
    for s in ctx.sides():
        ctx.box((0.1 * s, -0.37, 5.13), (0.14, 0.04, 0.07), mat="dark", rot=(0, 0, -8 * s), name="eye_socket")
        ctx.box((0.1 * s, -0.395, 5.13), (0.11, 0.025, 0.045), mat="yellow", rot=(0, 0, -8 * s), name="eye")
        ctx.box((0.12 * s, -0.33, 5.22), (0.2, 0.06, 0.03), mat="dark", rot=(0, 0, 14 * s), name="brow_slant")
        ctx.sphere((0.1 * s, -0.4, 5.13), 0.012, mat="white", name="eye_glint")

    # ---------- mouth grill plate ----------
    mf = ctx.frame((0, -0.375, 4.97), dir=(0, -1, 0), w=0.24, h=0.1)
    ctx.kit.vent(mf)
    ctx.box((0, -0.372, 4.97), (0.3, 0.02, 0.15), mat="chrome", name="grill_frame")
    for k in range(-2, 3):
        ctx.box((0.05 * k, -0.4, 4.97), (0.012, 0.014, 0.09), mat="dark", name="grill_slat")
    ctx.box((0, -0.375, 5.06), (0.06, 0.03, 0.05), mat="red", name="nose_bridge")

    # ---------- crest (yellow fin along the head's top) ----------
    ys = [-0.3, -0.18, -0.04, 0.1, 0.22]
    zb = [5.3, 5.42, 5.49, 5.45, 5.33]
    hs = [0.07, 0.17, 0.26, 0.2, 0.07]
    path = [(0, y, z) for y, z in zip(ys, zb)]
    prof = [(-0.03, 0.0), (0.03, 0.0), (0.02, 1.0), (-0.02, 1.0)]
    crest = ctx.loft(path, prof, scales=[(1, h) for h in hs], mat="yellow", samples=4, name="crest")
    base = ctx.loft([(0, y, z - 0.01) for y, z in zip(ys, zb)], ell(10, 1, 1),
                    scales=[(0.07, 0.05)] * 5, mat="chrome", name="crest_base")
    ctx.kit.emblem(ctx.frame((0, -0.335, 5.36), dir=(0, -1, 0), w=0.16, h=0.1))
    ctx.sphere((0, -0.29, 5.5), 0.035, mat="glow", name="crest_jewel")
    ctx.cyl((0, 0.2, 5.38), 0.03, 0.1, mat="chrome", dir=(0, 1, 0.2), name="crest_tail_cap")
    ctx.cyl((0, -0.31, 5.31), 0.028, 0.06, mat="chrome", dir=(0, -1, 0.5), name="crest_nose")

    # ---------- horn fins (swept out and up) ----------
    for s in ctx.sides():
        pts = [(0.2 * s, -0.12, 5.3), (0.3 * s, -0.08, 5.45), (0.4 * s, 0.05, 5.65), (0.5 * s, 0.25, 5.88)]
        hp = [(-0.035, 0.0), (0.035, 0.0), (0.02, 1.0), (-0.02, 1.0)]
        fin = ctx.loft(pts, hp, scales=[(1.0, 0.06), (1.2, 0.07), (0.9, 0.08), (0.2, 0.05)],
                       mat="yellow", up=(0.3 * s, 0.0, 1), samples=5, name="horn_fin")
        ctx.sphere((0.2 * s, -0.12, 5.3), 0.055, mat="chrome", name="horn_ball")
        ctx.kit.joint((0.2 * s, -0.12, 5.3), axis=(1, 0, 0), r=0.04)
        ctx.tube((0.25 * s, -0.1, 5.38), 0.07, 0.04, 0.03, mat="red", dir=(0.6 * s, 0.2, 0.7), name="horn_collar")
        ctx.sphere((0.5 * s, 0.25, 5.87), 0.025, mat="glow", name="horn_tip")
        ctx.lay_curve([helmet], [(0.28 * s, -0.2, 5.4), (0.22 * s, -0.05, 5.47), (0.1 * s, 0.1, 5.47)], 0.025,
                      mat="chrome", name="helmet_trim")

    # ---------- ear discs ----------
    for s in ctx.sides():
        x = 0.34 * s
        ctx.cyl((x, 0.0, 5.1), 0.15, 0.1, mat="blue", dir=(s, 0, 0), name="ear_disc")
        ctx.tube((0.4 * s, 0.0, 5.1), 0.15, 0.115, 0.05, mat="chrome", dir=(s, 0, 0), name="ear_rim")
        ctx.cyl((0.42 * s, 0.0, 5.1), 0.08, 0.04, mat="yellow", dir=(s, 0, 0), name="ear_hub")
        ctx.kit.joint((0.45 * s, 0.0, 5.1), axis=(1, 0, 0), r=0.04)
        ctx.box((0.3 * s, -0.12, 5.1), (0.06, 0.16, 0.12), mat="dark", name="ear_mount")
        ctx.kit.light((0.33 * s, -0.22, 4.98), normal=(0.3 * s, -0.9, 0), r=0.022)
        ctx.box((0.2 * s, -0.33, 4.97), (0.1, 0.1, 0.14), mat="white", rot=(0, 0, 25 * s), name="cheek_guard")

    # ---------- 3. tertiary: planned detail clusters ----------
    # crest: chrome edge strip and bulb row
    ctx.lay_curve([helmet], [(0, -0.3, 5.3), (0, -0.1, 5.47), (0, 0.15, 5.46), (0, 0.24, 5.34)], 0.03,
                  mat="chrome", up=(0, 0, 1), name="crest_strip")
    for k in range(4):
        y = -0.1 + 0.1 * k
        ctx.kit.light((0.03, y, 5.56 - 0.02 * abs(k - 1.5)), normal=(1, 0, 0), r=0.014)
    # horn fins: banded stripes and tip cap
    for s in ctx.sides():
        ctx.tube((0.24 * s, -0.1, 5.38), 0.06, 0.035, 0.02, mat="chrome", dir=(0.6 * s, 0.2, 0.7), name="horn_ring")
        ctx.sphere((0.25 * s, -0.33, 5.24), 0.03, mat="chrome", name="brow_cap")
    # ear discs: spokes, hub bolt cap, caps
    for s in ctx.sides():
        with ctx.group() as g:
            ctx.box((0.405 * s, 0.0, 5.1 + 0.11), (0.03, 0.02, 0.05), mat="dark", name="ear_spoke")
        ctx.radial(g, 8, axis=(1, 0, 0), center=(0.405 * s, 0.0, 5.1))
        ctx.tube((0.395 * s, 0.0, 5.1), 0.1, 0.085, 0.03, mat="chrome", dir=(s, 0, 0), name="ear_inner")
        ctx.sphere((0.45 * s, 0.0, 5.1), 0.035, mat="chrome", name="ear_cap")
        ctx.lay_curve([helmet], [(0.3 * s, -0.05, 5.32), (0.32 * s, 0.1, 5.3), (0.27 * s, 0.2, 5.15)], 0.022,
                      mat="blue", name="side_seam")
        # cheek vent
        ctx.kit.vent(ctx.frame((0.31 * s, -0.2, 4.97), dir=(s, 0, 0), w=0.14, h=0.08))
        ctx.box((0.17 * s, -0.4, 5.0), (0.03, 0.02, 0.03), mat="yellow", name="cheek_stud")
        ctx.box((0.2 * s, -0.375, 5.05), (0.06, 0.02, 0.03), mat="chrome", name="mask_trim")
        ctx.box((0.3 * s, 0.27, 5.0), (0.05, 0.05, 0.16), mat="chrome", name="nape_post")
        ctx.cyl((0.14 * s, 0.35, 5.0), 0.045, 0.08, mat="dark", dir=(0, 1, 0), name="rear_port")
        ctx.cyl((0.14 * s, 0.4, 5.0), 0.03, 0.03, mat="glow", dir=(0, 1, 0), name="rear_glow")
    # neck rings
    for k in range(3):
        ctx.tube((0, 0, 4.76 + 0.07 * k), 0.215, 0.18, 0.025, mat="dark" if k % 2 else "chrome", name="neck_rib")
    # mouth plate: extra slats and lower trim
    for k in (-3, 3):
        ctx.box((0.05 * k, -0.4, 4.97), (0.012, 0.014, 0.09), mat="dark", name="grill_slat")
    ctx.box((0, -0.38, 4.9), (0.2, 0.02, 0.02), mat="chrome", name="grill_lower")
    ctx.box((0, -0.38, 5.04), (0.2, 0.02, 0.02), mat="chrome", name="grill_upper")
    # forehead: brow pips and side guards
    for k in (-2, -1, 0, 1, 2):
        ctx.kit.light((0.07 * k, -0.375, 5.24), normal=(0, -1, 0), r=0.012)
    # rear and side plating through the kit
    nf = ctx.face(nape, "+Y")
    ctx.kit.dress(nf, mat="red")
    ctx.kit.dress(ctx.face(jaw, "-Y"), mat="white")
    for s in ctx.sides():
        ctx.box((0.1 * s, -0.385, 5.185), (0.13, 0.02, 0.012), mat="chrome", name="eye_lid")
        ctx.box((0.1 * s, -0.385, 5.08), (0.13, 0.02, 0.012), mat="chrome", name="eye_sill")
        ctx.box((0.27 * s, -0.17, 5.4), (0.05, 0.1, 0.05), mat="blue", rot=(0, 0, 20 * s), name="temple_block")
