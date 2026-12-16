"""Zone: facade   (path facade)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, -1.7, 3.7], "size": [6.4, 1.2, 7.0]}}]
Budget: 300 parts   bbox min [-3.3, -2.4, 0.2] max [3.3, -1.0, 7.2]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: front gable wall with a tall pointed-arch doorway (about 2.2 m wide, 4.5 m high) in a deep moulded reveal of stepped orders, a broken rose-window/tracery remnant above it, a statue niche with a headless saint on each side, two corner buttresses ending in crocketed pinnacles (one snapped), a gable top with a cracked stone cross, a rusted iron gate leaf hanging open on one hinge, missing stones and cracks
Rests on: ground (built first). Place things on it with ctx.place_on(parts, at=(x, y)) / ctx.surface_top(x, y) instead of guessing heights.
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
