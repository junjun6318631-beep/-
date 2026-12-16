"""Zone: rocks   (path rocks)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"box": {"c": [0.0, -3.1, 0.37], "size": [3.4, 2.4, 0.74]}}]
Budget: 250 parts   bbox min [-2.4, -4.9, 0.0] max [2.4, -1.5, 1.0]
Anchors (must line up with neighbours):
  (none)
Connections:
  (none)
Brief: A jagged dark rock outcrop under the dragon's forefeet: top plateau ~0.75 m high (y -4.3..-2.2), broken cliff edges falling to the ground at the front, made of 5-9 big tilted angular blocks ('stone', a few 'stone_dark' faces), cracks, rubble and a scatter of pebbles at the base, a few old bones and a broken skull ('bone') of past victims, a little dead grass. Use ctx.texture(part, 'rock') on 2-4 of the biggest blocks (keep faces under 150k). Leave the plateau top flat enough to stand on.
Style: dark_fantasy - read references/styles.md#dark_fantasy
  materials: accent, belly, bone, bone_dark, claw, dark, glass, glow, gold, grass, gum, membrane, metal, primary, rubber, scale2, scale3, secondary, stone, stone_dark, teeth, tongue
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
