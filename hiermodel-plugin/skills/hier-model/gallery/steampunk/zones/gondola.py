"""Zone: gondola - riveted wooden-and-brass airship gondola (steampunk).
Layout along Y (bow = -Y): bow deck + anchor | wheelhouse | strut gap + lanterns | boiler with stack |
cargo + strut | stern helm.  Hull top (deck) z=2.9, keel saddle z=4.3.
"""
import math
from mathutils import Vector
from hmlib import detail as D

DECK = 2.9
HW = 1.45          # hull half width


def hull(ctx):
    prof = [(HW, 1.1), (HW, 0.15), (1.38, -0.5), (1.05, -0.95), (0.6, -1.1),
            (-0.6, -1.1), (-1.05, -0.95), (-1.38, -0.5), (-HW, 0.15), (-HW, 1.1)]
    stations = [(-4.3, 0.06, 0.55), (-4.1, 0.38, 0.72), (-3.4, 0.76, 0.9), (-2.5, 1.0, 1.0),
                (3.5, 1.0, 1.0), (4.15, 0.92, 0.97), (4.5, 0.75, 0.93)]
    path = [Vector((0, y, DECK - 1.1 * sz)) for y, sx, sz in stations]
    sc = [(sx, sz) for y, sx, sz in stations]
    h = ctx.loft(path, prof, scales=sc, mat="wood", name="hull")
    # keel runner and gunwale caps
    ctx.box((0, 0.1, 0.72), (0.34, 8.4, 0.12), mat="iron", name="keel_runner")
    for y in (-2.0, -0.2, 1.6, 3.2):
        bp = [(x * 1.035, z * 1.025) for x, z in prof]
        ctx.loft([Vector((0, y - 0.05, DECK - 1.1)), Vector((0, y + 0.05, DECK - 1.1))], bp, mat="brass", name="hull_band")
    for s in (1, -1):
        ctx.box((s * (HW + 0.02), 0.45, DECK + 0.03), (0.12, 7.2, 0.08), mat="brass", name="gunwale")
    # deck planking
    ctx.box((0, 0.5, DECK + 0.012), (2.7, 6.9, 0.025), mat="secondary", name="deck")
    for i in (-1, 0, 1):
        ctx.box((i * 0.5, 0.5, DECK + 0.03), (0.02, 6.9, 0.01), mat="dark", name="deck_seam")
    return h


def hull_dress(ctx):
    for s in (1, -1):
        for yc in (-1.35, 0.5, 2.35):
            f = ctx.frame((s * HW, yc, 2.4), dir=(s, 0, 0), w=1.78, h=0.8)
            ctx.kit.dress(f, split=(1, 1), edge="none", fasteners=False)
        # iron straps at the seams, riveted
        for yc in (-2.25, -0.4, 1.45, 3.25):
            ctx.box((s * (HW + 0.02), yc, 2.4), (0.05, 0.08, 0.9), mat="iron", name="hull_strap")
        for yc in (-0.4, 1.45):
            for z in (2.05, 2.75):
                ctx.kit.fastener((s * (HW + 0.05), yc, z), (s, 0, 0), size=0.022)
        # portholes on the lower hull
        for yc in (-1.35, 0.5, 2.35):
            ctx.kit.vent(ctx.frame((s * (HW + 0.03), yc, 2.4), dir=(s, 0, 0), w=0.4, h=0.4))


def rail(ctx):
    for s in (1, -1):
        for y in (-2.7, -0.3, 0.9, 2.1, 3.2, 4.3):
            ctx.cyl((s * 1.33, y, DECK + 0.25), 0.025, 0.5, mat="brass", name="rail_post")
        ctx.box((s * 1.33, 0.8, DECK + 0.5), (0.05, 7.2, 0.04), mat="brass", name="rail_top")
        ctx.box((s * 1.33, 0.8, DECK + 0.25), (0.03, 7.2, 0.025), mat="iron", name="rail_mid")
        ctx.between((s * 1.33, -2.7, DECK + 0.5), (s * 0.4, -4.1, DECK + 0.5), 0.022, mat="brass", name="bow_rail")
        ctx.between((s * 0.4, -4.1, DECK + 0.5), (0, -4.3, DECK + 0.5), 0.022, mat="brass", name="bow_rail")
        ctx.cyl((s * 0.4, -4.1, DECK + 0.25), 0.022, 0.5, mat="brass", name="bow_post")
        ctx.sphere((s * 1.33, -2.7, DECK + 0.54), 0.04, mat="brass", name="finial")
        ctx.sphere((s * 1.33, 4.3, DECK + 0.54), 0.04, mat="brass", name="finial")
    ctx.cyl((0, -4.3, DECK + 0.25), 0.03, 0.5, mat="brass", name="bow_post")
    ctx.box((0, 4.3, DECK + 0.5), (2.66, 0.04, 0.04), mat="brass", name="stern_rail")
    for x in (-0.7, 0.0, 0.7):
        ctx.cyl((x, 4.3, DECK + 0.25), 0.022, 0.5, mat="brass", name="stern_post")


def window(ctx, c, normal, r):
    n = Vector(normal)
    c = Vector(c)
    ctx.torus(c, r, r * 0.16, mat="brass", dir=normal, name="win_frame")
    ctx.cyl(c + n * 0.005, r * 0.97, 0.03, mat="glass", dir=normal, name="win_glass")
    ctx.box(c + n * 0.02, (r * 2, r * 0.07, r * 0.07), mat="brass", dir=normal, name="win_bar")
    up = Vector((0, 0, 1))
    u = n.cross(up)
    if u.length < 1e-3:
        u = Vector((1, 0, 0))
    u.normalize()
    v = u.cross(n)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        ctx.kit.fastener(c + (u * math.cos(a) + v * math.sin(a)) * r * 1.2, normal, size=r * 0.1)


def wheelhouse(ctx):
    y0, y1 = -3.0, -1.3
    zb, zt = DECK, 3.85
    w = 1.6
    yc = (y0 + y1) / 2
    ctx.box((0, yc, (zb + zt) / 2), (w, y1 - y0, zt - zb), mat="wood", name="bridge_body")
    ctx.box((0, yc, zb + 0.06), (w + 0.1, y1 - y0 + 0.1, 0.12), mat="brass", name="bridge_sill")
    ctx.box((0, yc, zt + 0.04), (w + 0.2, y1 - y0 + 0.2, 0.08), mat="dark", name="bridge_roof")
    ctx.box((0, yc, zt + 0.11), (w + 0.04, y1 - y0 + 0.04, 0.06), mat="copper", name="bridge_roofcap")
    ctx.box((0, yc, zt + 0.17), (0.08, y1 - y0 - 0.1, 0.06), mat="brass", name="roof_ridge")
    # big round brass-framed windows: 3 front, 2 each side
    for x in (-0.5, 0.0, 0.5):
        window(ctx, (x, y0 - 0.02, 3.5), (0, -1, 0), 0.19 if x == 0 else 0.17)
    for s in (1, -1):
        for y in (-2.45, -1.85):
            window(ctx, (s * (w / 2 + 0.01), y, 3.5), (s, 0, 0), 0.16)
    # wood panelling below the windows
    ctx.kit.dress(ctx.frame((0, y0 - 0.01, 3.17), dir=(0, -1, 0), w=1.4, h=0.3), split=(1, 1), edge="none")
    for s in (1, -1):
        ctx.kit.dress(ctx.frame((s * (w / 2 + 0.01), yc, 3.17), dir=(s, 0, 0), w=1.5, h=0.3), split=(1, 1), edge="none", fasteners=False)
    # corner brass pilasters
    for sx in (1, -1):
        for yy in (y0, y1):
            ctx.cyl((sx * (w / 2), yy, (zb + zt) / 2), 0.05, zt - zb, mat="brass", name="pilaster")
    # roof ventilator pipe and horn
    ctx.cyl((0.45, -1.7, zt + 0.15), 0.05, 0.25, mat="copper", name="roof_pipe")


def boiler(ctx):
    y0, y1 = -0.3, 2.35
    zc, r = 3.15, 0.6
    yc = (y0 + y1) / 2
    ctx.cyl((0, yc, zc), r, y1 - y0, mat="copper", dir=(0, 1, 0), name="boiler_shell")
    ctx.sphere((0, y0, zc), r, hemi=True, mat="copper", dir=(0, -1, 0), name="boiler_front")
    for yy in (0.15, 1.6):
        ctx.box((0, yy, DECK + 0.14), (1.2, 0.3, 0.28), mat="iron", name="boiler_cradle")
    for i in range(5):
        ctx.tube((0, y0 + 0.2 + i * 0.58, zc), r + 0.025, r - 0.02, 0.1, mat="brass", dir=(0, 1, 0), name="boiler_band")
    ctx.cyl((0, 0.45, zc + r + 0.03), 0.2, 0.12, mat="brass", name="steam_dome")
    ctx.sphere((0, 0.45, zc + r + 0.09), 0.18, hemi=True, mat="brass", name="steam_dome_cap")
    # tall smokestack with flared cap and bands
    ctx.lathe((0, 1.7, zc + r - 0.1), [(0, 0), (0.17, 0), (0.15, 0.06), (0.12, 0.2), (0.12, 0.27),
                                      (0.2, 0.31), (0.18, 0.35), (0, 0.35)], mat="iron", name="stack")
    ctx.tube((0, 1.7, zc + r + 0.1), 0.14, 0.11, 0.05, mat="brass", name="stack_band")
    # firebox door on the flat stern face of the boiler
    ctx.kit.dress(ctx.frame((0, y1 + 0.005, zc - 0.05), dir=(0, 1, 0), w=0.8, h=0.55), split=(1, 1), edge="none")
    ctx.kit.vent(ctx.frame((0, y1 + 0.05, zc - 0.05), dir=(0, 1, 0), w=0.26, h=0.26))
    # pressure gauges: three on the front dome, one each side
    for x, dz, rr in ((-0.3, -0.05, 0.08), (0.0, 0.2, 0.11), (0.3, -0.05, 0.08)):
        gauge(ctx, (x, y0 - r * 0.65, zc + dz), (0, -1, 0), rr, tilt=True)
    for s in (1, -1):
        gauge(ctx, (s * (r - 0.0), 1.0, zc + 0.2), (s, 0, 0), 0.09)
        valve(ctx, (s * (r + 0.0), 0.2, zc - 0.25), (s, 0, 0))
        valve(ctx, (s * (r + 0.0), 2.0, zc - 0.25), (s, 0, 0))


def gauge(ctx, c, normal, r, tilt=False):
    n = Vector(normal)
    c = Vector(c)
    if tilt:
        n = (n + Vector((0, 0, 0))).normalized()
    ctx.torus(c, r, r * 0.17, mat="brass", dir=n, name="gauge_bezel")
    ctx.cyl(c - n * 0.005, r * 0.95, 0.03, mat="glass", dir=n, name="gauge_glass")
    ctx.box(c + n * 0.012, (r * 0.07, r * 0.8, 0.008), mat="dark", dir=n, spin=35, name="gauge_needle")


def valve(ctx, c, normal):
    n = Vector(normal)
    c = Vector(c)
    ctx.cyl(c + n * 0.05, 0.035, 0.1, mat="brass", dir=normal, name="valve_stem")
    ctx.torus(c + n * 0.11, 0.06, 0.012, mat="iron", dir=normal, name="valve_wheel")


def pipes(ctx):
    zc = 3.15
    ctx.kit.pipe([(0.1, 0.45, 3.9), (0.45, 0.45, 3.98), (0.45, -0.5, 3.98), (0.45, -0.95, 3.8)], r=0.03)
    ctx.kit.pipe([(0.68, 0.2, zc - 0.25), (0.88, 0.2, zc - 0.5), (0.88, -0.9, zc - 0.5), (0.88, -1.25, zc + 0.3)], r=0.03)
    ctx.cyl((0.45, -0.95, 3.7), 0.05, 0.25, mat="brass", name="whistle")
    ctx.cyl((0.45, -0.95, 3.88), 0.03, 0.1, mat="copper", name="whistle_top")


def struts(ctx):
    # A-frame struts up to the rigging mounts under the envelope (z=4.02, x=+-0.55)
    for yc in (-1.2, 1.2, 3.6):
        for s in (1, -1):
            for dy in (-0.25, 0.25):
                ctx.between((s * 1.3, yc + dy, DECK + 0.02), (s * 0.55, yc + dy * 0.2, 3.98), 0.05, mat="brass", name="strut")
            ctx.tube((s * 1.3, yc, DECK + 0.07), 0.1, 0.06, 0.14, mat="iron", dir=(0, 1, 0), name="strut_collar")
            ctx.cyl((s * 0.55, yc, 3.99), 0.07, 0.06, mat="iron", name="strut_mount")
        ctx.box((0, yc, 3.97), (1.2, 0.1, 0.05), mat="iron", name="strut_beam")
    for s in (1, -1):   # single raked bow struts ahead of the bridge
        ctx.between((s * 1.0, -3.6, DECK + 0.02), (s * 0.55, -3.6, 3.98), 0.045, mat="brass", name="bow_strut")
        ctx.cyl((s * 0.55, -3.6, 3.99), 0.07, 0.06, mat="iron", name="strut_mount")
        # mount plate for the engine arm
        ctx.box((s * 1.56, 0.5, 2.88), (0.08, 0.6, 0.5), mat="brass", name="engine_mount")
        ctx.tube((s * 1.52, 0.5, 2.88), 0.12, 0.07, 0.06, mat="iron", dir=(s, 0, 0), name="engine_collar")
    ctx.box((0, -3.6, 3.97), (1.0, 0.1, 0.05), mat="iron", name="strut_beam")


def lantern(ctx, top, drop=0.3, r=0.07):
    top = Vector(top)
    if drop > 0:
        ctx.between(top, top - Vector((0, 0, drop)), 0.006, mat="iron", name="lantern_chain")
    c = top - Vector((0, 0, drop + r))
    ctx.sphere(c, r, mat="lamp", name="lantern_glass")
    ctx.cyl(c + Vector((0, 0, r * 0.9)), r * 0.7, 0.05, mat="brass", r2=r * 1.0, name="lantern_cap")
    ctx.cyl(c - Vector((0, 0, r * 0.95)), r * 0.55, 0.03, mat="brass", name="lantern_base")


def lanterns(ctx):
    for s in (1, -1):
        ctx.between((s * 0.8, -3.0, 3.85), (s * 1.1, -3.25, 3.85), 0.015, mat="brass", name="lantern_bracket")
        lantern(ctx, (s * 1.1, -3.25, 3.85), 0.22, 0.08)
    ctx.cyl((0, 4.3, DECK + 0.6), 0.02, 0.4, mat="brass", name="stern_lamp_post")
    lantern(ctx, (0, 4.3, DECK + 1.0), 0.0, 0.1)


def wheel(ctx):
    c = Vector((0, 3.85, DECK + 0.8))
    ctx.cyl((0, 3.85, DECK + 0.35), 0.07, 0.7, mat="wood", r2=0.05, name="helm_pedestal")
    ctx.box((0, 3.85, DECK + 0.03), (0.4, 0.4, 0.06), mat="brass", name="helm_base")
    ctx.torus(c, 0.3, 0.025, mat="wood", dir=(0, 1, 0), name="wheel_rim")
    ctx.cyl(c, 0.07, 0.1, mat="brass", dir=(0, 1, 0), name="wheel_hub")
    for k in range(8):
        a = math.radians(45 * k)
        d = Vector((math.cos(a), 0, math.sin(a)))
        ctx.between(c + d * 0.05, c + d * 0.38, 0.012, mat="wood", name="wheel_spoke")
    ctx.cyl((0.55, 3.85, DECK + 0.3), 0.08, 0.6, mat="wood", name="binnacle")
    ctx.sphere((0.55, 3.85, DECK + 0.6), 0.1, hemi=True, mat="brass", name="binnacle_dome")
    ctx.kit.joint((0, 3.85 - 0.12, c.z), axis=(0, 1, 0), r=0.06)


def anchor(ctx):
    x, y = -1.0, -3.7
    ctx.cyl((x, y, DECK + 0.4), 0.05, 0.8, mat="iron", name="davit_post")
    ctx.between((x, y, DECK + 0.8), (x + 0.3, y, DECK + 0.68), 0.04, mat="iron", name="davit_arm")
    ax = x + 0.3
    top = DECK + 0.66
    shank_b = top - 0.5
    ctx.torus((ax, y, top - 0.04), 0.045, 0.012, mat="iron", dir=(0, 1, 0), name="anchor_ring")
    ctx.between((ax, y, top - 0.08), (ax, y, shank_b), 0.022, mat="iron", name="anchor_shank")
    ctx.between((ax - 0.16, y, top - 0.15), (ax + 0.16, y, top - 0.15), 0.018, mat="iron", name="anchor_stock")
    for sg in (1, -1):
        ctx.between((ax, y, shank_b), (ax + sg * 0.2, y, shank_b + 0.13), 0.02, mat="iron", name="anchor_arm")
        ctx.cyl((ax + sg * 0.22, y, shank_b + 0.15), 0.03, 0.03, mat="iron", r2=0.0, dir=(sg, 0, 1), name="anchor_fluke")
    # chain from the davit tip down to a heap on deck
    for k in range(7):
        t = k / 6.0
        p = Vector((x + 0.02 - 0.12 * t, y + 0.1 * t, DECK + 0.78 - 0.7 * t))
        ctx.torus(p, 0.022, 0.006, mat="iron", dir=(0, 1, 0) if k % 2 else (1, 0, 0), name="chain_link")
    ctx.cyl((0.4, -3.65, DECK + 0.16), 0.15, 0.32, mat="brass", r2=0.11, name="capstan")
    ctx.cyl((0.4, -3.65, DECK + 0.36), 0.17, 0.05, mat="iron", name="capstan_head")
    for k in range(4):
        a = math.radians(90 * k + 20)
        ctx.between((0.4, -3.65, DECK + 0.36), (0.4 + 0.3 * math.cos(a), -3.65 + 0.3 * math.sin(a), DECK + 0.36), 0.014, mat="wood", name="capstan_bar")


def crate(ctx, c, size, mat="wood"):
    c = Vector(c)
    sx, sy, sz = size
    ctx.box(c + Vector((0, 0, sz / 2)), size, mat=mat, name="crate")
    for dy in (-0.3, 0.3):
        ctx.box(c + Vector((0, dy * sy, sz / 2)), (sx + 0.02, 0.05, sz + 0.02), mat="leather", name="crate_strap")
    for sxs in (1, -1):
        ctx.kit.fastener(c + Vector((sxs * sx * 0.4, 0, sz + 0.01)), (0, 0, 1), size=0.02)


def barrel(ctx, c, r=0.17, h=0.45):
    c = Vector(c)
    ctx.lathe(c, [(0, 0), (r * 0.9, 0), (r, h * 0.3), (r, h * 0.7), (r * 0.9, h), (0, h)], mat="wood", name="barrel")
    for z in (0.12, 0.33):
        ctx.tube(c + Vector((0, 0, z)), r * 1.0, r * 0.93, 0.03, mat="brass", name="barrel_hoop")


def cargo(ctx):
    crate(ctx, (1.0, 0.2, DECK + 0.02), (0.5, 0.6, 0.45))
    crate(ctx, (1.0, 1.0, DECK + 0.02), (0.5, 0.6, 0.35))
    crate(ctx, (1.0, 1.0, DECK + 0.37), (0.4, 0.45, 0.3))
    crate(ctx, (0.9, 2.5, DECK + 0.02), (0.5, 0.5, 0.5))
    crate(ctx, (-1.0, 3.0, DECK + 0.02), (0.5, 0.55, 0.38))
    for p in ((-1.05, 0.4), (-1.05, 0.9), (-1.05, 1.6)):
        barrel(ctx, (p[0], p[1], DECK + 0.02))
    for k in range(3):
        ctx.torus((-0.95, 2.4, DECK + 0.04 + k * 0.035), 0.2 - k * 0.012, 0.025, mat="canvas2", name="rope_coil")


def build(ctx):
    hull(ctx)
    hull_dress(ctx)
    rail(ctx)
    wheelhouse(ctx)
    boiler(ctx)
    pipes(ctx)
    struts(ctx)
    lanterns(ctx)
    wheel(ctx)
    anchor(ctx)
    cargo(ctx)
