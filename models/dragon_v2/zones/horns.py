"""Zone: horns   (path head/horns)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"capsule": {"a": [0.17, -4.857, 2.614], "b": [0.681, -3.964, 3.585], "r": 0.13, "r2": 0.03}}, {"capsule": {"a": [-0.17, -4.857, 2.614], "b": [-0.681, -3.964, 3.585], "r": 0.13, "r2": 0.03}}]
Budget: 440 parts   bbox min [-0.881, -5.057, 2.058] max [0.881, -3.764, 3.785]
Anchors (must line up with neighbours):
  horn_root_L: [0.17, -4.857, 2.614]
  horn_root_R: [-0.17, -4.857, 2.614]
Connections:
  horns.horn_root_L meets skull.horn_root_L at [0.17, -4.857, 2.614]
Brief: Horns and crown of the head. Two big swept-back horns from HORN_ROOT_L and its mirror (shared.horn, length ~1.35 m, root radius 0.13, curl back and slightly outwards past the back of the skull, see the proxy capsules), with growth ridges ('bone_dark' rings); the left horn's tip is broken off (a jagged stump) - asymmetry from old battles. Behind them a crown: 4-6 smaller swept spikes each side along the back of the skull, and a frill of blade spikes (spike(..., flat=0.35)) fanning back from behind each jaw hinge along the cheek. 'bone' material with 'bone_dark' tips/rings. Build both sides in this zone (for s in ctx.sym()).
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
