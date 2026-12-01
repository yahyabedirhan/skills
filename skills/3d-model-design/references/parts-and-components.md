# Parts and components

A model improves fastest where its score can see the improvement.
A score taken over a whole object hides a small part's progress: a better pavilion moves a gate's score by a fraction of its noise.
So the plan is a **part tree** that grows as the model improves, each part judged by its own **part ruler**, and the patterns that repeat across objects live once, as shared **components**.

## The part tree

The plan starts with a few large parts, as the Plan stage says.
Each part is a node of the tree, with a name, the build code that makes it, its references, and its own score.
A part grows children only when it splits; the leaves are the parts that passes work on.

Write the tree in the object's folder as `parts.md`, one line per node: its path (`gate/pavilions/cap`), its build function, its ruler, its latest score and its state (`open`, `plateau`, `split`).
Keep the tree in sync with the checkpoints, because the tree is how the user sees where an object stands.

### The split rule

Split a part when both hold:

1. **It plateaus:** three scored passes on the part raise its part score by less than 1 point together.
2. **Its children can be measured:** each child covers enough pixels in at least one view to score on its own, about 2,000 pixels in a view or a close crop of the reference at native resolution.

A part that plateaus with children too small to measure is not split. Diagnose it as the Passes stage says, and move on to the next part.
Split along the subject's own construction, such as a gate into its arch, its columns, its entablature, its attic and crown, and its pavilions, because a builder recognises those pieces and the references name them.

### Promotion to an object

A part becomes an **object** of its own when its tree is deep enough to need its own references, scorecard and checkpoints, such as a palace's wing or a gate of a palace's walls.
The parent then becomes an **assembly**: it places its children and owns only what joins them.

Work each product inside a scene, such as each car in a street, as its own mini project, one at a time: its own reference set, scorecard, visual gate and checkpoints, finished or sealed at a review version before the next one starts.
Several products built at once share the attention and none reaches its gate.

1. Move the part's build code, facts, references and masks into the new object's folder, and give it its own checkpoint series.
2. Make the parent build the child through the child's own entry point, at the same place.
3. Render the parent's score views before and after the move: the assembly must score the same within its noise band, because a promotion changes where code lives, not what the world shows.

## The part ruler

A part ruler scores one part inside its own **part mask**, in the object's views:

- **The part mask:** the pixels where the part shows, in each view, cut to the part's own region in the reference. Make it from two sources: the model's part render (a pass that renders only the part, with everything else as a holdout) and a segmentation of the reference, such as SAM masks prompted from the part's projected outline. A view where the part covers too few pixels has no part mask.
- **Close crops:** where a part is small in the object's views, crop each view round the part's mask and score the crop at the reference's native resolution, because a downscaled view leaves a cornice two pixels high.
- **The measures:** shape, materials and lines, as [scoring.md](scoring.md) defines them, computed inside the part mask. Shape is the IoU of the model's part pixels and the reference's part pixels; materials and lines are taken only where both masks agree, so a neighbour's error does not count against the part.
- **The noise band:** measure it inside the part mask as [scoring.md](scoring.md) > 'The noise band' says, before the part's first pass. Never borrow the whole object's band: one part's band was 0.009, a tenth of its object's, because the reference half of its mask is fixed, and a borrowed band would hide a real change of a few tenths.

Score the reference against itself inside the part mask first. It must return 100, or the mask is broken.

- **Fix the reference's half of the mask, and let the model's half move.** Take the reference side from measured facts, such as the part's seed boxes, so the ruler stays one ruler across passes; take the model side from the part render, so a part that grows past its seeds pays for it.
- **Count a view for a part only where the part render shows the part's own pixels.** A part's seed volume can project behind another building, and a seed-only mask then scores the building in front as the part.
- **Judge a part pass inside the part mask.** One pass on two pavilions moved its whole object by −0.39, close to the noise; inside the pavilions' mask it moved by −1.89, which no reading of noise can hide.

### The keep rule for a part pass

Keep a part pass when both hold:

1. The part's score rises by more than its noise band.
2. The whole object's score does not drop by more than the whole object's noise band.

Otherwise revert it and record why.
The second condition guards the whole: a part must not win at the cost of the parts around it, such as a taller cap that now covers a wall behind it.

### Working on parts

- **Change one part per pass.** Five parts changed in one pass scored −0.08, because their gains and losses cancelled and no part could be judged.
- **Land a fix together with the neighbour it exposes,** such as a wall moved out together with the roof edge it uncovers. One fix landed alone cost 0.28.
- **Give each surface one owner.** Two parts that both cap one roof fight in the depth buffer, and their false edges stand in for real detail.
- **Seed one box per real wing or mass,** read from a plan as overlapping rectangles split at the walls, not at height levels. Check every part from above before its first score.
- **Keep relief inside the fitted envelope,** and put new modules on the outline face, so detail never pushes the silhouette out.

## Components

A **component** is a module shared by several objects, such as an arched window, a pilaster, a cornice, a balustrade or a window bay.
Repetition inside one object is a module, as the Plan stage says; repetition across objects is a component, like a library that several programs import.

- **Where it lives:** a components area beside the objects, one folder per component, with its build code, its **parameters** (width, height, profile, count), its references and its score.
- **Its parameters:** each object passes the values it needs, such as a bay's width and a sill's height, from its own facts. The component's shape lives in one place; the measurements stay with the object.
- **Its material:** the component carries its library material and that material's version, so every use matches.
- **Its versions:** every change makes a new version, and the old versions stay buildable. Objects **pin** the version they use.
- **Its score:** the mean of its part scores at every place it is used, in every object that uses it, so an improvement that helps one building and hurts another does not count as one.
- **The landing rule:** a new component version lands in an object only when that object's whole score does not drop beyond its noise band. An object that drops keeps its pin on the old version and records why.
- **Its owner:** one agent owns each component and makes its versions. Builders of objects request changes from the owner, because two builders who edit one cornice undo each other's work.

Extract a component when the same pattern appears in two objects, or when one object's module would serve another. Keep it a module while only one object uses it.
Decompose a front into its elements before you share them: columns, bays, niches and the passage, each on its own plane. One decomposed front raised its lines from 2 to 60. Then make the elements that repeat into components.
Hash each object's meshes before and after a new component version, so an object the version does not touch is proven unchanged.

### Building and landing components

- **Keep the shape in data and the code in one kit.** A version is a file of shape only, such as a profile, proportions and which parts exist, and a kind's code turns it and a use's parameters into a mesh. When objects build in different languages, such as a Blender script and a WebGL loader, write the kit in both and keep a parity test that builds every version on both sides and compares an order-free hash of the triangles.
- **Start with an extraction.** Version 1 reproduces the module an object already has, vertex for vertex, so its landing needs no render: the mesh hash proves the object unchanged. Improve in version 2, where the score can judge the change alone. One building's 96 window types became the first window component this way, 641 of 641 objects unchanged.
- **Pin in the object's facts** under a key of its own, such as `component_pins`, and keep each use's measurements beside it with their sources. A generic key such as `components` may already name something else in an object's facts.
- **Land a version in one object at a time.** Score the object with the new pin against its latest kept checkpoint, written apart from the object's own checkpoint series, and land it when the whole does not drop beyond its band. The object's usual keep rule asks for a rise; the landing rule asks only for no drop, because a shared version serves other objects too.
- **Make each placed component an object of its own,** named with the component's name, so the part ruler can score it. Take the component's seed boxes from the parameters of each use, not from the version's shape, so one ruler judges every version.
- **Instance repeated small pieces.** A balustrade on 3 km of roof edge is 9,400 balusters: merged into the walls it made a 126 MB file, and as one instanced mesh 3.6 MB.
- **Respect the owners' files.** Change only the call sites in an object's build, ask its owner first, and keep the object names its part ruler selects.

### A family's kit

A family of models, such as a fleet of cars or a library of species, shares its method as it shares components.
Keep the family's tools in one kit, and put a fix into the kit when its render proves it, before the next member's job is queued: two faults cured on one car came back on the next, whose job used the older tools.
Use a finished member as the family's bar, on one sheet beside the new member and its photo.
