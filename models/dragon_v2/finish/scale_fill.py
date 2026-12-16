"""Finish pass: cover the bare skin the zone builders left at their seams (neck halves, neck to
chest, shoulders, hips, tail joins) and on bare muscle masses, with the body's own scales.
ctx.bare_spots finds outside surface points with no scale, plate or spike near them."""
from mathutils import Vector
from shared import *

BODY = {"neck_upper": 0.15, "neck_lower": 0.16, "chest": 0.19, "torso_rear": 0.19,
        "tail_base": 0.16, "tail_mid": 0.14, "tail_tip": 0.11}
LIMB = {"fore_arm_L": 0.14, "fore_R": 0.14, "hindleg_L": 0.15, "hind_R": 0.15}
SKIP = ("toe", "claw", "pad", "talon", "palm", "dew", "ball", "heel")   # feet keep their own small scales

_SP = [(i * 0.05, spine(i * 0.05)) for i in range(int(LENGTH / 0.05) + 1)]


def tailward(p):
    s = min(_SP, key=lambda q: (q[1] - p).length_squared)[0]
    return tangent(min(s, LENGTH - 0.01))


def build(ctx):
    rng = ctx.rng
    for zones, down in ((BODY, False), (LIMB, True)):
        for z, size in zones.items():
            parts = [ob for ob in ctx.zone_parts(z)
                     if not any(w in ob.name.split(".")[1] for w in SKIP)
                     and ".hand" not in ob.name and "foot" not in ob.name]
            for p, n, ob in ctx.bare_spots(parts, size * 0.8, min_size=0.25):
                if ctx.remaining <= 0:
                    return
                along = Vector((0, 0, -1)) if down else tailward(p)
                if abs(along.dot(n)) > 0.9:
                    along = tailward(p)
                scale(ctx, tuple(p - n * size * 0.04), tuple(n), tuple(along),
                      size * rng.uniform(0.85, 1.1), mat=SCALE_MATS[rng.randrange(3)], name="seam_scale")
