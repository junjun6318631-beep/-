"""Materials and low-level mesh builders (bmesh only, no bpy.ops, so they work
headless and fast). Every builder returns a bmesh centred on the origin with
its main axis along local +Z; ctx.py places it in the world."""
import math

import bmesh
import bpy


# ----------------------------------------------------------------- materials
def make_materials(palette):
    mats = {}
    for name, d in palette.items():
        m = bpy.data.materials.get("hm_" + name) or bpy.data.materials.new("hm_" + name)
        col = list(d.get("color", [0.5, 0.5, 0.5]))[:3]
        m.diffuse_color = col + [1.0]          # Workbench / viewport colour
        m.metallic = float(d.get("metal", 0.0))
        m.roughness = float(d.get("rough", 0.5))
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = col + [1.0]
            bsdf.inputs["Metallic"].default_value = m.metallic
            bsdf.inputs["Roughness"].default_value = m.roughness
            if d.get("emit"):
                bsdf.inputs["Emission Color"].default_value = col + [1.0]
                bsdf.inputs["Emission Strength"].default_value = float(d["emit"])
        mats[name] = m
    return mats


# ----------------------------------------------------------------- helpers
def _smooth_sides(bm, cap_normal_z=0.99):
    """Smooth side faces, flat caps, and mark the cap rims sharp."""
    for f in bm.faces:
        f.smooth = abs(f.normal.z) < cap_normal_z
    for e in bm.edges:
        fs = e.link_faces
        if len(fs) == 2 and fs[0].smooth != fs[1].smooth:
            e.smooth = False


def _all_smooth(bm):
    for f in bm.faces:
        f.smooth = True


# ----------------------------------------------------------------- builders
def box(size, taper=None):
    """size=(x,y,z). taper=(sx,sy) scales the +Z face (frustum / armour plate)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
        if taper and v.co.z > 0:
            v.co.x *= taper[0]
            v.co.y *= taper[1]
    return bm


def cylinder(r, depth, verts=16, r2=None):
    """Closed cylinder (or cone/frustum when r2 is given) along Z."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=max(3, int(verts)),
                          radius1=r, radius2=r if r2 is None else r2, depth=depth)
    if verts >= 10:
        _smooth_sides(bm)
    return bm


def tube(r_out, r_in, depth, verts=24):
    """Hollow cylinder (ring / collar / barrel) along Z."""
    bm = bmesh.new()
    n = max(3, int(verts))
    h = depth / 2
    rings = []
    for r, z in ((r_out, -h), (r_out, h), (r_in, h), (r_in, -h)):
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / n),
                                    r * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    for a in range(4):
        ra, rb = rings[a], rings[(a + 1) % 4]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((ra[i], ra[j], rb[j], rb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if n >= 10:
        _smooth_sides(bm)
    return bm


def sphere(r, verts=16, hemi=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=max(6, int(verts)), v_segments=max(4, int(verts) // 2), radius=r)
    if hemi:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-6], context="VERTS")
        edges = [e for e in bm.edges if e.is_boundary]
        if edges:
            bmesh.ops.edgeloop_fill(bm, edges=edges)
    _all_smooth(bm)
    if hemi:
        for f in bm.faces:
            if f.normal.z < -0.99:
                f.smooth = False
    return bm


def torus(R, r, verts=24, minor=8):
    bm = bmesh.new()
    n, m = max(3, int(verts)), max(3, int(minor))
    grid = []
    for i in range(n):
        a = 2 * math.pi * i / n
        row = []
        for j in range(m):
            b = 2 * math.pi * j / m
            rr = R + r * math.cos(b)
            row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), r * math.sin(b))))
        grid.append(row)
    for i in range(n):
        for j in range(m):
            bm.faces.new((grid[i][j], grid[(i + 1) % n][j], grid[(i + 1) % n][(j + 1) % m], grid[i][(j + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _all_smooth(bm)
    return bm


def prism(profile, depth):
    """Extrude a 2D polygon (list of (x,y), any winding, may be concave) along Z."""
    bm = bmesh.new()
    h = depth / 2
    bot = [bm.verts.new((x, y, -h)) for x, y in profile]
    top = [bm.verts.new((x, y, h)) for x, y in profile]
    n = len(profile)
    bm.faces.new(bot)
    bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def wedge(size):
    """Right-angle wedge: full height at -Y, sloping to zero at +Y (ramp, armour slope)."""
    sx, sy, sz = size
    return _rotate_prism_x([(-sy / 2, -sz / 2), (sy / 2, -sz / 2), (-sy / 2, sz / 2)], sx)


def _rotate_prism_x(profile_yz, length_x):
    bm = prism(profile_yz, length_x)
    # prism is extruded along Z with profile in XY; rotate so profile is YZ, extrusion X
    for v in bm.verts:
        x, y, z = v.co
        v.co = (z, x, y)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def lathe(profile_rz, verts=24):
    """Revolve a (r, z) polyline around Z. Endpoints with r=0 close the shape.
    Good for drill bits, nozzles, gun barrels with steps, knobs."""
    bm = bmesh.new()
    n = max(3, int(verts))
    rings = []
    for r, z in profile_rz:
        if r <= 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / n),
                                        r * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    for a in range(len(rings) - 1):
        ra, rb = rings[a], rings[a + 1]
        if len(ra) == 1 and len(rb) == 1:
            continue
        for i in range(n):
            j = (i + 1) % n
            if len(ra) == 1:
                bm.faces.new((ra[0], rb[i], rb[j]))
            elif len(rb) == 1:
                bm.faces.new((ra[i], ra[j], rb[0]))
            else:
                bm.faces.new((ra[i], ra[j], rb[j], rb[i]))
    for ring in (rings[0], rings[-1]):
        if len(ring) > 2:
            bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _all_smooth(bm)
    # sharpen steps: edges whose faces differ a lot in angle
    for e in bm.edges:
        fs = e.link_faces
        if len(fs) == 2 and fs[0].normal.angle(fs[1].normal, 0) > math.radians(35):
            e.smooth = False
    return bm
