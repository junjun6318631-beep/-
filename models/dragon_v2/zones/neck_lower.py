"""Zone: neck_lower   (path neck/neck_lower)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"tube": {"points": [[0.0, -3.419, 3.218], [0.0, -3.244, 3.223], [0.0, -3.071, 3.199], [0.0, -2.902, 3.153], [0.0, -2.737, 3.095], [0.0, -2.582, 3.014], [0.0, -2.437, 2.917], [0.0, -2.29, 2.821], [0.0, -2.134, 2.744]], "r": [0.372, 0.406, 0.436, 0.454, 0.463, 0.5, 0.551, 0.596, 0.615]}}]
Budget: 400 parts   bbox min [-0.795, -3.647, 2.109] max [0.795, -1.58, 4.199]
Anchors (must line up with neighbours):
  neck_mid: [0.0, -3.419, 3.218]
  neck_base: [0.0, -2.134, 2.744]
Connections:
  neck_lower.neck_mid meets neck_upper.neck_mid at [0.0, -3.419, 3.218]
  neck_lower.neck_base meets chest.neck_base at [0.0, -2.134, 2.744]
Brief: Lower neck (s 1.4-2.8 m), thickening into the chest. body_segment; heavier scales than the upper neck (bigger towards the chest), throat plates continuing underneath (belly_plates), dorsal crest 0.37-0.45 m, side spike rows. Heavy neck muscle masses on both sides near the base (shared.muscle, flattened) under the scales.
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
