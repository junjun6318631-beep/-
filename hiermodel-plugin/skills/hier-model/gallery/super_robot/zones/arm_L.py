"""Zone: arm_L - super robot left arm: red pauldron with yellow rim + spike fin, blue arm,
flared-cuff forearm with a blade fin, oversized clenched fist."""
import math
from hmlib import detail as D
from mathutils import Vector


def circ(n=28):
    return [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]


def flat_prism(ctx, center, axis, pts, thick, mat, name):
    """Prism whose outline is given in world offsets (a, b) = (world u-ish, world z) around
    `center`; extruded along `axis` (a world unit axis). Outline: axis X -> (y, z), axis Y -> (x, z)."""
    f = ctx.frame(center, dir=axis, w=1, h=1)
    ax = Vector(axis)
    loc = []
    for a, b in pts:
        w = Vector((0, a, b)) if abs(ax.x) > 0.5 else Vector((a, 0, b))
        loc.append((w.dot(f.u), w.dot(f.v)))
    return ctx.prism(center, loc, thick, mat=mat, orient=f, name=name)


def build(ctx):
    sh = Vector(ctx.anchor("shoulder_L"))
    X = 1.5

    # ================= 1. primary forms =================
    ctx.kit.joint(sh, axis=(1, 0, 0), r=0.2)                       # shoulder ball on the anchor
    zs = [3.97, 4.06, 4.25, 4.45, 4.62, 4.74, 4.82]
    sc = [0.82, 0.99, 1.0, 0.94, 0.80, 0.52, 0.18]
    pauld = ctx.loft([(1.45, 0.0, z) for z in zs], circ(), scales=[(0.5 * s, 0.55 * s) for s in sc],
                     mat="red", up=(0, 1, 0), name="pauldron")
    ctx.loft([(1.45, 0.0, 3.93), (1.45, 0.0, 4.07)], circ(), scales=[(0.505, 0.555), (0.52, 0.57)],
             mat="yellow", up=(0, 1, 0), name="pauldron_rim")
    ctx.cyl((X, 0.0, 3.99), 0.31, 0.1, mat="dark", verts=28, name="collar")
    upper = ctx.cyl((X, 0.0, 3.6), 0.27, 0.86, mat="blue", r2=0.25, dir=(0, 0, -1), verts=28, name="upper_arm")
    # elbow
    ctx.kit.joint((1.55, 0.0, 3.2), axis=(1, 0, 0), r=0.3)
    ctx.cyl((1.55, 0.0, 3.2), 0.17, 0.74, mat="chrome", dir=(1, 0, 0), verts=24, name="elbow_pin")
    # forearm (leans forward), thick
    lean = (0, -0.22, -1)
    fore = ctx.cyl((1.55, -0.12, 2.94), 0.31, 0.5, mat="blue", r2=0.34, dir=lean, verts=28, name="forearm")
    cuff = ctx.cyl((1.55, -0.21, 2.66), 0.36, 0.22, mat="red", r2=0.43, dir=lean, verts=28, name="cuff")
    # fist
    fc = Vector((1.55, -0.30, 2.40))
    ctx.sphere((1.55, -0.26, 2.56), 0.2, mat="chrome", verts=20, name="wrist")
    fist = ctx.box(fc, (0.72, 0.64, 0.54), mat="red", name="fist")

    # ================= 2. secondary forms =================
    # pauldron front: big dressed slab and the V emblem
    pf = ctx.frame((1.45, -0.53, 4.38), dir=(0, -1, 0), w=0.46, h=0.34)
    ctx.kit.dress(pf, mat="yellow", fasteners=False)
    ctx.kit.emblem(pf.sub(-0.3, -0.3, 0.3, 0.3).offset(0.05))
    # spike fin on the outer shoulder
    flat_prism(ctx, (1.95, 0.0, 4.45), (0, -1, 0),
               [(-0.2, -0.28), (0.33, 0.18), (-0.05, 0.12), (-0.2, 0.0)], 0.1, "yellow", "spike_fin")
    flat_prism(ctx, (1.95, 0.0, 4.45), (0, -1, 0),
               [(-0.2, -0.28), (0.33, 0.18), (0.3, 0.17), (-0.2, -0.24)], 0.14, "red", "spike_edge")
    # pauldron panel splits: yellow ribs running over the dome
    with ctx.group() as rib:
        ctx.loft([(1.45 + 0.50, 0.0, 4.0), (1.45 + 0.52, 0.0, 4.3), (1.45 + 0.4, 0.0, 4.65), (1.45 + 0.1, 0.0, 4.81)],
                 [(-0.02, -0.02), (0.02, -0.02), (0.02, 0.02), (-0.02, 0.02)], mat="yellow",
                 up=(0, 1, 0), samples=3, name="pauldron_rib")
    ctx.radial(rib, 9, axis=(0, 0, 1), center=(1.45, 0.0, 4.4), angle=320)
    # chrome pipe + lamp on the pauldron
    # upper arm: yellow bands, dark seams, chrome pistons on the back
    for z in (3.9, 3.4):
        ctx.torus((X, 0.0, z), 0.27, 0.03, mat="yellow", verts=28, name="band")
    for z in (3.82, 3.68, 3.54):
        ctx.torus((X, 0.0, z), 0.262, 0.012, mat="dark", verts=28, name="seam")
    f = ctx.frame((X + 0.26, 0.0, 3.64), dir=(1, 0, 0), w=0.3, h=0.5)
    ctx.kit.dress(f, mat="blue", fasteners=False)
    ctx.kit.pipe([(X - 0.06, 0.25, 3.9), (X - 0.06, 0.29, 3.55), (X - 0.02, 0.27, 3.3)], r=0.025)
    ctx.kit.pipe([(X + 0.06, 0.25, 3.9), (X + 0.06, 0.29, 3.55), (X + 0.02, 0.27, 3.3)], r=0.025)
    # elbow guard (yellow dome in front) and chrome end caps
    ctx.sphere((1.55, -0.24, 3.2), 0.24, mat="yellow", hemi=True, dir=(0, -1, 0), verts=24, name="elbow_guard")
    ctx.torus((1.55, -0.24, 3.2), 0.24, 0.03, mat="chrome", dir=(0, -1, 0), verts=24, name="elbow_ring")
    for s in (1, -1):
        ctx.cyl((1.55 + s * 0.37, 0.0, 3.2), 0.12, 0.04, mat="yellow", dir=(s, 0, 0), verts=20, name="elbow_cap")
    # forearm: dressed panels on front, outer, back; cuff rings; blade fin
    ctx.kit.dress(ctx.frame((1.55, -0.45, 2.98), dir=(0, -1, 0), w=0.42, h=0.34), mat="blue", fasteners=False)
    ctx.kit.dress(ctx.frame((1.55 + 0.33, -0.16, 2.95), dir=(1, 0, 0), w=0.3, h=0.36), mat="yellow", fasteners=False)
    ctx.torus((1.55, -0.2, 2.76), 0.355, 0.03, mat="yellow", dir=lean, verts=28, name="cuff_band")
    ctx.torus((1.55, -0.23, 2.58), 0.43, 0.035, mat="yellow", dir=lean, verts=28, name="cuff_ring")
    ctx.torus((1.55, -0.24, 2.52), 0.425, 0.02, mat="dark", dir=lean, verts=28, name="cuff_seam")
    blade = flat_prism(ctx, (1.9, 0.0, 2.9), (1, 0, 0),
                       [(-0.2, 0.28), (0.52, -0.08), (0.25, -0.16), (-0.1, 0.0)], 0.07, "yellow", "blade_fin")
    flat_prism(ctx, (1.9, 0.0, 2.9), (1, 0, 0),
               [(-0.2, 0.28), (0.52, -0.08), (0.48, -0.1), (-0.2, 0.24)], 0.1, "red", "blade_edge")

    # ================= 3. fist: fingers, thumb, knuckles =================
    fy = fc.y - 0.34
    for i in range(4):
        x = fc.x - 0.27 + i * 0.18
        ctx.sphere((x, fy + 0.04, fc.z + 0.2), 0.095, mat="red", verts=16, name="knuckle")        # big knuckle
        ctx.box((x, fy - 0.025, fc.z - 0.02), (0.16, 0.1, 0.32), mat="red", name="finger")      # curled finger front
        ctx.box((x, fy + 0.06, fc.z - 0.27), (0.16, 0.26, 0.1), mat="red", name="fingertip")    # curled under
        ctx.torus((x, fy - 0.07, fc.z + 0.07), 0.07, 0.01, mat="dark", dir=(0, 0, 1), verts=12, name="crease") if False else None
        ctx.box((x, fy - 0.08, fc.z + 0.08), (0.17, 0.03, 0.03), mat="dark", name="crease")
        ctx.box((x, fy - 0.08, fc.z - 0.14), (0.17, 0.03, 0.03), mat="dark", name="crease")
        ctx.sphere((x, fy - 0.02, fc.z + 0.2), 0.055, mat="yellow", verts=12, name="knuckle_cap")
    # thumb across the fingers
    ctx.cyl((fc.x, fy - 0.07, fc.z - 0.2), 0.08, 0.6, mat="red", dir=(1, 0, 0), verts=16, name="thumb")
    ctx.sphere((fc.x + 0.32, fy - 0.07, fc.z - 0.2), 0.08, mat="red", verts=14, name="thumb_tip")
    # back of the hand + wrist cuff plate
    ctx.kit.dress(ctx.frame((fc.x, fc.y + 0.32, fc.z + 0.02), dir=(0, 1, 0), w=0.5, h=0.38), mat="yellow", fasteners=False)
    ctx.kit.dress(ctx.frame((fc.x + 0.33, fc.y, fc.z), dir=(1, 0, 0), w=0.5, h=0.38), mat="yellow", fasteners=False)
    ctx.kit.light((fc.x, fy - 0.12, fc.z + 0.12), normal=(0, -1, 0), r=0.03) if False else None
    # blade fin ridges, fingertip caps
    for i in range(4):
        ctx.box((fc.x - 0.27 + i * 0.18, fy + 0.06, fc.z - 0.33), (0.17, 0.27, 0.025), mat="chrome", name="tip_cap")
    ctx.loft([(1.45, 0.0, 4.09), (1.45, 0.0, 4.13)], circ(), scales=[(0.53, 0.58), (0.53, 0.58)], mat="chrome", up=(0, 1, 0), name="rim_cap")
    ctx.loft([(1.45, 0.0, 3.9), (1.45, 0.0, 3.94)], circ(), scales=[(0.5, 0.55), (0.5, 0.55)], mat="chrome", up=(0, 1, 0), name="rim_foot")
    for z, k in ((4.32, 1.015), (4.56, 0.9)):
        ctx.loft([(1.45, 0.0, z), (1.45, 0.0, z + 0.03)], circ(), scales=[(0.5 * k, 0.55 * k)] * 2, mat="chrome", up=(0, 1, 0), name="pauldron_band")
    for z in (3.95, 3.3 + 0.0):
        ctx.cyl((X + (0.05 if z < 3.5 else 0), 0.0, z + (0.0 if z > 3.5 else 0.0)), 0.285 if z > 3.5 else 0.27, 0.03, mat="chrome", verts=28, name="arm_ring") if z > 3.5 else None
    ctx.cyl((X + 0.03, 0.0, 3.4), 0.265, 0.03, mat="chrome", verts=28, name="arm_ring")
    with ctx.group() as stud:
        ctx.cyl((1.55, -0.21 - 0.37 * 0.2, 2.76), 0.03, 0.04, mat="chrome", dir=(0.0, -0.2, -1), verts=12, name="cuff_stud") if False else None
        ctx.sphere((1.55 + 0.45, -0.24, 2.6), 0.03, mat="chrome", verts=10, name="cuff_stud")
    ctx.radial(stud, 8, axis=(0, -0.2, -1), center=(1.55, -0.24, 2.6))
    # more planned detail
    for ang in (-60, -30, 0, 30, 60):
        a = math.radians(ang)
        ctx.kit.light((1.45 + 0.5 * math.sin(a) * 0.98, -0.55 * math.cos(a) * 0.98, 4.02), normal=(math.sin(a), -math.cos(a), 0), r=0.035)
    # upper arm: slabs on all four sides
    for dx, dy in ((0, -1), (0, 1), (-1, 0)):
        c = (X + dx * 0.26, dy * 0.26, 3.64)
        ctx.kit.dress(ctx.frame(c, dir=(dx, dy, 0), w=0.3, h=0.5), mat="blue", fasteners=False)
    # forearm: back and inner slabs, long dark seams
    ctx.kit.dress(ctx.frame((1.55, 0.2, 2.95), dir=(0, 1, 0), w=0.4, h=0.34), mat="blue", fasteners=False)
    ctx.kit.dress(ctx.frame((1.55 - 0.33, -0.16, 2.95), dir=(-1, 0, 0), w=0.3, h=0.36), mat="yellow", fasteners=False)
    # stepped wrist guard under the cuff
    for i, (r, z) in enumerate(((0.40, 2.5), (0.37, 2.46))):
        ctx.cyl((1.55, -0.26, z + 0.04), r, 0.05, mat="dark" if i else "yellow", verts=28, name="wrist_step")
    # chrome elbow hydraulics front
    ctx.kit.pipe([(1.55 - 0.15, 0.2, 3.45), (1.55 - 0.15, 0.3, 3.2), (1.55 - 0.15, 0.22, 2.95)], r=0.022)
    ctx.kit.pipe([(1.55 + 0.15, 0.2, 3.45), (1.55 + 0.15, 0.3, 3.2), (1.55 + 0.15, 0.22, 2.95)], r=0.022)
    return
