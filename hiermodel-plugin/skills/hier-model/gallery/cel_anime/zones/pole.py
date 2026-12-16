"""Zone: pole   (path pole)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"capsule": {"a": [2.75, 1.7, 0.2], "b": [2.75, 1.7, 6.0], "r": 0.18, "r2": 0.13}}]
Budget: 270 parts   bbox min [2.4, 1.3, 0.1] max [3.1, 2.1, 6.2]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: concrete utility pole at the back-left corner with step bolts, crossarms, insulators, a pole transformer drum, short wire runs leaving the frame, a street lamp arm, a round convex traffic mirror, an address plate and a small sign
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
