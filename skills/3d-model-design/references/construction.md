# Construction

Build each part with the technique that fits its form, in code, so a rebuild is one command and a pass changes a parameter rather than a hand edit.
Blender's Python API, run headless, is the default builder, because a script records every step and can be re-run after any change upstream.

## Techniques

| Technique | Fits | How |
|---|---|---|
| Profile and extrude | walls, facades, stands, roofs in plan | Draw the footprint or the section as a curve from measured points, extrude it, and bevel its edges. |
| Lathe | wheels, columns, domes, bowls | Revolve a measured profile around an axis. |
| Loft from silhouettes | smooth bodies, hulls, fuselages | Take the section shape from the front view, scale it per station by the top-view width and the side-view height, and build the surface through the stations. |
| Visual hull | small attached parts, such as mirrors and brackets | Keep the volume inside the outline in every view, then smooth it. |
| Modules and arrays | seats, columns, windows, railings, steps | Build one module, then place it by a rule: an array along a curve, a grid on a surface, or a list of measured positions. |
| Booleans | openings, arches, cut-outs | Subtract a simple solid. Apply booleans before smoothing, and check the result for stray faces. |
| Subdivision and bevel | hard surfaces with soft edges | Model a coarse cage and let subdivision round it; bevel the edges that catch light. |
| Generated mesh | organic one-off forms | Generate a rough mesh locally, retopologise it, and treat it as a blockout. |

## Parts and assembly

- Give each part its own script or function, its own origin and its own name, so a part can be rebuilt, scored and versioned alone.
- Assemble the whole model from the parts in one **assembly** script, by placement only, so a part's change never needs a change to the assembly.
- Keep the shared measurements, such as the pitch size, the roof ring radius or the wheelbase, in one facts file that every part reads, because a measurement written twice drifts.
- Name every object for what it is. Scripts that select by name, such as a render that removes a ground plane, will hit any object with a generic name.

## Part trees

A part tree lets a detailed region improve on its own score instead of hiding inside the whole model's.

- **Split a part when it plateaus** (three scored passes rise less than 1 point) **and it covers enough pixels to measure** in the views. A part too small to measure gets close crops from the same cameras, or waits.
- **Name each child part for what it is,** such as the arch, the columns, the entablature and the crown of a gate, and give it its own script or function.
- **Give each child a part ruler:** its mask in the model's views, from a segmentation such as SAM 2 or from the ruler's seed boxes, plus close crops where it is small. Measure its noise band before its first pass.
- **Guard every part pass with the whole model's score,** so a part cannot rise at the whole's cost.
- **Change one part per pass.** Five parts changed in one pass scored −0.08, because their gains and losses cancelled and no part could be judged.
- **Land a fix together with the neighbour it exposes,** such as a wall moved out together with the roof edge it uncovered. One fix landed alone cost 0.28.
- **Promote a part to a model of its own** when it holds enough detail to need its own references and scorecard. Its parent becomes an assembly that places it.
- **Give each surface one owner.** Two parts that both cap one roof fight in the depth buffer, and their false edges stand in for real detail.
- **Seed one box per real wing or mass,** read from a plan as overlapping rectangles split at the walls, not at height levels. Check every part from above before its first score.
- **Keep relief inside the fitted envelope,** and put new modules on the outline face, so detail never pushes the silhouette out.

## Components

A component makes one improvement reach every place that uses it.

- **Make a module a component when two or more parts or models use it,** such as one arched window type, one cornice or one balustrade.
- **Give each component parameters,** such as width, height and bay count, so one component fits each place without a copy.
- **Version each component, and let each user pin a version.** A new version lands in a user only when that user's score does not fall beyond its noise band.
- **Score a component over every place it is used,** from all of its users' views, because a fix for one place can break another.
- **Give each component one owner,** so two builders never edit one cornice.
- **Decompose a front into its elements before you share them:** columns, bays, niches and the passage, each on its own plane. One decomposed front raised its lines from 2 to 60. Then make the elements that repeat into components.
- **Measure what a component changes:** hash each user's meshes before and after a new version, so an unchanged user is proven unchanged.

Find the rule behind a repeated element before placing it: equal spacing, a count around a ring, rows that follow a rake angle.
Place a repeat by its measured count, phase and spacing, not at a loft's or a curve's sample points, because sample points drift from the real bays.
Measure the rule from the references, such as the number of columns between two known points, and check it against an overlay.
Build the module at full detail once, because a single module can carry detail that would be unaffordable as unique geometry.

## Surfaces

- A voxel remesh gives a clean closed surface from a messy volume, but leaves faint terraces. Smooth it, then check reflections in a perspective view with an HDRI.
- Smoothing rounds corners and can shrink silhouettes; compare the shape score before and after.
- A crease that defines the form, such as a beltline or a roof edge, should be geometry, not only texture, because light reveals it.
