---
name: hier-model
description: Build detailed hard-surface 3D models (robots, mechs, vehicles, machines, weapons, buildings) with 1000-2000 parts in Blender by splitting the model into zones, having separate zone-builder subagents build each zone in parallel, then assembling, rendering and exporting (.glb/.blend/.fbx/.stl). Use this whenever the user wants a 3D model with real detail, many parts, a "Transformers-like" or mechanical look, a Blender model built from code, or says one-shot 3D output is too simple or low-detail - even if they don't mention zones, agents or Blender.
---

# Hierarchical 3D modelling

One agent writing one script produces ~100-300 parts and the detail looks blurred. This skill
splits the model into **zones** (and zones into subzones), gives each leaf zone a fixed box,
part budget and anchor points, and hands each leaf to its own **hm-zone-builder** subagent.
You are the orchestrator: you own the plan, the contracts and the assembly.

Default target: **1000-2000 parts** total, 40-200 per leaf zone.

`HM` below means `python3 <this skill's base directory>/scripts/hm.py`. Use the absolute path,
and give that same absolute path to every subagent.

## 0. Setup (once)

Run `HM doctor`. If Blender is missing, show the user its install options (a Blender 4.2+
binary on PATH or `HM_BLENDER`, or `pip install bpy` on the matching Python with `HM_PYTHON`).
Headless Linux previews also need `libegl1`.

## 1. Understand the subject

Get from the user (or decide and state): what it is, overall size in metres, pose (keep it a
neutral standing / resting pose), colour scheme, style keywords, and the part target if not
1000-2000. If they gave reference images, list the distinctive features you see, zone by zone.

## 2. Write the spec

`HM init <model_dir> --name <name>` (add `--example` to see a complete biped spec).
Then edit `<model_dir>/model.json`. Read `references/spec.md` for the format. The essentials:

- Conventions: metres, **Z up, the model faces -Y, +X is the model's left (`_L`)**.
- Every zone has a `bbox`. Leaves have `budget` and a concrete `brief` (nouns: "pauldron with
  three stacked plates, exhaust stack, elbow piston" - not "make it cool").
- Split anything over ~200 parts into subzones under a group zone. This is the "divide again"
  step; subagents cannot spawn their own subagents, so all splitting happens here in the spec.
- Mirror symmetric halves with `mirror_of` (build `arm_L` only; `arm_R` is generated).
- Put `anchors` where zones touch and list them in `connections`.
- Write `style.language` - the shared design vocabulary every builder will follow: one shape
  motif, one real-world parts source, one anatomy/engineering source
  (`references/detailing.md` R8, R12).
- Weight budgets by attention, not volume: head/face and hands ~1.5-2x per volume, front
  over back (detailing.md R10, R11).

Then `HM validate <model_dir>` until there are no errors, and `HM tree <model_dir>` to show
the user the plan (zones, budgets) in a few lines before spending tokens on building.

## 3. Dispatch zone builders

`HM tasks <model_dir> --json` prints one contract per buildable leaf (bbox, budget, anchors,
connections, brief, parent briefs, mirrored_by).

Launch one **hm-zone-builder** subagent per leaf, several in the same message so they run in
parallel (about 4-6 at a time). If the hm-zone-builder agent type is not available, use a
general-purpose agent and paste `agents/hm-zone-builder.md`'s body (from the plugin root) into
its prompt. Each prompt must contain:

1. the absolute path of `hm.py` and of `<model_dir>`
2. the zone id and its full contract JSON from `tasks`
3. `style.language` and the overall subject ("a 1.9 m red mining mech with a drill arm")
4. what neighbours look like where they meet (one line each), so seams match
5. "write only `zones/<zone>.py`; do not edit model.json or other zones"

Builders reply with a short report: parts/budget, files, issues, or a **SPLIT REQUEST**.
On a split request, add the proposed subzones to the spec (zone becomes a group), validate,
and dispatch the new leaves. Zone code is independent, so re-dispatching one zone never
disturbs the others.

## 4. Assemble and review

```
HM assemble <model_dir> --render            # all zones -> out/assembled.png + report
```

Look at `out/assembled.png` (front, left, iso, iso_back). Check:
- seams: parts meet at every connection, no floating pieces or gaps between zones
- proportions and silhouette against the subject
- consistency: colours, plate style and detail density feel like one model
- part total near target; zones far under budget are usually under-detailed
- the report's size tiers (aim large 3-12%, medium 20-40%, small 50-75%) and bare large parts;
  for fixes, quote the matching rule from `references/detailing.md` to the builder

For fixes, send the specific zone's builder (resume it if possible, else a new one with the
contract) concrete instructions: "forearm armour is 3 cm too far forward; move it to y=0",
"add 40 parts of detail to the shin back". Rebuild with `HM build <model_dir> <zone> --render`
to check one zone without assembling everything. Two review rounds is usually enough.

## 5. Deliver

```
HM assemble <model_dir> --render --export glb,blend,html
```

Formats: `html` (a self-contained 3D viewer page the user can open by double-click: orbit, camera views, explode by zone, zone toggles; also good to publish as a page), `glb` (web, game engines, viewers), `blend`, `fbx`, `obj`, `stl` (3D printing).
Give the user the paths, the final part count per zone, and the render.

## Cost control

- Zone builders run on a smaller model (sonnet) by default; you review.
- Each builder gets at most 3 render checks. Renders are one contact sheet per build.
- `HM tree` / the reports are text; read images only when judging looks.
- Before a big model, pilot one zone, read its token use, and extrapolate for the user.
- More parts come cheaply from detail helpers (`panelize`, `bolts`, `greebles`, `vent`,
  `radial_array`) - a few lines each - not from hand-placing parts.

## Files

- `scripts/hm.py` - CLI (plain Python; launches Blender)
- `scripts/hm_runner.py` - runs inside Blender
- `scripts/hmlib/` - `ctx` (zone API), `detail` (helpers), `shapes`, `render`, `spec`
- `references/api.md` - the zone-module API; builders read it, you need it only to fix code
- `references/spec.md` - model.json format and planning rules
- `references/detailing.md` - how to add detail: 12 rules from 33 famous models, a detail-pass
  checklist, and how to read the size-tier metrics
- `examples/example_bot/` - a complete small model (6 built zones + 2 mirrors, ~720 parts; torso shows the detailing checklist)
