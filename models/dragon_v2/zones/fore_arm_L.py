"""Zone: fore_arm_L   (path fore_L/fore_arm_L)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"tube": {"points": [[0.62, -1.75, 2.25], [0.98, -1.3, 1.28], [1.05, -2.55, 0.98]], "r": [0.46, 0.26, 0.19]}}]
Budget: 300 parts   bbox min [0.06, -2.84, 0.69] max [1.34, -0.94, 2.81]
Anchors (must line up with neighbours):
  shoulder_L: [0.62, -1.75, 2.25]
  wrist_L: [1.05, -2.55, 0.98]
Connections:
  fore_arm_L.shoulder_L meets chest.shoulder_L at [0.62, -1.75, 2.25]
  fore_arm_L.wrist_L meets forefoot_L.wrist_L at [1.05, -2.55, 0.98]
Brief: Left foreleg from the shoulder to the wrist (FORE_L: shoulder -> elbow -> wrist, radii 0.46/0.26/0.19). HEAVY forelimb: limb() lofts for upper arm and forearm, big muscle masses (biceps/triceps, forearm), a bony elbow spur pointing back, armour scales in bands around both segments (bigger on the outside), a few spikes on the back of the forearm. It continues the chest's shoulder bulge at shoulder_L and ends at wrist_L where the forefoot zone starts.
Style: dark_fantasy - read references/styles.md#dark_fantasy
  materials: accent, belly, bone, bone_dark, claw, dark, glass, glow, gold, grass, gum, membrane, metal, primary, rubber, scale2, scale3, secondary, stone, stone_dark, teeth, tongue
Mirrored automatically to: fore_R (build only this side)
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
