"""Zone: nose - art deco streamliner bullet prow, fin, headlight, grille, pilot and coupler."""
import math
from hmlib import detail as D

CZ = 2.58                       # axis height of the prow (matches the boiler shroud)
# (y, radius) of the prow section; the rear ring meets the body at y=-4.4
RT = [(-4.4, 1.40), (-5.0, 1.37), (-5.6, 1.29), (-6.2, 1.15), (-6.7, 1.0), (-7.0, 0.85),
      (-7.12, 0.72)]
FRONT = -7.12


def rad(y):
    for (y0, r0), (y1, r1) in zip(RT, RT[1:]):
        if y1 <= y <= y0:
            t = (y0 - y) / (y0 - y1)
            return r0 + (r1 - r0) * t
    return RT[-1][1] if y < RT[-1][0] else RT[0][1]


def build(ctx):
    cz = CZ
    # ---------- 1. primary forms
    ring = [(math.cos(a * math.pi / 14), math.sin(a * math.pi / 14)) for a in range(28)]
    path = [(0, y, cz) for y, _ in RT]
    prow = ctx.loft(path, ring, scales=[r for _, r in RT], mat="body", samples=4,
                    smooth_profile=0, name="prow")
    # pilot deck: V-shaped plan, chrome-edged, tying the pilot to the prow underside
    vplan = [(-1.05, 0.85), (1.05, 0.85), (0.12, -1.25), (-0.12, -1.25)]
    ctx.prism((0, -6.4, 1.2), vplan, 0.1, mat="body2", name="pilot_deck")
    ctx.prism((0, -6.4, 1.27), [(-1.0, 0.8), (1.0, 0.8), (0.1, -1.2), (-0.1, -1.2)], 0.025,
              mat="chrome", name="pilot_deck_trim")

    # ---------- fin: stepped chrome crest on the prow
    fin_pts = [(-4.85, 3.72), (-5.25, 4.0), (-6.15, 4.0), (-6.95, 3.35), (-7.05, 3.0),
               (-6.2, 3.05), (-5.0, 3.3)]
    fr = ctx.frame((0, 0, 0), dir=(1, 0, 0))
    ctx.prism((0, 0, 0), fin_pts, 0.09, mat="chrome", orient=fr, bevel=0.01, name="fin")
    # inset gold blade, slightly proud on both sides
    gold = [(-5.3, 3.9), (-6.1, 3.9), (-6.8, 3.4), (-6.0, 3.45), (-5.3, 3.55)]
    for s in ctx.sides():
        ctx.prism((s * 0.05, 0, 0), gold, 0.02, mat="accent", orient=fr, bevel=0, name="fin_gold")
    # fin ribs: three stepped ziggurat fillets at the foot
    for i in range(3):
        ctx.box((0, -4.9 - i * 0.12, 3.48 - i * 0.04 + 0.0), (0.22 - i * 0.05, 0.1, 0.12),
                mat="chrome" if i % 2 == 0 else "accent", name="fin_step")

    # ---------- headlight with a stepped deco bezel
    hz = 2.92
    hy = FRONT + 0.03
    ctx.lathe((0, hy, hz), [(0, 0), (0.58, 0), (0.58, -0.05), (0.5, -0.08), (0.5, -0.14),
                            (0.44, -0.17), (0.44, -0.26), (0.38, -0.28), (0.0, -0.28)],
              mat="chrome", dir=(0, -1, 0), name="bezel")
    ctx.torus((0, hy - 0.2, hz), 0.46, 0.022, mat="accent", dir=(0, -1, 0), name="bezel_gold")
    ctx.sphere((0, hy - 0.2, hz), 0.34, mat="lamp", hemi=True, dir=(0, -1, 0), name="lens")
    ctx.sphere((0, hy - 0.2, hz), 0.37, mat="glass", hemi=True, dir=(0, -1, 0), name="lens_glass")
    # sunburst rays fanned round the bezel
    with ctx.group() as ray:
        ctx.box((0, hy - 0.01, hz + 0.72), (0.05, 0.03, 0.28), mat="accent", taper=(0.4, 1.0),
                name="sun_ray")
    ctx.radial(ray, 16, axis=(0, 1, 0), center=(0, hy, hz))

    # ---------- grille: stepped ziggurat below the lamp
    gf = ctx.frame((0, FRONT, 2.18), dir=(0, -1, 0), w=0.95, h=0.5)
    ctx.kit.dress(gf, mat="chrome", inset="flute", fasteners=False, split=(1, 1))
    for i in range(3):          # stepped crown above the grille
        ctx.box((0, FRONT - 0.03 - i * 0.015, 2.5 + i * 0.05), (0.8 - i * 0.22, 0.04, 0.05),
                mat="accent", name="grille_step")
    ctx.kit.emblem(ctx.frame((0, FRONT - 0.02, 2.18), dir=(0, -1, 0), w=0.3, h=0.3))

    # ---------- marker lamps
    for s in ctx.sides():
        ctx.kit.light((s * 0.68, FRONT - 0.01, hz), normal=(0, -1, 0), r=0.07)
        for y in (-5.3, -6.5):
            r = rad(y) * 0.99
            ctx.kit.light((s * r * 0.97, y, cz + 0.2), normal=(s, -0.25, 0.1), r=0.06)

    # ---------- chrome bands round the prow (stepped pair at the seam) and speed lines
    for y, rr, m in ((-4.5, 1.40, "chrome"), (-4.68, 1.385, "accent"), (-4.84, 1.37, "chrome")):
        ctx.torus((0, y, cz), rad(y) * 1.0, 0.03, mat=m, dir=(0, 1, 0), minor=6, name="seam_band")
    S = ctx.surface([prow])
    for s in ctx.sides():
        for k, (dz, m, w) in enumerate(((0.55, "chrome", 0.05), (0.2, "accent", 0.03),
                                        (-0.15, "chrome", 0.05), (-0.5, "chrome", 0.03))):
            pts = []
            for y in (-4.5, -5.2, -5.9, -6.5, -6.9):
                r = rad(y)
                dzz = dz * r / 1.4
                x = s * math.sqrt(max(r * r - dzz * dzz, 0.01))
                pts.append((x, y, cz + dzz))
            ctx.lay_curve(S, pts, w, mat=m, fade=0.1, name="speedline")
    S.free()

    # ---------- cowcatcher pilot: chromed V of horizontal bars
    back_y, tip_y = -5.6, -7.62
    levels = [0.56, 0.69, 0.82, 0.95, 1.08, 1.2]
    for s in ctx.sides():
        for i, z in enumerate(levels):
            ctx.between((s * 1.02, back_y, z), (s * 0.1, tip_y, z - 0.07), 0.026, mat="chrome",
                        name="pilot_bar")
        # raked chrome strut and gold frame
        ctx.between((s * 1.02, back_y, 0.5), (s * 1.0, back_y + 0.1, 1.2), 0.04, mat="chrome",
                    name="pilot_post")
    ctx.between((0.1, tip_y, 0.42), (0.1, tip_y + 0.05, 1.08), 0.035, mat="accent", name="pilot_nose")
    ctx.between((-0.1, tip_y, 0.42), (-0.1, tip_y + 0.05, 1.08), 0.035, mat="accent", name="pilot_nose")
    ctx.prism((0, -6.6, 0.48), [(-1.04, 1.0), (1.04, 1.0), (0.14, -1.0), (-0.14, -1.0)], 0.05,
              mat="body2", name="pilot_floor")
    ctx.prism((0, -6.6, 0.56), [(-0.9, 0.9), (0.9, 0.9), (0.1, -0.95), (-0.1, -0.95)], 0.04,
              mat="metal", name="pilot_plate")
    # vertical stiles tying the bars together
    for s in ctx.sides():
        for t in (0.35, 0.7):
            x = s * (1.02 - 0.92 * t)
            y = back_y + (tip_y - back_y) * t
            ctx.box((x, y, 0.86 - 0.07 * t), (0.04, 0.04, 0.72), mat="accent", name="pilot_stile")


    # ---------- flank badges, top flutes, handrails, hoses
    S2 = ctx.surface([prow])
    for s in ctx.sides():
        for y in (-5.7,):
            r = rad(y)
            ctx.lay_patch(S2, (s * r, y, cz - 0.1), 0.2, shape="diamond", height=0.012,
                          profile="lens", mat="accent", dir=(0, 1, 0), name="flank_badge")
            ctx.lay_patch(S2, (s * r, y, cz - 0.1), 0.12, shape="diamond", height=0.02,
                          profile="lens", mat="chrome", dir=(0, 1, 0), name="flank_badge_core")
        for dx in (0.2, 0.34):          # fluted shoulder lines flanking the fin
            pts = [(s * dx * (1 + (y + 4.5) * -0.0), y, cz + math.sqrt(rad(y) ** 2 - (s * dx) ** 2))
                   for y in (-4.6, -5.3, -6.0, -6.5)]
            ctx.lay_curve(S2, pts, 0.03, mat="accent" if dx < 0.3 else "chrome",
                          fade=0.1, name="shoulder_flute")
    S2.free()
    for s in ctx.sides():
        # grab handrail across the front corner, with two stanchions
        a = (s * 0.78, FRONT + 0.05, 2.45)
        b = (s * 0.98, -6.6, 2.5)
        ctx.kit.pipe([a, ((a[0] + b[0]) / 2 + s * 0.06, (a[1] + b[1]) / 2 - 0.04, 2.5), b], r=0.018)
        # pilot valance wing: stepped deco cheek plate
        ctx.box((s * 1.0, -6.2, 0.85), (0.05, 1.3, 0.55), mat="body2", taper=(0.9, 0.7),
                name="pilot_cheek")
        ctx.box((s * 1.03, -6.2, 0.85), (0.02, 1.0, 0.3), mat="accent", name="pilot_cheek_inlay")
        ctx.kit.light((s * 0.6, -7.5, 0.92), normal=(0, -1, 0), r=0.04)
        # air hose to the coupler
        ctx.kit.pipe([(s * 0.3, -7.45, 1.0), (s * 0.28, -7.62, 0.9), (s * 0.12, -7.7, 0.8)], r=0.015)
    # vent: speed-line slots on the chin below the grille
    ctx.kit.vent(ctx.frame((0, FRONT - 0.005, 1.86), dir=(0, -1, 0), w=0.7, h=0.16))

    # ---------- more deco detail: bezel flutes, brow, cheek vents, deck panels, fin speed lines
    with ctx.group() as fl:
        ctx.box((0, hy - 0.2, hz + 0.53), (0.035, 0.08, 0.1), mat="chrome", taper=(0.6, 0.8),
                name="bezel_flute")
    ctx.radial(fl, 12, axis=(0, 1, 0), center=(0, hy, hz))
    for i in range(3):          # stepped brow over the headlight
        ctx.box((0, hy - 0.04 - i * 0.03, hz + 0.6 + i * 0.045), (0.9 - i * 0.25, 0.05, 0.05),
                mat="chrome" if i != 1 else "accent", name="brow_step")
    for s in ctx.sides():
        ctx.kit.vent(ctx.frame((s * 1.06, -6.2, 0.85), dir=(s, 0, 0), w=0.8, h=0.22))
        for t in (0.2, 0.55, 0.9):
            x = s * (1.02 - 0.92 * t)
            ctx.box((x, back_y + (tip_y - back_y) * t, 0.5), (0.05, 0.05, 0.1), mat="chrome",
                    name="pilot_foot")
    for i in range(4):          # speed lines on the fin
        ctx.box((0.047, -6.0 + i * 0.1 - 0.12 * i, 3.8 - i * 0.12), (0.01, 0.9 - 0.2 * i, 0.018),
                mat="dark", name="fin_line")
        ctx.box((-0.047, -6.0 + i * 0.1 - 0.12 * i, 3.8 - i * 0.12), (0.01, 0.9 - 0.2 * i, 0.018),
                mat="dark", name="fin_line")
    for k in range(5):          # pilot deck ribs
        ctx.box((0, -5.8 - k * 0.32, 1.3), (1.7 - k * 0.38, 0.05, 0.04), mat="accent",
                name="deck_rib")

    # ---------- coupler
    ctx.box((0, -7.68, 0.78), (0.16, 0.26, 0.15), mat="metal", name="coupler_shank")
    ctx.box((0, -7.69, 0.78), (0.05, 0.4, 0.12), mat="dark", name="coupler_head")
    ctx.cyl((0, -7.7, 0.78), 0.035, 0.22, mat="chrome", name="coupler_pin")
    ctx.box((0, -7.55, 0.78), (0.26, 0.1, 0.26), mat="body2", name="coupler_pocket")
