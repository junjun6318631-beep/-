"""Zone: shelter   (path shelter)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [-1.0, 0.9, 1.4], "size": [3.1, 2.1, 2.6]}}]
Budget: 350 parts   bbox min [-2.6, -0.2, 0.1] max [0.6, 2.0, 2.8]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: small wooden bus shelter with a corrugated tin roof sloping back, open front, wooden bench inside, timetable board and posters on the back wall, a round bus-stop sign on a post in front with a timetable plate, a potted plant, a cushion on the bench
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
