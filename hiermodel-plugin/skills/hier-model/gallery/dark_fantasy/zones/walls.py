"""Zone: walls   (path walls)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [2.6, 0.9, 2.9], "size": [0.6, 4.2, 5.4]}}, {"box": {"c": [-2.6, 0.9, 2.9], "size": [0.6, 4.2, 5.4]}}, {"box": {"c": [0, 2.75, 3.1], "size": [5.8, 0.5, 5.8]}}]
Budget: 330 parts   bbox min [-3.3, -1.2, 0.2] max [3.3, 3.0, 6.2]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: two thick side walls (x ~±2.6, 0.5 m thick) and a back wall with a pointed lancet window with broken tracery; each side wall has two tall pointed-arch window openings (one wall partly collapsed to a jagged top), stepped buttresses outside with pinnacle tops (one fallen), engaged columns inside carrying the springers of a collapsed rib vault (a few ribs still arching in from the walls), chains and torn banners hanging inside, ivy runs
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
