"""Zone: altar   (path altar)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, 1.9, 0.9], "size": [2.4, 1.0, 1.2]}}, {"box": {"c": [0, 0.6, 1.5], "size": [1.3, 1.5, 2.5]}}]
Budget: 350 parts   bbox min [-2.2, -0.8, 0.2] max [2.2, 2.5, 4.2]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: at the back centre: a stone altar block with a carved front, cloth runner, dense clusters of candles with melted wax pools and a few lit flames, an iron candelabrum on each side; in front of it a larger-than-life kneeling knight statue in fluted Gothic plate armour (articulated lames at shoulders, elbows and knees, rivets, a tabard) resting both hands on a long greatsword planted point-down, on a stepped plinth with an inscription band; a broken pew, an offering bowl, a fallen helmet, chains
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
