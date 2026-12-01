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

## Base models

A published base model, such as a human body, a tree or a car, can start a part that would take days to model.

- **Search widely, and never let one source block the search:** open mirrors that need no account, such as Objaverse; model libraries, such as Sketchfab, through the user's signed-in account where a download needs one; other open libraries; and the user. Search under every name the subject has. Record every candidate with its page, author, licence, triangle count and previews.
- **Reject a generated or scanned mesh as a base:** fused parts, melted detail, noisy triangles and no symmetry. A printable model is a solid shell with no parts, and serves as a reference for shape only.
- **Record the licence as the page states it, and any provenance gap.** A model ripped from a game or taken from a maker's own site is not the uploader's to license: use it as a reference, and as a base only when the user accepts it for a project that will not be published as it is. A NoAI tag forbids training a model on the file; building from the file is not training, so record the tag and go on.
- **Take the donor route when no base passes:** the nearest subject of the same family lends its part structure, it is warped to the published dimensions by moving its vertices, and what differs is rebuilt from the photos. A warp keeps the donor's smooth surface, where a solid cut from drawings does not.
- **Prefer base models whose data is open and plain,** such as OBJ meshes and text files, over a tool that must be installed to read them. An install into a shared Blender changes every other agent's Blender, and a plain format reads with a short script.
- **Record each base model's source, author, licence, archive hash and download date** in `references/base-models.md` before you build from it, because a licence checked later cannot undo a model already built on it.
- **Measure size on the bare base model,** before clothes or attachments hide it. Figures scaled by the visible parts under their clothes came out 2.2 times too tall.
- **Pass three checks before a render job is spent on a base model.** Identity: it is the same real thing as the scored reference, in class, year, length and trim. A fine model of a 73 m ferry stood in for a 57 m one, and that view fell 18.9. Quality: it is better than the kept model in flat views. A donor of the same family had flat walls and painted windows, and gave no part. Licence: as above.
- **Weld, then survey.** A base that looked like an unusable triangle soup became clean hinged panels after a 0.2 mm weld. A base whose materials are named for what they are takes its whole look from one rule per name.
- **Ray-cast for back-facing hits before you delete geometry from an imported base.** A glTF import culls back faces on every material that is not marked double-sided, so faces wound the wrong way look like z-fighting, a white band at a hem, or mirrored text. Recalculate the normals outward on closed pieces, mark thin single sheets as two-sided, and check which way a text face reads before you set its UVs.
- **Rebuild the normals after a weld:** drop the base's per-corner normals and shade from the faces with a split angle of about 35 degrees. Welded custom normals made clean paint look dented.
- **Convert a part made for another technique,** such as hair cards with alpha, to a solid; do not decimate it.
- **Keep colour and pose out of the baked asset.** Bake the rest mesh with a material class, an occlusion value and skin weights per vertex, and let the loader pose and colour it, so a new pose or palette changes no binary.

## Parts and assembly

- Give each part its own script or function, its own origin and its own name, so a part can be rebuilt, scored and versioned alone.
- Assemble the whole model from the parts in one **assembly** script, by placement only, so a part's change never needs a change to the assembly.
- Keep the shared measurements, such as the pitch size, the roof ring radius or the wheelbase, in one facts file that every part reads, because a measurement written twice drifts.
- Name every object for what it is. Scripts that select by name, such as a render that removes a ground plane, will hit any object with a generic name.
- **Build a product as an assembly of its real parts,** such as a car's body shell, doors, bonnet, boot lid, wheels and lamps, each a separate object with its origin on its real hinge or axle. A door then opens about its hinge line and a wheel turns about its axle, and an opened-part reference can score the model in the same pose.
- Grow the parts into a part tree and share modules across models as components, as [parts-and-components.md](parts-and-components.md) says.

## Measuring before modelling

- **Measure a facade before you model it:** project the photo through its solved camera onto the facade's plane with a metre grid, and read the axes, widths and heights from it.
- **Survey every footprint from above before you plan a building on it:** draw each outline and its id on the overhead views and look. Map tags called 27 footprints apartments, and the views showed 16 of them as sheds, annexes, yards and outlines under trees.
- **Distrust a height measured where trees stand over a footprint,** because a photogrammetry mesh gives the canopy's top: three sheds became blocks of 6 and 7 storeys.
- **Rebuild a plan traced from an aerial mesh on measured planes.** The mesh rounds every step into a bow, and an oblique ground photo shows the true plan at a glance. Three fronts rebuilt this way gained 1.5 to 4 points.
- **Measure each member of a group before a pass moves the group.** One shared offset cannot fix errors of opposite sign.
- **Model only the joints and lines the photo shows.** A full grid of paving joints lost 3 points of lines, and the visible joints alone gained 6.6.

## Repetition

Find the rule behind a repeated element before placing it: equal spacing, a count around a ring, rows that follow a rake angle.
Place a repeat by its measured count, phase and spacing, not at a loft's or a curve's sample points, because sample points drift from the real bays.
Measure the rule from the references, such as the number of columns between two known points, and check it against an overlay.
Build the module at full detail once, because a single module can carry detail that would be unaffordable as unique geometry.

## Surfaces

- A voxel remesh gives a clean closed surface from a messy volume, but leaves faint terraces. Smooth it, then check reflections in a perspective view with an HDRI.
- Smoothing rounds corners and can shrink silhouettes; compare the shape score before and after.
- Orient a rib or a block on a curved surface by the surface's normal, not by a fixed axis: radial blocks along a dome's meridians stood out as a saw edge near the flat crown.
- Grow a tree's crown from the outside in: put the growth targets in a shell under the crown's envelope, and carry the leaves on hanging sprays. Leaves stand where the light is, and a crown filled from the trunk outward stays thin: this moved shape by 10 to 22 points per view in one step, where four density passes had moved it by 5. It holds only where a leaf covers pixels at the view's scale: 0.36 m needle brushes gained 22 points, and 0.11 m flat blades, thinner than a pixel from the side, lost.
- Make glass see-through, with a simple interior behind it, not a dark panel. A tram's window band as tinted glass over a plain saloon raised lines by 5.9 in one pass, because every pane edge, seat and pole became a real edge.
- A crease that defines the form, such as a beltline or a roof edge, should be geometry, not only texture, because light reveals it.
