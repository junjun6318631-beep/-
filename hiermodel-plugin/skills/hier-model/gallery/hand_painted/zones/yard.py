"""Zone: yard   (path yard)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, -1.7, 1.2], "size": [4.8, 1.5, 1.6]}}]
Budget: 350 parts   bbox min [-2.5, -2.5, 0.4] max [2.5, -0.9, 2.6]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: open work area in front: an anvil on a stump, a glowing stone hearth with embers and leather bellows, a quench barrel with water, a weapon rack with swords and axes, a grindstone wheel, stacked crates and barrels, a coal pile, tongs and hammers, a cloth awning on two posts over the hearth
Rests on: base (built first). Place things on it with ctx.place_on(parts, at=(x, y)) / ctx.surface_top(x, y) instead of guessing heights.
Style: hand_painted - read references/styles.md#hand_painted
  materials: accent, cloth, dark, darkwood, ember, glass, glow, gold, metal, primary, roof, rubber, secondary, stone, wood
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
