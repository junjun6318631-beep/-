"""Zone: tracks_L - left running gear of a military APC."""
import math
from mathutils import Vector

CX = 1.55          # track centre line (x)
TW = 0.46          # track width
PITCH = 0.32


def _loop(sp, ip):
    """Closed link-centre path in (y, z): bottom run, sprocket arc, top run, idler arc."""
    (y1, z1, r1), (y2, z2, r2) = sp, ip      # sprocket (front, -y), idler (rear, +y)
    d = math.hypot(y2 - y1, z2 - z1)
    phi = math.atan2(z2 - z1, y2 - y1)
    a = math.acos((r1 - r2) / d)
    th = phi + a                              # outward normal of the top tangent
    if math.sin(th) < 0:
        th = phi - a
    n = (math.cos(th), math.sin(th))
    pts = []
    # bottom run from idler bottom to sprocket bottom
    pts.append((y2, z2 - r2))
    pts.append((y1, z1 - r1))
    # arc around sprocket: from -90deg going through 180deg (front) to th
    a0, a1 = -math.pi / 2, th - 2 * math.pi if th > 0 else th
    # go clockwise (decreasing angle) via the front (180deg == -180)
    a1 = th - 2 * math.pi if th > 0 else th
    steps = 24
    for i in range(1, steps + 1):
        t = a0 + (a1 - a0) * i / steps
        pts.append((y1 + r1 * math.cos(t), z1 + r1 * math.sin(t)))
    # top run to idler
    pts.append((y2 + r2 * n[0], z2 + r2 * n[1]))
    # arc around idler from th down to -90deg (through +y)
    b0, b1 = th, -math.pi / 2
    for i in range(1, steps + 1):
        t = b0 + (b1 - b0) * i / steps
        pts.append((y2 + r2 * math.cos(t), z2 + r2 * math.sin(t)))
    return pts


def _resample(pts, n):
    seg = [math.dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    total = sum(seg)
    out = []
    for k in range(n):
        s = total * k / n
        i = 0
        while s > seg[i] and i < len(seg) - 1:
            s -= seg[i]
            i += 1
        p, q = pts[i], pts[(i + 1) % len(pts)]
        t = s / seg[i] if seg[i] else 0
        out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out, total


def build(ctx):
    SP = (-3.1, 0.46, 0.43)      # sprocket (y, z, link-path radius)
    IP = (3.0, 0.42, 0.39)       # idler
    wheel_y = [-2.2, -1.32, -0.44, 0.44, 1.32, 2.2]
    wr, wz = 0.30, 0.37

    # ---------------- primary: track loop of individual links ----------------
    path = _loop(SP, IP)
    n = max(8, round(_resample(path, 8)[1] / PITCH))
    pos, total = _resample(path, n)
    for k in range(n):
        p = pos[k]
        q = pos[(k + 1) % n]
        pr = pos[k - 1]
        ty, tz = q[0] - pr[0], q[1] - pr[1]
        ang = math.degrees(math.atan2(tz, ty))
        ny, nz = -tz, ty                       # outward normal (left of travel -> check)
        ln = math.hypot(ny, nz)
        ny, nz = ny / ln, nz / ln
        # travel is clockwise-ish (bottom toward -y), outward is (-nz.. ) -> flip if needed
        cy, cz = p
        # outward = away from loop centre
        if (cy - 0.0) * ny + (cz - 0.6) * nz < 0:
            ny, nz = -ny, -nz
        ctx.box((CX, cy, cz), (TW, PITCH * 0.9, 0.04), mat="track", rot=(ang, 0, 0), bevel=0.004,
                name="link")
        ctx.box((CX, cy + ny * 0.028, cz + nz * 0.028), (TW - 0.06, 0.045, 0.028), mat="dark",
                rot=(ang, 0, 0), bevel=0.003, name="grouser")

    # ---------------- road wheels (built once, copied) ----------------
    with ctx.group() as wh:
        y0 = wheel_y[0]
        ctx.tube((CX, y0, wz), wr, 0.19, 0.19, mat="rubber", dir=(1, 0, 0), verts=24, name="tyre")
        ctx.cyl((CX, y0, wz), 0.21, 0.23, mat="olive2", dir=(1, 0, 0), verts=20, name="rim")
        ctx.cyl((CX + 0.13, y0, wz), 0.07, 0.04, mat="steel", dir=(1, 0, 0), verts=8, name="hubcap")
        for i in range(4):
            a = math.radians(45 + 90 * i)
            ctx.kit.fastener((CX + 0.12, y0 + 0.15 * math.cos(a), wz + 0.15 * math.sin(a)),
                             (1, 0, 0), size=0.014)
    for y in wheel_y[1:]:
        ctx.copy(wh, move=(0, y - wheel_y[0], 0))
    # suspension: arm from wheel hub inboard to hull pivot
    for i, y in enumerate(wheel_y):
        s = 1 if i % 2 == 0 else -1
        px = 1.2
        ctx.between((CX - 0.12, y, wz), (px, y + s * 0.34, wz + 0.2), 0.035, mat="steel")
        ctx.kit.joint((px, y + s * 0.34, wz + 0.2), axis=(1, 0, 0), r=0.05, length=0.1)

    # ---------------- sprocket (front) ----------------
    sy, sz = SP[0], SP[1]
    ctx.cyl((CX, sy, sz), 0.30, 0.10, mat="olive2", dir=(1, 0, 0), verts=24, name="sprocket_disc_in")
    ctx.cyl((CX + 0.2, sy, sz), 0.30, 0.04, mat="olive2", dir=(1, 0, 0), verts=24, name="sprocket_disc_out")
    ctx.cyl((CX + 0.12, sy, sz), 0.12, 0.12, mat="steel", dir=(1, 0, 0), verts=12, name="sprocket_hub")
    with ctx.group() as tooth:
        ctx.prism((CX + 0.2, sy, sz + 0.34), [(-0.05, -0.05), (0.05, -0.05), (0.025, 0.07), (-0.025, 0.07)],
                  0.04, mat="steel", rot=(0, 90, 0), bevel=0.003, name="tooth")
    ctx.radial(tooth, 12, axis=(1, 0, 0), center=(CX + 0.2, sy, sz))
    ctx.kit.joint((CX + 0.16, sy, sz), axis=(1, 0, 0), r=0.07, length=0.12)

    # ---------------- idler (rear) ----------------
    iy, iz = IP[0], IP[1]
    ctx.tube((CX, iy, iz), 0.36, 0.2, 0.2, mat="rubber", dir=(1, 0, 0), verts=24, name="idler_tyre")
    ctx.cyl((CX, iy, iz), 0.22, 0.24, mat="olive2", dir=(1, 0, 0), verts=20, name="idler_rim")
    ctx.cyl((CX + 0.14, iy, iz), 0.08, 0.04, mat="steel", dir=(1, 0, 0), verts=8, name="idler_cap")
    ctx.between((CX - 0.1, iy, iz), (1.22, iy - 0.5, iz + 0.15), 0.04, mat="steel", name="idler_arm")
    ctx.kit.joint((1.22, iy - 0.5, iz + 0.15), axis=(1, 0, 0), r=0.05, length=0.1)

    # ---------------- return rollers ----------------
    for y in (-1.7, 0.0, 1.7):
        zt = 0.78
        ctx.cyl((CX, y, zt), 0.085, 0.2, mat="rubber", dir=(1, 0, 0), verts=14, name="return_roller")
        ctx.between((CX - 0.1, y, zt), (1.22, y, zt + 0.1), 0.025, mat="steel")

    # ---------------- side skirt armour over the upper run ----------------
    sx = 1.83
    segs = [(-2.6, -1.2), (-1.15, 0.25), (0.3, 1.7), (1.75, 2.5)]
    for (a, b) in segs:
        w = b - a
        f = ctx.frame((sx, (a + b) / 2, 1.03), dir=(1, 0, 0), w=w, h=0.5)
        ctx.kit.dress(f, inset="none", fasteners=False)
    ctx.kit.joint((sx - 0.03, -1.17, 1.22), axis=(0, 1, 0), r=0.025, length=0.1)
    ctx.kit.joint((sx - 0.03, 0.27, 1.22), axis=(0, 1, 0), r=0.025, length=0.1)
    ctx.kit.joint((sx - 0.03, 1.72, 1.22), axis=(0, 1, 0), r=0.025, length=0.1)
    # sloped front mud guard over the sprocket
    ctx.box((CX + 0.08, -3.05, 1.06), (0.46, 0.78, 0.035), mat="olive", rot=(28, 0, 0), name="front_fender")
