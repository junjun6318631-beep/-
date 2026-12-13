"""Detail helpers: the cheap way to multiply part count with believable
hard-surface detail. Every helper takes the ZoneContext first, places parts on
a Frame (from ctx.face / ctx.frame / ctx.bounds_face) and returns the list of
parts it created. Sizes default to fractions of the frame so they scale.

    from hmlib import detail as D
    f = ctx.face(chest, "-Y")
    D.panelize(ctx, f, cols=3, rows=2)          # 6 raised plates with panel gaps
    D.bolts(ctx, f, 4, 3)                       # 12 hex bolt heads
    D.vent(ctx, f.sub(-0.4, -0.4, 0, -0.1), slats=5)
"""
import math

from mathutils import Vector

from .ctx import Frame, frame_from_dir


def _thick(f, frac=0.04, lo=0.004, hi=0.03):
    return max(lo, min(hi, min(f.w, f.h) * frac))


# -------------------------------------------------------------- fasteners
def bolts(ctx, f, nx, ny, margin=0.08, r=None, mat="metal", hex=True):
    """Grid of bolt heads on frame f (nx * ny parts)."""
    r = r or max(0.004, min(f.w, f.h) * 0.03)
    out = []
    for i in range(nx):
        for j in range(ny):
            fu = 0 if nx == 1 else -0.5 + margin + (1 - 2 * margin) * i / (nx - 1)
            fv = 0 if ny == 1 else -0.5 + margin + (1 - 2 * margin) * j / (ny - 1)
            out.append(ctx.cyl(f.at(fu, fv, r * 0.35), r, r * 0.7, mat=mat, verts=6 if hex else 12,
                               orient=f, bevel=0, name="bolt"))
    return out


def bolt_border(ctx, f, n_u, n_v, margin=0.06, r=None, mat="metal"):
    """Bolts around the edge of the frame only (2*(n_u+n_v)-4 parts)."""
    r = r or max(0.004, min(f.w, f.h) * 0.025)
    out = []
    for i in range(n_u):
        for j in range(n_v):
            if 0 < i < n_u - 1 and 0 < j < n_v - 1:
                continue
            fu = -0.5 + margin + (1 - 2 * margin) * i / max(1, n_u - 1)
            fv = -0.5 + margin + (1 - 2 * margin) * j / max(1, n_v - 1)
            out.append(ctx.cyl(f.at(fu, fv, r * 0.35), r, r * 0.7, mat=mat, verts=6, orient=f, bevel=0, name="bolt"))
    return out


def bolt_ring(ctx, center, normal, radius, n, r=None, mat="metal"):
    fr = frame_from_dir(normal, center)
    r = r or max(0.004, radius * 0.08)
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        p = fr.center + (fr.u * math.cos(a) + fr.v * math.sin(a)) * radius + fr.n * r * 0.35
        out.append(ctx.cyl(tuple(p), r, r * 0.7, mat=mat, verts=6, dir=tuple(fr.n), bevel=0, name="bolt"))
    return out


def rivet_line(ctx, a, b, n, r=0.006, normal=(0, -1, 0), mat="metal"):
    a, b = Vector(a), Vector(b)
    out = []
    for k in range(n):
        p = a.lerp(b, k / max(1, n - 1))
        out.append(ctx.sphere(tuple(p), r, mat=mat, verts=8, hemi=True, dir=normal, name="rivet"))
    return out


# -------------------------------------------------------------- surfaces
def panelize(ctx, f, cols=2, rows=2, gap=None, height=None, mat="primary", skip=(), inset=0.0, taper=0.92):
    """Split the frame into cols x rows raised plates separated by gaps (panel lines).
    skip = {(col,row), ...} to leave holes for other details. Returns the plates."""
    gap = gap if gap is not None else max(0.004, min(f.w, f.h) * 0.025)
    height = height if height is not None else _thick(f, 0.05)
    out = []
    w = (f.w * (1 - 2 * inset) - gap * (cols + 1)) / cols
    h = (f.h * (1 - 2 * inset) - gap * (rows + 1)) / rows
    if w <= 0 or h <= 0:
        return out
    for i in range(cols):
        for j in range(rows):
            if (i, j) in skip:
                continue
            du = -f.w * (0.5 - inset) + gap + w / 2 + i * (w + gap)
            dv = -f.h * (0.5 - inset) + gap + h / 2 + j * (h + gap)
            out.append(ctx.box(f.at_abs(du, dv, height / 2), (w, h, height), mat=mat, orient=f,
                               taper=(taper, taper), name="panel"))
    return out


def plate(ctx, f, fu0, fv0, fu1, fv1, height=None, mat="primary", taper=0.9):
    """One raised plate covering a sub-rectangle of the frame."""
    s = f.sub(fu0, fv0, fu1, fv1)
    height = height if height is not None else _thick(s, 0.06)
    return ctx.box(s.at(0, 0, height / 2), (s.w, s.h, height), mat=mat, orient=f, taper=(taper, taper), name="plate")


def trim(ctx, f, width=None, height=None, mat="dark"):
    """Raised frame along the 4 edges of f (4 parts)."""
    width = width or max(0.006, min(f.w, f.h) * 0.06)
    height = height or _thick(f, 0.05)
    out = []
    for sgn in (-1, 1):
        out.append(ctx.box(f.at_abs(0, sgn * (f.h - width) / 2, height / 2), (f.w, width, height), mat=mat, orient=f, name="trim"))
        out.append(ctx.box(f.at_abs(sgn * (f.w - width) / 2, 0, height / 2), (width, f.h - 2 * width, height), mat=mat, orient=f, name="trim"))
    return out


def vent(ctx, f, slats=5, depth=None, mat="dark", slat_mat="metal", angle=30):
    """Recessed-looking vent: dark back plate + frame + angled slats (slats + 5 parts)."""
    depth = depth or _thick(f, 0.08)
    out = [ctx.box(f.at(0, 0, depth * 0.15), (f.w, f.h, depth * 0.3), mat=mat, orient=f, name="vent_back")]
    out += trim(ctx, f, height=depth, mat=slat_mat)
    inner_h = f.h * 0.86
    sh = inner_h / slats
    for k in range(slats):
        dv = -inner_h / 2 + sh * (k + 0.5)
        out.append(ctx.box(f.at_abs(0, dv, depth * 0.55), (f.w * 0.86, sh * 0.85, depth * 0.12),
                           mat=slat_mat, orient=Frame(f.center, f.u, _rot(f.v, f.u, angle), _rot(f.n, f.u, angle)), name="slat"))
    return out


def _rot(vec, axis, deg):
    from mathutils import Quaternion
    return Quaternion(axis, math.radians(deg)) @ vec


def greebles(ctx, f, n=12, seed=0, mats=("dark", "metal"), min_frac=0.06, max_frac=0.2, height=None, cyl_ratio=0.3):
    """n small random boxes/cylinders scattered on a jittered grid over f (no overlaps)."""
    import random
    rng = random.Random(f"{ctx.id}:{seed}")
    cols = max(1, round(math.sqrt(n * f.w / max(f.h, 1e-6))))
    rows = max(1, math.ceil(n / cols))
    cells = [(i, j) for i in range(cols) for j in range(rows)]
    rng.shuffle(cells)
    height = height or _thick(f, 0.06)
    out = []
    cw, ch = f.w / cols, f.h / rows
    for i, j in cells[:n]:
        sw = cw * rng.uniform(0.45, 0.85)
        sh = ch * rng.uniform(0.45, 0.85)
        sw = max(min(sw, f.w * max_frac * 2), f.w * min_frac)
        sh = max(min(sh, f.h * max_frac * 2), f.h * min_frac)
        hh = height * rng.uniform(0.5, 1.6)
        du = -f.w / 2 + cw * (i + 0.5) + rng.uniform(-0.1, 0.1) * cw
        dv = -f.h / 2 + ch * (j + 0.5) + rng.uniform(-0.1, 0.1) * ch
        m = rng.choice(mats)
        if rng.random() < cyl_ratio:
            r = min(sw, sh) / 2
            out.append(ctx.cyl(f.at_abs(du, dv, hh / 2), r, hh, mat=m, orient=f, name="greeble"))
        else:
            out.append(ctx.box(f.at_abs(du, dv, hh / 2), (sw, sh, hh), mat=m, orient=f, name="greeble"))
    return out


def light(ctx, f, fu=0.0, fv=0.0, w=None, h=None, mat="glow", housing="dark"):
    """Rectangular light: housing + emissive lens (2 parts)."""
    w = w or f.w * 0.3
    h = h or f.h * 0.1
    t = _thick(f, 0.04)
    return [ctx.box(f.at(fu, fv, t / 2), (w * 1.15, h * 1.4, t), mat=housing, orient=f, name="light_housing"),
            ctx.box(f.at(fu, fv, t + t * 0.15), (w, h, t * 0.3), mat=mat, orient=f, bevel=0, name="light")]


def lens(ctx, center, normal, r, mat="glass", ring="metal"):
    """Round lens / eye / camera: housing tube + glass dome + ring (3 parts)."""
    fr = frame_from_dir(normal, center)
    d = r * 0.5
    return [ctx.tube(fr.at_abs(0, 0, d / 2), r * 1.25, r * 0.95, d, mat=ring, dir=normal, name="lens_housing"),
            ctx.sphere(fr.at_abs(0, 0, d * 0.2), r, mat=mat, hemi=True, dir=normal, name="lens"),
            ctx.torus(fr.at_abs(0, 0, d), r * 1.1, r * 0.12, mat=ring, dir=normal, name="lens_ring")]


# -------------------------------------------------------------- mechanical
def pipe(ctx, points, r, mat="metal", joints=True, joint_mat=None):
    """Polyline pipe: a cylinder per segment + a sphere at each bend."""
    out = []
    pts = [Vector(p) for p in points]
    for a, b in zip(pts, pts[1:]):
        out.append(ctx.between(tuple(a), tuple(b), r, mat=mat, name="pipe"))
    if joints:
        for p in pts[1:-1]:
            out.append(ctx.sphere(tuple(p), r * 1.15, mat=joint_mat or mat, name="pipe_joint"))
        for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            d = (p - q).normalized()
            out.append(ctx.cyl(tuple(p - d * r * 0.3), r * 1.35, r * 0.6, mat=joint_mat or "dark", dir=tuple(d), name="pipe_flange"))
    return out


def cable_bundle(ctx, points, n=3, r=0.008, spacing=None, mat="rubber"):
    """n parallel thin pipes following the same path (offset sideways)."""
    spacing = spacing or r * 2.4
    pts = [Vector(p) for p in points]
    d = (pts[-1] - pts[0]).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = d.cross(Vector((1, 0, 0)))
    side.normalize()
    out = []
    for k in range(n):
        off = side * (k - (n - 1) / 2) * spacing
        out += pipe(ctx, [tuple(p + off) for p in pts], r, mat=mat, joints=False)
    return out


def piston(ctx, a, b, r, mat="metal", rod_mat="secondary", eyes=True):
    """Hydraulic piston from a to b: housing, rod, collar, optional eye mounts (3-5 parts)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    dn = d.normalized()
    mid = a + dn * L * 0.55
    out = [ctx.between(tuple(a), tuple(mid), r, mat=mat, name="piston_body"),
           ctx.between(tuple(mid - dn * r * 0.2), tuple(b), r * 0.45, mat=rod_mat, name="piston_rod"),
           ctx.cyl(tuple(mid), r * 1.15, r * 0.5, mat="dark", dir=tuple(dn), name="piston_collar")]
    if eyes:
        side = dn.cross(Vector((0, 0, 1)))
        if side.length < 1e-3:
            side = dn.cross(Vector((1, 0, 0)))
        for p in (a, b):
            out.append(ctx.tube(tuple(p), r * 1.1, r * 0.45, r * 1.2, mat="dark", dir=tuple(side), name="piston_eye"))
    return out


def hinge(ctx, center, axis, r, length, knuckles=3, mat="metal", pin_mat="dark"):
    """Barrel hinge along `axis`: alternating knuckles + pin (knuckles + 1 parts)."""
    c, ax = Vector(center), Vector(axis).normalized()
    seg = length / knuckles
    out = [ctx.cyl(tuple(c), r * 0.45, length * 1.08, mat=pin_mat, dir=tuple(ax), name="hinge_pin")]
    for k in range(knuckles):
        p = c + ax * (-length / 2 + seg * (k + 0.5))
        out.append(ctx.cyl(tuple(p), r, seg * 0.9, mat=mat, dir=tuple(ax), name="hinge_knuckle"))
    return out


def radial_array(ctx, n, center, axis, radius, make, phase=0.0):
    """Call make(pos, frame, k) n times around `axis`. frame.n points radially outward,
    frame.v along the axis. Use it for drill flutes, turbine blades, wheel lugs, teeth."""
    base = frame_from_dir(axis, center)
    out = []
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        radial = base.u * math.cos(a) + base.v * math.sin(a)
        pos = base.center + radial * radius
        fr = Frame(pos, radial.cross(base.n) * -1, base.n, radial)
        res = make(tuple(pos), fr, k)
        if res is None:
            continue
        out += res if isinstance(res, list) else [res]
    return out


def helix(ctx, n, center, axis, r0, r1, length, turns, make):
    """Call make(pos, frame, k) at n points along a helix from r0 to r1 radius over `length`
    (drill spiral, spring, screw thread). frame.n = radial out, frame.v = tangent."""
    base = frame_from_dir(axis, center)
    out = []
    for k in range(n):
        t = k / max(1, n - 1)
        a = 2 * math.pi * turns * t
        rr = r0 + (r1 - r0) * t
        radial = base.u * math.cos(a) + base.v * math.sin(a)
        pos = base.center + base.n * (length * t) + radial * rr
        tangent = (radial.cross(base.n) * -1).normalized()
        fr = Frame(pos, tangent.cross(radial), tangent, radial)
        res = make(tuple(pos), fr, k)
        if res is None:
            continue
        out += res if isinstance(res, list) else [res]
    return out


def ribs(ctx, a, b, n, size, mat="dark", dir=None):
    """n evenly spaced boxes from a to b (ribbing, rungs, treads, fins)."""
    a, b = Vector(a), Vector(b)
    out = []
    for k in range(n):
        p = a.lerp(b, (k + 0.5) / n) if n > 1 else (a + b) / 2
        out.append(ctx.box(tuple(p), size, mat=mat, dir=dir, name="rib"))
    return out


def treads(ctx, center, axis, radius, width, n=24, mat="rubber", size=None):
    """Tyre/track tread blocks around a wheel (n parts)."""
    size = size or (width, 2 * math.pi * radius / n * 0.6, radius * 0.08)
    return radial_array(ctx, n, center, axis, radius,
                        lambda p, fr, k: ctx.box(p, (size[1], size[0], size[2]), mat=mat, orient=fr, name="tread"))
