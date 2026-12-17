"""Zone: alley   (path alley)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, 0, 0.1], "size": [7.2, 6.2, 0.2]}}]
Budget: 230 parts   bbox min [-3.6, -3.1, 0] max [3.6, 3.1, 0.6]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: wet asphalt alley floor with puddles, a drain grate, cable bundles on the ground, cracked kerb, stacked crates and trash bags, a manhole cover, stray cans
Style: cyberpunk - read references/styles.md#cyberpunk
  materials: accent, amber, asphalt, cyan, dark, glass, glow, glow2, magenta, metal, primary, puddle, red, rubber, secondary, wall, wood
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
