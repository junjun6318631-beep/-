"""Zone: torso - chest, collar, waist frame, pelvis with skirts (real_robot kit)."""
from hmlib import detail as D
from mathutils import Vector


def build(ctx):
    k = ctx.kit

    def dr(f, mat=None, inset='none', split=(2, 1), fasteners=False):
        return k.dress(f, mat=mat, inset=inset, split=split, fasteners=fasteners)
    # ---------------- 1. primary forms ----------------
    # chest: lower dark box, upper blue shell tapered, front wedge (V shape)
    chest_core = ctx.box((0, 0.05, 4.2), (1.9, 1.15, 1.1), mat="frame", name="chest_core")
    chest_up = ctx.box((0, 0.05, 4.3), (2.05, 1.2, 0.75), mat="blue", taper=(0.92, 0.9), name="chest_upper")
    chest_low = ctx.box((0, 0.0, 3.82), (1.7, 1.0, 0.3), mat="white", taper=(0.8, 0.9), name="chest_lower")
    # V front: slanted blue prows left and right of a centre keel
    for s_ in ctx.sides():
        ctx.prism((s_ * 0.5, -0.585, 4.62),
                  [(-0.45, 0.0), (0.45, 0.0), (0.45, 0.12), (-0.45, 0.22)] if s_ > 0 else
                  [(-0.45, 0.0), (0.45, 0.0), (0.45, 0.22), (-0.45, 0.12)],
                  0.1, mat="white", rot=(90, 0, 0), name="chest_brow")
    ctx.wedge((0, -0.6, 4.3), (0.16, 0.12, 0.8), mat="white", rot=(0, 0, 180), name="chest_keel")
    # back hull
    back_hull = ctx.box((0, 0.5, 4.2), (1.7, 0.3, 0.9), mat="white", taper=(0.95, 0.95), name="back_hull")
    # collar ring and neck seat
    collar = ctx.tube((0, 0, 4.82), 0.4, 0.26, 0.2, mat="white", verts=8, name="collar")
    ctx.cyl((0, 0, 4.75), 0.3, 0.2, mat="frame", verts=8, name="neck_seat")
    # waist frame
    waist = ctx.box((0, 0, 3.35), (0.8, 0.7, 0.6), mat="frame", name="waist_core")
    # pelvis
    pelvis = ctx.box((0, 0, 2.85), (1.3, 1.0, 0.5), mat="white", taper=(0.95, 0.95), name="pelvis")
    ctx.box((0, 0, 3.08), (1.1, 0.9, 0.12), mat="frame", name="pelvis_top")

    # ---------------- 2. secondary: dressed faces ----------------
    f = ctx.face(chest_up, "-Y")
    dr(f.sub(-0.5, -0.5, 0.0, 0.5), mat="blue", split=(1, 2), fasteners=True)
    dr(f.sub(0.0, -0.5, 0.5, 0.5), mat="blue", split=(1, 2), fasteners=True)
    fb = ctx.face(back_hull, "+Y")
    dr(fb.sub(-0.5, -0.5, 0.0, 0.5), mat="white")
    dr(fb.sub(0.0, -0.5, 0.5, 0.5), mat="white")
    # chest lower plate dress
    dr(ctx.face(chest_low, "-Y"), mat="white", inset="vent")
    # top deck of chest
    dr(ctx.face(chest_up, "+Z").sub(-0.5, -0.5, -0.1, 0.5), mat="blue")
    dr(ctx.face(chest_up, "+Z").sub(0.1, -0.5, 0.5, 0.5), mat="blue")

    for s_ in ctx.sides():
        sf2 = ctx.frame((s_ * 0.93, -0.3, 4.2), dir=(s_, 0, 0), w=0.55, h=0.7)
        dr(sf2, mat="blue", split=(1, 2), fasteners=True)
    # cockpit hatch front centre
    hf = ctx.frame((0, -0.66, 4.15), dir=(0, -1, 0), w=0.5, h=0.4)
    D.hatch(ctx, hf, 0, 0, 0.5, 0.4)
    ctx.box(hf.at(0, 0.0, 0.0), (0.2, 0.12, 0.03), orient=hf, mat="glass", name="cockpit_glass")
    k.light(hf.at(0.0, 0.62, 0.02), normal=(0, -1, 0), r=0.02)
    k.emblem(ctx.frame((0, -0.67, 3.84), dir=(0, -1, 0), w=0.3, h=0.12))

    # yellow intake vents either side of the hatch
    for s in ctx.sides():
        vf = ctx.frame((s * 0.62, -0.665, 4.25), dir=(0, -1, 0), w=0.38, h=0.5)
        ctx.box(vf.at(0, 0, 0.0), (0.4, 0.52, 0.04), orient=vf, mat="yellow", name="intake_frame")
        k.vent(vf.offset(0.02))
        D.panelize(ctx, ctx.frame((s * 0.62, -0.66, 3.9), dir=(0, -1, 0), w=0.4, h=0.18), 2, 1, mat="red")

    # shoulder sockets (sides) with frame joints
    for s in ctx.sides():
        sh = Vector((s * 1.05, 0, 4.35))
        sock = ctx.cyl((s * 1.0, 0, 4.35), 0.3, 0.2, mat="frame", dir=(s, 0, 0), verts=8, name="shoulder_socket")
        ctx.tube((s * 1.07, 0, 4.35), 0.31, 0.22, 0.1, mat="dark", dir=(s, 0, 0), verts=8, name="socket_ring")
        k.joint(sh, axis=(s, 0, 0), r=0.17)
        ctx.box((s * 1.05, 0, 4.7), (0.2, 0.55, 0.12), mat="blue", taper=(0.8, 0.9), name="shoulder_cap")
        ctx.box((s * 1.05, 0, 4.0), (0.2, 0.6, 0.12), mat="blue", taper=(0.8, 0.9), name="shoulder_sill")
        # side panels
        sf = ctx.frame((s * 1.02, 0.0, 4.35), dir=(s, 0, 0), w=0.8, h=0.7)
        # collar armour wings
        ctx.prism((s * 0.38, -0.05, 4.9), [(-0.12, -0.35), (0.2, -0.3), (0.28, 0.0), (0.2, 0.3), (-0.12, 0.35)],
                  0.08, mat="blue", name="collar_wing")

    # collar dressing
    for a in (-1, 1):
        dr(ctx.frame((0, a * 0.42, 4.93), dir=(0, 0, 1), w=0.6, h=0.12), mat="white")

    # waist: frame ribs, abdomen plates, pistons
    for i in range(4):
        ctx.box((0, 0, 3.12 + i * 0.15), (0.92, 0.78, 0.04), mat="metal", name="waist_ring")
    for s in ctx.sides():
        ctx.box((s * 0.3, -0.38, 3.35), (0.3, 0.1, 0.55), mat="white", taper=(0.9, 0.9), name="abdomen_plate")
        D.piston(ctx, Vector((s * 0.4, -0.2, 3.1)), Vector((s * 0.4, -0.2, 3.62)), 0.04)
        D.piston(ctx, Vector((s * 0.15, 0.3, 3.1)), Vector((s * 0.15, 0.3, 3.62)), 0.035)
    for r in range(3):
        dr(ctx.frame((0, -0.46, 3.55 - r * 0.17), dir=(0, -1, 0), w=0.28, h=0.12), mat="white")
    k.pipe([Vector((0.1, -0.3, 3.1)), Vector((0.1, -0.36, 3.35)), Vector((0.1, -0.3, 3.6))], r=0.015)
    k.pipe([Vector((-0.1, -0.3, 3.1)), Vector((-0.1, -0.36, 3.35)), Vector((-0.1, -0.3, 3.6))], r=0.015)
    k.pipe([Vector((0.2, 0.36, 3.6)), Vector((0.25, 0.38, 3.35)), Vector((0.2, 0.36, 3.1))], r=0.015)

    # backpack mount at back anchor
    k.joint(ctx.anchor("back"), axis=(0, 1, 0), r=0.2)
    ctx.box((0, 0.62, 4.1), (0.9, 0.12, 0.7), mat="frame", name="back_mount")
    D.panelize(ctx, ctx.frame((0, 0.7, 4.1), dir=(0, 1, 0), w=0.8, h=0.6), 2, 2, mat="dark")

    # pelvis: hip joints, skirts on hinges
    for s in ctx.sides():
        hip = Vector((s * 0.48, 0, 2.85))
        k.joint(hip, axis=(1, 0, 0), r=0.2)
        ctx.cyl(hip, 0.24, 0.3, mat="frame", dir=(1, 0, 0), verts=8, name="hip_socket")
        # front skirt plate
        fs = ctx.box((s * 0.5, -0.56, 2.88), (0.55, 0.12, 0.5), mat="white", taper=(0.9, 0.85), rot=(10, 0, 0), name="front_skirt")
        dr(ctx.face(fs, "-Y"), mat="white")
        D.hinge(ctx, Vector((s * 0.5, -0.5, 3.12)), (1, 0, 0), 0.025, 0.4, knuckles=2)
        # side skirt plate
        ss = ctx.box((s * 0.74, 0, 2.9), (0.12, 0.7, 0.5), mat="white", taper=(0.85, 0.9), rot=(0, 0, 0), name="side_skirt")
        dr(ctx.face(ss, "+X" if s > 0 else "-X"), mat="white")
        D.hinge(ctx, Vector((s * 0.7, 0, 3.14)), (0, 1, 0), 0.025, 0.4, knuckles=2)
        # rear skirt
        rs = ctx.box((s * 0.4, 0.55, 2.9), (0.55, 0.12, 0.45), mat="white", taper=(0.9, 0.85), name="rear_skirt")
        dr(ctx.face(rs, "+Y"), mat="white")
        ctx.box((s * 0.5, -0.64, 2.68), (0.4, 0.04, 0.06), mat="red", name="skirt_trim")
    # crotch block
    ctx.box((0, -0.5, 2.78), (0.3, 0.2, 0.4), mat="red", taper=(0.7, 0.8), name="crotch_front")
    ctx.box((0, 0.5, 2.8), (0.4, 0.2, 0.3), mat="frame", name="crotch_rear")
    k.vent(ctx.frame((0, 0.62, 2.9), dir=(0, 1, 0), w=0.35, h=0.2))

    # ---------------- 3. tertiary ----------------
    for s in ctx.sides():
        k.light(Vector((s * 0.9, -0.62, 4.62)), normal=(0, -1, 0), r=0.025)
        k.greeble(ctx.frame((s * 0.8, 0.0, 4.7), dir=(0, 0, 1), w=0.5, h=0.4), n=3)
        k.greeble(ctx.frame((s * 0.45, 0.2, 4.76), dir=(0, 0, 1), w=0.3, h=0.3), n=2)
