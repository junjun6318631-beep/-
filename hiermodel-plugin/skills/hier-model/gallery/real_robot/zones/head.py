"""Zone: head - faceted helmet, V-fin, sensor eyes, vented mask, side pods, vulcans, neck frame."""
from hmlib import detail as D
from mathutils import Vector


def build(ctx):
    kit = ctx.kit
    # ---- 1. primary forms ----
    # neck frame (dark inner frame, meets torso at z 4.85)
    neck = ctx.cyl((0, 0.0, 4.82), 0.15, 0.24, mat="frame", verts=8, name="neck_core")
    ctx.tube((0, 0.0, 4.74), 0.19, 0.13, 0.06, mat="dark", verts=8, name="neck_ring_lo")
    ctx.tube((0, 0.0, 4.93), 0.2, 0.14, 0.05, mat="metal", verts=8, name="neck_ring_hi")
    kit.joint((0, 0.0, 4.85), axis=(1, 0, 0), r=0.08, length=0.34)
    # neck frame struts
    for s in ctx.sides():
        ctx.between((0.1 * s, 0.08, 4.76), (0.15 * s, 0.1, 4.97), 0.018, mat="metal")
        ctx.box((0.12 * s, -0.1, 4.8), (0.05, 0.1, 0.12), mat="dark")

    # helmet shell: skull (white), chamfered by taper
    skull = ctx.box((0, 0.06, 5.2), (0.66, 0.66, 0.46), mat="white", taper=(0.82, 0.86), name="skull")
    cheek = ctx.box((0, -0.12, 5.08), (0.6, 0.46, 0.26), mat="white", taper=(0.8, 0.9), name="cheek")
    brow = ctx.box((0, -0.3, 5.36), (0.56, 0.22, 0.12), mat="blue", taper=(0.9, 0.7),
                   dir=(0, 0, 1), name="brow")
    # face mask below the visor
    mask = ctx.box((0, -0.34, 5.04), (0.36, 0.2, 0.26), mat="secondary", taper=(0.85, 0.75), name="mask")
    chin = ctx.wedge((0, -0.4, 4.93), (0.26, 0.14, 0.1), mat="white", name="chin", rot=(0, 0, 180))
    # visor housing + glass
    visor = ctx.box((0, -0.38, 5.24), (0.46, 0.12, 0.14), mat="dark", name="visor_housing")
    ctx.box((0, -0.445, 5.24), (0.4, 0.02, 0.095), mat="glass", name="visor_glass")
    for s in ctx.sides():
        ctx.box((0.1 * s, -0.46, 5.24), (0.14, 0.02, 0.045), mat="sensor", name="eye")
        ctx.box((0.1 * s, -0.455, 5.24), (0.17, 0.012, 0.065), mat="frame", name="eye_frame")
    # rear helmet block
    back = ctx.box((0, 0.36, 5.18), (0.46, 0.2, 0.36), mat="white", taper=(0.85, 0.8), name="back_shell")

    # ---- V fin ----
    for s in ctx.sides():
        pts = [(0.02, 0), (0.1, 0.0), (0.3, 0.30), (0.22, 0.30)]
        fin = ctx.prism((0.02 * s, -0.36, 5.44), [(x * s * 1.0, z) for x, z in [(0.0, 0.0), (0.12, 0.0), (0.3, 0.3), (0.2, 0.3)]],
                        0.03, mat="yellow", rot=(90, 0, 0), name="v_fin")
    ctx.box((0, -0.38, 5.44), (0.07, 0.07, 0.08), mat="red", name="fin_gem")
    ctx.box((0, -0.34, 5.52), (0.06, 0.2, 0.05), mat="red", taper=(0.6, 0.9), name="crest_red")
    # antenna stubs
    for s in ctx.sides():
        ctx.between((0.12 * s, 0.1, 5.4), (0.15 * s, 0.12, 5.7), 0.01, mat="metal")
        ctx.cyl((0.15 * s, 0.12, 5.72), 0.013, 0.05, mat="red", verts=6)

    # ---- side pods and vulcans ----
    for s in ctx.sides():
        pod = ctx.box((0.38 * s, 0.0, 5.12), (0.13, 0.36, 0.3), mat="blue", taper=(0.85, 0.8), name="pod")
        ctx.box((0.43 * s, -0.04, 5.14), (0.03, 0.2, 0.18), mat="dark", name="pod_cover")
        ctx.cyl((0.45 * s, -0.12, 5.14), 0.035, 0.03, mat="sensor", dir=(s, 0, 0), verts=8, name="pod_lens")
        # vulcan barrels pair
        for dz in (-0.045, 0.045):
            ctx.cyl((0.3 * s, -0.42, 5.1 + dz), 0.026, 0.28, mat="dark", dir=(0, -1, 0), verts=8, name="vulcan")
            ctx.tube((0.3 * s, -0.56, 5.1 + dz), 0.03, 0.017, 0.03, mat="metal", dir=(0, -1, 0), verts=8, name="muzzle")
        ctx.box((0.3 * s, -0.3, 5.1), (0.1, 0.1, 0.17), mat="frame", name="vulcan_mount")
        # ear plate
        ctx.box((0.34 * s, 0.14, 5.3), (0.08, 0.24, 0.16), mat="red", taper=(0.8, 0.8), name="ear_red")

    # ---- 2. secondary: dressed panels ----
    kit.dress(ctx.face(skull, "+Z"), mat="white", fasteners=False)
    for s in ctx.sides():
        sx = "+X" if s > 0 else "-X"
        kit.panel(ctx.face(cheek, sx), mat="white")
        kit.vent(ctx.face(pod, sx).sub(-0.3, -0.2, 0.3, 0.2))
    kit.panel(ctx.face(back, "+Y"), mat="white")
    kit.dress(ctx.face(mask, "-Y"), mat="secondary", inset="none", fasteners=False)
    kit.panel(ctx.face(brow, "+Z"), mat="blue")

    # ---- 3. tertiary ----
    # mouth vent slats on the mask
    f = ctx.face(mask, "-Y")
    kit.vent(f.sub(-0.3, -0.35, 0.3, 0.1).offset(0.01))
    # yellow cheek vents and little lights
    for s in ctx.sides():
        kit.light((0.22 * s, -0.42, 5.34), normal=(0, -1, 0), r=0.012)
        D.indicator_row(ctx, ctx.face(cheek, "-Y").sub(0.15 * s - 0.1, -0.2, 0.15 * s + 0.1, -0.1), n=3)
        ctx.box((0.26 * s, -0.31, 5.0), (0.07, 0.03, 0.1), mat="yellow", name="cheek_vent")
    kit.emblem(ctx.face(brow, "-Y").sub(-0.12, -0.3, 0.12, 0.3).offset(0.0))
    kit.greeble(ctx.face(back, "+Y"), n=4)
    kit.pipe([(0.1, 0.05, 4.78), (0.18, 0.15, 4.9), (0.12, 0.28, 5.0)], r=0.008)
    kit.pipe([(-0.1, 0.05, 4.78), (-0.18, 0.15, 4.9), (-0.12, 0.28, 5.0)], r=0.008)
