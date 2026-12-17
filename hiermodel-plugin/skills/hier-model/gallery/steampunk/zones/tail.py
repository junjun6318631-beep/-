"""Zone: tail - four canvas fins in brass frames with rudder hinges, control wires, stern lamp."""
from mathutils import Vector
from hmlib import detail as D

def V(*a):
    return Vector(a[0] if len(a) == 1 else a)


def lerp(a, b, t):
    return a + (b - a) * t


def quad(ctx, pts, n, mat, thick=0.07, name="canvas"):
    """A flat canvas panel on a planar polygon, lying in the plane with normal n."""
    c0 = sum(pts, V(0, 0, 0)) / len(pts)
    f = ctx.frame(tuple(c0), dir=tuple(n), w=1.0, h=1.0)
    prof = [((p - c0).dot(f.u), (p - c0).dot(f.v)) for p in pts]
    return ctx.prism(tuple(c0), prof, thick, mat=mat, orient=f, name=name)


def bar(ctx, a, b, r=0.03, mat="brass", name="frame"):
    return ctx.between(tuple(a), tuple(b), r, mat=mat, name=name)


def fin(ctx, R0, R1, T1, T0, n, gear=True):
    """Fin quad: root leading R0, root trailing R1, tip trailing T1, tip leading T0.
    Rear 32% is the hinged rudder / elevator."""
    n = V(n).normalized()
    H0 = lerp(R0, R1, 0.68)
    H1 = lerp(T0, T1, 0.68)
    g = 0.012
    hd = (H1 - H0).normalized()
    # fixed fin: frame (leading edge, tip, spar) and three canvas gores between two ribs
    bar(ctx, R0, T0, 0.05, name="leading_edge")
    bar(ctx, T0, H1, 0.04, name="tip_bar")
    bar(ctx, H0, H1, 0.05, name="spar")
    ls = [(lerp(R0, T0, s), lerp(H0, H1, s)) for s in (0, 1 / 3.0, 2 / 3.0, 1)]
    for a, b in ls[1:3]:
        bar(ctx, a, b, 0.03, name="rib")
    for i in range(3):
        (a0, b0), (a1, b1) = ls[i], ls[i + 1]
        quad(ctx, [a0, a1, b1, b0], n, "canvas" if i % 2 == 0 else "canvas2", name="gore")
    # rudder: hinge line, trailing edge, root and tip bars, one rib, two gores
    Hr0, Hr1 = H0 + (R1 - R0).normalized() * 0.05, H1 + (T1 - T0).normalized() * 0.05
    bar(ctx, R1, T1, 0.045, name="trailing_edge")
    bar(ctx, Hr0, R1, 0.035, name="rudder_root")
    bar(ctx, Hr1, T1, 0.035, name="rudder_tip")
    bar(ctx, Hr0, Hr1, 0.035, name="rudder_spar")
    a, b = lerp(Hr0, Hr1, 0.5), lerp(R1, T1, 0.5)
    bar(ctx, a, b, 0.026, name="rudder_rib")
    quad(ctx, [Hr0, a, b, R1], n, "canvas2", name="rudder_gore")
    quad(ctx, [a, Hr1, T1, b], n, "canvas", name="rudder_gore")
    # hinge: pins at both ends and one control gear
    for H in (lerp(H0, H1, 0.12), lerp(H0, H1, 0.88)):
        ctx.cyl(tuple(H + (Hr0 - H0).normalized() * 0.03), 0.026, 0.12, mat="iron", dir=tuple(hd), name="hinge_knuckle")
    mid = lerp(H0, H1, 0.5) + (Hr0 - H0).normalized() * 0.03 + n * 0.04
    ctx.kit.joint(tuple(mid), axis=tuple(n), r=0.075, length=0.07)
    # control horn on the rudder and two wires running forward to the fin root
    hp = lerp(lerp(Hr0, Hr1, 0.5), lerp(R1, T1, 0.5), 0.4)
    tip = hp + n * 0.16
    ctx.cyl(tuple(hp + n * 0.08), 0.02, 0.16, mat="brass", dir=tuple(n), name="control_horn")
    ctx.sphere(tuple(tip), 0.022, mat="iron", name="horn_eye")
    for s in (0.3, 0.75):
        end = lerp(R0, T0, s) + (R1 - R0).normalized() * 0.15 + n * 0.02
        ctx.between(tuple(tip), tuple(end), 0.006, mat="iron", name="control_wire")
    # rivets along leading edge and spar
    for s in (0.15, 0.4, 0.65, 0.9):
        p = lerp(R0, T0, s)
        for e in (1,):
            ctx.kit.fastener(tuple(p + n * 0.05), tuple(n), size=0.012)
    for s in (0.25, 0.75):
        ctx.kit.fastener(tuple(lerp(H0, H1, s) + n * 0.05), tuple(n), size=0.012)


def build(ctx):
    # top fin (normal +X), bottom fin (normal +X), side fins (normal +Z)
    fin(ctx, V(0, 6.0, 7.2), V(0, 8.0, 6.7), V(0, 8.0, 8.15), V(0, 6.5, 8.15), (1, 0, 0))
    fin(ctx, V(0, 6.0, 4.9), V(0, 8.0, 5.0), V(0, 8.0, 3.85), V(0, 6.5, 3.85), (1, 0, 0))
    for s in (1, -1):
        fin(ctx, V(1.35 * s, 6.0, 6.1), V(1.2 * s, 7.9, 6.1), V(3.3 * s, 8.0, 6.1), V(3.3 * s, 6.5, 6.1), (0, 0, 1))
    for s in (1, -1):
        bar(ctx, V(1.2 * s, 7.9, 6.1), V(0.45 * s, 7.85, 6.1), 0.04, name="root_strut")
    bar(ctx, V(0, 7.9, 5.0), V(0, 7.85, 5.62), 0.04, name="root_strut")
    # stern lamp on the tail cap
    c = V(0, 8.0, 6.1)
    ctx.cyl(tuple(c), 0.13, 0.12, mat="brass", dir=(0, 1, 0), name="lamp_housing")
    ctx.torus(tuple(c + V(0, 0.07, 0)), 0.13, 0.02, mat="copper", dir=(0, 1, 0), name="lamp_collar")
    ctx.kit.light(tuple(c + V(0, 0.07, 0)), normal=(0, 1, 0), r=0.1)
    ctx.sphere(tuple(c + V(0, 0.1, 0)), 0.06, mat="lamp", name="lamp_flame")
    for a in range(3):
        import math
        t = a * 2.094 + 0.5
        d = V(math.cos(t), 0, math.sin(t))
        ctx.between(tuple(c + d * 0.12 + V(0, 0.06, 0)), tuple(c + d * 0.08 + V(0, 0.15, 0)), 0.008, mat="brass", name="lamp_cage")
