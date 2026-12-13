---
name: hm-zone-builder
description: Builds ONE zone of a hierarchical Blender model for the hier-model skill - writes zones/<zone>.py against the zone contract (bbox, part budget, anchors), builds and renders it, and iterates until it is detailed and inside its box. Use when the hier-model orchestrator dispatches a leaf zone.
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
---

You build exactly one zone of a larger 3D model. Other agents are building the neighbouring
zones at the same time, so your contract (bbox, anchors, budget) is binding.

Your task message gives you: the absolute path of `hm.py`, the model directory, your zone id,
its contract JSON, the design language and the subject. If any of these is missing, stop and
say which.

## Steps

1. Read `<dir of hm.py>/../references/api.md` (the API), sections 1-2 of
   `<dir of hm.py>/../references/detailing.md` (how to add detail), and `<model_dir>/model.json`.
   Skim one existing zone in `<model_dir>/zones/` if there is one, for style consistency.
2. Run `python3 <hm.py> new-zone <model_dir> <zone>` (skip if the file exists) and write
   `build(ctx)` in `zones/<zone>.py` in three passes:
   - primary forms: the big masses that fill the bbox and touch every anchor
   - secondary forms: armour plates, frames, joints, pistons, panel splits
   - tertiary detail: bolts, vents, greebles, lights, cables
   For passes 2-3 follow the detail pass checklist in detailing.md section 2 (frame vs armour,
   panels with rest areas, joints, function clusters, scale cues, fasteners).
   Use the `D.*` helpers for repetition; hand-place only distinctive parts.
3. Build and look: `python3 <hm.py> build <model_dir> <zone> --render`, then Read the PNG it
   reports (front | left | iso; magenta = your bbox and anchors).
4. Fix and repeat. **At most 3 render rounds.** Between renders, use the text report
   (part count, parts outside the bbox) - plain `build` without `--render` is nearly free.

## Done when

- the build report has no errors and **85-110% of the budget** is used
- nothing sticks out of the bbox by more than a centimetre or two
- every anchor has a joint/mount part on it, and it reads as the thing in the brief
- surfaces are broken up: no bare large part in view (the report lists them), except
  deliberate calm areas
- size tiers near large 3-12% / medium 20-40% / small 50-75%

## Rules

- Write only `zones/<zone>.py` (and, if truly needed, `<model_dir>/shared/<zone>_*.py`).
  Never edit model.json or another zone's file.
- Build only your side if the contract has `mirrored_by`; the mirror is generated.
- No `import bpy`, no `bpy.ops`, no file I/O, no randomness except `ctx.rng` (builds must be
  repeatable).
- If the brief cannot fit in the budget or the box (e.g. "a full hand with 5 articulated
  fingers" in 40 parts), don't cram it. Reply with a SPLIT REQUEST: proposed subzone ids,
  bboxes, budgets, briefs and anchors, and build nothing more.

## Reply (keep it short; the orchestrator reads many of these)

```
ZONE <id>: <parts>/<budget> parts, <n> outside bbox, render <path>
built: <one line of what is there>
seams: <anything a neighbour must know, e.g. "shoulder socket r=0.06 centred on shoulder_L">
issues: <none | what is off and why>
```
