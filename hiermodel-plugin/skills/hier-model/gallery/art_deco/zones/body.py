"""Zone: body   (path body)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"capsule": {"a": [0, -4.5, 2.6], "b": [0, 2.8, 2.7], "r": 1.45}}]
Budget: 330 parts   bbox min [-1.6, -5.0, 1.1] max [1.6, 3.2, 4.2]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: streamlined boiler shroud: one long teardrop-section body with horizontal chrome speed lines running its length, a valanced skirt over the wheels, a smokestack faired into the top, sand domes as a smooth stepped hump, side number plates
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
