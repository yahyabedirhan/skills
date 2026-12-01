# Kind: car

Build one real car that reads as a photograph of that exact car, closed and open and close up, and, when the brief asks, in its world and drivable in a game.
This file is the car's entry: its parameters, its stages with a checklist each, its bar and its exits.
The car references it points to hold the detail of each stage.

Two failures recur.
The first is the **carved blob**: a body fitted to silhouettes until the shape score is high.
It scores above 94 and looks 3D-printed, with no wheels in its arches and no panel gaps.
A real **base model**, improved, beats it in one pass.
The second is the **wrong car**: a fine model of another generation, facelift or trim.
No look pass hides a wrong bumper, so settle the car's identity before anything is downloaded.

A bus, a van or another long vehicle walks this kind too.
Its own rows are in the car references, each marked as a **long vehicle**.

The **visual gate** is the judge.
A score reports proportions and regressions, and it never decides that a car is good.
Where this file and the core framework disagree, this file decides for a car; 'What a car changes in the core' lists each point.

## Parameters

- `<bar-car>`: a finished car that the user accepted as the quality bar, with its review shots. It is the Brief's quality benchmark for a car. When none: this car is the first, so line 8 of 'The bar' is left out, the beside-the-bar sheet has two columns, the car and its photo, and the car becomes `<bar-car>` when the user accepts it.
- `<car-kit>`: the folder of shared car tools, with the fixes proven on earlier cars. When none: copy this skill's `scripts/car/` to `_tools/car-kit/` beside the car projects.
- `<leap-agent>`, `<polish-agent>`, `<scout-agent>`: the agents of 'Model routing'. When none: this session does every stage itself.

## Stages

A car walks the core framework with these stages, one car at a time, each car in its own project:

```text
Identity → References → Base model → Build → Look → Review → Passes ⟲ → Game-ready → Delivery
```

| Car stage | Core stage | Product |
|---|---|---|
| Identity | Brief | `brief.md` with the identity card and the car's brief fields; the dimensions in the facts. |
| References | References | The photo set and its manifest; a drawing as a measuring fact. |
| Base model | Plan | `references/base-models.md`: the chosen base, its checks and each difference's decision. |
| Build | Blockout | The placed, split car with pivots, and its checks without a render. |
| Look | Passes, materials | The look rules in the facts; plates and livery. |
| Review | Scorecard and Checkpoints | A checkpoint with the four sheets and a verdict. |
| Passes | Passes | One checkpoint per render job. |
| Game-ready | Delivery, for a game | The rigged glTF and the drive test's record. |
| Delivery | Delivery and Journal | The delivered file, its measures, the in-world shots, the journal and the handoff. |

Base model through the first Review is the car's **leap**: one run that takes the car from a base to near the bar.

### The car's brief fields

Add these to the Brief, and ask the user once, together, for the ones the request leaves open, each with your default:

- **Identity:** the facelift, the body style, and the trim and colour when the user has a wish.
- **Quality level:** hero.
- **Drivable:** whether a player enters and drives the car, and in which game engine. When no: skip Game-ready.
- **World:** the scene the car goes into, and whether it must read at night. When none: skip line 9 of 'The bar' and the in-world shots. When night: read `night-readiness.md`.
- **Brands and plates:** whether the maker's badges may show; the plate is always an invented number.
- **Accounts and bases:** which model libraries the user is signed in to, and whether a base with a provenance gap may be used.
- **`<bar-car>` and `<car-kit>`:** where they are, when they exist.

### What a car changes in the core

- **The judge:** the visual gate on the review sheets decides every pass. A score is optional, so the scorecard's views, noise bands and keep rule apply only when the car is scored; unscored, a fix is kept or reverted by eye on its own region.
- **The checkpoint:** the four sheets, a before-and-after crop per fix and `notes.md`; a score table and diagnosis maps only when scored.
- **The verdict:** one of pass, near, mid or far. Pass is the core's pass; the other three are a fail with its distance.
- **The plateau:** three passes that change nothing a person sees, in place of the score's plateau.
- **A pass:** several fixes may share one render job when their regions do not overlap.
- **Photos:** at least 1,600 px on the long side, or the largest size the market's main listing sites serve when that is smaller, such as arabam.com's 1440 × 1080; each manifest row also records the licence and the identity the photo shows.
- **Facts:** `facts.md` records each fact with its source, and `facts.json` holds the values the tools read.

Each stage ends on its checklist.
Go on only when every line holds, and go back when a later stage exposes a gap.
No pass count and no time limit ends the pass loop; only the bar or a blocker for the user ends it.

## The bar

A car passes when a person who knows the car accepts every review shot as that car.
Each line is judged on the sheets, never on a score:

1. **Closed:** four round wheels with tyres and rims stand in their arches; the glass sits flush in its frames; the surfaces are clean, with no fins, steps, slivers, dents or specks; the panel gaps run where the car has them.
2. **Detail as geometry:** the lamps with their inner parts, the grille, the badges, the mirrors, the handles and the wipers are modelled, not painted on.
3. **Light:** the paint, the glass and the chrome mirror the street; the tyres read as rubber and not as black discs.
4. **Open:** the doors, the bonnet and the boot open on their hinges onto an interior.
5. **Identity:** the generation, the facelift and the trim match the photos, and every accepted difference is listed.
6. **Text:** the plates and any livery read as real, in the real layout.
7. **Close views:** the grille, a headlamp and a wheel hold up at close range.
8. **Beside the bar:** on the beside-the-bar sheet, the car stands level with `<bar-car>` in every row. Left out for a fleet's first car.
9. **In its world:** the car reads right where it is used, by day, and by night when the brief asks. Left out when the brief names no world.

The user's verdict on the beside-the-bar sheet is final.
A car whose brief says drivable must also pass the exit of 'Game-ready'.

## Stage checklists

### Identity

Write the car's identity card before any search: make, model, generation, facelift, body style, trim, market, colour and variant, each with its source, and the published dimensions.
[car-references.md](car-references.md) > 'The identity card' has the fields and how to settle each.

- [ ] Every field of the identity card has a value and a source, or is marked as a Gap with the stand-in the model uses.
- [ ] The card names the visible marks that tell this generation, facelift and trim from its neighbours.
- [ ] The published dimensions are in the facts: length, width, height, wheelbase, tracks, overhangs and tyre size.

### References

Collect at least 10 photos of the closed car on the card from different angles, and the close-ups, open and interior shots on top, before any modelling.
[car-references.md](car-references.md) > 'The photo set' lists the views and the sources.

- [ ] At least 10 photos of the closed car match the identity card in generation, facelift and trim.
- [ ] The set covers the front, the rear, both sides, the four three-quarters, a high view, close-ups of a headlamp, a tail lamp, the grille and a wheel, and the doors, bonnet and boot open.
- [ ] A variant has its own photos: a taxi's paint, roof sign, door markings and plate.
- [ ] The manifest records each photo's source, licence, date and what it shows.
- [ ] A dimensioned drawing or blueprint is saved as a measuring fact.

A car with fewer photos is not built yet: collect more, or report the gap to the user.

### Base model

Search every source for a published model of the exact car, and pass it through the identity, quality and licence checks before any build work.
[car-references.md](car-references.md) > 'The base model' has the sources, the checks and the donor route for a car with no base.

- [ ] The search covered every source named above, and each candidate is recorded with its previews.
- [ ] The chosen base matches the identity card, and each difference is listed with a decision: accept as a planned pass, or reject the base.
- [ ] The base is a modelled car with separate panels, not a generated blob or a scan.
- [ ] Its source, author, licence, provenance, triangle count and download date are recorded.
- [ ] When no base passes: the user knows, and the donor route in the reference is chosen.

### Build

Turn the base into an assembly of real parts on real hinges, in the car frame, at the published size, and check it without a render.
[car-build.md](car-build.md) has the steps, the parts and pivots, the wheels, the interior and the checks.

- [ ] The car stands in the car frame, and its length, wheelbase and height match the facts within 1 %.
- [ ] Each door, the bonnet and the boot lid or tailgate is its own part, pivoted on its hinge line, with its open angle.
- [ ] Each wheel is its own part on its axle, with a tyre and a rim as separate materials.
- [ ] An open door shows an interior: seats, a dashboard and a steering wheel, at least in simple form.
- [ ] A ray-cast from the review cameras finds no back-facing hit on the outside surface.
- [ ] The material map of each review view shows the right class on every panel.

### Look

Give every material class its photographed look, one rule per class, then add the plates, and the livery of a variant.
[car-look.md](car-look.md) has the classes with their starting values, the paint palette, plates by country, liveries and text.

- [ ] Every material of the base maps to one class rule, and no material keeps the base's own look by accident.
- [ ] The paint colour, the rim finish and the lamp colours come from the photos of this trim.
- [ ] No dark part has a base colour under 0.02, and dark parts were checked brightened.
- [ ] Both plates show an invented number in the country's real layout and typeface, and read from outside.
- [ ] Every text face reads the right way from both sides.

### Review

Render the review set in one render job, lay out the four sheets, and judge the car against the bar.
[car-review.md](car-review.md) has the shots, the street scene, the sheets, the verdict words and what a score can say.

- [ ] One job rendered the closed shots, the open shots and the close views, path-traced in the street scene.
- [ ] The review sheet, the close sheet, the side-by-side with the photos and the **beside-the-bar sheet** are saved in the checkpoint.
- [ ] The verdict is written as one word (pass, near, mid or far) with every fault listed by region.
- [ ] A fresh agent that did not build the car judged the sheets, and its faults are in the list.

### Passes

Close the gap to the bar one pass at a time, the fault a person sees first on the beside-the-bar sheet before the others.
[car-passes.md](car-passes.md) has the loop, the fault table with each fault's cause and cure, plateaus, the shared kit and its tools.

- **One cause per region.** A render job may hold several fixes when their regions do not overlap, and each fix is judged on its own region and kept or reverted alone.
- **Diagnose before you fix.** A fault on a part's outline is geometry; a fault only in its shading is the shader or the normals.
- **Put a proven fix into `<car-kit>` before the next car's job.**

The loop ends only in two ways:

1. **The bar:** every line of 'The bar' holds, and the user accepts the beside-the-bar sheet.
2. **A blocker only the user can lift,** such as no base model, too few photos or an account: report it with what is needed, and go on with every part that is not blocked.

A plateau does not end it: change the technique, as [car-passes.md](car-passes.md) > 'Plateaus' says, report, and go on.

### Game-ready

Make the car drivable: a player walks up to the driver's door, gets in, and drives it through the city in first and third person.
Run this stage after the car passes the bar, because a rig on a model that still changes is rework.
[game-ready.md](game-ready.md) has the rig, the collision pieces, the mass, the levels of detail, the driver's nodes, the lights, the export and the drive test, with the node names every vehicle shares.

- [ ] Each wheel has its own pivot at the hub and a spin axis along the axle; each front wheel also has a steer pivot on its kingpin line.
- [ ] The suspension travel of each axle is recorded, and each wheel moves through it without cutting its arch.
- [ ] A simplified collision hull encloses the body, in a few convex pieces, with the wheels left out.
- [ ] The mass and the centre of mass are recorded, with their source.
- [ ] Each level of detail meets its triangle budget, and the switch between levels shows no pop from its switching distance.
- [ ] The driver's seat position, the eye point, the steering wheel's pivot and an entry point at the driver's door are named nodes.
- [ ] The head, tail, brake, reverse and indicator lights are separate named materials or nodes that switch on alone.
- [ ] The paint is one material named `paint` on the paint-only parts, and the root node's extras hold the palette of real factory colours, as [car-look.md](car-look.md) > 'The paint palette' says.
- [ ] The interior holds up in a first-person view: dashboard, instruments, steering wheel, seats, door cards, mirrors and the view through every pane.
- [ ] The car is exported as glTF with the node names of the reference, and the engine loads it with no fix by hand.

**Exit:** the drive test passes in the game engine. The car spawns on its wheels and stays still; it accelerates, brakes, steers and reverses; it meets a kerb, a slope and a wall without sinking, flying or tipping from a standstill; the player enters and leaves by the driver's door; every light switches; each palette colour repaints the paint-only parts and nothing else; and the frame time stays inside the budget with the planned number of cars in view.

A car's own values, as stand-ins until a source gives them:

- **Steering lock:** about 35 degrees at the front wheels.
- **Suspension travel:** about 8 cm up and 8 cm down from the rest height.
- **Centre of mass:** between the axles by the front-to-rear weight split, on the centre line, about 0.5 to 0.6 m high, and higher for an SUV or a van.
- **Eye point:** about 0.65 m above the driver's hip point, on the side the market drives on.
- **Levels of detail:** hero at the full model; near at about 40 % of it; mid at about 10 %; far under 2,000 triangles.
- **Lights:** head, tail, brake, reverse and four indicators, each switched alone; the brake light brighter than the tail light in the same lamp.

### Delivery

Deliver the car where it runs, as `webgl-delivery.md` says: a GLB with its parts and pivots, its levels of detail, and the budgets measured.
Then place it in its world, and render it there by day and by night.

- [ ] The delivered file opens every hinged part from its pivot.
- [ ] Triangles, draw calls, texture memory and file size are measured against the brief's budgets.
- [ ] The in-world shots, day and night, are in the last checkpoint.
- [ ] The journal is written, and the handoff lists the faults left, the next adjustments and how to rebuild.
- [ ] The base model's credit and licence are recorded for publication.

## Cost and time

Readings from one fleet's car ledger of 19 cars, to plan a car and to notice when one goes wrong.
Its token counts are estimates: 72 to 100 % of a car's tokens were matched to it by the commit that followed them.

- **A real base reaches the visual pass in about 6 hours of wall time** after it is recorded: a median of 6.3 hours over five cars, from 5.0 to 6.7. Most of that is waiting in a shared render queue and for reviews, not work.
- **A donor from a finished car of the same maker is the cheapest start:** the first donor build reached its first review in 0.2 hours and 15 k tokens, at mid. Its remaining passes are geometry, as [car-references.md](car-references.md) > 'When no base passes' says.
- **Rendering is cheap:** a car took 1 to 6 render jobs and 1 to 8 GPU minutes in all. Put every view of a checkpoint into one job, and spend the waits on references and the next fixes.
- **A high shape score is fast and proves nothing.** Carved bodies scored 90 or more within 0.7 to 3.3 hours, and none of them passed the visual gate.
- **A checkpoint costs about 30 k output tokens on either route,** so the route's cost is its number of checkpoints. The car with the longest carved history took 16 passes, 5 of them reverted, 2.5 million new input tokens and 261 million cache reads. Cars that went from a base through one leap and a few polish passes took 0.04 to 0.27 million new input tokens and 10 to 75 million cache reads.
- **Cache reads are about 580 times the output,** a median from 270 to 1,130, so a car's cost follows how long its sessions run with a full context, not how much they write. Start a pass from its checkpoint and handoff, not from a long session.
- **Stop and check the route when a car passes its sixth polish pass without reaching near,** because the fleet's good cars were done in four or fewer.

## Model routing

Do every stage yourself by default.
When the project or the user sets the agents of this table, hand a stage over to the agent it names, with the checkpoint and the handoff as `/handover` says.

| Stage | Agent | Why |
|---|---|---|
| Collecting for Identity, References and the base-model search | `<scout-agent>` | Searching and downloading take many calls. The session that builds the car writes the identity card and checks every photo and candidate against it, because a wrong car costs every later stage. |
| The base-model checks, Build, Look and the first Review | `<leap-agent>` | One leap takes the car from a base to near the bar, and its judgments shape every later pass. |
| Passes | `<polish-agent>` | Each pass has one named cause, a known cure in the fault table, and a region to judge. |
| Game-ready | `<polish-agent>`, with the drive test run in the engine | The rig follows fixed names and measured values. |
| The verdict at each Review | a fresh agent with no build context, then the user | The builder sees what it meant to build. |
| Sheets, manifests and render-queue waits | scripts in `<car-kit>` | No model is needed. |

Run one leap per car, then polish.
Start a second leap only at a plateau, with a new technique.

## References

- [car-references.md](car-references.md): the identity card, the dimensions, the photo set and its sources, and the base model's identity and quality checks with the donor route.
- [car-build.md](car-build.md): the car frame, the build steps, parts and pivots, flipped faces, wheels, the interior and the checks without a render.
- [car-look.md](car-look.md): mapping a base's materials, the material classes, the paint palette of factory colours, plates by country, liveries and text.
- [car-review.md](car-review.md): the review set, the street scene, the sheets, the verdict, and scoring with its limits.
- [car-passes.md](car-passes.md): the pass loop, the fault table, plateaus, the shared kit, the handoff, and the car kit's tools and facts file.
- [game-ready.md](game-ready.md): the shared rig, collision, levels of detail, lights, export and drive test.

## Scripts

`scripts/car/` holds the start of a car kit; each script's docstring gives its usage, and each reads the car's `facts.json` from the folder it runs in.

- `sizecheck.py`: prints each image address's pixel size without saving the image.
- `place_base.py`, `survey_parts.py`, `split_parts.py`: place a base model in the car frame, list its pieces, and split it into hinged parts. They run inside Blender and render nothing.
- `look.py`: applies the facts' look rules per material class, inside Blender.
- `plate.py`: draws a Turkish plate from its measured layout with the bundled open typeface in `fonts/`.
- `render_review.py`: renders the closed, open and close shots, in a street HDRI you supply, inside Blender.
- `review_sheet.py`, `side_by_side.py`, `beside_bar.py`: lay out the sheets.
