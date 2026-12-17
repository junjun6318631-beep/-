"""Zone: lot - ps1 forecourt, road, island, verge, litter. Chunky boxes, few sides, colour does the detail."""
from hmlib import detail as D

TOP = 0.2     # forecourt surface height
ROAD = 0.16   # road surface height


def build(ctx):
    rng = ctx.rng
    # ---- 1. primary forms
    ctx.box((0, 0, ROAD / 2), (13.2, 12.2, ROAD), mat="asphalt", bevel=0, name="base")
    ctx.box((0, 1.05, (TOP + ROAD) / 2), (13.2, 10.1, TOP - ROAD + 0.0), mat="asphalt", bevel=0,
            name="forecourt") if False else None
    ctx.box((0, 1.05, TOP / 2), (11.6, 10.1, TOP), mat="asphalt", bevel=0, name="forecourt")
    # dead grass verges left and right of the forecourt, raised behind kerbs
    for s in (1, -1):
        ctx.box((s * 6.15, 1.05, 0.24), (0.9, 10.1, 0.48), mat="grass", bevel=0, name="verge")
        ctx.box((s * 5.65, 1.05, 0.14), (0.14, 10.1, 0.28), mat="concrete", bevel=0, name="verge_kerb")
    # road side kerb / pavement edge between forecourt and road
    ctx.box((0, -4.12, 0.14), (13.2, 0.24, 0.28), mat="concrete", bevel=0, name="road_kerb")
    ctx.box((0, -4.12, 0.3), (13.2, 0.1, 0.02), mat="accent", bevel=0, name="kerb_paint")
    # road far side grass strip
    ctx.box((0, -5.95, 0.2), (13.2, 0.3, 0.2), mat="grass", bevel=0, name="road_verge")
    # driveway cut in the kerb (ramps) in front of the canopy
    for x in (-3.4, 2.2):
        ctx.wedge((x, -3.85, 0.1), (1.8, 0.5, 0.0 + 0.2), mat="concrete", bevel=0, rot=(0, 0, 0), name="ramp")
    # concrete island under the canopy
    ctx.box((-1.0, -0.3, 0.2), (4.6, 1.2, 0.4), mat="concrete", bevel=0, name="island")
    ctx.box((-1.0, -0.3, 0.405), (4.2, 0.9, 0.02), mat="wall", bevel=0, name="island_top")
    for sx in (1, -1):
        ctx.box((-1.0 + sx * 2.35, -0.3, 0.3), (0.12, 1.3, 0.2), mat="accent", bevel=0, name="island_cap")
    for sy in (1, -1):
        ctx.box((-1.0, -0.3 + sy * 0.61, 0.28), (4.7, 0.04, 0.12), mat="white", bevel=0, name="island_stripe")

    z = TOP + 0.004
    # ---- 2. road markings: centre dashes, faded edge lines
    for i in range(7):
        ctx.box((-5.7 + i * 1.9, -5.1, ROAD + 0.004), (1.0, 0.12, 0.008), mat="white" if i % 3 else "concrete",
                bevel=0, name="road_dash")
    for x0, x1 in ((-6.4, -3.2), (-2.0, 0.6), (1.8, 6.4)):
        ctx.box(((x0 + x1) / 2, -4.4, ROAD + 0.004), (x1 - x0, 0.1, 0.008), mat="white", bevel=0, name="road_edge")
    # stop line / worn crosswalk blocks near the exit
    for i in range(4):
        ctx.box((4.4 + i * 0.4, -4.55 + 0.0, ROAD + 0.004), (0.2, 0.5, 0.008), mat="white", bevel=0, name="zebra")
    # parking bays right of canopy
    for i in range(5):
        ctx.box((3.4 + i * 0.5 + 0.0, -3.0, z + 0.003), (0.07, 2.0, 0.008), mat="white" if i != 2 else "concrete",
                bevel=0, name="bay_line")
    # wheel stops
    for i in range(3):
        ctx.box((3.65 + i * 0.5, -1.85, z + 0.07), (0.38, 0.14, 0.14), mat="concrete", bevel=0, name="wheel_stop")
    # pump-lane arrow decals on forecourt
    for sx in (-1, 1):
        ctx.box((-1.0 + sx * 0.0, -1.7, z + 0.003), (0.1, 0.9, 0.008), mat="white", bevel=0, name="arrow_shaft")
        break
    ctx.prism((-1.0, -2.3, z + 0.003), [(-0.3, 0), (0.3, 0), (0, 0.45)], 0.008, mat="white", name="arrow_head",
              bevel=0)
    ctx.box((-5.2, 2.0, z + 0.003), (0.1, 0.9, 0.008), mat="white", bevel=0, name="arrow_shaft2")
    ctx.prism((-5.2, 2.55, z + 0.003), [(-0.3, 0), (0.3, 0), (0, 0.45)], 0.008, mat="white", name="arrow_head2",
              bevel=0)

    # ---- 3. cracks, patches, stains
    cracks = []
    for i in range(22):
        x = rng.uniform(-5.2, 5.2)
        y = rng.uniform(-3.6, 5.8)
        if -3.4 < x < 1.4 and -1.0 < y < 0.5:
            x += 3.0
        L = rng.uniform(0.7, 1.8)
        a = rng.uniform(0, 180)
        c = ctx.box((x, y, z + 0.002), (L, 0.035, 0.008), mat="dark", rot=(0, 0, a), bevel=0, name="crack")
        cracks.append((x, y, L, a))
        if i % 2 == 0:
            # branch
            ctx.box((x + 0.2, y + 0.1, z + 0.002), (L * 0.5, 0.03, 0.008), mat="dark", rot=(0, 0, a + 55),
                    bevel=0, name="crack_branch")
    # weeds in cracks (4-sided cones)
    for (x, y, L, a) in cracks[:16]:
        ctx.cyl((x, y, z + 0.1), 0.06, 0.2, mat="grass", verts=4, r2=0.0, bevel=0, name="weed")
        ctx.cyl((x + 0.12, y + 0.05, z + 0.07), 0.04, 0.14, mat="grass", verts=4, r2=0.0, bevel=0, name="weed")
    # patched asphalt squares
    for (x, y, w, d) in ((2.8, 2.2, 1.2, 0.9), (-4.6, -0.8, 0.9, 1.4), (4.6, 0.0, 1.0, 0.7)):
        ctx.box((x, y, z + 0.002), (w, d, 0.006), mat="dark", rot=(0, 0, rng.uniform(-8, 8)), bevel=0, name="patch")
    # oil stains under the pump lane
    for (x, y, r) in ((-2.3, -1.6, 0.5), (0.2, -1.5, 0.4), (-1.0, 1.3, 0.35)):
        ctx.cyl((x, y, z + 0.002), r, 0.006, mat="dark", verts=8, bevel=0, name="stain")
    # road potholes
    for (x, y, r) in ((-3.0, -5.5, 0.28), (2.0, -4.8, 0.2)):
        ctx.cyl((x, y, ROAD - 0.012), r, 0.03, mat="dark", verts=6, bevel=0, name="pothole")

    # ---- puddles (glass-like octagons)
    for (x, y, rx, ry) in ((-4.3, -2.6, 0.9, 0.5), (0.6, -3.3, 0.7, 0.4), (3.3, 3.2, 0.8, 0.55), (-5.0, 4.0, 0.5, 0.35)):
        oct_ = [(rx * 0.92, 0), (rx * 0.65, ry * 0.8), (0, ry), (-rx * 0.7, ry * 0.7), (-rx, 0),
                (-rx * 0.6, -ry * 0.9), (0.1, -ry), (rx * 0.7, -ry * 0.75)]
        ctx.prism((x, y, z + 0.001), oct_, 0.008, mat="glass", bevel=0, name="puddle")
    # road puddle
    ctx.cyl((4.8, -5.4, ROAD + 0.004), 0.7, 0.008, mat="glass", verts=8, bevel=0, name="puddle_road")

    # ---- drain, manhole
    ctx.box((0.5, -3.6, z + 0.003), (1.0, 0.35, 0.008), mat="dark", bevel=0, name="drain")
    for i in range(5):
        ctx.box((0.1 + i * 0.2, -3.6, z + 0.012), (0.04, 0.3, 0.012), mat="metal", bevel=0, name="drain_bar")
    ctx.cyl((-4.5, 1.2, z + 0.01), 0.35, 0.02, mat="metal", verts=8, bevel=0, name="manhole")
    ctx.cyl((-4.5, 1.2, z + 0.022), 0.22, 0.006, mat="rust", verts=8, bevel=0, name="manhole_pad")
    ctx.box((-4.5, 1.2, z + 0.03), (0.5, 0.05, 0.01), mat="rust", bevel=0, name="manhole_bar")

    # ---- verge details: dead tufts, stones, a broken kerb chunk
    for s in (1, -1):
        for i in range(7):
            x = s * rng.uniform(5.85, 6.4)
            y = rng.uniform(-3.2, 5.8)
            ctx.cyl((x, y, 0.53), 0.1, 0.12, mat="grass", verts=5, r2=0.0, bevel=0, name="tuft",
                    rot=(rng.uniform(-12, 12), rng.uniform(-12, 12), 0))
    for (x, y) in ((-6.2, 0.5), (6.1, 3.6), (-5.9, 4.6)):
        ctx.box((x, y, 0.56), (0.3, 0.25, 0.14), mat="concrete", rot=(0, 0, rng.uniform(0, 90)), bevel=0, name="stone")
    ctx.box((5.4, -2.0, 0.08), (0.3, 0.2, 0.1), mat="concrete", rot=(0, 15, 25), bevel=0, name="kerb_chunk")
    # kerb cracks / chipped paint on the road kerb
    for x in (-5.0, -2.3, 1.1, 4.3):
        ctx.box((x, -4.0, 0.29), (0.5, 0.03, 0.025), mat="dark", bevel=0, name="kerb_chip")
    # road verge weeds
    for i in range(6):
        ctx.cyl((-6.0 + i * 2.3, -5.95, 0.4), 0.12, 0.3, mat="grass", verts=5, r2=0.0, bevel=0, name="road_tuft")

    # ---- litter
    for i in range(8):
        x = rng.uniform(-5.5, 5.3); y = rng.uniform(-3.5, 5.5)
        if -3.4 < x < 1.4 and -1.0 < y < 0.5:
            y += 1.5
        ctx.cyl((x, y, z + 0.045), 0.04, 0.09, mat="red" if i % 2 else "metal", verts=6, bevel=0,
                rot=(90, 0, rng.uniform(0, 180)) if i % 3 == 0 else (0, 0, 0), name="can")
    for i in range(7):
        x = rng.uniform(-5.5, 5.3); y = rng.uniform(-3.5, 5.5)
        ctx.box((x, y, z + 0.006), (rng.uniform(0.12, 0.22), rng.uniform(0.1, 0.18), 0.012), mat="white" if i % 2 else "wall",
                rot=(0, rng.uniform(-8, 8), rng.uniform(0, 180)), bevel=0, name="paper")
    # newspaper pile, bag, tyre scrap, crate by the island
    ctx.box((-3.7, 0.7, z + 0.05), (0.5, 0.4, 0.1), mat="wall", rot=(0, 0, 20), bevel=0, name="crate")
    ctx.box((-3.7, 0.7, z + 0.11), (0.52, 0.42, 0.02), mat="rust", rot=(0, 0, 20), bevel=0, name="crate_top")
    ctx.cyl((2.8, 0.9, z + 0.05), 0.28, 0.1, mat="rubber", verts=8, bevel=0, name="tyre_scrap")
    ctx.cyl((2.8, 0.9, z + 0.06), 0.14, 0.1, mat="dark", verts=8, bevel=0, name="tyre_hole")
    ctx.box((1.8, 1.5, z + 0.07), (0.3, 0.2, 0.14), mat="dark", rot=(0, 0, 35), bevel=0, name="bag")
    # skid marks
    for i, (x, y) in enumerate(((-1.8, -3.0), (-1.3, -3.0), (4.0, -4.9), (4.5, -4.9))):
        ctx.box((x, y, (z if y > -4 else ROAD) + 0.003), (0.12, 1.6, 0.006), mat="dark", rot=(0, 0, 5 + i * 3),
                bevel=0, name="skid")
    # fuel spill rainbow patch + blood-brown stain for horror
    ctx.cyl((-3.0, 1.4, z + 0.004), 0.55, 0.007, mat="rust", verts=7, bevel=0, name="rust_stain")
    ctx.cyl((-1.4, -1.0, 0.411), 0.22, 0.008, mat="rust", verts=6, bevel=0, name="island_stain")
    # island weeds and cracks
    for x in (-2.6, 0.5):
        ctx.cyl((x, 0.0, 0.5), 0.07, 0.18, mat="grass", verts=4, r2=0.0, bevel=0, name="island_weed")
    for x in (-2.0, -0.2, 0.7):
        ctx.box((x, -0.3, 0.412), (0.7, 0.03, 0.006), mat="dark", rot=(0, 0, 25), bevel=0, name="island_crack")

    # ---- medium forms: broken kerb blocks, bollards, planter, pallet, cinder blocks, slab joints
    for i, x in enumerate((-5.0, -1.5, 2.5)):
        ctx.box((x, -4.12, 0.3), (1.1, 0.3, 0.12), mat="concrete" if i % 2 else "wall", bevel=0, name="kerb_cap",
                rot=(0, 0, 0))
    for x in (-6.0, -2.7, 0.5, 4.3):
        ctx.box((x, -4.3 + 0.0, 0.01), (0.1, 0.1, 0.02), mat="dark", bevel=0, name="kerb_gap") if False else None
    for x in (-2.0, 0.0, 2.0):
        ctx.cyl((x, -3.5, z + 0.19), 0.09, 0.38, mat="rust", verts=6, bevel=0, name="bollard")
        ctx.cyl((x, -3.5, z + 0.4), 0.1, 0.06, mat="accent", verts=6, bevel=0, name="bollard_cap")
    # planter with dead shrub, back right of forecourt
    ctx.box((5.0, 1.2, 0.3), (0.9, 0.9, 0.3), mat="concrete", bevel=0, name="planter")
    ctx.box((5.0, 1.2, 0.61), (0.7, 0.7, 0.04), mat="dark", bevel=0, name="planter_soil") if False else None
    for dx, dy, h in ((0, 0, 0.18), (0.18, 0.1, 0.12), (-0.15, -0.12, 0.14)):
        ctx.cyl((5.0 + dx, 1.2 + dy, 0.45 + h / 2 - 0.02), 0.07, h, mat="rust", verts=4, r2=0.0, bevel=0, name="dead_shrub")
    # pallet and cinder blocks near the building
    for i in range(3):
        ctx.box((-4.6 + 0.0, 3.0 + (i - 1) * 0.33, z + 0.06), (1.0, 0.1, 0.06), mat="rust", bevel=0, name="pallet_slat",
                rot=(0, 0, 0))
    for i in range(2):
        ctx.box((-4.6 + (i - 0.5) * 0.7, 3.0, z + 0.015), (0.1, 0.9, 0.03), mat="rust", bevel=0, name="pallet_rail")
    for i in range(4):
        ctx.box((5.2 + (i % 2) * 0.42, 3.8 + (i // 2) * 0.0, z + 0.1 + (i // 2) * 0.2),
                (0.4, 0.2, 0.2), mat="concrete", bevel=0, name="cinder_block")
    # slab joints across the forecourt
    for y in (-2.0, 1.8, 4.2):
        ctx.box((0, y, z + 0.001), (11.6, 0.04, 0.006), mat="dark", bevel=0, name="slab_joint")
    for x in (-3.0, 3.0):
        ctx.box((x, 1.05, z + 0.001), (0.04, 10.1, 0.006), mat="dark", bevel=0, name="slab_joint_v")
    # big stained slab and spilled rubble
    ctx.box((-3.5, 5.0, z + 0.003), (2.4, 1.6, 0.006), mat="wall", bevel=0, name="stained_slab")
    for i in range(6):
        ctx.box((1.2 + i * 0.3, 5.3 - (i % 2) * 0.3, z + 0.04), (0.2, 0.15, 0.08), mat="concrete",
                rot=(rng.uniform(-15, 15), 0, rng.uniform(0, 90)), bevel=0, name="rubble")
