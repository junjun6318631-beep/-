"""Zone: legs_L - super robot left leg: blue thigh, yellow knee guard, wide red boot, fin, thick sole."""
from hmlib import detail as D
from mathutils import Vector


def build(ctx):
    cx = 0.62
    hip = Vector(ctx.anchor("hip_L"))

    # ---------- 1. primary forms ----------
    ctx.kit.joint(hip, axis=(1, 0, 0), r=0.20)                       # hip ball at the anchor
    collar = ctx.cyl((0.50, 0.0, 2.80), 0.37, 0.12, mat="dark", verts=24)
    # thigh: blue tapered mass, hip -> knee
    thigh = ctx.cyl((0.54, 0.0, 2.25), 0.35, 1.20, mat="blue", r2=0.30, dir=(0, 0, -1), verts=24)
    thigh_back = ctx.box((0.54, 0.16, 2.25), (0.46, 0.22, 1.0), mat="blue")      # calf of the thigh
    # knee: chrome ball + round yellow guard
    ctx.kit.joint(Vector((0.58, 0.0, 1.66)), axis=(1, 0, 0), r=0.27)
    guard = ctx.sphere((0.58, -0.16, 1.66), 0.40, mat="yellow", hemi=True, dir=(0, -1, 0), verts=24)
    ctx.torus((0.58, -0.16, 1.66), 0.40, 0.045, mat="chrome", dir=(0, -1, 0), verts=24)
    hub = ctx.cyl((0.58, -0.54, 1.66), 0.13, 0.06, mat="red", r2=0.10, dir=(0, -1, 0), verts=20)
    ctx.torus((0.58, -0.55, 1.66), 0.13, 0.02, mat="chrome", dir=(0, -1, 0), verts=20)
    # boot shaft + flared rim
    shaft = ctx.cyl((cx, 0.0, 0.88), 0.44, 0.98, mat="red", r2=0.46, verts=28)
    rim = ctx.cyl((cx, 0.0, 1.38), 0.46, 0.14, mat="red", r2=0.53, verts=28)
    ctx.torus((cx, 0.0, 1.46), 0.52, 0.035, mat="yellow", verts=28)
    ctx.torus((cx, 0.0, 1.31), 0.48, 0.025, mat="white", verts=28)
    # foot: wide block, round toe, heel
    foot = ctx.box((cx, -0.10, 0.31), (0.84, 1.50, 0.38), mat="red")
    toe = ctx.cyl((cx, -0.53, 0.31), 0.42, 0.38, mat="red", verts=24)
    toe_cap = ctx.sphere((cx, -0.53, 0.50), 0.40, mat="red", hemi=True, verts=24)
    heel = ctx.box((cx, 0.52, 0.42), (0.80, 0.40, 0.56), mat="red")
    ankle = ctx.sphere((cx, 0.0, 0.58), 0.38, mat="red", verts=24)
    # thick sole
    sole = ctx.box((cx, 0.05, 0.08), (0.94, 1.60, 0.17), mat="dark")
    sole_f = ctx.cyl((cx, -0.48, 0.08), 0.47, 0.17, mat="dark", verts=24)

    # ---------- fin (outer side): swept-back blade, red inner layer, chrome leading edge ----------
    ff = ctx.frame((1.09, 0.12, 0.95), dir=(1, 0, 0), w=1.0, h=1.0)
    fprof = [(-0.40, -0.60), (0.50, -0.60), (0.50, -0.30), (0.10, 0.30), (-0.05, 0.62), (-0.22, 0.0)]
    ctx.prism(ff.at(0, 0, 0), fprof, 0.09, mat="yellow", orient=ff)
    ctx.prism(ff.at(0, 0, 0.0), [(u * 0.62 + 0.10, v * 0.62 - 0.12) for u, v in fprof], 0.115, mat="blue", orient=ff)
    ctx.between(ff.at_abs(-0.22, 0.0, 0.0), ff.at_abs(-0.05, 0.62, 0.0), 0.022, mat="chrome")
    ctx.between(ff.at_abs(-0.05, 0.62, 0.0), ff.at_abs(0.10, 0.30, 0.0), 0.02, mat="chrome")

    # ---------- 2. secondary: kit panels, bands, trims ----------
    # thigh: front armour panel + white/yellow bands
    tf = ctx.face(thigh, "-Y")
    ctx.kit.dress(tf.sub(-0.30, -0.36, 0.30, 0.30).offset(0.0), mat="blue")
    for z, m in ((2.62, "white"), (1.98, "yellow")):
        r = 0.35 - (2.8 - z) * 0.04
        ctx.torus((0.54, 0.0, z), r + 0.005, 0.022, mat=m, verts=24)
    # knee: ring of ribs on the guard (built once, radial)
    with ctx.group() as rb:
        ctx.box((0.58, -0.47, 1.66 + 0.30), (0.05, 0.05, 0.12), mat="chrome", dir=(0, 0, 1))
    ctx.radial(rb, 12, axis=(0, -1, 0), center=(0.58, -0.16, 1.66))
    # hydraulic chrome pipes behind the knee
    for dx in (-0.10, 0.10):
        ctx.kit.pipe([Vector((0.58 + dx, 0.24, 2.10)), Vector((0.58 + dx, 0.34, 1.68)),
                      Vector((cx + dx, 0.30, 1.40))], r=0.035)
    # boot shaft: front dress panel, side chrome struts, back vents
    sf = ctx.face(shaft, "-Y")
    ctx.kit.dress(sf.sub(-0.30, -0.40, 0.30, 0.38).offset(0.0))
    bf = ctx.face(shaft, "+Y")
    ctx.kit.vent(bf.sub(-0.30, -0.35, 0.30, 0.25).offset(0.0))
    # rim bulbs round the flared rim
    with ctx.group() as bl:
        ctx.kit.light((cx, -0.535, 1.40), normal=(0, -1, 0), r=0.03)
    ctx.radial(bl, 10, axis=(0, 0, 1), center=(cx, 0.0, 1.40))
    # toe chevrons and lens
    for i, dz in enumerate((0.0, 0.07, 0.14)):
        ctx.box((cx, -0.92 + dz * 0.2, 0.40 + dz), (0.42 - i * 0.08, 0.04, 0.045), mat="white", rot=(-20, 0, 0))
    ctx.kit.light((cx, -0.93, 0.28), normal=(0, -1, 0), r=0.06)
    # ankle ring (chrome)
    ctx.torus((cx, 0.0, 0.40), 0.47, 0.04, mat="chrome", verts=28)
    # heel vent
    hf = ctx.face(heel, "+Y")
    ctx.kit.vent(hf.sub(-0.30, -0.30, 0.30, 0.25))
    # sole treads (both flanks)
    with ctx.group() as tr:
        ctx.box((cx + 0.475, 0.55, 0.08), (0.03, 0.10, 0.12), mat="rubber")
    ctx.array(tr, 9, move=(0, -0.16, 0))
    with ctx.group() as tr2:
        ctx.box((cx - 0.475, 0.55, 0.08), (0.03, 0.10, 0.12), mat="rubber")
    ctx.array(tr2, 9, move=(0, -0.16, 0))
    # fin trims
    # more medium armour: side plates on thigh and foot, knee back plate
    for sgn, side in ((1, "+X"), (-1, "-X")):
        ctx.kit.dress(ctx.face(thigh, side).sub(-0.30, -0.35, 0.30, 0.30), mat="blue")
    ctx.kit.dress(ctx.face(foot, "+X").sub(-0.40, -0.30, 0.40, 0.30), mat="red")
    ctx.kit.dress(ctx.face(foot, "-X").sub(-0.40, -0.30, 0.40, 0.30), mat="red")
    ctx.kit.dress(ctx.face(foot, "+Z").sub(-0.35, -0.30, 0.35, 0.30), mat="red")
    # ---------- 3. more planned features ----------
    # hip skirt: stacked rings under the collar
    for k, (z, r) in enumerate(((2.70, 0.40), (2.58, 0.39))):
        ctx.cyl((0.51, 0.0, z), r, 0.09, mat="dark" if k == 0 else "white", r2=r - 0.02, verts=24)
    # chest-style emblem on the boot shaft panel
    ctx.kit.emblem(ctx.face(shaft, "-Y").sub(-0.22, -0.28, 0.22, 0.20).offset(0.02))
    # eight flare ribs up the boot shaft (radial, built once)
    with ctx.group() as sr:
        ctx.box((cx + 0.44, 0.0, 0.88), (0.05, 0.12, 0.62), mat="yellow")
    ctx.radial(sr, 8, axis=(0, 0, 1), center=(cx, 0.0, 0.88))
    # instep straps across the foot top and ankle chrome hubs
    for y in (-0.34, -0.12):
        ctx.box((cx, y, 0.52), (0.86, 0.07, 0.06), mat="white")
    for sx in (1, -1):
        ctx.kit.joint(Vector((cx + sx * 0.45, 0.0, 0.62)), axis=(1, 0, 0), r=0.11)
    # rear thrusters on the heel
    for dx in (-0.18, 0.18):
        ctx.tube((cx + dx, 0.74, 0.46), 0.09, 0.06, 0.12, mat="chrome", dir=(0, 1, 0))
        ctx.cyl((cx + dx, 0.70, 0.46), 0.06, 0.04, mat="glow", dir=(0, 1, 0))
    # knee guard bulbs, thigh chrome strips
    with ctx.group() as kb:
        ctx.kit.light((0.58, -0.16 - 0.26, 1.66 + 0.30), normal=(0, -1, 0), r=0.025)
    ctx.radial(kb, 8, axis=(0, -1, 0), center=(0.58, -0.16, 1.66))
    for dx in (-0.22, 0.22):
        ctx.box((0.55 + dx, -0.345, 2.25), (0.03, 0.03, 0.85), mat="chrome")
    for sx in (1, -1):
        ctx.cyl((0.54 + sx * 0.33, 0.0, 2.45), 0.05, 0.06, mat="chrome", dir=(sx, 0, 0), verts=16)
    # sole: yellow pin stripe and tread blocks round the toe and heel
    ctx.box((cx, 0.05, 0.175), (0.96, 1.62, 0.025), mat="yellow", bevel=0)
    with ctx.group() as tt:
        ctx.box((cx, -0.48 - 0.48, 0.08), (0.12, 0.03, 0.12), mat="rubber")
    ctx.radial(tt, 9, axis=(0, 0, 1), center=(cx, -0.48, 0.08), angle=160)
    for dx in (-0.30, -0.10, 0.10, 0.30):
        ctx.box((cx + dx, 0.86, 0.08), (0.12, 0.03, 0.12), mat="rubber")
    return
