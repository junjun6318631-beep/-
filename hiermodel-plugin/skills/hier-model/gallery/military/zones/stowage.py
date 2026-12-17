"""Zone: stowage   (path stowage)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, 2.2, 2.3], "size": [2.6, 2.6, 0.7]}}]
Budget: 170 parts   bbox min [-1.4, 0.8, 1.95] max [1.4, 3.7, 2.9]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: rear deck load: rolled tarps strapped down, jerry cans in racks, ammo boxes, a spare track section, shovel and pickaxe on clips, cargo net, exhaust pipe with heat shield
Rests on: hull (built first). Place things on it with ctx.place_on(parts, at=(x, y)) / ctx.surface_top(x, y) instead of guessing heights.
Style: military - read references/styles.md#military
  materials: accent, dark, glass, glow, mark, metal, olive, olive2, primary, rubber, secondary, steel, track
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
