"""Runs INSIDE Blender (blender -b -P hm_runner.py -- ...) or with the bpy module
(python hm_runner.py ...). Called by hm.py; not meant to be run by hand.

  build-zone <model_dir> <zone_id> [--render] [--views a,b] [--res N] [--blend]
  assemble   <model_dir> [--render] [--views ...] [--res N] [--export glb,blend] [--only z1,z2]
"""
import argparse
import importlib.util
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from hmlib import spec as S  # noqa: E402
from hmlib import shapes, render  # noqa: E402
from hmlib.ctx import ZoneContext, BudgetExceeded  # noqa: E402


def argv():
    a = sys.argv
    return a[a.index("--") + 1:] if "--" in a else a[1:]


def fresh_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load_zone_module(model_dir, zid):
    if model_dir not in sys.path:
        sys.path.insert(0, model_dir)          # lets zones do `from shared import ...`
    path = os.path.join(model_dir, "zones", f"{zid}.py")
    if not os.path.exists(path):
        raise FileNotFoundError(f"zones/{zid}.py not found")
    spec = importlib.util.spec_from_file_location(f"hm_zone_{zid}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "build"):
        raise AttributeError(f"zones/{zid}.py has no build(ctx) function")
    return mod


def new_collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def build_leaf(spec, model_dir, zone, coll, mats):
    ctx = ZoneContext(spec, zone, coll, mats)
    mod = load_zone_module(model_dir, zone["id"])
    mod.build(ctx)
    return ctx.parts


def mirror_parts(parts, target_zone_id, coll):
    """Bake each part's transform into its mesh, mirror across X, flip normals."""
    flip = Matrix.Diagonal((-1, 1, 1, 1))
    out = []
    for ob in parts:
        mw = Matrix.LocRotScale(ob.location, ob.rotation_quaternion if ob.rotation_mode == "QUATERNION"
                                else ob.rotation_euler.to_quaternion(), ob.scale)
        me = ob.data.copy()
        me.transform(flip @ mw)
        me.flip_normals()
        nm = ob.name.replace(ob["hm_zone"] + ".", target_zone_id + ".", 1)
        nob = bpy.data.objects.new(nm, me)
        for md in ob.modifiers:
            if md.type == "BEVEL":
                n = nob.modifiers.new(md.name, "BEVEL")
                n.width, n.segments, n.limit_method, n.angle_limit = md.width, md.segments, md.limit_method, md.angle_limit
        nob["hm_zone"] = target_zone_id
        nob["hm_kind"] = ob.get("hm_kind", "")
        coll.objects.link(nob)
        out.append(nob)
    return out


def build_zone_any(spec, model_dir, zone, mats):
    """Build a leaf zone or a mirror zone. Returns (parts, collection)."""
    coll = new_collection(zone["id"])
    if zone.get("mirror_of"):
        src_parts = []
        tmp = new_collection("_tmp_" + zone["id"])
        for leaf in S.leaves_under(spec, zone["mirror_of"]):
            src_parts += build_leaf(spec, model_dir, leaf, tmp, mats)
        parts = mirror_parts(src_parts, zone["id"], coll)
        for ob in src_parts:
            me = ob.data
            bpy.data.objects.remove(ob)
            bpy.data.meshes.remove(me)
        bpy.data.collections.remove(tmp)
        return parts, coll
    return build_leaf(spec, model_dir, zone, coll, mats), coll


def bounds_report(parts, zone):
    bpy.context.view_layer.update()
    lo, hi = Vector(zone["bbox"]["min"]), Vector(zone["bbox"]["max"])
    size = hi - lo
    tol = Vector([max(0.01, s * 0.04) for s in size])
    bad = []
    for ob in parts:
        a, b = render.world_bounds([ob])
        over = max(max(lo[i] - a[i] - tol[i], b[i] - hi[i] - tol[i]) for i in range(3))
        if over > 0:
            bad.append((round(over, 3), ob.name))
    bad.sort(reverse=True)
    return {"outside_count": len(bad), "worst": [{"part": n, "outside_by_m": o} for o, n in bad[:8]]}


def stats(parts):
    kinds = {}
    faces = 0
    for ob in parts:
        k = ob.get("hm_kind", "?")
        kinds[k] = kinds.get(k, 0) + 1
        faces += len(ob.data.polygons)
    return {"parts": len(parts), "base_faces": faces, "by_kind": dict(sorted(kinds.items(), key=lambda x: -x[1]))}


def detail_report(parts, zone=None):
    """Size hierarchy (large / medium / small parts) and bare large parts.
    Studio hard-surface models read as detailed because of a clear size hierarchy:
    few large forms, more medium, many small. Targets: L 3-12%, M 20-40%, S 50-75%."""
    if not parts:
        return {}
    bpy.context.view_layer.update()
    boxes = [(ob, *render.world_bounds([ob])) for ob in parts]
    if zone:
        ref = max(Vector(zone["bbox"]["max"]) - Vector(zone["bbox"]["min"]))
    else:
        lo, hi = render.world_bounds(parts)
        ref = max(hi - lo)
    tiers = {"L": 0, "M": 0, "S": 0}
    large = []
    for ob, a, b in boxes:
        d = sorted(b - a)
        m = (d[1] * d[2]) ** 0.5 / max(ref, 1e-6)   # visual size ~ sqrt of the largest face area
        t = "L" if m >= 0.25 else ("M" if m >= 0.07 else "S")
        tiers[t] += 1
        if t == "L":
            large.append((ob, a, b))
    n = len(parts)
    pct = {k: round(100 * v / n) for k, v in tiers.items()}
    # a large part is "bare" if few small/medium parts sit on or near its surface
    bare = []
    pad = ref * 0.02
    centers = [((a + b) / 2, ob) for ob, a, b in boxes]
    for ob, a, b in large:
        near = 0
        for c, o2 in centers:
            if o2 is ob:
                continue
            if all(a[i] - pad <= c[i] <= b[i] + pad for i in range(3)):
                near += 1
        ext = b - a
        dims = sorted(ext)
        area = dims[1] * dims[2] * 2 + dims[0] * dims[2] * 2
        dens = near / max(area / (ref * ref), 1e-3)
        if dens < 6:
            bare.append({"part": ob.name, "attached_parts": near})
    hints = []
    if pct["S"] < 50:
        hints.append("too few small parts: add bolts/indicators/kitbash/greebles (tertiary pass)")
    if pct["M"] < 18:
        hints.append("too few medium parts: add plates, hatches, vents, pistons (secondary pass)")
    if pct["L"] > 15:
        hints.append("too many large parts: merge or shrink them; large forms should be few")
    if bare:
        hints.append(f"{len(bare)} large parts are bare: panelize/layer them or add a cluster of detail")
    return {"size_tiers_pct": pct, "tier_counts": tiers, "bare_large": bare[:6], "bare_count": len(bare), "hints": hints}


def cmd_build_zone(a):
    spec = S.load(a.model_dir)
    byid = S.zones_by_id(spec)
    if a.zone not in byid:
        raise SystemExit(f"unknown zone {a.zone}")
    zone = byid[a.zone]
    if not S.is_leaf(spec, a.zone):
        raise SystemExit(f"{a.zone} has subzones; build its leaves: "
                         + ", ".join(z['id'] for z in S.leaves_under(spec, a.zone)))
    out_dir = os.path.join(a.model_dir, "out", "zones")
    os.makedirs(out_dir, exist_ok=True)
    fresh_scene()
    mats = shapes.make_materials(spec["style"]["palette"])
    rep = {"zone": a.zone, "budget": S.budget_of(spec, a.zone), "ok": False}
    t0 = time.time()
    try:
        parts, coll = build_zone_any(spec, a.model_dir, zone, mats)
        rep.update(stats(parts))
        rep["bounds"] = bounds_report(parts, zone)
        rep["detail"] = detail_report(parts, zone)
        b = rep["budget"]
        rep["budget_use"] = f"{rep['parts']}/{b} ({100 * rep['parts'] // max(1, b)}%)"
        rep["ok"] = True
        if a.render:
            anchors = {}
            for an in zone["anchors"]:
                anchors[an] = S.resolve_anchor(spec, an, a.zone)
            if zone.get("mirror_of"):
                for an in S.zones_by_id(spec)[zone["mirror_of"]]["anchors"]:
                    sw = S.swap_side(an)
                    anchors[sw] = S.resolve_anchor(spec, f"{a.zone}.{sw}")
            bb = (zone["bbox"]["min"], zone["bbox"]["max"])
            markers = render.add_marker_objects(coll, bb, anchors)
            lo, hi = render.world_bounds(parts + markers[:1])
            png = os.path.join(out_dir, f"{a.zone}.png")
            render.render_sheet(parts, png, views=a.views.split(","), res=a.res, frame_bounds=(lo, hi))
            rep["render"] = os.path.relpath(png, a.model_dir)
            rep["render_views"] = a.views
        if a.blend:
            p = os.path.join(out_dir, f"{a.zone}.blend")
            bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(p))
    except BudgetExceeded as e:
        rep["error"] = str(e)
    except Exception:
        rep["error"] = traceback.format_exc(limit=6)
    rep["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(out_dir, f"{a.zone}.json"), "w") as f:
        json.dump(rep, f, indent=1)
    print("HM_REPORT " + json.dumps(rep))
    return 0 if rep["ok"] else 1


def cmd_assemble(a):
    spec = S.load(a.model_dir)
    out_dir = os.path.join(a.model_dir, "out")
    os.makedirs(out_dir, exist_ok=True)
    fresh_scene()
    mats = shapes.make_materials(spec["style"]["palette"])
    only = set(a.only.split(",")) if a.only else None
    t0 = time.time()
    rep = {"model": spec.get("name"), "target": spec.get("part_budget"), "zones": {}, "errors": {}}
    all_parts = []
    tier_tot = {"L": 0, "M": 0, "S": 0}
    for z in S.leaves(spec):
        if only and z["id"] not in only:
            continue
        try:
            parts, _ = build_zone_any(spec, a.model_dir, z, mats)
            all_parts += parts
            br = bounds_report(parts, z)
            dr = detail_report(parts, z)
            rep["zones"][z["id"]] = {"parts": len(parts), "budget": S.budget_of(spec, z["id"]),
                                     "outside": br["outside_count"], "tiers": dr.get("size_tiers_pct"),
                                     "bare": dr.get("bare_count", 0)}
            for k, v in dr.get("tier_counts", {}).items():
                tier_tot[k] += v
        except Exception as e:
            rep["errors"][z["id"]] = f"{type(e).__name__}: {e}"
    rep["total_parts"] = len(all_parts)
    rep.update({k: v for k, v in stats(all_parts).items() if k != "parts"})
    n = max(1, sum(tier_tot.values()))
    rep["detail"] = {"size_tiers_pct": {k: round(100 * v / n) for k, v in tier_tot.items()},
                     "hints": [], "bare_large": []}
    if a.render and all_parts:
        png = os.path.join(out_dir, "assembled.png")
        render.render_sheet(all_parts, png, views=a.views.split(","), res=a.res, cols=2 if len(a.views.split(",")) == 4 else None)
        rep["render"] = os.path.relpath(png, a.model_dir)
        rep["render_views"] = a.views
    rep["exports"] = []
    for fmt in [x for x in (a.export or "").split(",") if x]:
        p = os.path.abspath(os.path.join(out_dir, f"{spec.get('name', 'model')}.{fmt}"))
        if fmt == "blend":
            bpy.ops.wm.save_as_mainfile(filepath=p)
        elif fmt in ("glb", "gltf"):
            bpy.ops.export_scene.gltf(filepath=p, export_format="GLB" if fmt == "glb" else "GLTF_SEPARATE",
                                      export_apply=True)
        elif fmt == "fbx":
            bpy.ops.export_scene.fbx(filepath=p, use_mesh_modifiers=True)
        elif fmt == "obj":
            bpy.ops.wm.obj_export(filepath=p, apply_modifiers=True)
        elif fmt == "stl":
            bpy.ops.wm.stl_export(filepath=p, apply_modifiers=True)
        else:
            rep["errors"]["export_" + fmt] = "unknown format"
            continue
        rep["exports"].append(os.path.relpath(p, os.path.abspath(a.model_dir)))
    rep["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(out_dir, "assembled.json"), "w") as f:
        json.dump(rep, f, indent=1)
    print("HM_REPORT " + json.dumps(rep))
    return 0 if not rep["errors"] else 1


def main():
    p = argparse.ArgumentParser(prog="hm_runner")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build-zone")
    b.add_argument("model_dir")
    b.add_argument("zone")
    b.add_argument("--render", action="store_true")
    b.add_argument("--views", default="front,left,iso")
    b.add_argument("--res", type=int, default=512)
    b.add_argument("--blend", action="store_true")
    s = sub.add_parser("assemble")
    s.add_argument("model_dir")
    s.add_argument("--render", action="store_true")
    s.add_argument("--views", default="front,left,iso,iso_back")
    s.add_argument("--res", type=int, default=640)
    s.add_argument("--export", default="")
    s.add_argument("--only", default="")
    a = p.parse_args(argv())
    rc = cmd_build_zone(a) if a.cmd == "build-zone" else cmd_assemble(a)
    sys.stdout.flush()
    os._exit(rc)  # bpy-as-module can hang on interpreter shutdown


if __name__ == "__main__":
    main()
