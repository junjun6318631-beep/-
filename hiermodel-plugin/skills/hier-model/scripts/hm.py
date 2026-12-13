#!/usr/bin/env python3
"""hm - hierarchical modelling pipeline CLI (runs on plain Python; launches Blender).

  hm.py doctor                         find Blender / bpy
  hm.py init <dir> [--name N] [--example]   new model folder (model.json + zones/)
  hm.py validate <dir> [--strict]      check the spec (bboxes, budgets, anchors, mirrors)
  hm.py tree <dir>                     zone hierarchy with budgets and build status
  hm.py tasks <dir> [--json]           leaf zones to hand to zone-builder agents
  hm.py new-zone <dir> <zone>          write a zones/<zone>.py skeleton with its contract
  hm.py build <dir> <zone> [--render] [--views front,left,iso] [--res 512] [--blend]
  hm.py assemble <dir> [--render] [--views ...] [--res 640] [--export glb,blend,html] [--only a,b]

Blender is found via $HM_BLENDER (blender binary), $HM_PYTHON (a python that can
`import bpy`), `blender` on PATH, or this python if it has bpy.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hmlib import spec as S  # noqa: E402

SKILL_DIR = os.path.dirname(HERE)


# ------------------------------------------------------------------ blender
def _py_has_bpy(py):
    try:
        r = subprocess.run([py, "-c", "import bpy"], capture_output=True, timeout=120)
        return r.returncode == 0
    except Exception:
        return False


def find_blender():
    """-> (kind, path) with kind 'blender' or 'python'."""
    if os.environ.get("HM_BLENDER"):
        return "blender", os.environ["HM_BLENDER"]
    if os.environ.get("HM_PYTHON"):
        return "python", os.environ["HM_PYTHON"]
    b = shutil.which("blender")
    if b:
        return "blender", b
    if _py_has_bpy(sys.executable):
        return "python", sys.executable
    return None, None


def run_blender(args, timeout=1800):
    kind, path = find_blender()
    if not kind:
        sys.exit("Blender not found. Run `hm.py doctor` for install options.")
    runner = os.path.join(HERE, "hm_runner.py")
    if kind == "blender":
        cmd = [path, "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1", "-P", runner, "--"] + args
    else:
        cmd = [path, runner] + args
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    rep = None
    for line in r.stdout.splitlines():
        if line.startswith("HM_REPORT "):
            rep = json.loads(line[len("HM_REPORT "):])
    if rep is None:
        tail = "\n".join((r.stdout + "\n" + r.stderr).strip().splitlines()[-30:])
        print("Blender run failed (no report). Last output:\n" + tail)
        sys.exit(2)
    return rep, r.returncode


# ------------------------------------------------------------------ commands
def cmd_doctor(a):
    kind, path = find_blender()
    if kind:
        print(f"OK: using {kind} at {path}")
        rep = subprocess.run(([path, "-b", "--factory-startup", "--version"] if kind == "blender"
                              else [path, "-c", "import bpy;print('Blender', bpy.app.version_string)"]),
                             capture_output=True, text=True, timeout=300)
        print((rep.stdout.strip().splitlines() or ["?"])[0])
        return 0
    print("""Blender not found. Pick one:
  1) Install Blender 4.2+ and put `blender` on PATH, or set HM_BLENDER=/path/to/blender
     (Linux: download from blender.org, or `snap install blender --classic`;
      macOS: HM_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender;
      Windows: HM_BLENDER="C:\\Program Files\\Blender Foundation\\Blender 4.x\\blender.exe")
  2) pip install bpy  (needs the exact Python version that bpy release targets:
     bpy 5.x -> Python 3.13, bpy 4.x -> 3.11), then set HM_PYTHON to that python.
Headless Linux also needs libEGL for previews:  apt-get install -y libegl1 libgl1""")
    return 1


EXAMPLE = {
    "name": "example_bot",
    "unit": "m",
    "notes": "Z up, model faces -Y, +X = model's left (_L).",
    "bounds": {"min": [-0.6, -0.35, 0.0], "max": [0.6, 0.35, 1.9]},
    "part_budget": 1400,
    "style": {
        "palette": {"primary": [0.75, 0.12, 0.1], "secondary": [0.85, 0.85, 0.88]},
        "bevel": 0.012,
        "detail_density": 1.0,
        "language": "boxy industrial mech: chamfered armour plates over dark mechanical frame, exposed pistons at joints",
    },
    "zones": [
        {"id": "torso", "bbox": {"min": [-0.32, -0.25, 1.0], "max": [0.32, 0.25, 1.6]}, "budget": 240,
         "brief": "Chest armour with intake vents, a central glowing core, back pack with exhaust pipes.",
         "anchors": {"neck": [0, 0, 1.6], "shoulder_L": [0.32, 0, 1.48], "waist": [0, 0, 1.0]}},
        {"id": "head", "bbox": {"min": [-0.12, -0.14, 1.6], "max": [0.12, 0.12, 1.88]}, "budget": 120,
         "brief": "Helmet with visor, antennae, side lenses.", "anchors": {"neck": [0, 0, 1.6]}},
        {"id": "arm_L", "bbox": {"min": [0.32, -0.14, 0.75], "max": [0.58, 0.14, 1.6]}, "brief": "Left arm group",
         "anchors": {"shoulder_L": [0.32, 0, 1.48]}},
        {"id": "upper_arm_L", "parent": "arm_L", "bbox": {"min": [0.32, -0.14, 1.15], "max": [0.58, 0.14, 1.6]},
         "budget": 110, "brief": "Shoulder pauldron (big armour block) + upper arm frame + elbow piston.",
         "anchors": {"elbow_L": [0.46, 0, 1.15]}},
        {"id": "forearm_L", "parent": "arm_L", "bbox": {"min": [0.36, -0.12, 0.75], "max": [0.56, 0.12, 1.15]},
         "budget": 130, "brief": "Forearm armour, wrist joint, three-fingered claw hand.",
         "anchors": {"elbow_L": [0.46, 0, 1.15]}},
        {"id": "arm_R", "mirror_of": "arm_L", "bbox": {"min": [-0.58, -0.14, 0.75], "max": [-0.32, 0.14, 1.6]}},
        {"id": "pelvis", "bbox": {"min": [-0.25, -0.2, 0.85], "max": [0.25, 0.2, 1.0]}, "budget": 90,
         "brief": "Hip block with skirt armour plates and hip joints.",
         "anchors": {"waist": [0, 0, 1.0], "hip_L": [0.15, 0, 0.88]}},
        {"id": "leg_L", "bbox": {"min": [0.04, -0.25, 0.0], "max": [0.3, 0.2, 0.88]}, "budget": 220,
         "brief": "Thigh, knee guard, shin with pistons, big boxy foot.", "anchors": {"hip_L": [0.15, 0, 0.88]}},
        {"id": "leg_R", "mirror_of": "leg_L", "bbox": {"min": [-0.3, -0.25, 0.0], "max": [-0.04, 0.2, 0.88]}},
    ],
    "connections": [
        {"a": "torso.neck", "b": "head.neck"},
        {"a": "torso.shoulder_L", "b": "arm_L.shoulder_L"},
        {"a": "upper_arm_L.elbow_L", "b": "forearm_L.elbow_L"},
        {"a": "torso.waist", "b": "pelvis.waist"},
        {"a": "pelvis.hip_L", "b": "leg_L.hip_L"},
    ],
}

BLANK = {
    "name": "model", "unit": "m", "notes": "Z up, model faces -Y, +X = model's left (_L).",
    "bounds": {"min": [-1, -1, 0], "max": [1, 1, 2]}, "part_budget": 1500,
    "style": {"palette": {}, "bevel": 0.01, "detail_density": 1.0, "language": ""},
    "zones": [], "connections": [],
}


def cmd_init(a):
    os.makedirs(os.path.join(a.dir, "zones"), exist_ok=True)
    p = os.path.join(a.dir, "model.json")
    if os.path.exists(p) and not a.force:
        sys.exit(f"{p} exists (use --force to overwrite)")
    data = json.loads(json.dumps(EXAMPLE if a.example else BLANK))
    if a.name:
        data["name"] = a.name
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"wrote {p}" + (" (example spec)" if a.example else ""))
    return 0


def _load(d):
    try:
        return S.load(d)
    except S.SpecError as e:
        sys.exit(f"spec error: {e}")


def cmd_validate(a):
    spec = _load(a.dir)
    errs, warns = S.validate(spec, a.dir, a.strict)
    for e in errs:
        print("ERROR  ", e)
    for w in warns:
        print("warning", w)
    if not errs:
        total = sum(S.budget_of(spec, z["id"]) for z in S.leaves(spec))
        print(f"OK: {len(spec['zones'])} zones, {len(S.build_leaves(spec))} to build, "
              f"{len([z for z in S.leaves(spec) if z.get('mirror_of')])} mirrored, planned parts {total}")
    return 1 if errs else 0


def _zone_status(d, zid):
    mod = os.path.exists(os.path.join(d, "zones", f"{zid}.py"))
    rp = os.path.join(d, "out", "zones", f"{zid}.json")
    rep = json.load(open(rp)) if os.path.exists(rp) else None
    return mod, rep


def cmd_tree(a):
    spec = _load(a.dir)

    def walk(z, depth):
        zid = z["id"]
        b = S.budget_of(spec, zid)
        tag = ""
        if z.get("mirror_of"):
            tag = f"mirror of {z['mirror_of']}"
        elif S.is_leaf(spec, zid):
            mod, rep = _zone_status(a.dir, zid)
            if rep and rep.get("ok"):
                tag = f"built {rep['parts']} parts" + (f", {rep['bounds']['outside_count']} outside bbox" if rep['bounds']['outside_count'] else "")
            elif rep:
                tag = "BUILD FAILED"
            else:
                tag = "module written" if mod else "todo"
        print(f"{'  ' * depth}{zid:<{24 - 2 * depth}} budget {b:>5}  {tag}")
        for c in S.children(spec, zid):
            walk(c, depth + 1)

    for z in spec["zones"]:
        if not z.get("parent"):
            walk(z, 0)
    total = sum(S.budget_of(spec, z["id"]) for z in S.leaves(spec))
    print(f"planned total {total} (target {spec.get('part_budget')})")
    return 0


def zone_contract(spec, z):
    zid = z["id"]
    anchors = {}
    for anc in S.path_of(spec, zid):           # own anchors + inherited from parent groups
        for an in S.zones_by_id(spec)[anc]["anchors"]:
            anchors.setdefault(an, S.resolve_anchor(spec, f"{anc}.{an}"))
    conns = [c for c in spec.get("connections", [])
             if any(c[s].split(".")[0] in S.path_of(spec, zid) for s in ("a", "b"))]
    neigh = []
    for c in conns:
        for s, o in (("a", "b"), ("b", "a")):
            if c[s].split(".")[0] in S.path_of(spec, zid):
                neigh.append({"my_anchor": c[s], "meets": c[o], "at": S.resolve_anchor(spec, c[o])})
    parent_briefs = [S.zones_by_id(spec)[p].get("brief", "") for p in S.path_of(spec, zid)[:-1]]
    return {
        "zone": zid, "path": "/".join(S.path_of(spec, zid)), "budget": S.budget_of(spec, zid),
        "bbox": z["bbox"], "anchors": anchors, "connections": neigh,
        "brief": z.get("brief", ""), "parent_briefs": [b for b in parent_briefs if b],
        "mirrored_by": [m["id"] for m in spec["zones"] if m.get("mirror_of") in S.path_of(spec, zid)],
    }


def cmd_tasks(a):
    spec = _load(a.dir)
    errs, _ = S.validate(spec, a.dir)
    if errs:
        sys.exit("spec has errors; run validate first")
    out = []
    for z in S.build_leaves(spec):
        mod, rep = _zone_status(a.dir, z["id"])
        c = zone_contract(spec, z)
        c["status"] = "built" if rep and rep.get("ok") else ("failed" if rep else ("written" if mod else "todo"))
        out.append(c)
    if a.json:
        print(json.dumps(out, indent=1))
    else:
        for c in out:
            print(f"- {c['zone']:<20} budget {c['budget']:>4}  [{c['status']}]  {c['brief'][:70]}")
    return 0


TEMPLATE = '''"""Zone: {zid}   (path {path})
Budget: {budget} parts   bbox min {bmin} max {bmax}
Anchors (must line up with neighbours):
{anchors}
Connections:
{conns}
Brief: {brief}
{mirror}"""
from hmlib import detail as D


def build(ctx):
    # 1. primary forms (big masses, 5-15 parts) - fill the bbox, respect anchors
    # 2. secondary forms (plates, frames, joints) - split masses with panelize/trim
    # 3. tertiary detail (bolts, vents, greebles, pipes) until ctx.remaining ~ 0
    pass
'''


def cmd_new_zone(a):
    spec = _load(a.dir)
    byid = S.zones_by_id(spec)
    if a.zone not in byid or not S.is_leaf(spec, a.zone) or byid[a.zone].get("mirror_of"):
        sys.exit(f"{a.zone} is not a buildable leaf zone")
    p = os.path.join(a.dir, "zones", f"{a.zone}.py")
    if os.path.exists(p) and not a.force:
        sys.exit(f"{p} exists")
    c = zone_contract(spec, byid[a.zone])
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(TEMPLATE.format(
            zid=a.zone, path=c["path"], budget=c["budget"], bmin=c["bbox"]["min"], bmax=c["bbox"]["max"],
            anchors="\n".join(f"  {k}: {v}" for k, v in c["anchors"].items()) or "  (none)",
            conns="\n".join(f"  {n['my_anchor']} meets {n['meets']} at {n['at']}" for n in c["connections"]) or "  (none)",
            brief=c["brief"],
            mirror=("Mirrored automatically to: " + ", ".join(c["mirrored_by"]) + " (build only this side)\n") if c["mirrored_by"] else ""))
    print(f"wrote {p}")
    return 0


def _print_zone_report(rep):
    if not rep.get("ok"):
        print(f"FAILED {rep['zone']}:\n{rep.get('error')}")
        return
    print(f"zone {rep['zone']}: {rep['budget_use']} parts, {rep['base_faces']} faces, {rep['seconds']}s")
    print("  by kind: " + ", ".join(f"{k} {v}" for k, v in list(rep["by_kind"].items())[:10]))
    b = rep["bounds"]
    if b["outside_count"]:
        print(f"  WARNING {b['outside_count']} parts stick out of the zone bbox; worst:")
        for w in b["worst"]:
            print(f"    {w['part']}  by {w['outside_by_m']} m")
    else:
        print("  all parts inside the zone bbox")
    d = rep.get("detail") or {}
    if d:
        t = d["size_tiers_pct"]
        print(f"  size tiers: large {t['L']}%  medium {t['M']}%  small {t['S']}%  (aim ~3-12 / 20-40 / 50-75)")
        for h in d["hints"]:
            print(f"  hint: {h}")
        for b_ in d["bare_large"]:
            print(f"    bare: {b_['part']} ({b_['attached_parts']} parts on it)")
    if rep.get("render"):
        print(f"  render: {rep['render']}  (views: {rep['render_views']}; magenta = zone bbox + anchors)")


def cmd_build(a):
    args = ["build-zone", os.path.abspath(a.dir), a.zone, "--views", a.views, "--res", str(a.res)]
    if a.render:
        args.append("--render")
    if a.blend:
        args.append("--blend")
    rep, rc = run_blender(args)
    _print_zone_report(rep)
    return 0 if rep.get("ok") else 1


def write_viewer(model_dir, spec, glb_path):
    """Self-contained HTML viewer (three.js from a CDN, model embedded)."""
    import base64
    tpl = open(os.path.join(HERE, "viewer_template.html"), encoding="utf-8").read()
    names = {z["id"]: z["id"] + (" (mirror)" if z.get("mirror_of") else "") for z in S.leaves(spec)}
    glb = base64.b64encode(open(glb_path, "rb").read()).decode()
    title = spec.get("name", "model")
    out = os.path.join(model_dir, "out", f"{title}_viewer.html")
    html = (tpl.replace("__NAMES__", json.dumps(names, ensure_ascii=False))
               .replace("__TITLE__", title).replace("__GLB__", glb))
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    return out


def cmd_assemble(a):
    args = ["assemble", os.path.abspath(a.dir), "--views", a.views, "--res", str(a.res)]
    if a.render:
        args.append("--render")
    fmts = [x for x in a.export.split(",") if x]
    want_html = "html" in fmts
    fmts = [x for x in fmts if x != "html"]
    if want_html and "glb" not in fmts:
        fmts.append("glb")
    if fmts:
        args += ["--export", ",".join(fmts)]
    if a.only:
        args += ["--only", a.only]
    rep, rc = run_blender(args)
    tgt = rep.get("target")
    print(f"assembled {rep['model']}: {rep['total_parts']} parts" + (f" (target {tgt})" if tgt else "")
          + f", {rep.get('base_faces', 0)} faces, {rep['seconds']}s")
    for zid, z in rep["zones"].items():
        flag = f"  {z['outside']} outside bbox" if z["outside"] else ""
        t = z.get("tiers") or {}
        tiers = f"  L/M/S {t.get('L')}/{t.get('M')}/{t.get('S')}%" if t else ""
        bare = f"  {z['bare']} bare large" if z.get("bare") else ""
        print(f"  {zid:<20} {z['parts']:>5}/{z['budget']}{tiers}{bare}{flag}")
    for zid, e in rep["errors"].items():
        print(f"  ERROR {zid}: {e}")
    d = rep.get("detail") or {}
    if d:
        t = d["size_tiers_pct"]
        print(f"size tiers (per zone, summed): large {t['L']}%  medium {t['M']}%  small {t['S']}%")
        for h in d["hints"]:
            print(f"hint: {h}")
    if rep.get("render"):
        print(f"render: {rep['render']} (views: {rep['render_views']})")
    for e in rep.get("exports", []):
        print(f"exported: {e}")
    if want_html:
        spec = _load(a.dir)
        glb = os.path.join(a.dir, "out", f"{spec.get('name', 'model')}.glb")
        if os.path.exists(glb):
            print("exported: " + os.path.relpath(write_viewer(a.dir, spec, glb), a.dir)
                  + "  (open in a browser: orbit, views, explode, zone toggles)")
    return 0 if not rep["errors"] else 1


def main():
    p = argparse.ArgumentParser(prog="hm.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor")
    s = sub.add_parser("init"); s.add_argument("dir"); s.add_argument("--name"); s.add_argument("--example", action="store_true"); s.add_argument("--force", action="store_true")
    s = sub.add_parser("validate"); s.add_argument("dir"); s.add_argument("--strict", action="store_true")
    s = sub.add_parser("tree"); s.add_argument("dir")
    s = sub.add_parser("tasks"); s.add_argument("dir"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("new-zone"); s.add_argument("dir"); s.add_argument("zone"); s.add_argument("--force", action="store_true")
    s = sub.add_parser("build"); s.add_argument("dir"); s.add_argument("zone"); s.add_argument("--render", action="store_true")
    s.add_argument("--views", default="front,left,iso"); s.add_argument("--res", type=int, default=512); s.add_argument("--blend", action="store_true")
    s = sub.add_parser("assemble"); s.add_argument("dir"); s.add_argument("--render", action="store_true")
    s.add_argument("--views", default="front,left,iso,iso_back"); s.add_argument("--res", type=int, default=640)
    s.add_argument("--export", default=""); s.add_argument("--only", default="")
    a = p.parse_args()
    fn = {"doctor": cmd_doctor, "init": cmd_init, "validate": cmd_validate, "tree": cmd_tree, "tasks": cmd_tasks,
          "new-zone": cmd_new_zone, "build": cmd_build, "assemble": cmd_assemble}[a.cmd]
    sys.exit(fn(a))


if __name__ == "__main__":
    main()
