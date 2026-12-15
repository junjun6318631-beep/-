"""Zone: wing_membrane_L   (path wing_L/wing_membrane_L)
Budget: 330 parts   bbox min [0.2, -1.2, 1.7] max [5.35, 1.95, 5.15]
Anchors (must line up with neighbours):
  wing_root_L: [0.4, -0.75, 2.38]
  wing_membrane_body_L: [0.45, 1.0, 2.15]
Connections:
  wing_membrane_L.wing_membrane_body_L meets torso_rear.wing_membrane_body_L at [0.45, 1.0, 2.15]
Brief: Wing membrane: thin skin panels (mat 'membrane') spanning between consecutive bones of shared.WING_L (humerus/forearm leading edge to finger 1, finger 1-2, 2-3, 3-4, and finger 4 back to the body point WING_L['body']), each panel slightly billowed (sagging between bones) with a scalloped trailing edge between finger tips. Build them from lofts or thin smooth prisms; add raised veins radiating from the bones (thin lofts), a few small tears/holes with ragged rims, darker edge band. Build only the left wing (mirrored). Leave the bones to wing_arm_L.
Style: hand_painted - read references/styles.md#hand_painted
  materials: accent, bone, claw, dark, glass, glow, membrane, metal, primary, rubber, scale2, scale3, secondary, tongue
Mirrored automatically to: wing_R (build only this side)
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms in the STYLE's kit: ctx.kit.dress(frame) on each big face,
    #    ctx.kit.joint(...) at hinges, ctx.kit.pipe([...]) for hoses/cables
    # 3. tertiary detail: ctx.kit.vent / .light / .fastener / .emblem / .greeble until ctx.remaining ~ 0
    #    (the kit decides their shape - rivets or hex bolts, portholes or slats - from model.json's style)
    pass
