"""Zone: ground   (path ground)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, -0.25, 0.18], "size": [7.0, 6.4, 0.35]}}]
Budget: 220 parts   bbox min [-3.5, -3.5, 0] max [3.5, 3.0, 0.45]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: cracked and sunken flagstone floor inside the chapel footprint (x -2.8..2.8, y -1.6..2.6, top z ~0.3), three worn broken entrance steps at the front (-Y) centre, scattered rubble and fallen voussoir blocks, two tilted grave slabs and a broken grave marker outside the front, exposed tree roots, moss patches, bones and a skull as scale cues; the ground outside is a lower dirt plinth at z ~0.1
Style: dark_fantasy - read references/styles.md#dark_fantasy
  materials: accent, bone, cloth, dark, glass, glow, gold, metal, moss, primary, rubber, rust, secondary, wax
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
