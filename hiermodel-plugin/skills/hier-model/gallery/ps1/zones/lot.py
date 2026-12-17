"""Zone: lot   (path lot)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, 0, 0.1], "size": [13.2, 12.2, 0.2]}}]
Budget: 230 parts   bbox min [-6.6, -6.1, 0] max [6.6, 6.1, 0.6]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: cracked asphalt forecourt and a strip of road with faded lines, weeds in cracks, a concrete island under the canopy, kerbs, a dead grass verge, puddles, litter
Style: ps1 - read references/styles.md#ps1
  materials: accent, asphalt, car, concrete, dark, glass, glow, grass, light, metal, primary, red, rubber, rust, secondary, wall, white
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
