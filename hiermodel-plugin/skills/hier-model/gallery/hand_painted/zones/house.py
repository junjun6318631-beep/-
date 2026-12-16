"""Zone: house   (path house)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, 0.5, 1.85], "size": [4.4, 2.8, 2.9]}}]
Budget: 330 parts   bbox min [-2.3, -1.0, 0.4] max [2.3, 2.0, 3.3]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: timber-frame workshop walls on the back half: plaster panels between chunky dark beams, cross braces, a big arched wooden double door at front centre with iron hinges and ring handle, two small shuttered windows, a stone forge chimney stack on the left (+X) side wall rising to z 3.3, wall lantern by the door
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
