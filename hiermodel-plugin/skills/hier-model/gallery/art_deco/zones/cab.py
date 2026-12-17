"""Zone: cab   (path cab)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, 3.6, 2.7], "size": [2.9, 1.6, 2.6]}}, {"box": {"c": [0, 5.6, 2.2], "size": [2.9, 2.8, 2.4]}}]
Budget: 220 parts   bbox min [-1.6, 2.8, 0.3] max [1.6, 7.2, 4.4]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: cab with rounded roof and porthole-style windows, deco handrails, then a short streamlined tender with matching speed lines, coal bunker top, rear lamps, its own small wheels under a skirt
Rests on: track (built first). Place things on it with ctx.place_on(parts, at=(x, y)) / ctx.surface_top(x, y) instead of guessing heights.
Style: art_deco - read references/styles.md#art_deco
  materials: accent, body, body2, chrome, cream, dark, glass, glow, lamp, metal, primary, rail, red, rubber, secondary, wood
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
