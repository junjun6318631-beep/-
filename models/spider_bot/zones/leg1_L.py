"""Zone: leg1_L - left front spider leg."""
import math
from hmlib import detail as D


def _sub(a, b): return tuple(x - y for x, y in zip(a, b))
def _add(a, b): return tuple(x + y for x, y in zip(a, b))
def _mul(a, k): return tuple(x * k for x in a)
def _len(a): return math.sqrt(sum(x * x for x in a))
def _norm(a):
    l = _len(a); return tuple(x / l for x in a)
def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def _lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))


def build(ctx):
    H = ctx.anchor("hip1_L"); K = ctx.anchor("knee1_L"); F = ctx.anchor("foot1_L")
    rng = ctx.rng

    def basis(a, b):
        d = _norm(_sub(b, a))
        s = _norm(_cross(d, (0, 0, 1)))
        u = _cross(s, d)   # roughly "up/outward" normal
        return d, s, u

    # ---------- hip: ball + collar ----------
    ctx.sphere(H, 0.07, mat="metal")
    fd, fs, fu = basis(H, K)
    ctx.tube(_add(H, _mul(fd, 0.07)), 0.06, 0.04, 0.05, mat="dark", dir=fd)
    D.bolt_ring(ctx, _add(H, _mul(fd, 0.095)), fd, 0.055, 6)
    ctx.cyl(_add(H, _mul(fd, 0.12)), 0.045, 0.04, mat="secondary", dir=fd)

    # ---------- femur ----------
    ctx.between(_add(H, _mul(fd, 0.1)), _add(K, _mul(fd, -0.08)), 0.026, mat="dark")
    for sgn in (1, -1):
        off = _mul(fs, 0.032 * sgn)
        ctx.between(_add(_add(H, _mul(fd, 0.14)), off), _add(_add(K, _mul(fd, -0.1)), off), 0.011, mat="secondary")
    # bone ribs between rods
    Lf = _len(_sub(K, H))
    for i in range(7):
        t = 0.2 + 0.075 * i * 1.6 * 0.8
        t = 0.18 + i * 0.105
        p = _lerp(H, K, t)
        ctx.between(_add(p, _mul(fs, 0.032)), _add(p, _mul(fs, -0.032)), 0.007, mat="secondary")
    # armour plates: 5 overlapping segments, tapered, on top, with side fins
    n = 5
    for i in range(n):
        t0 = 0.14 + i * 0.165; t1 = t0 + 0.15
        c = _lerp(H, K, (t0 + t1) / 2)
        c = _add(c, _mul(fu, 0.03))
        ln = Lf * (t1 - t0)
        w = 0.085 - 0.006 * i
        ctx.box(c, (w, 0.03, ln), mat="primary", dir=fd, orient=None) if False else None
        fr = ctx.frame(c, dir=fu, w=w, h=ln)
        plate = ctx.prism(c, [(-w/2*0.7, -ln/2), (w/2*0.7, -ln/2), (w/2, -ln/2+0.03), (w/2, ln/2-0.03),
                              (w/2*0.6, ln/2), (-w/2*0.6, ln/2), (-w/2, ln/2-0.03), (-w/2, -ln/2+0.03)],
                          0.026, mat="primary", dir=fu, spin=0)
        # inner raised ridge plate
        ctx.box(_add(c, _mul(fu, 0.03)), (w*0.35, ln*0.7, 0.014), mat="dark", dir=fu)
        # side blade fins
        for sgn in (1, -1):
            ctx.wedge(_add(_add(c, _mul(fs, 0.04 * sgn)), _mul(fu, -0.015)), (0.012, ln * 0.85, 0.045),
                      mat="primary", dir=_mul(fs, sgn), spin=0)
        if i % 2 == 0:
            ctx.cyl(_add(c, _mul(fu, 0.047)), 0.007, 0.01, mat="metal", dir=fu)
    # rust accent patches
    for t in (0.33, 0.62):
        ctx.box(_add(_lerp(H, K, t), _mul(fu, 0.047)), (0.04, 0.05, 0.006), mat="accent", dir=fu)
    # piston on the underside (femur), anchored near hip and mid-femur
    pa = _add(_lerp(H, K, 0.12), _add(_mul(fu, -0.07), _mul(fs, 0.0)))
    pb = _add(_lerp(H, K, 0.62), _mul(fu, -0.045))
    D.piston(ctx, pa, pb, 0.016)
    # tendon cables along sides
    for sgn in (1, -1):
        pts = [_add(_lerp(H, K, t), _add(_mul(fs, 0.05 * sgn), _mul(fu, -0.01 + 0.012 * math.sin(t * 9))))
               for t in (0.1, 0.35, 0.6, 0.9)]
        D.cable_bundle(ctx, pts, n=2, r=0.006)

    # ---------- knee ----------
    ctx.sphere(K, 0.07, mat="dark")
    kd, ks, ku = basis(K, F)
    hax = fs
    ctx.cyl(K, 0.062, 0.12, mat="metal", dir=hax)
    for sgn in (1, -1):
        ctx.cyl(_add(K, _mul(hax, 0.07 * sgn)), 0.05, 0.02, mat="primary", dir=hax)
        ctx.cyl(_add(K, _mul(hax, 0.084 * sgn)), 0.024, 0.012, mat="secondary", dir=hax)
        D.bolt_ring(ctx, _add(K, _mul(hax, 0.082 * sgn)), hax, 0.04, 5)
    # spike up/out
    sp = _norm(_add(_add((0, 0, 1), _mul(hax, 0.5)), _mul(fd, -0.15)))
    ctx.cyl(_add(K, _mul(sp, 0.1)), 0.035, 0.16, r2=0.002, mat="primary", dir=sp, verts=6)
    ctx.cyl(_add(K, _mul(sp, 0.025)), 0.045, 0.03, mat="dark", dir=sp)
    for sgn in (1, -1):
        sd = _norm(_add(_mul(sp, 0.7), _mul(fd, 0.4 * sgn)))
        ctx.cyl(_add(K, _mul(sd, 0.07)), 0.014, 0.1, r2=0.002, mat="secondary", dir=sd, verts=5)
    # red light
    ctx.sphere(_add(K, _add(_mul(fd, 0.0), _mul(ku, 0.0) if False else (0.0, 0.0, 0.0))), 0.001, mat="dark") if False else None
    D.light(ctx, ctx.frame(_add(K, _mul(hax, 0.093)), dir=hax, w=0.03, h=0.02), 0, 0, 0.018, 0.012)
    ctx.sphere(_add(K, _mul(fd, 0.062)), 0.014, mat="glow")
    # femur-end clevis and shin start
    ctx.cyl(_add(K, _mul(fd, -0.075)), 0.04, 0.05, mat="secondary", dir=fd)
    ctx.cyl(_add(K, _mul(kd, 0.075)), 0.035, 0.05, mat="secondary", dir=kd)

    # ---------- shin ----------
    S0 = _add(K, _mul(kd, 0.09)); S1 = _add(F, (0, 0, 0.12))
    Ls = _len(_sub(S1, S0))
    ctx.between(S0, S1, 0.015, mat="dark")
    for sgn in (1, -1):
        off = _mul(ks, 0.022 * sgn)
        ctx.between(_add(S0, off), _add(S1, off), 0.007, mat="secondary")
    # segmented armour sleeves tapering
    segs = 6
    for i in range(segs):
        t0 = 0.04 + i * 0.145; t1 = t0 + 0.115
        c = _lerp(S0, S1, (t0 + t1) / 2)
        ln = Ls * (t1 - t0)
        r = 0.03 - 0.0035 * i
        ctx.cyl(c, r, ln, r2=r * 0.78, mat="primary", dir=kd, verts=6)
        ctx.tube(_lerp(S0, S1, t1 + 0.012), r * 0.85, r * 0.55, 0.014, mat="metal", dir=kd)
        if i < 4:
            ctx.box(_add(c, _mul(ku, r + 0.004)), (0.018, 0.01, ln * 0.7), mat="dark", dir=kd)
    # top blade ridge along shin
    for sgn in (1, -1):
        pass
    for i in range(3):
        t0 = 0.1 + i * 0.28
        c = _add(_lerp(S0, S1, t0 + 0.1), _mul(ku, 0.035))
        ctx.wedge(c, (0.01, Ls * 0.2, 0.03), mat="primary", dir=_mul(ks, 1), spin=0)
    # small piston on shin
    D.piston(ctx, _add(_lerp(S0, S1, 0.08), _mul(ks, 0.045)), _add(_lerp(S0, S1, 0.5), _mul(ks, 0.036)), 0.01)
    # cables
    pts = [_add(_lerp(S0, S1, t), _mul(ks, -0.04 + 0.01 * t)) for t in (0.05, 0.3, 0.55, 0.8)]
    D.cable_bundle(ctx, pts, n=2, r=0.005)
    # rivets
    for t in (0.2, 0.4, 0.6, 0.78):
        ctx.sphere(_add(_lerp(S0, S1, t), _mul(ku, 0.027 - 0.003 * t * 5)), 0.005, mat="metal", verts=6)

    # ---------- foot ----------
    ctx.cyl(_add(F, (0, 0, 0.1)), 0.026, 0.05, mat="dark", dir=(0, 0, 1))
    D.bolt_ring(ctx, _add(F, (0, 0, 0.125)), (0, 0, 1), 0.024, 5)
    fdir = _norm((0.2, -0.65, 0))
    ctx.cyl(_add(F, (0, 0, 0.055)), 0.022, 0.1, r2=0.003, mat="primary", dir=(0, 0, -1) if False else (0, 0, 1) if False else _norm((0, 0, -1)))
    ctx.lathe(F, [(0, 0.0), (0.006, 0.02), (0.014, 0.07), (0.022, 0.1), (0, 0.1)], mat="metal", dir=(0, 0, 1))
    for k in range(3):
        a = math.radians(-70 + 70 * k + rng.uniform(-8, 8))
        dx, dy = math.cos(a + 1.2), math.sin(a - 1.9)
        tdir = _norm((math.sin(math.radians(30 + k * 120)) * 0.6, math.cos(math.radians(30 + k * 120)) * 0.6, -0.5))
        base = _add(F, (0, 0, 0.085))
        ctx.cyl(_add(base, _mul(tdir, -0.0)), 0.009, 0.055, r2=0.002, mat="secondary", dir=_norm(_add(_mul(tdir, 1.0), (0, 0, 0.0))))
    # side claw blades
    for sgn in (1, -1):
        ctx.wedge(_add(F, (0.028 * sgn * 0.7, 0.0, 0.07)), (0.01, 0.08, 0.06), mat="primary", dir=(sgn, 0, 0))
    ctx.sphere(_add(F, (0, 0, 0.0)), 0.006, mat="metal", verts=6)
