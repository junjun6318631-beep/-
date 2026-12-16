"""Zone: vending   (path vending)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [1.85, 0.9, 1.07], "size": [2.0, 1.3, 1.9]}}]
Budget: 350 parts   bbox min [0.8, 0.2, 0.1] max [2.9, 1.6, 2.1]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: two drink vending machines side by side (one white, one blue) with display windows full of can and bottle rows, buttons, coin slot, pickup bay, a recycling bin pair next to them, a bicycle leaning on the side with basket
Rests on: ground (built first). Place things on it with ctx.place_on(parts, at=(x, y)) / ctx.surface_top(x, y) instead of guessing heights.
Style: cel_anime - read references/styles.md#cel_anime
  materials: accent, asphalt, concrete, dark, glass, glow, grass, line, metal, pole, primary, red, rubber, screen, secondary, tin, vend, vend2, wood
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
