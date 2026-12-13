# Detailing guide: what famous models teach about adding detail

Distilled from 33 well-known models (film VFX robots, studio miniatures, mecha designs,
CG test models), using their Wikipedia articles. Facts marked (≈) came from a
summarised part of the article: treat them as approximate.
Use these as **techniques**. Never copy a specific copyrighted design (its name, look or
characteristic silhouette) unless the user owns it.

## Contents
1. The 12 rules (with the hmlib recipe for each)
2. Detail pass checklist (what to do, in order, for one zone)
3. Case notes: 33 models and the lesson from each
4. Reading the build report's detail metrics

---

## 1. The 12 rules

### R1. Size hierarchy: few large, more medium, many small
Hard-surface work reads as "detailed" when there are three clear size tiers. The Driller in
*Transformers: Dark of the Moon* had over 70,000 parts versus about 10,000 for Optimus
Prime (≈). Most of that count is small pieces on top of a readable large silhouette.
**Recipe:** large forms are 3-12% of parts, medium 20-40%, small 50-75%. `hm.py build`
prints these tiers. Large = primitives; medium = `panelize`, `chamfer_plate`, `hatch`,
`vent`, `piston`; small = `bolts`, `indicator_row`, `kitbash`, `greebles`, `rivet_line`.

### R2. Start simple, then add relief detail
Many Star Wars ship models "began as simple shapes" and got greebles from commercial
model kits (Greeble). Joe Johnston's Falcon was a simple base form, "detailed with various
kit parts" (Millennium Falcon). **Recipe:** pass 1 is 5-15 primitives only. Render. When the
silhouette is right, add detail. Never detail a form you might still move.

### R3. Detail implies function
Greebles "imply mechanical function without necessarily having any real purpose" (Greeble).
Random noise reads as noise; clusters that look like valves, tanks, junction boxes and pipe
runs read as machinery. **Recipe:** prefer `kitbash` (2-4-part assemblies that look like
components) over `greebles`. Connect things: run a `pipe` or `cable_bundle` from a `tank` to a
joint, put a `hatch` where a person would service it, put `vent` near heat (engines, joints).

### R4. Detail creates scale
Greebles "may also serve to create an illusion of scale" (Greeble). ILM put "additional hull
details" on the 91 cm Star Destroyer instead of building it bigger; the 2.6 m version had
internal lights "to provide a better sense of scale" (Star Destroyer). **Recipe:** small
repeated human-scale items make a big object feel big: `ladder`, `hatch`, `indicator_row`,
`hazard_stripes`, `rivet_line`, small `light`s. The smaller the detail relative to the form,
the larger the form looks. Keep at least one item of "human" size per zone.

### R5. Layer: frame first, armour on top
Gunpla Perfect Grade kits use "body on frame": separate exterior panels on an articulated
internal frame, and some kits build in phases: bare frame, then metal detail, then armour
(Gunpla, ≈). Iron Man's Hulkbuster is described as a shell over the standard suit (≈).
Revenge of the Fallen's Sentinel Prime had "a more complex frame and a greater number of
plates" (≈). **Recipe:** build a `dark` core/frame, put `primary` plates over it with small
gaps so the frame shows at joints and edges. Use `layered_plates` for stacked armour and
`truss` / `ribs` where the frame is exposed.

### R6. Break big surfaces into panels with seams
Gunpla finishing names "panel lining" and "panel line scribing". The original Enterprise
had a painted "Aztec" pattern to suggest interlocking panels (USS Enterprise, ≈).
**Recipe:** no plain face larger than about 1/4 of the zone. `panelize` (gaps = panel lines),
`chamfer_plate` with cut corners, `trim` along edges, or `hazard_stripes`/colour blocks.
The build report lists "bare large parts" so you can find the plain faces.

### R7. Leave rest areas (contrast between busy and calm)
The Enterprise hull was kept smooth "with a sense that the ship's components were serviced
from inside", and the design "very simple, but immediately identifiable" (USS Enterprise).
The GM keeps the Gundam silhouette but "cuts away ornamental features" (Gundam).
**Recipe:** detail is not spread evenly. Concentrate it at joints, edges, the face/head, the
weapon and the chest; keep 20-30% of the visible area as clean panelled plates. Calm areas
make busy ones look busier.

### R8. Use real-world parts as the vocabulary
*Transformers* (2007): Bay rejected "boxy" designs and asked for "more car parts" (≈); each
robot is built around a real vehicle (Peterbilt 379, Camaro, Mack Granite). Devastator was
assembled from construction vehicles (≈). Pacific Rim's Jaegers took shape language from Art
Deco towers, a T-series tank and a Land Rover (≈). Kits for Star Wars/2001/Star Trek ships used
"tank, speedboat and car kits" (Kitbashing). **Recipe:** decide the real-world source of the
design language in `style.language` ("truck parts: grilles, wheels, windscreen panels,
exhaust stacks") and use matching helpers: `wheel`, `tank`, `vent` (grille), `light`,
`pipe` (exhaust), `treads`.

### R9. Joints need many small visible parts
"Turning a wrist required 17 visible parts" (Transformers 2007, ≈). Gunpla joints use ball and
socket pivots, poly-caps and "doubly-articulated" hinges, with trim panels sliding over the
bend (Gunpla). Evangelion's movement was imagined as bundles of wires contracting like
muscles (Evangelion). **Recipe:** every joint gets: a socket (`tube` or `sphere`), a `hinge`
or ring of bolts (`bolt_ring`), one or two `piston`s or a `cable_bundle` spanning the joint, and
an armour plate that overlaps it. Budget 10-25 parts per major joint.

### R10. The face and focal points get the most pieces
In Revenge of the Fallen, "The heads had to be designed with more pieces in order to express
emotions" (≈). Bay preferred "Rubik's Cube"-like mechanical faces to a liquid-metal face (≈).
ED-209 has no eyes, deliberately, to be less sympathetic (ED-209). **Recipe:** in the spec,
give the head and hands 1.5-2x the budget per volume of the limbs. Faces are made of many
small plates (`layered_plates`, `chamfer_plate`) around one strong feature (visor, `lens`).

### R11. Detail where the camera looks
The Return of the Jedi Death Star model only had its front side completed (Death Star). The
11-foot Enterprise was filmed only from one side and some details were only on that side.
Dark of the Moon's effects "had to be designed for 3D" (≈). AT-ST was made "more detailed"
for closer shots (Walker). **Recipe:** spend most of the budget on the front and 3/4 views:
roughly front 50%, sides 30%, back 20%. Distant or hidden faces get panels, not bolts.

### R12. Shape language from one strong idea, then animal or engineering logic
ED-209's designer drew on killer whales and an A-7 Corsair (ED-209). AT-AT motion was studied
from elephants (Walker). Gipsy Danger came from Art Deco towers; Pacific Rim designers mixed
outlandish shapes with "real animal anatomy" (≈). Metal Gear's design premise: "for a tank to
be perfect, it needs legs" (Metal Gear). Samurai armour influenced Gundam (Gundam), Transformers
(≈) and Iron Man's Silver Centurion (Iron Man's armor). **Recipe:** write one sentence of
shape language plus one source of anatomy/engineering into `style.language`. Every zone
builder repeats the same motifs (for example a chamfered corner, a V-crest, a stripe colour).

---

## 2. Detail pass checklist (one zone)

After the primary forms are right (R2):

1. **Frame vs. armour** (R5): which parts are `dark` frame, which are `primary`/`secondary`
   plates? Leave gaps so the frame shows.
2. **Panel the big faces** (R6): `panelize` or `chamfer_plate`/`layered_plates` on every
   face larger than about 1/4 of the zone. Leave 20-30% calm (R7).
3. **Joints** (R9): socket + hinge/bolt ring + piston or cables + overlapping plate.
4. **Function clusters** (R3, R8): 2-4 clusters per zone, each a believable component:
   tank + pipe to a joint, vent block near heat, hatch with handle, sensor/lens cluster.
5. **Scale cues** (R4): at least one of `ladder`, `hatch`, `indicator_row`,
   `hazard_stripes`, small `light`s.
6. **Small fasteners** (R1): `bolt_border` on plates, `bolt_ring` on round parts, `rivet_line`
   along seams. This is where most parts come from.
7. **Check the report**: size tiers near 3-12 / 20-40 / 50-75, no bare large parts in view,
   budget 85-110%. Then render.

Rough share of a zone's budget: primary 5%, armour/panels 25%, joints 15%,
function clusters 20%, scale cues 5%, fasteners 30%.

---

## 3. Case notes (33 models)

| # | Model (source article) | Fact | Lesson → recipe |
|---|---|---|---|
| 1 | Optimus Prime, Transformers 2007 | about 10,000 parts (≈, DOTM article); truck parts visible on the robot | R8: vehicle parts as armour → `wheel`, `vent` grille, `light`, `pipe` exhaust |
| 2 | Wrist of a 2007 Transformers robot | "Turning a wrist required 17 visible parts" (≈) | R9: joints are part-dense |
| 3 | Ironhide's guns, 2007 | about ten thousand parts each (≈) | R10: focal props get huge budgets |
| 4 | Bumblebee, 2007 | Camaro alt mode; design changed significantly from the cartoon | R8: one clear real-world source |
| 5 | Driller, Dark of the Moon | over 70,000 parts (≈), the user's reference | R1: count comes from small tiers |
| 6 | Sentinel Prime, Dark of the Moon | more complex frame and more plates for expressiveness (≈) | R5: frame + many plates |
| 7 | Devastator, Revenge of the Fallen | combined from construction vehicles, each a body section (≈) | zones = sub-machines; each zone has its own real-world source |
| 8 | Robot heads, Revenge of the Fallen | heads designed "with more pieces in order to express emotions" (≈) | R10 |
| 9 | Megatron (films) | jet, flying tank, then a Mack truck | R8 |
| 10 | 2007 design brief | Bay rejected boxy designs, wanted more car parts and "Rubik's Cube"-like faces (≈) | R6, R10: break boxes into many plates |
| 11 | Gipsy Danger, Pacific Rim | Art Deco tower shapes (≈) | R12: one architectural motif |
| 12 | Cherno Alpha, Pacific Rim | T-series tank shape and paint plus a silo (≈) | R8, R12 |
| 13 | Striker Eureka, Pacific Rim | likened to a Land Rover (≈) | R8 |
| 14 | Millennium Falcon (5 ft model) | simple base, "detailed with various kit parts"; the ESB model got different greebles | R2, R3 |
| 15 | Star Destroyer (91 cm) | ILM added hull details instead of enlarging it | R4 |
| 16 | Star Destroyer (259 cm) | internal lighting "to provide a better sense of scale" | R4: `light`, `indicator_row` |
| 17 | Executor | built with over 150,000 individual lights | R4: tiny repeated lights read as vast scale |
| 18 | Death Star | trench came from a model that did not fit together; only the front of the RotJ model was finished | `trench`; R11 |
| 19 | X-wing | built around a hollow core (surgical tubing) for lights and motors; markings identify pilots | R5 core first; markings = `hazard_stripes` |
| 20 | AT-AT / AT-ST | models 6-50 cm; movement studied from elephants; AT-ST more detailed for closer shots | R12, R11 |
| 21 | Discovery One (2001) | a 54 ft model so focus would not betray the scale | R4: detail size must be tiny relative to form |
| 22 | USS Enterprise (11 ft model) | smooth hull "serviced from inside"; detail only on the filmed side; "Aztec" paint suggests panels | R7, R11, R6 |
| 23 | Greebles (Star Wars, Babylon 5, 2001) | "greeblies", "nurnies", "wiggets": relief detail that implies function and scale | R3, R4: `kitbash` |
| 24 | Kitbashing (Thunderbirds, Star Trek, 2001, Star Wars) | details from tank, speedboat and car kits; parts cut and filed to fit | R8: `kitbash` assemblies |
| 25 | RX-78 Gundam | samurai-styled design; the GM drops ornaments but keeps the shape | R7, R12 |
| 26 | Gunpla kits | body on frame; ball joints, poly-caps, sliding trim panels; panel lining | R5, R6, R9 |
| 27 | Evangelion | built as "a giant barely under the control of humankind"; wire bundles contract like muscles | R9: `cable_bundle` across joints |
| 28 | ED-209 | killer whale + A-7 Corsair; backwards knees; no eyes; model scaled from cross-sections | R12; plan by cross-sections = zones by bbox |
| 29 | Iron Man armour | samurai motifs; modular shell over a base suit; repulsors double as cameras | R5, R3 (one part, two functions) |
| 30 | Metal Gear REX / RAY | "a tank ... needs legs"; realism was the contest criterion; open cockpit as a "character flaw" | R12: one deliberate asymmetric weakness |
| 31 | Batmobile (Tumbler) | "a cross between a Lamborghini and a tank" (≈); bat motif via tail fins | R12: two sources blended |
| 32 | Utah teapot | saddle points, a hole, self-shadowing; the team liked the 4:3 vertically stretched version | proportions can be pushed; test renders reveal shape |
| 33 | Stanford bunny (69,451 tris), dragon (871,414 tris), Suzanne (500 faces), Cornell box | scanned or measured test objects; normal maps bake a 78,642-tri model onto 768 tris | parts ≠ polygons: we spend budget on parts, the bevel modifier adds smoothness for free |

---

## 4. Reading the build report's detail metrics

`hm.py build` and `hm.py assemble` print:

```
size tiers: large 8%  medium 31%  small 61%  (aim ~3-12 / 20-40 / 50-75)
hint: 2 large parts are bare: panelize/layer them or add a cluster of detail
  bare: torso.box.0003 (1 parts on it)
```

- **Tier** = square root of a part's largest face area relative to the zone's largest
  dimension: large ≥ 25%, medium ≥ 7%, small below.
- **Bare large part** = a large part with few parts touching or inside its bounds. Fix it with
  `panelize`, `chamfer_plate`/`layered_plates`, `kitbash`, `hatch` or `vent` on its visible
  faces, or accept it as a deliberate rest area (R7) if it is on the back or hidden.
