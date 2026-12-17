"""Zone: arm_L - real_robot left arm: shoulder shell, upper arm, elbow with pistons, forearm, half-fist hand."""
from mathutils import Vector
from hmlib import detail as D


def V(*a):
    return Vector(a)


def build(ctx):
    def dress(f, mat, inset="none", split=None):
        return ctx.kit.dress(f, mat=mat, inset=inset, split=split, fasteners=False)

    sh = Vector(ctx.anchor("shoulder_L"))

    # ---------------- 1. primary forms ----------------
    # shoulder: inner frame block + big boxy armour shell
    s_core = ctx.box((1.38, 0, 4.3), (0.5, 0.7, 0.55), mat="frame", name="shoulder_core")
    ctx.sphere(sh + V(0.05, 0, 0), 0.15, mat="frame", verts=8, name="shoulder_ball")
    s_shell = ctx.box((1.55, 0, 4.42), (0.68, 0.95, 0.72), mat="white", taper=(0.88, 0.9),
                      name="shoulder_shell")  # tapered upward (local Z) -> slanted top
    s_low = ctx.box((1.6, 0, 4.02), (0.52, 0.8, 0.2), mat="white", taper=(0.8, 0.85),
                    rot=(180, 0, 0), name="shoulder_lower")
    # upper arm: frame + armour
    ua_a, ua_b = V(1.45, 0, 4.05), V(1.5, 0, 3.27)
    ctx.between(ua_a, ua_b, 0.23, mat="frame", name="upper_frame")
    ua_core = ctx.box((1.5, 0, 3.7), (0.46, 0.48, 0.64), mat="dark", name="upper_core")
    ua_out = ctx.box((1.68, 0, 3.68), (0.2, 0.46, 0.62), mat="white", name="upper_armour_out")
    ua_front = ctx.box((1.5, -0.22, 3.68), (0.4, 0.14, 0.6), mat="blue", name="upper_armour_front")
    # elbow
    ctx.kit.joint(V(1.5, 0, 3.22), axis=(1, 0, 0), r=0.2, length=0.5)
    # forearm: frame + armour (runs forward and down)
    fa_a, fa_b = V(1.5, 0, 3.18), V(1.5, -0.25, 2.58)
    ctx.between(fa_a, fa_b, 0.27, mat="frame", name="fore_frame")
    fdir = (fa_b - fa_a).normalized()
    fmid = (fa_a + fa_b) / 2
    fa_arm = ctx.box(fmid + V(0, -0.02, 0.0), (0.56, 0.56, 0.56), mat="white", taper=(0.8, 0.82),
                     dir=tuple(-fdir), name="fore_armour")
    # hand
    palm = ctx.box((1.5, -0.33, 2.38), (0.34, 0.22, 0.28), mat="dark", name="palm")
    palm_arm = ctx.box((1.5, -0.3, 2.5), (0.3, 0.16, 0.1), mat="white", taper=(0.9, 0.9), name="back_of_hand")

    # ---------------- 2. secondary: kit panels, trim, joints ----------------
    # shoulder panels
    for face, sub in (("+X", None), ("-Y", None), ("+Z", None), ("+Y", None)):
        f = ctx.face(s_shell, face)
        dress(f, "white")
    # red trim along the shoulder front-top edge and sides
    ctx.box((1.55, -0.485, 4.82), (0.6, 0.04, 0.05), mat="red", name="s_trim_top")
    ctx.box((1.88, -0.1, 4.5), (0.04, 0.85, 0.08), mat="red", name="s_trim_out")
    ctx.box((1.55, -0.49, 4.4), (0.55, 0.03, 0.1), mat="red", name="s_trim_front")
    ctx.box((1.55, 0.49, 4.4), (0.55, 0.03, 0.1), mat="red", name="s_trim_rear")
    # lower shoulder panel + underside
    dress(ctx.face(s_low, "+X"), "blue")
    dress(ctx.face(s_low, "-Y"), "blue")
    # shoulder pivot ring: hinge pins in the socket
    ctx.kit.joint(sh + V(0.15, 0, 0.0), axis=(1, 0, 0), r=0.12, length=0.2)
    # thruster underneath the shoulder
    ctx.lathe((1.72, 0.15, 3.97), [(0, 0), (0.1, 0), (0.1, 0.04), (0.16, 0.2), (0.13, 0.2), (0.08, 0.07), (0, 0.06)],
              dir=(0, 0, -1), mat="metal", name="thruster_bell")
    ctx.tube((1.72, 0.15, 3.78), 0.165, 0.12, 0.03, mat="yellow", name="thruster_ring")
    ctx.box((1.72, 0.15, 4.0), (0.28, 0.28, 0.06), mat="dark", name="thruster_mount")
    # shoulder vents (yellow slats) on the rear/top
    ctx.kit.vent(ctx.face(s_shell, "+Y").sub(-0.3, -0.25, 0.3, 0.25).offset(0.02))
    ctx.kit.emblem(ctx.face(s_shell, "+X").sub(-0.2, -0.2, 0.2, 0.2).offset(0.03))

    # upper arm panels
    dress(ctx.face(ua_out, "+Z"), "white")
    dress(ctx.face(ua_front, "+Z"), "blue")
    # frame ribs showing between armour (rear)
    for z in (3.9, 3.7, 3.5):
        ctx.box((1.5, 0.19, z), (0.3, 0.05, 0.05), mat="dark", name="rear_rib")
    for sx in (-0.15, 0.15):
        ctx.box((1.5 + sx, 0.15, 3.7), (0.04, 0.06, 0.6), mat="metal", name="rear_rail")
    # upper arm red band
    ctx.box((1.5, 0, 3.99), (0.46, 0.5, 0.06), mat="red", name="ua_band_top")
    ctx.box((1.5, 0, 3.37), (0.46, 0.5, 0.06), mat="red", name="ua_band_low")
    # elbow pistons (two, behind)
    D.piston(ctx, V(1.4, 0.14, 3.5), V(1.4, 0.22, 3.1), 0.03)
    D.piston(ctx, V(1.62, 0.14, 3.5), V(1.62, 0.22, 3.1), 0.03)
    # elbow guard plate over the joint
    ctx.box((1.5, 0.2, 3.22), (0.32, 0.14, 0.2), mat="blue", taper=(0.8, 0.8), dir=(0, 1, 0), name="elbow_guard")
    ctx.kit.pipe([V(1.5, 0.12, 3.62), V(1.52, 0.2, 3.35), V(1.5, 0.16, 3.0)], r=0.012)

    # forearm panels
    fo = ctx.face(fa_arm, "+Z")
    dress(fo, "white")
    dress(ctx.face(fa_arm, "+X"), "white")
    dress(ctx.face(fa_arm, "-X"), "white")
    # red forearm bands
    ctx.box(fmid + V(0, 0.1, 0.12), (0.5, 0.06, 0.06), mat="red", name="fa_band_a", rot=(25, 0, 0))
    ctx.box(fmid + V(0, -0.1, -0.2), (0.46, 0.06, 0.06), mat="red", name="fa_band_b", rot=(25, 0, 0))
    # shield mount plate on the outer side
    mp = ctx.box((1.84, -0.12, 2.9), (0.06, 0.44, 0.56), mat="dark", name="shield_mount")
    mf = ctx.face(mp, "+X")
    dress(mf.sub(-0.4, -0.4, 0.4, 0.4).offset(0.01), "yellow")
    ctx.box((1.9, -0.12, 2.9), (0.04, 0.3, 0.1), mat="metal", name="mount_rail_h")
    ctx.box((1.9, -0.12, 2.9), (0.04, 0.1, 0.3), mat="metal", name="mount_rail_v")
    for dy in (-0.15, 0.15):
        for dz in (-0.2, 0.2):
            ctx.kit.fastener(V(1.88, -0.12 + dy, 2.9 + dz), (1, 0, 0), size=0.02)
    # wrist ring
    ctx.tube((1.5, -0.27, 2.58), 0.19, 0.14, 0.05, mat="frame", dir=tuple(fdir), name="wrist_ring")
    ctx.kit.joint(V(1.5, -0.27, 2.54), axis=(1, 0, 0), r=0.1, length=0.3)
    # forearm side vents + lights
    ctx.kit.vent(ctx.frame(V(1.5, 0.0, 3.0) + V(-0.26, 0, 0), dir=(-1, 0, 0), w=0.3, h=0.18))
    ctx.kit.light(V(1.5, -0.2, 2.9) + V(0.0, -0.05, 0.22), normal=(0, -1, 0), r=0.015)
    ctx.kit.light(V(1.5, -0.2, 2.9) + V(0.1, -0.05, 0.22), normal=(0, -1, 0), r=0.015)

    # ---------------- hand: half-fist, segmented fingers ----------------
    xs = (1.39, 1.46, 1.53, 1.6)
    lens = (0.075, 0.085, 0.08, 0.065)
    for x, L in zip(xs, lens):
        # proximal segment angled forward/down, middle curls down
        p0 = V(x, -0.44, 2.46)
        p1 = V(x, -0.52, 2.38)
        p2 = V(x, -0.50, 2.28)
        ctx.box((p0 + p1) / 2, (0.06, 0.07, L + 0.04), mat="white", dir=tuple(p1 - p0), name="finger_prox")
        ctx.box((p1 + p2) / 2 + V(0, -0.005, 0), (0.055, 0.065, L), mat="dark", dir=tuple(p2 - p1), name="finger_mid")
        ctx.box(p2 + V(0, 0.03, -0.03), (0.05, 0.06, 0.05), mat="white", dir=(0, 0.5, -1), name="finger_tip")
        ctx.sphere(p0 + V(0, 0.01, 0), 0.03, mat="metal", verts=6, name="knuckle")
    # thumb
    ctx.box((1.69, -0.33, 2.4), (0.07, 0.08, 0.14), mat="white", dir=(0.3, -1, -0.3), name="thumb_base")
    ctx.box((1.7, -0.42, 2.34), (0.06, 0.07, 0.1), mat="dark", dir=(0, -1, -0.6), name="thumb_tip")
    dress(ctx.face(palm_arm, "+Z"), "white")
    ctx.kit.light(V(1.5, -0.33, 2.52), normal=(0, 0, 1), r=0.012)

    # ---------------- 3. fill to budget with planned detail ----------------
    # shoulder joint cover seams + bolts on socket ring
    D.bolt_ring(ctx, sh + V(0.15, 0, 0), (1, 0, 0), 0.14, 6)
