"""Zone: skull   (path head/skull)
Proxy (the planned mass you must fill; see hm.py blueprint): [{"ellipsoid": {"c": [0.0, -4.842, 2.371], "r": [0.34, 0.36, 0.3]}}, {"capsule": {"a": [0.0, -5.065, 2.255], "b": [0.0, -5.546, 2.032], "r": 0.24, "r2": 0.13}}]
Budget: 450 parts   bbox min [-0.47, -5.899, 1.651] max [0.47, -4.199, 2.992]
Anchors (must line up with neighbours):
  skull_base: [0.0, -4.55, 2.45]
  jaw_hinge_L: [0.27, -4.599, 2.256]
  jaw_hinge_R: [-0.27, -4.599, 2.256]
  horn_root_L: [0.17, -4.857, 2.614]
  horn_root_R: [-0.17, -4.857, 2.614]
Connections:
  skull.skull_base meets neck_upper.skull_base at [0.0, -4.55, 2.45]
  skull.jaw_hinge_L meets jaw.jaw_hinge_L at [0.27, -4.599, 2.256]
  skull.horn_root_L meets horns.horn_root_L at [0.17, -4.857, 2.614]
Brief: Upper head of an ancient, battle-scarred dark-fantasy dragon. Head frame: head_pt(fwd, side, up) from the skull base; the head points forward and 23 deg down, snout tip SNOUT_TIP, length 1.15 m. Wedge skull from smooth lofts: wide at the jaw hinges (half width 0.34, wider than the neck), a heavy brow ridge overhanging small deep-set eyes at EYE_L / mirrored (glowing 'glow' ember sphere r 0.045 with a dark slit pupil, a bone-plated lid), angular cheek plates, flared nostrils near the tip with dark insides, a row of small horn nubs along the snout ridge. Upper jaw open (the lower jaw is another zone, hinged at JAW_HINGE_L/R): the upper lip edge runs from the hinge to the snout tip; under it a row of long jagged 'teeth' fangs (bigger canines at the front, some chipped or broken), and a dark 'gum' strip. Cover the top and sides with faceted armour scales (shared.scale, SCALE_MATS), large on the brow and cheeks, small on the snout; 2-3 scars (missing scales, a groove with 'belly' red inside). Leave the horn roots HORN_ROOT_L/R clear: the horns zone builds them.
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
