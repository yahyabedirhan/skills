# Kind: building

Build one real building that a person recognises from the street: a **landmark**, with its carved detail in relief, or an **ordinary block**, built fast and right in mass, roof and rhythm.
This file is the building's entry: its two tracks, its stages with a checklist each, its bar and its exits.
The shared references hold the method of each step.

Three failures recur.
The first is the **traced plan**: an outline traced from an aerial mesh rounds every step into a bow and cannot tell a column from a wall, and five passes that traced it again lost points each time.
The second is **wallpaper**: a photo or a painted view worn over a whole front, which sits misaligned on the building and casts no shadow.
The third is the **bundled dressing**: plinth, courses, materials and weathering in one pass, reverted three times because nothing said which part cost the points.

## Parameters

- `<bar-landmark>`: the **bar building** of the landmark track: a finished landmark front that the user accepted, with its review shots. When none: line 9 of 'The bar' is left out, and the first front the user accepts becomes it.
- `<bar-block>`: the bar building of the ordinary track: a finished ordinary block that the user accepted, with its review shots. When none: the same.
- `<building-ledger>`: the page that records each building object's time, render jobs, tokens and method, as a car ledger does for cars. When none: record them in each object's journal.
- `<component-kit>`: the folder of shared facade components, such as window types, cornices and balustrades. When none: start one, as `parts-and-components.md` > 'Components' says.
- `<city-mesh>`: a photogrammetry mesh or point cloud of the area, when one exists. When none: massing comes from map footprints, plans and photos.

## Tracks

| | Landmark | Ordinary block |
|---|---|---|
| Aim | Every front reads as that building, close up, with its ornament in relief. | The block reads as a real building of its street: right mass, roof, storey rhythm and openings. |
| Unit of work | One object, split into fronts, and each front into its elements. | A group of blocks built by one rule, each from its own footprint. |
| Shape source | Measured fronts on rectified photos; the mesh for mass only. | The city mesh, or footprints with surveyed heights. |
| Detail | Elements, components and carved relief, measured on close photos. | A facade kit of shared components placed by measured bays. |
| Passes | Many, one element or one cause each. | Few: massing, roofs, the kit, materials. |

Choose the track in the Brief.
A block that turns out to need its own references is promoted to a landmark, as `parts-and-components.md` > 'Promotion to an object' says.

## One object per building

Each detached building is its own object, as each car is: its own folder, brief, references, checkpoints and score, inside the world's repository.
It walks the stages one building at a time, and its bar is the bar building of its track.

- **Make an attached row one object,** as 'Massing' says, when the joins between its buildings cannot be seen. A building that turns out to join a row becomes the row's object.
- **Keep a group of blocks as a set of objects.** One shared builder takes a filter per object; each object's fronts live in its own facts, and the group reads them by reference, so every fact has one home.
- **Move a building out of a group by moving its facts,** and check that the group's build is byte-equal before and after the move.
- **Share a capture by reference:** an object's manifest names the source capture's path and gives it the object's own view id. Copy no image between objects.
- **Start every building object from one generator,** a script that writes the folder, brief, facts, parts, notes, scorecard and builder entry from the block's id, so the tenth object costs minutes. One builder made six objects for eleven blocks this way.
- **Make one collection per part in the builder,** named by the part, before a part tree is planned on it. A part tree written ahead of a builder that makes one collection per block has no part ruler.
- **Match a group object's masks to what it builds.** Where a row's masks hold attached neighbours that the object does not build, build them or take them out of the masks as a ruler step, before a pass is scored on those views.
- **Record each object in `<building-ledger>`,** so the next building is planned on the last ones' time and cost.

## Stages

```text
Brief → References → Massing → Part tree → Facades → Roofs → Surfaces → Review → Passes ⟲ → Game-ready → Delivery
```

| Building stage | Core stage | Product |
|---|---|---|
| Brief | Brief | The track, the building's version by date, its scope, day and night, and whether a player enters it. |
| References | References and Scorecard | Photos per front with solved and tested cameras; mesh views; the ruler. |
| Massing | Blockout | Wings, heights and roof forms at their measured places, scored. |
| Part tree | Plan | Fronts, their elements and the shared components. |
| Facades, Roofs, Surfaces | Passes | One element, one component or one material per pass. |
| Review | Checkpoints | Side-by-sides per front, close crops, a visual verdict. |
| Game-ready | Delivery, for a game | Collision, entries, lit windows and levels of detail. |
| Delivery | Delivery and Journal | The delivered file, its measures and its place in the world. |

### What a building changes in the core

- **The judge:** the score decides a pass by the core keep rule, and the visual gate decides whether a part is done. Where they disagree, `decision-rules.md` > 'When the visual gate overrules the score' applies.
- **Review shots:** per front, one frontal and one oblique shot from eye level at the brief's viewing distance, beside the photo of the same view, with close crops of each element type; per group of blocks, one aerial shot and one from each street.
- **Reporting:** in all-in mode, report a landmark front or a group of blocks when it reaches the bar or a blocker, not each pass.
- **The brief's extra fields,** asked once, together, with your defaults: the track; the building's date; the fronts in scope; the viewing distance; day and night; whether a player enters; the triangle budget per level; the shared texel density in texels per metre; and where `<bar-landmark>`, `<bar-block>`, `<component-kit>` and `<city-mesh>` are.
- **Budgets:** when the brief gives none, measure a finished block and a finished landmark of the same world, and take their figures as the budgets.

## The bar

A building passes when a person who knows it accepts each review shot as that building, at the distance the brief names.

1. **Mass:** every wing, height and roof form stands where the photos and the mesh have it, and no check view disagrees.
2. **Plan:** fronts run straight where the building is straight, and step where it steps.
3. **Openings:** every window and door is geometry in a reveal, at its measured bay, with glass that is see-through or lit.
4. **Elements:** columns, piers, cornices, string courses, balustrades and pediments are parts of their own, at measured sizes.
5. **Relief:** on a landmark, the carved ornament reads in relief under the scene's light, from the street.
6. **Surfaces:** each part holds a library material at the shared texel density, in the photo's colour, with its own weathering, and no front reads as one flat colour or as a clean repeat.
7. **Roof:** the roof's form, pitch, covering, eaves and its visible fittings match the high views.
8. **Night:** when the brief asks, the building's own lights stand where the night photos show them, in their measured colour.
9. **Beside the bar:** the review shots stand level with `<bar-landmark>` or `<bar-block>`.

The user's verdict on the review shots is final.

## Stage checklists

### Brief

Add to the core Brief: the track, the building's state by date, the fronts in scope, the distance it is seen from, day and night, and whether a player walks into it.

- [ ] The track is chosen, and the date of the building's state is written with its source.
- [ ] The viewing distance is named: street level, across a square, or from the air.

### References

Collect photos per front, as `references-and-cameras.md` says: a frontal and an oblique photo of each front, close photos of each element type, a high view of the roof, and night photos when the brief asks.
Where no photo of a front can be kept, a Street View screenshot of it is the front's reference, and its camera is solved as a ruler step before it is scored.

- [ ] Landmark: each front in scope has a frontal and an oblique ground photo of the right date.
- [ ] Ordinary blocks: the group has mesh views from four sides and above, and one street photo per street for the facade kit's bays, storeys and colours. A block needs no photo of its own.
- [ ] Each building has a top-down reference, from a municipal orthophoto first, such as İBB's, for its roof outline and rooftop furniture, its footprint, setbacks and yard. It is registered to the city mesh before any score uses it.
- [ ] Before planning on a satellite view, the block is checked in it: some city blocks are blurred whole, and the mesh's top view is then the only roof reference.
- [ ] Each block's street visibility is checked before a street front is planned for it: a block that stands behind a frontage has no street view, and its fronts are scored from the air or recorded as a gap.
- [ ] Each screenshot of Street View or a satellite view is one view, taken in a browser, with its place, heading, capture date and attribution recorded in the manifest. It may be a reference and a score view. No bulk download and no tile API.
- [ ] Every photo camera that a front is measured or scored through is tested on points measured apart from the model: a second depth, or a symmetric form off the solve plane.
- [ ] Each photo's time is checked against its own shadows, and each photo view has its own fitted light.
- [ ] The ruler has photo views for lines and materials, not mesh views alone, and check views the passes never tune on.
- [ ] Each photo is placed in the plan by its camera, so a photo named for one front is not scored on another.

### Massing

Derive the mass in one pass from one source, as `decision-rules.md` > 'Leaps' says: position, height, roof form and pitch together.

- **With a city mesh:** trace the wings from a height map of the mesh, square them onto the block's axes, and take each wing's height and roof pitch from it. Eleven blocks as 21 wings gained 9.9 points of shape with no view down, where a corrected height alone had been reverted.
- **Without one:** survey every footprint from above first, as `construction.md` > 'Measuring before modelling' says, because map tags mislabel sheds, annexes and yards as buildings.
- **Distrust a height where trees stand over the footprint.**
- **For a landmark, use the mesh for mass only.** Its fronts come from photos in the next stages.
- **Build an attached row as one group,** such as a terrace or a block of apartments that share party walls, when the joins between them cannot be seen: one massing for the whole row, each visible street front its own part, and no hidden party wall modelled. The maintainer decided this on 1 Dec 2026.
- **On a slope, give each corner one foot, shared by every wall that meets there,** not one height per block and not one per front. Read the ground in a band just outside each front, and trust only readings lower than the block's ground: a higher one is a neighbour's roof or a tree. Then let each wall run between its two corner feet. A block whose downhill feet were set per front gained 0.21, and a block whose foot was lowered on one wall only gapped at its corners.

- [ ] Every wing has its own footprint, height and roof form, each with its source.
- [ ] An attached row whose joins cannot be seen is one massing, with no party walls inside it.
- [ ] The blockout is scored, and its shape is near the target before any detail.

### Part tree

Split along the building's own construction: wings, then fronts, then elements.

- [ ] Landmark: each front lists its elements: plinth, bays, openings by type, piers or columns, string courses, cornice, attic, parapet or balustrade, crown.
- [ ] Each element type that repeats on this building or on another is a component, pinned by version.
- [ ] In an attached row, each visible street front is its own part, with its own ruler or listed for the visual gate.
- [ ] Each part that a pass will change has a part ruler, or is too small to score and is listed for the visual gate.

### Facades

Measure a front before you model it: project its photo through the solved camera onto the front's plane with a metre grid, and read the axes, widths and heights.
Before a facade pass, read in the baseline's notes which measures each view scores. An aerial ruler that scores shape only sees roofs and massing, never openings, and a facade pass judged on it was reverted.
**The first gate of a facade pass is an eye-level review shot of each front it changes,** rendered in the pass's own job beside the front's street reference. Two passes kept on an aerial score had glass floating past the ends of their walls, and only the street shots showed it.

- **Rebuild a front on its measured planes,** where its outline came from a trace. Three fronts rebuilt this way gained 1.5 to 4 points, and one gained 2.9 on materials through its shadows alone.
- **Place piers and bays where the photo's light and dark columns stand,** and repeat the measured bay on fronts with no photo. A kit placed by measurement gained where one placed by a guessed rhythm drew edges the photo lacks.
- **Keep relief inside the measured outline:** step the body back and let the kit stand up to the outline, so shape holds while lines rise.
- **Build each opening as a module of its type:** frame, leaves, glazing bars, glass in a reveal, sill and hood. Every window as a detailed module gained 10.6 points on one building.
- **Check each kit parameter's unit on one placed module before placing it at scale:** render one module in a close shot and measure it against its wall. One kit read an opening's width per light where the plan gave the whole opening's width, so 203 wide windows and 62 shopfronts stood wider than their walls from the first checkpoint on.
- **Split a front into elements, each with its own measured size,** before any tuning: each bay as an element gained 15.9 on one front.
- **One element type per pass.** A pass that bundled coffers, walls, materials and pavilions lost, and one cause on the next front gained.

- [ ] Landmark: each front's axes, bay widths and storey heights are read from a rectified photo and written in the facts.
- [ ] Ordinary blocks: each street's bay width, storey height and opening types are read from its street photo, and the facade kit repeats them on every block of that street.
- [ ] Each opening type is a module, and each module is placed by count, phase and spacing.
- [ ] Each front has a street-level review camera before its first facade pass, and each facade pass is judged first on its eye-level shots. An aerial crop is too coarse to pass a front on the visual gate.
- [ ] Each kit module was placed once and measured in a close shot, and its parameters' units are written in the kit.
- [ ] A photo view scores each front's lines, and each element pass names the views that will fall, when views rendered from the mesh disagree with the photos.

### Roofs

- [ ] Each roof has its form, pitch and covering from the high views, with eaves, ridges and gutters as geometry. Before reading a roof from an aerial view, project the model's block into that view, so the roof read is this block's and not a neighbour's.
- [ ] Dormers, chimneys, lanterns and rooftop plant that the views show are listed, and built or recorded as a gap.

### Surfaces

Apply materials part by part, leaf first, as `materials-and-textures.md` > 'Materials part by part' says.

- **Take a library material's structure first, at the part's kept colour,** and change colour in its own pass against the photo's hue. A library stone's own colour turned three buildings grey.
- **Check a materials loss for missing geometry before a colour pass.**
- **Bake occlusion on a merged watertight shell, or use shader occlusion,** because walls built from abutting boxes bake black at their hidden faces.
- **Never wear a photo or a painted view over a front.** Paint one material tile or one component unit, as `painted-projection.md` says.
- **Carve landmark ornament as relief:** geometry where it casts a shadow from the street, and a normal map for carving below that scale.

- [ ] The ruler can see the pass: the score render keeps textures, and the camera is finer than the detail.
- [ ] Each part's colour is measured from photos as the median of its region, and held when the material lands.
- [ ] Close crops, before and after, show each surface pass.

### Review and passes

Judge each pass on side-by-sides of the front it changed, with close crops, and write the visual verdict.
Render the street review shots with a tool, one job per object: for each front, a camera at eye level on the far side of its street, or at the brief's viewing distance, facing the front, beside the front's street reference.
Choose each next pass with `decision-rules.md`.

The work on a building ends only in two ways:

1. **The bar:** every line of 'The bar' holds at the brief's distance, and the user accepts the review shots.
2. **A blocker only the user can lift,** such as no photo of a front: report it, record the front as a gap, and go on with the other fronts.

A plateau on a part does not end it: split the part, make a leap, or seal a review version and go on with the next part.

### Game-ready

Run this stage when a player walks around or into the building.

- [ ] Collision is a few simple solids per wing, with real steps, ramps and kerbs where a player walks.
- [ ] Each door a player uses is a part on its hinge, named `door_<name>`, with an `entry_<name>` node on the ground before it, and what stands behind it is modelled or closed.
- [ ] Lit windows and the building's lamps are separate emissive materials or nodes that a night switch turns on.
- [ ] Each level of detail meets its triangle budget, and the far level is baked for a group of blocks, as `webgl-delivery.md` says.
- [ ] Repeated components are instanced in the export.

**Exit:** the walk test of `game-ready.md` passes: in the engine, a player walks along every front in scope and through each entry without passing through a wall or floating over a step, by day and by night, inside the frame budget.

### Delivery

- [ ] The building stands at its surveyed place and height in the world, on one coordinate system with its neighbours.
- [ ] Triangles, draw calls, texture memory and frame time are measured against the brief's budgets.
- [ ] The journal lists each front's state, the gaps and the next passes.

## Cost and time

Readings from one world's building ledger, to plan a building and to notice when one goes wrong.
Its token counts are estimates, matched to a building by the commit that followed them.

- **A landmark takes days, not hours:** the six longest ran 51 to 63 hours of wall time over 70 to 195 commits, and none of the five with a target reached its overall target of 80. Their best scores stand at 51 to 67.
- **A landmark keeps about 3 of 5 checkpoints:** a median of 28 checkpoints and 61 % kept over ten landmarks.
- **Ruler changes dominate a long build:** the four with the most commits took 17 or 18 ruler steps and 4 to 10 rulers each, and a score compares only on the current ruler. Settle the ruler before the passes, as 'References' says.
- **Rendering is cheap; context is not:** the six longest took 1 to 7 render jobs and 3 to 35 GPU minutes each, against 0.7 to 3.1 million new input tokens and 125 to 466 million cache reads.
- **A group of ordinary blocks is fast:** one neighbourhood reached 71 in 15 hours and 7 checkpoints, with 4 kept and 1 partly kept.
