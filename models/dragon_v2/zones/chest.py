"""Zone: chest   (path torso/chest)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"tube": {"points": [[0.0, -2.134, 2.744], [0.0, -1.919, 2.675], [0.0, -1.7, 2.625], [0.0, -1.479, 2.585], [0.0, -1.257, 2.548], [0.0, -1.034, 2.518], [0.0, -0.81, 2.494], [0.0, -0.585, 2.479], [0.0, -0.361, 2.479]], "r": [0.615, 0.664, 0.746, 0.772, 0.786, 0.807, 0.819, 0.813, 0.789]}}]
Budget: 550 parts   bbox min [-1.08, -2.476, 1.636] max [1.08, -0.223, 4.037]
Anchors (must line up with neighbours):
  neck_base: [0.0, -2.134, 2.744]
  waist: [0.0, -0.361, 2.479]
  shoulder_L: [0.62, -1.75, 2.25]
  shoulder_R: [-0.62, -1.75, 2.25]
  wing_root_L: [0.55, -1.45, 3.05]
  wing_root_R: [-0.55, -1.45, 3.05]
Connections:
  chest.neck_base meets neck_lower.neck_base at [0.0, -2.134, 2.744]
  chest.waist meets torso_rear.waist at [0.0, -0.361, 2.479]
  chest.shoulder_L meets fore_arm_L.shoulder_L at [0.62, -1.75, 2.25]
  chest.wing_root_L meets wing_arm_L.wing_root_L at [0.55, -1.45, 3.05]
Brief: Chest and shoulders (s 2.8-4.6 m): a deep barrel chest (the deepest point of the body). body_segment; big muscle masses for the pectorals and the shoulders where the forelegs attach at shoulder_L/R and the wing roots at wing_root_L/R (bulges, then scales over them); large armour scales on the back and flanks (scale_band, 3 materials), big transverse crimson belly plates underneath (belly_plates), the tallest part of the dorsal crest (up to 0.55 m) with side rows. Battle damage: a broken crest blade, a few missing scales with crimson flesh showing.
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
