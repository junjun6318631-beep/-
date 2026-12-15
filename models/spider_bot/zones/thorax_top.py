"""Zone: thorax_top - dorsal carapace of the spider mech."""
from hmlib import detail as D


def build(ctx):
    rng = ctx.rng
    YC = -0.08
    # ---- 1. primary: dark under-shell + bone ribcage frame
    ctx.box((0, YC, 1.025), (0.88, 0.72, 0.13), mat="dark", taper=(0.97, 0.97))
    ctx.box((0, YC, 1.1), (0.64, 0.62, 0.05), mat="dark")
    seg_y = [-0.40, -0.275, -0.15, -0.025, 0.10, 0.225]
    seg_w = [0.34, 0.42, 0.46, 0.46, 0.42, 0.33]
    seg_z = [1.17, 1.20, 1.21, 1.20, 1.18, 1.15]
    # bone ribs between segments, poking out at the sides (ribcage showing)
    for i, y in enumerate(seg_y):
        w = seg_w[i]
        for s in ctx.sides():
            ctx.box((s * (w * 0.5 + 0.06), y + 0.065, 1.07 - 0.01 * i * 0), (w, 0.03, 0.05),
                    mat="secondary", rot=(0, s * 14, 0))
        # spine ring: bone vertebra along the centreline
        ctx.box((0, y, 1.14), (0.12, 0.1, 0.04), mat="secondary")

    # ---- 2. layered chamfered dorsal plates, left and right
    for i, y in enumerate(seg_y):
        w = seg_w[i]
        L = 0.17
        z = seg_z[i] - 0.06
        for s in ctx.sides():
            hw = w * 0.5
            cx = s * (0.06 + hw)
            prof = [(-hw, -L / 2 + 0.03), (-hw + 0.03, -L / 2), (hw - 0.05, -L / 2),
                    (hw, -L / 2 + 0.05), (hw, L / 2 - 0.02), (hw - 0.04, L / 2),
                    (-hw, L / 2)]
            if s < 0:
                prof = [(-px, py) for px, py in prof][::-1]
            ctx.prism((cx, y, z), prof, 0.04, mat="primary", rot=(0, s * 10, 0), name=f"plate{i}")
            # second layer, shrunk, offset rearwards (overlapping scales)
            hw2 = hw * 0.78
            prof2 = [(-hw2, -0.05), (hw2 - 0.04, -0.06), (hw2, -0.03), (hw2, 0.05),
                     (hw2 - 0.03, 0.07), (-hw2, 0.07)]
            if s < 0:
                prof2 = [(-px, py) for px, py in prof2][::-1]
            ctx.prism((cx - s * 0.02, y + 0.012, z + 0.032), prof2, 0.03, mat="primary",
                      rot=(0, s * 10, 0))
            # side skirt plate dropping toward the hips
            ctx.box((s * (0.06 + w + 0.005), y, 1.02), (0.035, L - 0.02, 0.12 + 0.02 * (i % 2)),
                    mat="primary", rot=(0, 0, 0), taper=(0.85, 0.9))
            # bolts on the rear edge of the plate
            for k in (0.35, 0.8):
                ctx.cyl((cx + s * hw * (k - 0.5) * 1.2, y - L / 2 + 0.02, z + 0.052 + (hw*(k-0.5)*1.2)*0.0 - s*0.0), 0.009, 0.01,
                        verts=6, mat="metal", dir=(0, 0, 1))

    # ---- central spine ridge: base + irregular spikes
    ctx.box((0, YC, 1.2), (0.09, 0.66, 0.03), mat="dark", taper=(0.8, 1.0))
    for i in range(9):
        y = -0.43 + i * 0.08
        h = 0.07 + 0.06 * rng.random() + 0.04 * (1 - abs(i - 4) / 4)
        lean = (0.0, 0.5 + 0.4 * rng.random(), 1.0)
        ctx.cyl((0, y, 1.215), 0.028, 0.02, mat="metal", verts=6)
        ctx.cyl((0.004 * (i % 3 - 1), y, 1.225 + h / 2), 0.022, h, r2=0.002, mat="secondary" if i % 2 else "primary",
                verts=5, dir=(rng.uniform(-0.12, 0.12), lean[1] * 0.25, 1.0))

    # ---- vents (glowing) on the sides and top of the shoulders
    for s in ctx.sides():
        for yy in (-0.2, 0.05):
            fr = ctx.frame((s * 0.452, yy, 1.025), dir=(s, 0, 0), w=0.15, h=0.07)
            D.vent(ctx, fr, slats=3, angle=25)
            ctx.box(fr.at(0, 0, -0.002), (0.12, 0.04, 0.004), orient=fr, mat="glow")
            D.bolt_border(ctx, fr, 3, 2, margin=0.03, r=0.006)

    # ---- hazard marking on rear plates (dark, scratched)
    for s in ctx.sides():
        fr = ctx.frame((s * 0.27, 0.225, 1.17), dir=(0, 0.2, 1), w=0.2, h=0.11)
        D.hazard_stripes(ctx, fr, n=5, mats=("dark", "accent"))

    # ---- exhaust pipes at the rear shoulders
    for s in ctx.sides():
        base = (s * 0.36, 0.25, 1.1)
        top = (s * 0.37, 0.27, 1.3)
        ctx.cyl(base, 0.04, 0.05, mat="metal", verts=8)
        ctx.between(base, top, 0.026, mat="dark")
        ctx.tube((top[0], top[1], top[2]), 0.034, 0.02, 0.04, mat="metal", verts=8)
        ctx.cyl((top[0], top[1], top[2] - 0.01), 0.02, 0.02, mat="glow", verts=8)
        for t in (0.35, 0.65):
            ctx.tube((base[0] + (top[0]-base[0]) * t, base[1] + (top[1]-base[1]) * t, base[2] + (top[2]-base[2]) * t),
                     0.033, 0.024, 0.015, mat="secondary", verts=8)
        ctx.cyl((s * 0.31, 0.27, 1.14), 0.016, 0.12, mat="metal", dir=(s * 0.4, 0, 1), verts=6)

    # ---- sensor turret (front, forward of ridge start)
    tc = (0.12, -0.33, 1.2)
    ctx.cyl((tc[0], tc[1], 1.19), 0.075, 0.03, mat="dark", verts=10)
    ctx.tube((tc[0], tc[1], 1.215), 0.065, 0.05, 0.03, mat="metal", verts=10)
    ctx.sphere((tc[0], tc[1], 1.23), 0.055, hemi=True, mat="primary", verts=10)
    D.bolt_ring(ctx, (tc[0], tc[1], 1.206), (0, 0, 1), 0.07, 6)
    D.lens(ctx, (tc[0], tc[1] - 0.045, 1.255), (0, -1, 0.2), 0.022, mat="glow")
    for dx in (-0.025, 0.025):
        D.lens(ctx, (tc[0] + dx * 1.5, tc[1] - 0.03, 1.285), (dx * 4, -1, 0.5), 0.012, mat="glow")
    ctx.between((tc[0] + 0.05, tc[1] + 0.02, 1.27), (tc[0] + 0.07, tc[1] + 0.05, 1.32), 0.004, mat="metal")
    ctx.between((tc[0] - 0.05, tc[1] + 0.02, 1.27), (tc[0] - 0.08, tc[1] + 0.04, 1.31), 0.004, mat="metal")

    # ---- scale cues / function clusters
    fr = ctx.frame((-0.2, -0.28, 1.2), dir=(0, 0, 1), w=0.14, h=0.1)
    D.hatch(ctx, fr, 0, 0, 0.9, 0.9)
    fr = ctx.frame((0, 0.28, 1.12), dir=(0, 1, 0.3), w=0.3, h=0.07)
    D.indicator_row(ctx, fr, n=5)
    for s in ctx.sides():
        fr = ctx.frame((s * 0.19, -0.1, 1.215), dir=(0, 0, 1), w=0.2, h=0.2)
        D.kitbash(ctx, fr, n=3, seed=3 + int(s > 0))
        D.pipe(ctx, [(s * 0.46, -0.4, 1.06), (s * 0.46, -0.3, 1.1), (s * 0.44, -0.3, 1.12)], 0.012)
    print("remaining", ctx.remaining)
