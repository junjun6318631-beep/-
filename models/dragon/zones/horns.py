"""Zone: horns - big swept horns, lower pair, jaw frill fans, skull crest."""
import math
from mathutils import Vector
from shared import horn, spike, body_point, tangent


def _hp(base, d, bk, L, curl, f):
    return Vector(base) + d * (L * f) + bk * (L * curl * f * f)


def build(ctx):
    for s in ctx.sides():
        # ---- big horn
        root = Vector(ctx.anchor("horn_root_L" if s > 0 else "horn_root_R"))
        d = Vector((0.30 * s, 0.50, 0.80)).normalized()
        bk = Vector((0.10 * s, 1.0, -0.15)).normalized()
        L, curl = 0.92, 0.22
        horn(ctx, tuple(root), tuple(d), L, 0.115, curl=curl, back=tuple(bk), rings=5, ring_mat="secondary",
             name="horn_big")
        # root collar
        ctx.sphere(tuple(root), 0.15, mat="secondary", dir=tuple(d), hemi=True, name="horn_collar")
        ctx.torus(tuple(root + d * 0.07), 0.135, 0.035, mat="bone", dir=tuple(d), minor=6, name="horn_collar_ring")
        # tip cap + ridge spikes on the rear edge
        ctx.sphere(tuple(_hp(root, d, bk, L, curl, 0.99)), 0.02, mat="accent", name="horn_tip")
        for k in range(4):
            f = 0.2 + 0.17 * k
            p = _hp(root, d, bk, L, curl, f)
            tdir = (d + bk * (2 * curl * f)).normalized()
            out = tdir.cross(Vector((1, 0, 0))).normalized()
            if out.z < 0:
                out = -out
            spike(ctx, tuple(p), tuple((out + bk * 0.5).normalized()), 0.2 - 0.03 * k, 0.04 - 0.005 * k,
                  bend=0.3, back=tuple(bk), name="horn_ridge")
            ctx.sphere(tuple(p), 0.045 - 0.006 * k, mat="secondary", name="horn_knob")

        # bony knobs ringing the horn root
        for k in range(6):
            a = 2 * math.pi * k / 6
            o = d.cross(Vector((0, 0, 1))).normalized() * math.cos(a) + d.cross(d.cross(Vector((0, 0, 1)))).normalized() * math.sin(a)
            ctx.sphere(tuple(root + o * 0.13 + d * 0.05), 0.04, mat="bone", name="horn_root_knob")
        # ---- lower smaller horn (cheek/brow), swept back and out
        r2 = Vector((0.52 * s, -3.45, 3.05))
        d2 = Vector((0.30 * s, 0.70, 0.35)).normalized()
        bk2 = Vector((0.0, 1.0, 0.1))
        horn(ctx, tuple(r2), tuple(d2), 0.55, 0.07, curl=0.3, back=tuple(bk2), rings=3, ring_mat="secondary",
             name="horn_low")
        ctx.sphere(tuple(r2), 0.095, mat="secondary", dir=tuple(d2), hemi=True, name="horn_low_collar")
        ctx.sphere(tuple(_hp(r2, d2, bk2, 0.55, 0.3, 0.99)), 0.014, mat="accent", name="horn_low_tip")
        for k in range(2):
            f = 0.35 + 0.25 * k
            p = _hp(r2, d2, bk2, 0.55, 0.3, f)
            spike(ctx, tuple(p), (0.3 * s, 0.3, 0.9), 0.12 - 0.03 * k, 0.025, bend=0.3, back=tuple(bk2),
                  name="horn_low_ridge")

        # ---- frill fan: spikes along the back of the jaw, pointing back
        n = 6
        for i in range(n):
            f = i / (n - 1)
            z = 2.78 + 0.34 * f
            x = s * (0.50 - 0.10 * f)
            y = -3.52 + 0.05 * f
            ang = 25 - 55 * f  # degrees: low spikes point back/down, upper ones back/up
            dv = Vector((s * (0.55 - 0.3 * f), 0.8, math.sin(math.radians(ang)) * 0.9)).normalized()
            Ls = 0.40 - 0.07 * f + (0.06 if i in (1, 2) else 0)
            spike(ctx, (x, y, z), tuple(dv), Ls, 0.055, bend=0.25, back=(0, 0.2, 1.0), segments=5, name="frill")
            ctx.sphere((x, y, z), 0.06, mat="secondary" if i % 2 else "bone", dir=tuple(dv), hemi=True,
                       name="frill_base")
            ctx.sphere(tuple(Vector((x, y, z)) + dv * Ls + Vector((0, 0.2, 1.0)).normalized() * Ls * 0.25), 0.012, mat="accent", name="frill_tip")
            # small secondary thorn between spikes
            if i < n - 1:
                spike(ctx, (x * 0.98, y + 0.02, z + 0.17 / 2), tuple(dv), Ls * 0.45, 0.032, bend=0.2,
                      back=(0, 0.2, 1.0), segments=3, name="frill_thorn")

    # ---- crest along the skull top, flowing into the neck spikes (start y ~ -3.2)
    n = 8
    for i in range(n):
        f = i / (n - 1)
        y = -3.68 + 0.50 * f
        z = 3.34 + 0.01 * f - 0.10 * (1 - f) ** 2 * 0.2
        h = 0.14 + 0.15 * f
        base = Vector((0, y, z))
        dv = Vector((0, 0.35, 1.0)).normalized()
        spike(ctx, tuple(base - Vector((0, 0, 0.02))), tuple(dv), h, h * 0.32, bend=0.35, back=(0, 1, 0),
              name="crest")
        ctx.sphere(tuple(base), h * 0.38, mat="secondary", dir=(0, 0, 1), hemi=True, name="crest_base")
        for sx in (1, -1):
            spike(ctx, (sx * h * 0.25, y, z), (sx * 0.8, 0.3, 0.5), h * 0.5, h * 0.12, bend=0.2, back=(0, 1, 0),
                  segments=3, name="crest_thorn")
        if i % 2 == 0:
            ctx.sphere(tuple(base + dv * h * 0.97), 0.012, mat="accent", name="crest_tip")
    # brow-back ridge connecting crest and horn roots
    for s in ctx.sides():
        ctx.between((0.06 * s, -3.45, 3.38), (0.22 * s, -3.38, 3.36), 0.07, mat="bone")
