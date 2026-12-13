"""Zone: head_face   (path head/head_face)
Budget: 140 parts   bbox min [-0.34, -1.02, 0.84] max [0.34, -0.42, 1.22]
Anchors (must line up with neighbours):
  neck: [0, -0.43, 0.88]
  jaw_hinge: [0, -0.8, 0.84]
Connections:
  head_face.neck meets thorax.neck at [0, -0.43, 0.88]
  head_face.jaw_hinge meets head_jaws.jaw_hinge at [0, -0.8, 0.84]
Brief: Wedge-shaped armoured head carapace sloping down to the front. Eye cluster: 2 large + 6 small red glowing lenses arranged asymmetrically like a real spider's eyes, each in a dark socket housing. Sensor antennae/spikes on the brow, layered chamfered plates, bolt borders, a cable bundle running back to the neck.
"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms (plates, frames, joints) - split masses with panelize/trim
    # 3. tertiary detail (bolts, vents, greebles, pipes) until ctx.remaining ~ 0
    pass
