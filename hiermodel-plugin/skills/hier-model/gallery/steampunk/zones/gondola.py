"""Zone: gondola   (path gondola)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0, 0.1, 1.8], "size": [2.9, 8.8, 2.2]}}, {"box": {"c": [0, 0, 3.6], "size": [1.6, 6.0, 1.4]}}]
Budget: 330 parts   bbox min [-1.7, -4.5, 0.5] max [1.7, 4.8, 4.3]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: riveted wooden-and-brass gondola hanging under the keel on struts: a bow bridge with big round brass-framed windows, a deck rail, a boiler with a tall smokestack and pressure gauges, pipes and valves, hanging lanterns, a ship's wheel, an anchor on a chain, cargo crates
Style: steampunk - read references/styles.md#steampunk
  materials: accent, brass, canvas, canvas2, copper, dark, glass, glow, iron, lamp, leather, metal, primary, rubber, secondary, wood
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
