"""Zone: chest (s 2.8-4.6). Barrel chest, shoulders, wing roots, armour scales, belly plates, crest."""
import math
from mathutils import Vector
from hmlib import detail as D
from shared import *

S0, S1 = S_RANGE["chest"]
# scale language for the whole body: size 0.20 m (at chest radius), rows every ~0.14 m (7 rows/m)
SC = 0.20


def _on_sphere(ctx, c, r, d, size, mat, along, name="scale"):
    d = Vector(d).normalized()
    return scale(ctx, c + d * r, d, along, size, mat=mat, name=name)


def _band(ctx, s0, s1, a0, a1, rows, per_row, size, avoid, name="scale", jitter=0.18):
    rng = ctx.rng
    r_ref = max(radius((s0 + s1) / 2))
    n = 0
    for i in range(rows):
        s = s0 + (s1 - s0) * (i + 0.5) / rows
        off = 0.5 if i % 2 else 0.0
        tg = tangent(s)
        k = max(radius(s)) / r_ref
        for j in range(per_row):
            fa = (j + off + 0.5) / per_row
            if fa > 1.0:
                continue
            a = a0 + (a1 - a0) * fa + rng.uniform(-jitter, jitter) * (a1 - a0) / per_row
            ss = s + rng.uniform(-jitter, jitter) * (s1 - s0) / rows
            p, nn = body_point(ss, a, 0.0)
            if any((p - c).length < r + 0.02 for c, r in avoid):
                continue
            scale(ctx, p, nn, tg, size * k * rng.uniform(0.9, 1.1), mat=SCALE_MATS[rng.randrange(3)], name=name)
            n += 1
    return n


def build(ctx):
    rng = ctx.rng
    avoid = []
    for sd in (1, -1):
        sh = Vector(FORE_L["shoulder"]); sh.x *= sd
        wr = Vector(WING_L["root"]); wr.x *= sd
        avoid += [(sh, 0.36), (wr, 0.2), (sh + Vector((0, -0.4, -0.35)), 0.3)]
    # ---------------------------------------------------------------- 1. primary forms
    body_segment(ctx, S0, S1, mat="primary", sides=28, step=0.1, name="chest_body")

    for sd in ctx.sides():
        # shoulder masses (forelimb attaches at shoulder anchor)
        sh = Vector(FORE_L["shoulder"]); sh.x *= sd
        ctx.sphere(tuple(sh), 0.40, mat="primary", name="shoulder_mass")
        # scapula / deltoid ridge going up towards the wing root
        wr = Vector(WING_L["root"]); wr.x *= sd
        muscle(ctx, sh + Vector((0.0, -0.05, 0.25)), wr + Vector((0.0, -0.02, 0.0)), 0.22, mat="scale2", flat=0.85, name="scapula")
        # wing root mass (the wing arm's humerus joins here)
        ctx.sphere(tuple(wr), 0.24, mat="primary", name="wing_root_mass")
        # pectoral: from the breastbone out to the shoulder
        a = Vector((0.12 * sd, -2.15, 2.0)); b = sh + Vector((-0.05 * sd, -0.1, -0.12))
        muscle(ctx, a, b, 0.26, mat="primary", flat=0.8, name="pectoral")
        # lat / rib mass behind the shoulder
        muscle(ctx, Vector((0.62 * sd, -1.35, 2.15)), Vector((0.7 * sd, -0.65, 2.25)), 0.22, mat="scale2", flat=0.8, name="flank_mass")
        # joints on the anchors
        ctx.kit.joint(tuple(sh + Vector((0.1 * sd, 0, 0))), axis=(1, 0, 0), r=0.12, length=0.18)
        ctx.kit.joint(tuple(wr), axis=(0, 1, 0), r=0.09, length=0.14)
    # sternum keel and breast armour core
    keel_p = [tuple(body_point(s, 270, 0.0)[0]) for s in (2.95, 3.4, 3.9, 4.4)]
    ctx.loft(keel_p, [(0.12, 0.0), (0.07, -0.06), (0.0, -0.08), (-0.07, -0.06), (-0.12, 0.0), (-0.0, 0.05)],
             [(1, 1)] * 4, mat="bone_dark", up=(0, 0, 1), samples=3, name="keel")

    # ---------------------------------------------------------------- 2. secondary: belly plates, crest, scales
    belly_plates(ctx, S0 + 0.05, S1 - 0.05, 11, width=1.0, name="belly")
    # crest with side rows, tallest here
    crest = dorsal_crest(ctx, S0, S1, spacing=0.32, mat="bone", name="crest")
    # shoulder spurs (bone)
    for sd in ctx.sides():
        sh = Vector(FORE_L["shoulder"]); sh.x *= sd
        for k, (dx, dy, dz) in enumerate([(0.3, -0.15, 0.3), (0.38, 0.05, 0.1), (0.33, 0.2, -0.05)]):
            base = sh + Vector((dx * sd, dy, dz)) * 0.9
            d = Vector((sd * 0.8, 0.1 + 0.3 * k, 0.5 - 0.3 * k)).normalized()
            spike(ctx, tuple(base), tuple(d), 0.16 - 0.02 * k, 0.04, mat="bone", bend=0.4, back=(0, 1, 0), flat=0.6, name="shoulder_spur")

    # ---------------------------------------------------------------- 3. scales
    # back + upper flanks: angles -22 .. 202 (0=left, 90=back, 180=right)
    tg = tangent(3.7)
    _band(ctx, S0 + 0.05, S1 - 0.05, -30, 210, 14, 20, SC, avoid)
    # lower flank scales, below the belly plate band
    scale_band(ctx, S0 + 0.3, S1 - 0.05, 322, 358, 6, 4, SC * 0.9, out=0.0, name="scale_flank")
    scale_band(ctx, S0 + 0.3, S1 - 0.05, 182, 218, 6, 4, SC * 0.9, out=0.0, name="scale_flank")
    # scales over the shoulder masses
    for sd in ctx.sides():
        sh = Vector(FORE_L["shoulder"]); sh.x *= sd
        for i in range(14):
            th = rng.uniform(0.1, 1.2)
            ph = rng.uniform(-0.9, 2.2)
            d = Vector((sd * math.cos(th) * 0.9, -math.sin(ph) * 0.4 - 0.1 + 0.4 * math.sin(th) * math.cos(ph), math.sin(th) * 0.6 + 0.3 * math.cos(ph)))
            if d.length < 0.1:
                continue
            _on_sphere(ctx, sh, 0.40, d, SC * 0.85, SCALE_MATS[rng.randrange(3)], (0, 1, -0.3), name="shoulder_scale")
        wr = Vector(WING_L["root"]); wr.x *= sd
        for i in range(8):
            d = Vector((sd * rng.uniform(0.2, 1.0), rng.uniform(-0.8, 0.6), rng.uniform(0.2, 1.0)))
            _on_sphere(ctx, wr, 0.24, d, SC * 0.75, SCALE_MATS[rng.randrange(3)], (0, 1, 0), name="wing_root_scale")

    # ---------------------------------------------------------------- 4. battle damage
    # missing scales: crimson flesh wounds under the plates
    for (s, a, w) in [(3.4, 55, 0.2), (4.05, 140, 0.17), (3.9, 15, 0.14)]:
        p, n = body_point(s, a, 0.012)
        ctx.sphere(tuple(p), w, mat="belly", dir=tuple(n), hemi=True, name="wound").scale = (1.0, 0.9, 0.12)
        for k in range(3):
            q, nn = body_point(s + rng.uniform(-0.1, 0.1), a + rng.uniform(-9, 9), 0.015)
            ctx.box(tuple(q), (0.1, 0.012, 0.012), mat="bone_dark", rot=(0, 0, rng.uniform(0, 180)), name="scar")
    # broken crest blade stub near s=3.7 (replace is not possible; add a jagged stump + chipped tip)
    p, n = body_point(3.7, 90)
    ctx.cyl(tuple(p + n * 0.06), 0.045, 0.14, mat="bone_dark", dir=tuple(n), r2=0.03, name="broken_crest")
    ctx.prism(tuple(p + n * 0.15), [(-0.04, 0), (0.0, 0.06), (0.04, 0.01), (0.02, -0.02)], 0.03, mat="bone_dark", dir=tuple(n), name="crest_splinter")

    # ---------------------------------------------------------------- 5. kit details: breast plate + rib fluting
    for s in (3.2, 3.6, 4.0, 4.4):
        for sd in ctx.sides():
            p, n = body_point(s, 200 if sd < 0 else -20, 0.02)
            f = ctx.frame(tuple(p), dir=tuple(n), w=0.28, h=0.2)
            ctx.kit.panel(f, mat="scale2")
    # ember-lit rune scars on the breast
    for s in (3.5, 4.1):
        p, n = body_point(s, 270, 0.06)
        ctx.kit.light(tuple(p), tuple(n), r=0.012)

    # fill remaining budget with extra rib ridges / spines on the flanks
    while ctx.remaining > 0:
        s = rng.uniform(S0 + 0.1, S1 - 0.1)
        a = rng.choice([rng.uniform(-20, 20), rng.uniform(160, 200)])
        p, n = body_point(s, a, 0.0)
        scale(ctx, p, n, tangent(s), SC * rng.uniform(0.6, 0.8), mat=SCALE_MATS[rng.randrange(3)], name="scale_small")
