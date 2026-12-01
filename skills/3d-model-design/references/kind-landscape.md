# Kind: landscape

Build the soft landscape of a place: trees, shrubs, hedges, lawns, parks, forests and planted ground.
This file is the landscape's entry: its three scales, its stages with a checklist each, its bar and its exits.
The hard ground beside it, such as roads, paving and street furniture, is `kind-street.md`.

Three failures recur.
The first is the **carpet**: one crown repeated in one green, so a wood reads as a mat from the air and as clones from the path.
The second is the **thin crown**: a tree filled from the trunk outward, with limbs showing through and leaves scattered as an even speckle.
The third is the **view from nowhere**: a near tree scored from the air, where no measure can see its limbs or its trunk.

## Parameters

- `<bar-tree>`: a finished species that the user accepted, with its review shots. When none: line 9 of 'The bar' is left out, and the first accepted species becomes it.
- `<bar-stand>`: a finished park or wood that the user accepted, seen from the air and from a path. When none: the same.
- `<species-library>`: the folder of finished species, each with its levels of detail. When none: start one.

## Scales

| Scale | What it is | Judged from |
|---|---|---|
| Species | One tree or shrub kind, with its variants by age and form. | Close and mid photos of that species, from the ground. |
| Stand | The trees of one park, wood or street: which species stands where, at what size and tone. | Aerial views and a walker's view. |
| Ground | Lawns, beds, soil and paths under the trees. | A walker's view and the aerial views. |

Work a species first, then the stand that uses it, then the ground.

## Stages

```text
Brief → References → Species ⟲ → Stand → Ground → Review → Passes ⟲ → Game-ready → Delivery
```

| Landscape stage | Core stage | Product |
|---|---|---|
| Brief | Brief | The area, its season, the species list and the viewer's positions. |
| References | References and Scorecard | Photos per species; aerial and ground views of the stand; a ruler per scale. |
| Species | Blockout and Passes | One species at a time: skeleton, crown, leaves, bark, levels of detail. |
| Stand | Passes | Places, species, sizes and tones for every tree. |
| Ground | Passes | Class materials and paths. |
| Game-ready | Delivery, for a game | Trunk collision, levels of detail and the counts per view. |

### What a landscape changes in the core

- **The judge:** the score decides a pass where the ruler can see it; the visual gate decides whether a species or a stand is done.
- **Review shots:** per species, the whole tree from a path at 10 to 20 m, the crown from below, and a close view of leaves and bark, each beside its photo; per stand, one aerial shot and one from a path.
- **The brief's extra fields,** asked once, together: the area, the season, the viewer's positions, day and night, the triangle budget per level, and where `<bar-tree>`, `<bar-stand>` and `<species-library>` are.
- **The species list's sources:** ground photos of the area, a public tree register where the place has one, and the user. Aerial views give the canopy, not the species.
- **Order in a larger scene:** the ground is laid first so other objects can stand on it, and the ground under trees is revisited after the stands.

## The bar

1. **Species:** a person names the species from the review shot at first glance, by its crown form, its leaf mass and its bark.
2. **Crown:** the crown is full where the photo's is full and open where it is open, with the trunk and the limbs showing as the photos show them.
3. **Colour:** the leaf colour matches the photos' hue under the scene's light, and trees of one species differ in tone.
4. **Stand:** from the air, canopy stands where the views show canopy, with clearings and paths open, and no wood reads as a carpet.
5. **Walk:** from a path, near trees hold up from below, and no two neighbours are the same tree at the same turn.
6. **Ground:** lawns, beds and soil are materials laid by class, not a photo draped on the terrain.
7. **Night:** when the brief asks, crowns near lamps take their light, and the wood is dark and not black.
8. **Cost:** the walker's view and the aerial view both stay inside the frame budget.
9. **Beside the bar:** the species stands level with `<bar-tree>`, and the stand with `<bar-stand>`.

The user's verdict on the review shots is final.

## Stage checklists

### Brief

- [ ] The season and the date of the planting's state are written.
- [ ] The species list names each species, its share and where it stands, with a source.
- [ ] The viewer's positions are named: aerial, walker, driver, and the distances each sees trees at.

### References

- [ ] Each species has photos of the whole tree in the season, of its crown from below, and of its leaves and bark close up.
- [ ] The stand has dated aerial views and ground photos from paths.
- [ ] The ruler scores each scale from where it is seen: a near level from below, a stand from the air. An aerial ruler and a far side view cannot see limbs.
- [ ] The ruler has a colour measure before any colour or tone pass, since a ruler that scores shape only cannot see one.

### Species

Build one species per render job, so one species' gain is kept when another falls.

- **Start from a published base model** when one passes the identity, quality and licence checks of `construction.md` > 'Base models': the species, its age and its form.
- **Grow a crown from the outside in:** put the growth targets in a shell under the crown's envelope, gathered into bough masses, and let the skeleton grow to them. This moved one species by 10 to 22 points per view in one step, where four density passes had moved it by 5.
- **Carry leaves on sprays, not on twigs one by one.**
- **Check the leaf's size on screen before the render.** The grown crown gained 22 points with 0.36 m needle brushes and lost with 0.11 m flat blades, thinner than a pixel from the side. Test a thin-leaf species for coverage at render scale first, with a proxy whose porosity matches the render's.
- **Give the skirt a lifted line:** drop leaves and shoots below the height the photos show clear, because one leaf at the trunk's foot triples its measured width.
- **Treat a method proven on one species as a hypothesis for the next.**

- [ ] The species passes the bar's lines 1 to 3 on its own review shots.
- [ ] Each level of detail is built and compared with the next from its switching distance.
- [ ] A far impostor faces the eye and carries the lit tone of the tree it replaces.

### Stand

- **Let the views place the trees.** Vote each candidate place against the aerial views' canopy masks, then fill bare canopy: this raised one area's shape from 54 to 70, and the check views rose with it.
- **Fill the whole region the masks score,** not the map's wood outlines, which hold plazas and miss street trees.
- **Measure each view's ratio of model canopy to reference canopy before a size pass.** A ratio near 1 with a low overlap means the crowns stand in the wrong places.
- **Vary tone by stand and by tree,** from the photos' hue, so a wood stops reading as a carpet.

- [ ] Every tree has a place, a species, a size and a tone, each from the views or the species list.
- [ ] Clearings, paths and lawns that the views show are open.
- [ ] The loader that draws the stand reads every value the stand writes, such as the tone per place.

### Ground

- [ ] Lawns, beds, soil and paths are class materials laid by world position, as `kind-street.md` > 'Ground classes' says for hard ground.
- [ ] The ground under trees is darker and barer where the photos show it.

### Review and passes

Judge a species on its own shots, and a stand from the air and from a path.
Choose each next pass with `decision-rules.md`.

The work ends only in two ways:

1. **The bar:** every line holds, and the user accepts the review shots.
2. **A blocker only the user can lift,** such as no photo of a species: report it and go on with the others.

### Game-ready

- [ ] Each trunk has a simple collision shape; crowns have none.
- [ ] The triangle count of trees is measured per viewer position, at the loader's draw distance: one near kit drew 13 million triangles for a walker in the densest wood.
- [ ] A street-level camera is among the frame-time cameras.
- [ ] A forest draws in few calls, by instancing, and its levels switch before the frame, not in a render callback.

**Exit:** in the engine, a walker crosses the densest wood and a driver passes the longest street of trees inside the frame budget, with no pop at a level switch.

### Delivery

- [ ] The species joins `<species-library>` with its levels, its sources and its licence.
- [ ] The stand's data, such as places, species, sizes and tones, is delivered apart from the species' meshes.
