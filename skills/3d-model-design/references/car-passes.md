# Car passes

After the leap, a car is near the bar with a list of faults.
The pass loop closes them, the most visible first.

## The loop

1. **List the faults** from the last review, by region, and order them by how soon a person sees each on the beside-the-bar sheet.
2. **Diagnose each fault you take,** with the table below and the checks without a render. A fault on a part's outline is geometry; a fault only in its shading is the shader or the normals. Measure the outline before you choose the fix.
3. **Build the fixes for one render job.** One cause per region: several fixes may share a job when their regions do not overlap, such as the plate, the tyres and the door markings.
4. **Check each fix without a render,** as `car-build.md` > 'Checks without a render' says.
5. **Render the review set once,** and lay out the sheets with a before-and-after crop per fix.
6. **Judge each fix on its own region:** keep it when the region is closer to the photo and nothing else changed, and revert it alone otherwise. Three fixes in one job gave two kept and one reverted; one score for the bundle would have hidden the reverted one.
7. **Write the checkpoint:** the verdict, each fix kept or reverted with its reason, the faults left, and the visual verdict in one line.
8. **Put each proven fix into `<car-kit>`,** as 'The shared kit' says.
9. **Go to step 1,** or end the loop as `kind-car.md` > 'Passes' says.

While a job waits in the render queue, work on what needs no render: references, measurements, the next fixes and the kit.

## The fault table

Each row came from a real car.
Add a row when a new fault is cured.

| Fault seen | Cause | Cure |
|---|---|---|
| Holes, shards or a white band at an edge | Faces wound the wrong way, culled on import | Ray-cast for back-facing hits; recalculate normals; mark thin sheets two-sided. Delete no geometry first. |
| Dented, wavy or speckled paint | The base's per-corner normals after the weld | Drop the custom normals; shade from the faces with a 35 degree split. When dents stay, smooth the painted pieces only. |
| Wheels as flat black discs | Tyre and rim base colours under 0.02 | Rubber at 0.02 to 0.03; check with the image brightened. |
| Rims that read as mirrors | A chrome material on painted alloy | Painted alloy at roughness about 0.3. |
| A saw-toothed edge where the rim meets the tyre | The wheel cut into tyre and rim by radius | Split by connected piece first; never cut the tyre into the rim. |
| Tyre shoulders as coarse teeth | The tread shader's sipes, not the geometry | Measure the tyre's outline; when it is smooth, lower the sipes' depth and count in the shader. |
| Faceted tyres in close views | Too few segments | Subdivide the tyre pieces only. |
| A plate that sinks into the bumper, or hangs over the grille | A guessed plate height | Ray-cast for the base's plate holder; stand the plate a few millimetres off. |
| The base's own plate shows beside yours | The base draws its plate in a texture or a separate piece | Remove the base's plate pieces, or repaint that region, before adding yours. |
| Black headlamps, flat tail lamps or flat rims | The base drew them in a texture that a look rule replaced | Keep the base's texture on that part, or model the part. |
| A bonnet or a door that opens as strips | The panel is several pieces, and the part's region caught only some | Widen the region, or require a minimum span, so the whole panel goes to one part. |
| Mirrored text on a sign or a plate | Face winding against the UVs | Check which way the face reads from outside; lay the UVs out again. |
| A flat dark panel for a window | Opaque glass, or no interior | Thin clear glass with an interior behind. |
| Doors that open as skins | The frames and cards left on the shell | Cut the frame and the inner card into the door part. |
| A black roof, mirror cap or strip where the photos show paint or chrome | The base's trim differs | A look rule for that region, from the photos. |
| A wrong bumper, grille or lamp for the trim or facelift | The base's identity differs | A planned geometry pass from the photos, or a base that matches. |
| Lamps that glow in daylight | Emission too high | Lower the lens's and the reflector's emission. |
| A bright spot inside an unlit lamp | The reflector mirrors the sky | Accept it when the photos show the same; else dull the reflector. |
| A far ground like a grey wall, or smeared parked cars | The street projection | The projected mean colour for the far ground; a dome wall for standing objects. |
| A car too long, too low or with wheels off their arches | A wrong scale, or a wrong generation | The size print against the facts; then the identity check. |

## Plateaus

A plateau is three passes that change nothing a person sees on the beside-the-bar sheet.
It means the technique is spent, not that the car is done.

- **The surface stays wrong:** the base's geometry is at fault. Search again for a better base, or rebuild that panel from the photos on the base's shell.
- **The identity stays wrong:** the base is the wrong trim or facelift. Rebuild the differing parts from the photos, or lend them from a donor of the right trim.
- **The look stays synthetic:** the references are too thin. Go back to References for close photos of that surface.
- **Nothing is wrong that you can name:** have a fresh agent judge the sheets beside the bar car, and ask the user what they see first.

Report a plateau with the sheets, what was tried and the new technique, and go on.

## The shared kit

A fleet repeats its faults unless its fixes travel.
Two faults that one car had cured came back on the next car, because its job was queued from the older tools.

- **Keep the tools in one shared folder,** `<car-kit>`, and copy them into each car's project when it starts.
- **Put a fix into the kit when its render proves it,** before the next car's job is queued.
- **Copy the kit again at the start of each session on an older car,** and note the kit's version in the checkpoint.
- **Keep one facts file per car** for everything that differs between cars: dimensions, part regions, hinge points, look rules and the plate number. A fix that needs a car's own number belongs in its facts, and the rule that reads it belongs in the kit.
- **Test a method on one member before the family.** A method carried from one car to the next unchanged where its anchors were physical: the placement stood on the wheels' lowest vertices, and the materials were read from ray-cast maps.

## The handoff

When another agent takes the car, write the handoff with `/handoff`: the last checkpoint and its sheets, the faults by region, the fixes built and not yet rendered, each marked as a hypothesis, the next adjustments with the file and key each changes, and how to rebuild the car from the base.

## The car kit

The car kit is the shared folder of tools that every car's project copies.
Use the tools `<car-kit>` holds; where one is missing, write it to its contract here and add it to the kit.
The skill bundles the tools marked with a script in `scripts/car/`; copy that folder to start a kit.
Each tool reads the car's own values from its facts file, so the tools hold no car's numbers.
The leap needs Place, Survey, Split, Material map, Look, Plate, Review render and the three sheet tools; write the scoring and rig tools only when their stage is reached.

| Tool | Stage | Contract |
|---|---|---|
| Size check, `sizecheck.py` | References | Prints each image address's pixel size without saving the image. |
| Place, `place_base.py` | Build | Imports a base model, drops helpers, welds, finds the wheels and axles, turns the nose to +y, scales to the published length or wheelbase, grounds the tyres, rebuilds normals at the split angle, and prints the placed size against the facts, with the body height beside the box's. |
| Survey, `survey_parts.py` | Build | Lists every connected piece with its material, triangle count and box in the car frame, the largest first. |
| Split, `split_parts.py` | Build | Sends each piece to the named part whose region holds it, drops repeated pieces, cuts panels out of larger pieces, and parents each hinged part to an empty at its pivot with its axis and open angle. Opens every part on request. |
| Material map | Build, Passes | Casts rays from a camera and writes the first material each ray hits, and the count of back-facing hits. |
| Look, `look.py` | Look | Applies the facts' look rules: the first rule whose name prefix matches a material sets its class preset and overrides. Splits palette materials by swatch, sets two-sided materials, adds tread, plates and a roof sign, and names the body paint `paint` with the palette on the root nodes. |
| Plate, `plate.py` | Look | Draws a market's plate from its measured layout and an open typeface, as a colour image and an embossing map. |
| Review render, `render_review.py` | Review | Renders the closed, open and close shots in the street scene, path-traced, in one job; stands back for a long vehicle; renders the palette colours on request. |
| Review sheet, `review_sheet.py` | Review | Lays the closed and open shots out in the fixed layout. |
| Side-by-side, `side_by_side.py` | Review | Lays each render beside its photo. |
| Beside the bar, `beside_bar.py` | Review | Lays this car, the bar car and the photo in three columns, one row per closed view. |
| Camera solve | Scoring | Solves every photo's camera and the car's named points together from typed points, the wheelbase, the plate's size and mirror symmetry. |
| Score | Scoring | Scores shape, lines and materials through the frozen cameras, writes the checkpoint and its side-by-sides, and appends the index. |
| Deliver | Delivery | Builds the GLB with its parts, pivots and levels of detail, and measures it against the budgets. |
| Rig export | Game-ready | Names the nodes, writes the custom properties, builds the collision pieces and exports the game's glTF. |

`facts.json` in each car's project holds what differs between cars:

| Key | Holds |
|---|---|
| `identity` | The identity card's fields. |
| `dims` | Length, width, height, wheelbase, tracks, overhangs, ground clearance, tyre size. |
| `base` | The base model's file, its wheel name pattern, its nose direction, what it is scaled by, the split angle of its normals, a donor's own length, and `mirror_x` for a base built mirrored. |
| `parts` | Each part's region in the car frame, its side, its hinge point, its axis and its open angle; with `contain`, the whole piece must lie in the region within `tol` metres. |
| `look` | The look rules, in order: the material name prefixes, the class preset and its overrides. |
| `look_fixes` | The car's own fixes: two-sided materials, a roof moved to the paint, regions that give one material's faces in a box, or on some objects only, a new material, the tread, plate places, palette swatches and a roof sign. |
| `plate` | The market and the invented number. |
| `paint_palette` | The factory colours with their names, codes, values and finishes, the default and whether the paint is fixed. |
| `views` | Each photo's rough angle, and which photos are check views. |
| `game` | The suspension travel, the mass, the centre of mass, the seat and eye points, and the triangle budget per level. |
