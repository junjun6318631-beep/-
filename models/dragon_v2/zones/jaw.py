"""Zone: jaw   (path head/jaw)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"capsule": {"a": [0.0, -4.653, 2.172], "b": [0.0, -5.147, 1.419], "r": 0.25, "r2": 0.1}}]
Budget: 350 parts   bbox min [-0.48, -5.327, 1.189] max [0.48, -4.308, 2.549]
Anchors (must line up with neighbours):
  jaw_hinge_L: [0.27, -4.599, 2.256]
  jaw_hinge_R: [-0.27, -4.599, 2.256]
  chin: [0.0, -5.147, 1.419]
Connections:
  jaw.jaw_hinge_L meets skull.jaw_hinge_L at [0.27, -4.599, 2.256]
Brief: Lower jaw, wide open (HEAD['mouth_open_deg'] = 34 deg, direction shared.jaw_dir()), from the hinges JAW_HINGE_L/R (both sides, inside the neck outline) to the chin CHIN. Narrow V-shaped mandible lofts that meet at the chin; a row of jagged 'teeth' on each side (fangs at the front); inside the mouth a dark 'gum' floor, a forked dark-red 'tongue' curling up, and an ember glow deep in the throat (several 'glow' spheres / a lofted glowing throat core at the hinge end, so light spills out of the mouth). Under the jaw: throat plates ('belly' material, transverse, overlapping) and a fringe of bone spikes along each jaw line pointing back, longest at the hinge. Scales on the outer sides. Do not build anything behind the hinges (the neck is there).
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
