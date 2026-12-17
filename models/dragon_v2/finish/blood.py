"""Finish pass: fresh blood from the wounds and from where the weapons went in. Poured with
ctx.liquid so it runs over the scales by gravity, beads at the run fronts and drips off the
belly and the limbs (references/liquids.md); the wounds themselves are dark open cuts."""
from hmlib.liquid import Surface

WEAPON_WORDS = ("spear", "sword", "blade", "axe_head", "dagger_blade", "arrow_shaft")


def build(ctx):
    rng = ctx.rng
    skin = [ob for ob in ctx.all_parts if ob.get("hm_zone") != "relics" and ob.type == "MESH"]
    S = Surface(skin)                                   # one surface for every pour
    try:
        srcs = [(w.matrix_world.translation.copy(), 0.10, 1.2) for w in ctx.find("*.wound*")]
        weapons = [ob for ob in ctx.find(zone="relics") if any(k in ob.name for k in WEAPON_WORDS)]
        arrows = [ob for ob in weapons if "arrow" in ob.name]
        rng.shuffle(arrows)
        for ob in [o for o in weapons if "arrow" not in o.name] + arrows[:6]:
            mw = ob.matrix_world
            best, bd = None, 1e9
            vs = ob.data.vertices
            for v in vs[::max(1, len(vs) // 150)]:       # the weapon point closest to the skin
                p = mw @ v.co
                q, _ = S.nearest(p)
                if q is not None and (q - p).length < bd:
                    best, bd = q, (q - p).length
            if best is None or bd > 0.12:
                continue
            big = "arrow" not in ob.name
            srcs.append((best, 0.075 if big else 0.045, 1.0 if big else 0.6))
        for i, (p, size, amount) in enumerate(srcs):
            if ctx.remaining < 12:
                break
            k = "blood_dried" if i % 5 == 4 else "blood"       # an older wound has dried
            ctx.liquid(S, tuple(p), size * rng.uniform(0.85, 1.15), kind=k, amount=amount,
                       name="blood" if k == "blood" else "blood_old")
    finally:
        S.free()
