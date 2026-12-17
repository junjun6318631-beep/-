"""Zone: legs_L - real_robot left leg: hip ball, thigh shell over frame, knee with pistons,
shin with calf vents, ankle frame, wide foot with toe/heel blocks and treads."""
from mathutils import Vector
from hmlib import detail as D


def build(ctx):
    kit = ctx.kit
    X = 0.55
    hip = Vector(ctx.anchor("hip_L"))

    # ---------- 1. primary forms ----------
    # hip ball joint under the skirt
    ctx.sphere(hip, 0.2, mat="frame", name="hip_ball")
    kit.joint(hip, axis=(1, 0, 0), r=0.17, length=0.5)
    # thigh: dark frame core + white shell (narrowing downwards)
    ctx.box((X, 0.0, 2.25), (0.4, 0.36, 1.0), mat="frame", name="thigh_frame")
    thigh = ctx.box((X, -0.04, 2.3), (0.58, 0.5, 0.9), mat="primary", dir=(0, 0, -1),
                    taper=(0.82, 0.86), name="thigh_shell")
    # knee block (frame) and kneecap
    ctx.box((X, 0.0, 1.62), (0.5, 0.46, 0.3), mat="frame", name="knee_frame")
    cap = ctx.prism((X, -0.3, 1.65), [(-0.26, -0.14), (0.26, -0.14), (0.3, 0.0), (0.18, 0.2),
                                      (-0.18, 0.2), (-0.3, 0.0)], 0.12,
                    mat="red", rot=(90, 0, 0), name="kneecap")
    # shin: frame + armour (wider than thigh), calf bulge at the back
    ctx.box((X, 0.02, 1.0), (0.44, 0.42, 1.05), mat="frame", name="shin_frame")
    shin = ctx.box((X, -0.04, 1.02), (0.7, 0.6, 0.95), mat="primary", dir=(0, 0, -1),
                   taper=(0.78, 0.8), name="shin_shell")
    side = lambda c, d: ctx.frame((0, 0, 0), dir=(1, 0, 0), w=1.0, h=1.0)
    calf = ctx.prism((X, 0.0, 1.0), [(0.18, 0.48), (0.4, 0.3), (0.44, -0.2), (0.3, -0.46), (0.18, -0.46)],
                     0.5, mat="secondary", orient=side(0, 0), name="calf_pack")
    # ankle frame
    ctx.box((X, 0.02, 0.4), (0.38, 0.34, 0.2), mat="frame", name="ankle_frame")
    # foot: sole block, toe block, heel block
    foot = ctx.box((X, -0.05, 0.17), (0.72, 0.9, 0.22), mat="primary", name="foot_body")
    toe = ctx.prism((X, -0.62, 0.15), [(-0.34, -0.13), (0.2, -0.13), (0.2, 0.13), (-0.12, 0.13), (-0.34, -0.04)],
                    0.68, mat="secondary", orient=side(0, 0), name="toe_block")
    heel = ctx.prism((X, 0.5, 0.15), [(-0.2, -0.13), (0.26, -0.13), (0.3, 0.0), (0.12, 0.17), (-0.2, 0.17)],
                     0.62, mat="secondary", orient=side(0, 0), name="heel_block")
    ctx.box((X, -0.1, 0.04), (0.6, 1.4, 0.08), mat="dark", name="sole")

    # ---------- 2. secondary forms ----------
    # thigh armour panels
    f = ctx.face(thigh, "-Y")
    kit.dress(f.sub(-0.46, -0.46, 0.46, 0.46), fasteners=False)
    fs = ctx.face(thigh, "+X")
    kit.dress(fs.sub(-0.4, -0.4, 0.4, 0.4), fasteners=False)
    # hip skirt cuff: red band ring around thigh top
    ctx.tube((X, 0.0, 2.72), 0.3, 0.26, 0.08, mat="accent", name="thigh_collar")
    # kneecap dress
    kit.dress(ctx.face(cap, "+Z").sub(-0.35, -0.35, 0.35, 0.35), mat="red", fasteners=False)
    # knee side joints
    for s in (1, -1):
        kit.joint((X + 0.27 * s, 0.0, 1.62), axis=(1, 0, 0), r=0.1, length=0.12)
    # exposed pistons behind knee
    for s in (1, -1):
        x = X + 0.16 * s
        D.piston(ctx, (x, 0.26, 2.05), (x, 0.3, 1.2), 0.03)
    kit.pipe([(X, 0.26, 2.0), (X + 0.02, 0.34, 1.6), (X, 0.32, 1.25)], r=0.012)
    # shin armour
    fsh = ctx.face(shin, "-Y")
    kit.dress(fsh.sub(-0.46, -0.46, 0.46, 0.46), fasteners=False)
    kit.dress(ctx.face(shin, "+X").sub(-0.4, -0.4, 0.4, 0.4), fasteners=False)
    # calf thruster vents
    kit.vent(ctx.frame((X, 0.455, 1.15), dir=(0, 1, 0), w=0.4, h=0.3))
    for s in (1, -1):
        ctx.lathe((X + 0.14 * s, 0.44, 0.7), [(0, 0), (0.05, 0), (0.07, 0.08), (0.09, 0.14), (0.06, 0.14)],
                  dir=(0, 1, 0), mat="metal", name="calf_nozzle")
    # ankle joint
    kit.joint((X, 0.02, 0.4), axis=(1, 0, 0), r=0.1, length=0.5)
    # foot panels
    kit.dress(ctx.face(foot, "+Z").sub(-0.4, -0.45, 0.4, 0.2), fasteners=False)
    kit.dress(ctx.frame((X, -0.62, 0.285), dir=(0, 0, 1), w=0.5, h=0.3), mat="blue", fasteners=False)
    kit.dress(ctx.frame((X, 0.5, 0.325), dir=(0, 0, 1), w=0.44, h=0.2), mat="blue", fasteners=False)
    # sole treads
    D.ribs(ctx, (X, -0.7, 0.01), (X, 0.45, 0.01), 5, (0.56, 0.05, 0.03), mat="rubber")

    # medium armour: blue thigh side fins, red shin V chevron, ankle guards, knee side plates
    for s_ in (1, -1):
        ctx.prism((X + 0.3 * s_, -0.04, 2.35), [(-0.2, 0.42), (0.2, 0.42), (0.26, -0.2), (-0.1, -0.42)],
                  0.05, mat="secondary", orient=ctx.frame((0, 0, 0), dir=(s_, 0, 0), w=1, h=1), name="thigh_fin")
        ctx.prism((X + 0.34 * s_, -0.04, 1.05), [(-0.25, 0.4), (0.25, 0.4), (0.22, -0.3), (-0.12, -0.4)],
                  0.05, mat="secondary", orient=ctx.frame((0, 0, 0), dir=(s_, 0, 0), w=1, h=1), name="shin_fin")
        ctx.prism((X + 0.19 * s_, -0.16, 0.42), [(-0.1, -0.12), (0.12, -0.12), (0.16, 0.1), (-0.1, 0.12)],
                  0.07, mat="red", orient=ctx.frame((0, 0, 0), dir=(s_, 0, 0), w=1, h=1), name="ankle_guard")
    ctx.prism((X, -0.35, 1.15), [(-0.3, 0.1), (0.0, -0.1), (0.3, 0.1), (0.3, 0.2), (0.0, 0.0), (-0.3, 0.2)],
              0.04, mat="red", rot=(90, 0, 0), name="shin_chevron")
    # ---------- 3. tertiary ----------
    kit.light((X, -0.82, 0.18), normal=(0, -1, 0), r=0.03)
    
