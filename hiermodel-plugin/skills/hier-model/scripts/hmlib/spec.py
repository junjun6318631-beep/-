"""Model spec (model.json) loading and validation.

Pure Python: no bpy import, so it is shared by hm.py (system Python) and the
Blender-side runner.

Conventions (all zones share them):
  * unit: metres, Z up
  * the model FACES -Y (the front camera looks from -Y toward +Y)
  * +X is the model's LEFT side; zone ids use _L (+X) / _R (-X)
"""
import json
import os

DEFAULT_PALETTE = {
    "primary":   {"color": [0.80, 0.12, 0.10], "metal": 0.2, "rough": 0.45},
    "secondary": {"color": [0.85, 0.85, 0.88], "metal": 0.1, "rough": 0.5},
    "dark":      {"color": [0.08, 0.08, 0.09], "metal": 0.3, "rough": 0.6},
    "metal":     {"color": [0.55, 0.56, 0.60], "metal": 1.0, "rough": 0.3},
    "accent":    {"color": [0.95, 0.70, 0.10], "metal": 0.4, "rough": 0.35},
    "rubber":    {"color": [0.03, 0.03, 0.03], "metal": 0.0, "rough": 0.9},
    "glass":     {"color": [0.30, 0.70, 1.00], "metal": 0.0, "rough": 0.05},
    "glow":      {"color": [0.20, 0.80, 1.00], "metal": 0.0, "rough": 0.3, "emit": 4.0},
}

LEAF_SOFT_MAX = 250   # a leaf over this many parts should usually be split
TOL = 0.05            # bbox containment tolerance, fraction of the parent size


class SpecError(Exception):
    pass


def load(model_dir):
    path = os.path.join(model_dir, "model.json")
    if not os.path.exists(path):
        raise SpecError(f"no model.json in {model_dir}")
    with open(path, encoding="utf-8") as f:
        try:
            spec = json.load(f)
        except json.JSONDecodeError as e:
            raise SpecError(f"model.json is not valid JSON: {e}")
    spec.setdefault("style", {})
    pal = dict(DEFAULT_PALETTE)
    for k, v in spec["style"].get("palette", {}).items():
        pal[k] = {"color": v} if isinstance(v, list) else v
    spec["style"]["palette"] = pal
    spec["style"].setdefault("bevel", 0.01)
    spec["style"].setdefault("detail_density", 1.0)
    for z in spec.get("zones", []):
        z.setdefault("parent", None)
        z.setdefault("anchors", {})
        z.setdefault("brief", "")
    return spec


def zones_by_id(spec):
    return {z["id"]: z for z in spec.get("zones", [])}


def children(spec, zid):
    return [z for z in spec["zones"] if z.get("parent") == zid]


def is_leaf(spec, zid):
    return not children(spec, zid)


def leaves(spec):
    return [z for z in spec["zones"] if is_leaf(spec, z["id"])]


def leaves_under(spec, zid):
    """Leaf zones in the subtree of zid (zid itself if it is a leaf)."""
    if is_leaf(spec, zid):
        return [zones_by_id(spec)[zid]]
    out = []
    for c in children(spec, zid):
        out += leaves_under(spec, c["id"])
    return out


def build_leaves(spec):
    """Leaves that need their own module (not produced by mirroring)."""
    return [z for z in leaves(spec) if not z.get("mirror_of")]


def path_of(spec, zid):
    byid = zones_by_id(spec)
    p = []
    while zid:
        p.append(zid)
        zid = byid[zid].get("parent")
    return list(reversed(p))


def budget_of(spec, zid):
    z = zones_by_id(spec)[zid]
    if z.get("mirror_of"):
        return sum(budget_of(spec, l["id"]) for l in leaves_under(spec, z["mirror_of"])) \
            if not is_leaf(spec, z["mirror_of"]) else budget_of(spec, z["mirror_of"])
    if is_leaf(spec, zid):
        return int(z.get("budget", 0))
    return sum(budget_of(spec, c["id"]) for c in children(spec, zid))


def mirror_box(bmin, bmax):
    return [-bmax[0], bmin[1], bmin[2]], [-bmin[0], bmax[1], bmax[2]]


def resolve_anchor(spec, ref, default_zone=None):
    """'zone.anchor' or 'anchor' (in default_zone) -> [x,y,z]. Mirror zones
    inherit their source's anchors with X negated and _L/_R swapped."""
    if "." in ref:
        zid, name = ref.split(".", 1)
    else:
        zid, name = default_zone, ref
    byid = zones_by_id(spec)
    if zid not in byid:
        raise SpecError(f"anchor '{ref}': unknown zone '{zid}'")
    z = byid[zid]
    if name in z["anchors"]:
        return list(z["anchors"][name])
    if z.get("mirror_of"):
        src = swap_side(name)
        p = resolve_anchor(spec, f"{z['mirror_of']}.{src}")
        return [-p[0], p[1], p[2]]
    # look in ancestors and descendants
    for other in spec["zones"]:
        if name in other["anchors"] and (zid in path_of(spec, other["id"]) or other["id"] in path_of(spec, zid)):
            return list(other["anchors"][name])
    raise SpecError(f"anchor '{ref}' not found")


def swap_side(name):
    for a, b in (("_L", "_R"), ("_R", "_L")):
        if name.endswith(a):
            return name[: -len(a)] + b
    return name


def _inside(bmin, bmax, pmin, pmax, tol):
    for i in range(3):
        pad = (pmax[i] - pmin[i]) * tol
        if bmin[i] < pmin[i] - pad or bmax[i] > pmax[i] + pad:
            return False
    return True


def validate(spec, model_dir=None, strict=False):
    """Returns (errors, warnings). strict also requires zone modules to exist."""
    errs, warns = [], []
    if not spec.get("name"):
        errs.append("missing 'name'")
    b = spec.get("bounds")
    if not b or "min" not in b or "max" not in b:
        errs.append("missing 'bounds' {min,max}")
        return errs, warns
    zones = spec.get("zones", [])
    if not zones:
        errs.append("no zones")
        return errs, warns
    ids = [z.get("id") for z in zones]
    if len(set(ids)) != len(ids):
        errs.append("duplicate zone ids")
    byid = zones_by_id(spec)
    for z in zones:
        zid = z.get("id")
        if not zid or not zid.replace("_", "").isalnum():
            errs.append(f"bad zone id {zid!r} (use letters, digits, _)")
            continue
        p = z.get("parent")
        if p and p not in byid:
            errs.append(f"{zid}: parent '{p}' does not exist")
        # cycle check
        seen, cur = set(), zid
        while cur:
            if cur in seen:
                errs.append(f"{zid}: parent cycle")
                break
            seen.add(cur)
            cur = byid.get(cur, {}).get("parent")
        bb = z.get("bbox")
        if not bb or len(bb.get("min", [])) != 3 or len(bb.get("max", [])) != 3:
            errs.append(f"{zid}: bbox {{min:[x,y,z], max:[x,y,z]}} required")
            continue
        if any(bb["min"][i] >= bb["max"][i] for i in range(3)):
            errs.append(f"{zid}: bbox min must be < max on every axis")
        if not _inside(bb["min"], bb["max"], b["min"], b["max"], TOL):
            errs.append(f"{zid}: bbox leaves the model bounds")
        if p and p in byid and byid[p].get("bbox"):
            pb = byid[p]["bbox"]
            if not _inside(bb["min"], bb["max"], pb["min"], pb["max"], TOL):
                warns.append(f"{zid}: bbox sticks out of parent '{p}' bbox")
        for an, pos in z.get("anchors", {}).items():
            if len(pos) != 3:
                errs.append(f"{zid}.{an}: anchor must be [x,y,z]")
            elif not _inside(pos, pos, bb["min"], bb["max"], TOL):
                warns.append(f"{zid}.{an}: anchor lies outside the zone bbox")
        m = z.get("mirror_of")
        if m:
            if m not in byid:
                errs.append(f"{zid}: mirror_of '{m}' does not exist")
            elif byid[m].get("mirror_of"):
                errs.append(f"{zid}: cannot mirror a mirror zone ('{m}')")
            elif not is_leaf(spec, zid):
                errs.append(f"{zid}: a mirror zone must not have children")
            elif byid[m].get("bbox"):
                mn, mx = mirror_box(byid[m]["bbox"]["min"], byid[m]["bbox"]["max"])
                if any(abs(mn[i] - bb["min"][i]) > 1e-3 or abs(mx[i] - bb["max"][i]) > 1e-3 for i in range(3)):
                    warns.append(f"{zid}: bbox is not the X-mirror of '{m}' (expected min {mn} max {mx})")
        elif is_leaf(spec, zid):
            bud = z.get("budget")
            if not isinstance(bud, int) or bud <= 0:
                errs.append(f"{zid}: leaf zone needs an integer 'budget' > 0")
            elif bud > LEAF_SOFT_MAX:
                warns.append(f"{zid}: budget {bud} > {LEAF_SOFT_MAX}; consider splitting into subzones")
            if not z.get("brief"):
                warns.append(f"{zid}: empty 'brief' - the zone builder will have little to go on")
            if strict and model_dir and not os.path.exists(os.path.join(model_dir, "zones", f"{zid}.py")):
                errs.append(f"{zid}: zones/{zid}.py does not exist yet")
        elif "budget" in z and z["budget"] != budget_of(spec, zid):
            warns.append(f"{zid}: budget {z['budget']} != sum of children {budget_of(spec, zid)}")
    if errs:
        return errs, warns
    total = sum(budget_of(spec, z["id"]) for z in leaves(spec))
    target = spec.get("part_budget")
    if target:
        if abs(total - target) > 0.1 * target:
            warns.append(f"leaf budgets sum to {total}, part_budget is {target}")
    for c in spec.get("connections", []):
        for side in ("a", "b"):
            try:
                resolve_anchor(spec, c[side])
            except (SpecError, KeyError) as e:
                errs.append(f"connection {c}: {e}")
    return errs, warns
