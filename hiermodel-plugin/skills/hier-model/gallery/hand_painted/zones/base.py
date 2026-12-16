"""Zone: base   (path base)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, -0.2, 0.22], "size": [5.0, 4.5, 0.45]}}]
Budget: 220 parts   bbox min [-2.6, -2.5, 0] max [2.6, 2.1, 0.5]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: irregular cobblestone foundation platform with rounded big stones around the rim, stone steps at the front (-Y) centre, flagstone floor top at z 0.45, a few loose stones and grass tufts at the base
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
