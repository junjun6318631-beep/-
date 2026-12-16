"""Finish pass: relics of old battles (spears, swords, an axe, arrows, a chain round the left
foreleg, a torn banner on a crest blade). Everything is placed by ray casts on the real parts."""
import math
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from shared import *

BODY_ZONES = ["chest", "torso_rear", "neck_lower", "tail_base"]


def _bvh(parts):
    verts, polys = [], []
    for ob in parts:
        me, mw = ob.data, ob.matrix_world
        o = len(verts)
        verts += [tuple(mw @ v.co) for v in me.vertices]
        polys += [tuple(o + i for i in p.vertices) for p in me.polygons]
    return BVHTree.FromPolygons(verts, polys)


def _basis(d, hint=(0, 0, 1)):
    """Orthonormal (x, y, d) with y as close to `hint` as possible."""
    d = Vector(d).normalized()
    y = Vector(hint) - d * Vector(hint).dot(d)
    if y.length < 1e-4:
        y = Vector((1, 0, 0)) - d * d.x
    y.normalize()
    x = y.cross(d).normalized()
    return x, y, d


def build(ctx):
    rng = ctx.rng
    body = _bvh([p for z in BODY_ZONES for p in ctx.zone_parts(z)])
    leg_parts = [p for z in ("fore_arm_L", "forefoot_L") for p in ctx.zone_parts(z)]
    leg = _bvh(leg_parts)
    rocks = _bvh(ctx.zone_parts("rocks"))

    def surf(s, a):
        """(point on real surface, outward normal, tangent towards tail, side tangent)."""
        p, n = body_point(s, a)
        hit = body.ray_cast(p + n * 1.0, -n, 2.5)
        P = Vector(hit[0]) if hit[0] is not None else p
        tg = tangent(s)
        tg = (tg - n * tg.dot(n)).normalized()
        return P, n, tg, n.cross(tg).normalized()

    def axis(s, a, psi, elev):
        P, n, tg, w = surf(s, a)
        t = tg * math.cos(math.radians(psi)) + w * math.sin(math.radians(psi))
        e = math.radians(elev)
        return P, (n * math.sin(e) + t * math.cos(e)).normalized()

    def rod(a, b, r, mat, **k):
        return ctx.between(tuple(a), tuple(b), r, mat=mat, **k)

    def blade(tip, d, length, w, th, mat="metal", hint=(0, 0, 1), tipscale=0.05, prof=None, name="blade"):
        pts = [tip + d * (length * f) for f in (0, 0.5, 0.97, 1.0)]
        sc = prof or [tipscale, 0.85, 1.0, 1.0]
        return ctx.loft([tuple(p) for p in pts], [(-w, 0), (0, th), (w, 0), (0, -th)], scales=sc,
                        mat=mat, up=tuple(hint), name=name)

    # ------------------------------------------------------------------ spears
    def spear(P, d, total, hl, bur, name="spear", stub=False):
        tip = P - d * bur
        x, y, _ = _basis(d, (0.3, 0.2, 1))
        parts = [ctx.loft([tuple(tip + d * hl * f) for f in (0, 0.3, 0.62, 0.9, 1.0)],
                          [(-0.028, 0), (0, 0.007), (0.028, 0), (0, -0.007)],
                          scales=[0.05, 0.75, 1.0, 0.55, 0.3], mat="metal", up=tuple(y), name=name + "_head")]
        parts.append(ctx.cyl(tuple(tip + d * (hl + 0.05)), 0.026, 0.12, mat="metal", r2=0.02, dir=tuple(d),
                             name=name + "_socket"))
        end = tip + d * total
        parts.append(rod(tip + d * (hl + 0.1), end, 0.019 if not stub else 0.02, "secondary", name=name + "_shaft"))
        parts.append(ctx.cyl(tuple(end + d * 0.045), 0.016, 0.12, mat="secondary", r2=0.004, dir=tuple(d),
                             name=name + "_splinter"))
        for off in ((0.24, 0.5) if not stub else (0.22,)):
            bp = tip + d * (hl + off)
            parts.append(ctx.torus(tuple(bp), 0.021, 0.006, mat="dark", verts=8, dir=tuple(d),
                                   name=name + "_binding"))
            parts.append(ctx.box(tuple(bp + Vector((0.02, 0, -0.11))), (0.02, 0.004, 0.22), dir=(0.1, 0, -1),
                                 mat="secondary", bevel=0, taper=(0.5, 1.0), name=name + "_strip"))
        parts.append(ctx.box(tuple(tip + d * (hl * 0.5) + y * 0.0), (0.012, 0.012, 0.05), orient=(x, y, d),
                             mat="dark", bevel=0, name=name + "_rust"))
        return parts

    for (s, a, psi, el, tot, hl, bur, stub) in [
            (5.6, 62, 190, 28, 2.4, 0.34, 0.72, False),
            (3.75, 52, 165, 32, 2.6, 0.30, 0.80, False),
            (7.3, 42, 170, 26, 1.5, 0.30, 0.16, True),
            (2.1, 150, 195, 22, 2.3, 0.32, 0.70, False)]:
        P, d = axis(s, a, psi, el)
        spear(P, d, tot, hl, bur, stub=stub)

    # ------------------------------------------------------------------ swords
    def sword(P, d, blade_len, bur, snapped, name="sword"):
        tip = P - d * bur
        x, y, _ = _basis(d, (0, 0, 1))
        top = tip + d * blade_len
        parts = [ctx.loft([tuple(tip + d * blade_len * f) for f in (0, 0.4, 0.8, 1.0)],
                          [(-0.026, 0), (0, 0.006), (0.026, 0), (0, -0.006)],
                          scales=[0.06, 0.95, 1.0, 1.0], mat="metal", up=tuple(y), name=name + "_blade")]
        if snapped:      # jagged break
            parts.append(ctx.box(tuple(top - d * 0.02), (0.03, 0.012, 0.07), orient=(x, y, d), mat="metal",
                                 taper=(0.1, 0.4), bevel=0, name=name + "_break"))
            parts.append(ctx.box(tuple(tip + d * blade_len * 0.55 + x * 0.02), (0.012, 0.012, 0.05),
                                 orient=(x, y, d), mat="dark", bevel=0, name=name + "_nick"))
        else:
            parts.append(ctx.box(tuple(top + d * 0.012), (0.2, 0.026, 0.026), orient=(x, y, d), mat="metal",
                                 name=name + "_guard"))
            parts.append(rod(top + d * 0.025, top + d * 0.15, 0.016, "secondary", name=name + "_grip"))
            parts.append(ctx.sphere(tuple(top + d * 0.17), 0.028, mat="metal", name=name + "_pommel"))
            parts.append(ctx.box(tuple(tip + d * blade_len * 0.75 - x * 0.02), (0.014, 0.012, 0.06),
                                 orient=(x, y, d), mat="dark", bevel=0, name=name + "_nick"))
        return parts

    P, d = axis(4.9, 14, 175, 28)
    sword(P, d, 0.85, 0.38, False)
    P, d = axis(6.05, 72, 170, 30)
    sword(P, d, 0.80, 0.30, True, name="sword2")

    P, d = axis(4.6, 22, 175, 30)
    x, y, _ = _basis(d, (0, 0, 1))
    tip = P - d * 0.1
    ctx.loft([tuple(tip + d * 0.32 * f) for f in (0, 0.5, 0.9, 1.0)], [(-0.02, 0), (0, 0.005), (0.02, 0), (0, -0.005)],
             scales=[0.06, 0.95, 1.0, 1.0], mat="metal", up=tuple(y), name="dagger_blade")
    ctx.box(tuple(tip + d * 0.33), (0.1, 0.02, 0.02), orient=(x, y, d), mat="metal", name="dagger_guard")
    rod(tip + d * 0.34, tip + d * 0.44, 0.013, "secondary", name="dagger_grip")
    ctx.sphere(tuple(tip + d * 0.455), 0.02, mat="metal", name="dagger_pommel")

    # ------------------------------------------------------------------ axe
    P, d = axis(3.3, 40, 180, 34)
    tip = P - d * 0.25
    top = tip + d * 0.95
    x, y, _ = _basis(d, (0, 0, 1))
    rod(tip, top, 0.021, "secondary", name="axe_haft")
    ctx.cyl(tuple(top), 0.016, 0.1, mat="secondary", r2=0.003, dir=tuple(d), name="axe_splinter")
    hc = tip + d * 0.62
    ctx.prism(tuple(hc), [(-0.05, -0.05), (-0.05, 0.05), (0.04, 0.075), (0.17, 0.16), (0.2, 0.0), (0.17, -0.16),
                          (0.04, -0.075)], 0.03, mat="metal", orient=(x, d, -y), name="axe_head")
    ctx.torus(tuple(tip + d * 0.5), 0.022, 0.006, mat="dark", verts=8, dir=tuple(d), name="axe_binding")

    # ------------------------------------------------------------------ arrows
    arrows = [(1.6, 40), (1.9, 55), (2.2, 35), (2.5, 60), (2.05, 150), (2.4, 162), (3.0, 25), (3.25, 47),
              (3.55, 12), (3.7, 40), (4.0, 28), (4.3, 52), (4.5, 8), (3.4, 150), (3.95, 160), (4.25, 140)]
    arrows += [(7.0, 48), (7.45, 30), (6.5, 62)]
    snapped = {2, 6, 9, 13}
    for i, (s, a) in enumerate(arrows):
        psi = 180 + rng.uniform(-45, 45)
        P, d = axis(s, a, psi, rng.uniform(30, 48))
        tip = P - d * 0.2
        x, y, _ = _basis(d, (0, 0, 1))
        if i in snapped:
            L = 0.3 + rng.random() * 0.1
            rod(tip, tip + d * L, 0.0095, "secondary", name="arrow_shaft")
            ctx.cyl(tuple(tip + d * (L + 0.03)), 0.0085, 0.07, mat="secondary", r2=0.002, dir=tuple(d),
                    bevel=0, name="arrow_splinter")
            continue
        L = 0.78 + rng.uniform(-0.05, 0.05)
        end = tip + d * L
        rod(tip, end, 0.0095, "secondary", name="arrow_shaft")
        fm = "bone" if i % 3 else "dark"
        ctx.cyl(tuple(end + d * 0.008), 0.0125, 0.02, mat="dark", dir=tuple(d), bevel=0, name="arrow_nock")
        ctx.torus(tuple(end - d * 0.2), 0.012, 0.004, mat="dark", verts=6, minor=4, dir=tuple(d), name="arrow_bind")
        ang0 = rng.uniform(0, 120)
        for k in range(3):
            ang = ang0 + k * 120
            q = d.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), math.radians(ang))
            rad = q @ Vector((1, 0, 0))
            per = q @ Vector((0, 1, 0))
            ctx.box(tuple(end - d * 0.09 + rad * 0.014), (0.03, 0.003, 0.11), orient=(rad, per, d), mat=fm,
                    taper=(0.8, 0.4), bevel=0, name="arrow_fletch")

    # ------------------------------------------------------------------ chain on the left foreleg
    a_ax = (FORE_L["wrist"] - FORE_L["elbow"]).normalized()
    e1 = (Vector((1, 0, 0)) - a_ax * a_ax.x).normalized()
    e2 = a_ax.cross(e1).normalized()
    length = (FORE_L["wrist"] - FORE_L["elbow"]).length
    c0 = FORE_L["elbow"] + a_ax * length * 0.5
    th_end = -0.35 * math.pi
    th0 = th_end - 2 * math.pi - 0.15
    adv = 0.16
    poly, nrm = [], []
    steps = 90
    Rs = []
    for k in range(steps + 1):
        th = th0 + (th_end - th0) * k / steps
        ax_pt = c0 + a_ax * (adv * (k / steps - 0.5))
        rd = e1 * math.cos(th) + e2 * math.sin(th)
        hit = leg.ray_cast(ax_pt + rd * 0.9, -rd, 2.0)
        R = (hit[0] - ax_pt).dot(rd) if hit[0] is not None else 0.25
        Rs.append(R)
        poly.append(ax_pt + rd * (R + 0.02))
        nrm.append(rd)
    # trail onto the rock
    E, Nend = poly[-1], nrm[-1]
    gx, gy = E.x + 0.5, E.y - 0.05
    rh = rocks.ray_cast(Vector((gx, gy, 6.0)), Vector((0, 0, -1)), 10.0)
    gz = rh[0].z if rh[0] is not None else 0.75
    G = Vector((gx, gy, gz + 0.02))
    for k in range(1, 31):
        u = k / 30.0
        pos = E.lerp(G, u ** 0.8)
        pos.z = E.z + (G.z - E.z) * (u ** 0.5) - 0.06 * math.sin(math.pi * u)
        pos.x += 0.35 * u * u
        pos.y -= 0.35 * u * u
        h = rocks.ray_cast(Vector((pos.x, pos.y, 6.0)), Vector((0, 0, -1)), 10.0)
        if h[0] is not None:
            pos.z = max(pos.z, h[0].z + 0.03)
        poly.append(pos)
        nrm.append(Vector((0, 0, 1)))
    # resample at equal spacing and place alternating links
    pitch, cum, links = 0.078, [0.0], []
    for p, q in zip(poly, poly[1:]):
        cum.append(cum[-1] + (q - p).length)
    pos_s, j = 0.0, 0
    while pos_s < cum[-1] and len(links) < 40:
        while j < len(poly) - 2 and cum[j + 1] < pos_s:
            j += 1
        f = (pos_s - cum[j]) / max(cum[j + 1] - cum[j], 1e-6)
        p = poly[j].lerp(poly[j + 1], f)
        Tn = (poly[j + 1] - poly[j]).normalized()
        N = (nrm[j] - Tn * nrm[j].dot(Tn)).normalized()
        B = Tn.cross(N).normalized()
        links.append((p, N if len(links) % 2 == 0 else B))
        pos_s += pitch
    for i, (p, nn) in enumerate(links):
        ctx.torus(tuple(p), 0.05, 0.0105, mat="metal", verts=10, minor=5, dir=tuple(nn), name="chain_link")
    # manacle round the leg where the chain is fixed
    Rm = sum(Rs) / len(Rs)
    ctx.torus(tuple(c0 - a_ax * 0.17), Rm + 0.015, 0.03, mat="dark", verts=18, minor=6, dir=tuple(a_ax),
              name="manacle")
    ctx.torus(tuple(poly[0]), 0.04, 0.012, mat="dark", verts=10, minor=5, dir=tuple(nrm[0]), name="chain_eye")

    hp = poly[0]
    for k in range(7):
        ctx.torus((hp.x + 0.01 * k, hp.y, hp.z - 0.07 * (k + 1)), 0.05, 0.0105, mat="metal", verts=10, minor=5,
                  dir=(1, 0, 0) if k % 2 == 0 else (0, 1, 0), name="chain_link")

    # ------------------------------------------------------------------ banner rag on a crest blade
    sc = 3.9
    ns, nt = 16, 12
    pts, keep = [], []
    h = crest_height(sc)
    for i in range(ns + 1):
        fi = i / ns
        s_i = sc + (fi - 0.5) * 0.85
        row = []
        for j in range(nt + 1):
            fj = j / nt
            a = 90 - fj * 78 + 5 * math.sin(fi * 5 + fj * 3)
            out = 0.07 + 0.05 * math.sin(fj * 6 + fi * 4) + max(0.0, 1 - fj / 0.22) * h * 0.85 * (1 - abs(fi - 0.5) * 0.9)
            p, n = body_point(s_i + 0.18 * fj * fj, a, out)
            row.append(tuple(p))
        pts.append(row)
    for i in range(ns):
        r = []
        edge = nt - 2 + int(rng.random() * 3) - int(2.2 * abs(i - ns * 0.5) / ns * 3)
        for j in range(nt):
            ok = j < edge
            if (i, j) in ((5, 5), (6, 5), (6, 6), (11, 4), (10, 8), (11, 8)):
                ok = False
            r.append(ok)
        keep.append(r)
    ctx.sheet(pts, thickness=0.01, mat="accent", keep=keep, name="banner")
    for k in range(3):
        pt = Vector(pts[2 + k * 5][0])
        ctx.torus(tuple(pt), 0.02, 0.005, mat="secondary", verts=6, minor=4, dir=tuple(tangent(sc)), name="banner_tie")
    pb, nb = body_point(sc, 90, h * 0.9)
    ctx.torus(tuple(pb), 0.045, 0.01, mat="secondary", verts=8, dir=tuple(tangent(sc)), name="banner_knot")
