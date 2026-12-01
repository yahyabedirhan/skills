# Painted projection

**Painted projection** has an image model paint a render of one unit of the model from a known camera, then projects that painting back onto the unit's UVs.
The unit is one material tile or one component, such as a window, a door, a cornice or an ornament.
It gives a surface the detail that a plain material lacks, such as stains, repairs and uneven courses of stone.
The image model invents what it paints, so the method here keeps every invention inside a measured shape and close to real photos.

## Scope

Never project one painted or photographed view over a whole facade or a whole object.
A wall-sized image sits misaligned on its building, because every error of the camera and of the model shows as a window painted beside its opening, and the image serves that one wall only.
Work material by material and component by component instead:

- **A material tile:** paint or generate one tileable tile for a library material, and lay it at the shared texel density by the part's own UVs.
- **A component unit:** paint one copy of a repeated component on its own, away from the building, and reuse that unit everywhere the component stands.
- **Weathering:** give each part its own masks from its geometry, as 'Surface response' says, so two copies of one unit do not look the same.

## When it fits

Paint on a **measured baseline** only: a model whose shape passed the visual gate, whose parts hold library materials, and whose ruler is frozen.
A painting on an unmeasured blockout is a one-shot with a texture on it, because nothing says which of its details are true.

| Situation | Approach |
|---|---|
| A library material reads as too clean in close views, and the texture measure has plateaued | Paint a new tile for that material, anchored on photos of it. |
| A repeated component, such as a window, a door or a cornice, lacks surface detail | Paint one unit of the component, and reuse it. |
| A whole facade or object in one view | Never. Split it into its materials and components first. |
| Text, calligraphy, a tughra, a crest, a sign or a logo | The real photo or a plain surface; see 'Inscriptions and emblems'. |
| A loss in shape or lines | Geometry. Paint casts no shadow, as [materials-and-textures.md](materials-and-textures.md) > 'Geometry, not wallpaper' says. |

## The paint pass

A paint pass is a pass like any other: one unit, one cause, the keep rule written before scoring.

1. **Plan the cameras around the one unit.** Place a ring of cameras round the component, each overlapping the one before, with close views of its recesses. Weight the sides a viewer sees from the ground. Paint a ground or roof tile from straight above, because from eye height most ground is seen at under 20 degrees and its paint comes out stretched three times or more.
2. **Render a clay render and a geometry buffer for each camera.** The **clay render** is the model in plain grey under overcast light, with no cast shadows, so the paint comes out close to base colour. The **geometry buffer** stores each pixel's position, normal, UV and part, so every painted pixel is traced to its texel and its part.
3. **Write the prompt from the model.** Name the parts in view by their names in the part tree, with their library materials and rough positions. State that flat detail is allowed and that nothing may be added or stick out. For a view from above, state that it is the ground from above and how many metres it shows.
4. **Paint the views one at a time.** Composite the paint that earlier views produced into the next clay render, so each view continues what is already there, and put the known pixels back over the model's answer.
5. **Run the fidelity check on every view** before it is projected; see 'The fidelity check'.
6. **Project by quality.** A texel takes the view that sees it best: the most frontal and the closest. Count pixels near a silhouette low, so a better view replaces them.
7. **Join the views.** Give each texel one view, the **view label**, instead of an average of views, because an average shows every detail twice. Run the borders between labels where neighbouring views agree, and blend only the low-frequency colour step across a border.
8. **Remove the baked light.** Fit the painted colour against the surface normal for each part and divide the fit out, so the scene's own light is the only light. This is **delighting**.
9. **Fill what no view saw** with the same part's nearest painted colour, fading to the part's mean colour.
10. **Score the pass and apply the keep rule;** see 'The keep rule for a paint pass'.

The pass is done when every texel of the unit that a viewer can see holds checked paint or a recorded fill, and the keep rule has decided on the object that uses the unit.

## Anchors on real photos

The references stay the truth, and the paint is a guess between them.

- **Give the image model one to three reference photos of the same material or component,** cropped to it, from the reference manifest. More photos pull the picture away: in one test a single photo brought a ground tile's colour distance from 13.8 to 4.7, where three and six photos gave 6.8 and 9.6.
- **Give a sheet of material samples, not a whole neighbouring view,** to hold the style between views. Handed a neighbouring view's photo, a model returned that photo for three of five cameras.
- **Hold the base colour to the library's measured value.** After delighting, the median colour of each material class in the painted atlas must sit at the value measured from the photos. Shift the atlas to it when it drifts.
- **Score on photos the image model never saw.** A paint anchored on a score view and scored on that view is circular, so keep the anchor photos out of the part's score views, or add check views the painter never received.
- **Mark every painted part in the journal as generated detail,** with its anchor photos, because a painted surface claims no more than "plausible for this material".

### Inscriptions and emblems

An image model asked for text returns shapes that look like text and say nothing.

- **Never let the image model invent text, calligraphy, a tughra, a crest, a sign or a logo.**
- **Where one stands, project the real photo:** an overcast, frontal photo, rectified to the surface and delit, as a decal on its own part. This is the one place where photo pixels go on the model, and the brief's identity rules decide whether they may.
- **Leave the surface plain until a photo covers it,** and record it as a gap.
- **Mask these regions out of every paint view,** and say in the prompt that the area stays blank, so no later view paints into them.

## The fidelity check

Image models repaint the scene instead of the surfaces: a prop becomes paving, and a flat wall becomes an alley with sky.

- **Segment each painted view and compare it with the geometry buffer.** For each face the view was to paint, prompt a segmenter, such as SAM, at the face's centre. A mask that overlaps the face by half or more means the face was painted as its own surface.
- **Reject a replaced face,** where no mask contains the face, because something else was painted there. It never reaches the model.
- **Repaint a merged face,** where a mask runs well beyond the face, with a prompt that names the shapes as separate parts.
- **Compare edges, not colour, to check registration.** Measure the distance from each pixel of the clay render's silhouette to the nearest painted edge of the same direction. A colour threshold counts backdrop gradients and soft shadows as the subject, and scored a correctly placed paint 0.40.
- **Estimate depth and normals from the painted view,** with a model such as MoGe or MapAnything, and compare them with the geometry buffer. A large residual means the paint shows a shape the model lacks: reject the paint there, or treat it as a proposal, as 'Geometry proposals' says.
- **Never run a paint pass with the check off.** In a first local trial without it, a small 4-bit model returned a convincing weathered wall and replaced the roof with a mansard and dormers.
- **Test an image model on three to five views before a run,** and count the share of the clay render it paints over. On one scene a masked-fill model painted over 26% of the blockout where an edit model painted over 1 to 5%.

## The keep rule for a paint pass

Keep the paint when all of these hold, and otherwise revert the part to its library material and record why:

- the texture measure in close views of the parts that use the unit rises beyond its noise band;
- the whole model's score and every check view stay within their bands, since paint must not move shape or lines;
- every view passed the fidelity check;
- the visual gate still passes on the review shots, with an added check for the class: no doubled detail at view borders, no stretched ground, no invented text.

Critic and repair work the same way as diagnosis and pass.
A defect map marks the texels a viewer can see that are unpainted or hold under 40% of the detail the best view could give.
Aim one repair camera at each cluster of defects, paint only what that view captures better, and stop at the budget.

## The atlas

- **Unwrap automatically where UVs are missing, stacked or tiling,** with xatlas, and keep valid hand-made charts.
- **Size UV islands by what a viewer sees.** Shrink islands no viewer position can see to about a quarter of their size, and repack. On sample scenes this gave the seen faces 1.1 to 1.4 times the texels along each side.
- **Resample the painted atlas to the object's shared texel density at the export step,** so a painted part and a library part beside it look equally sharp. More atlas pages recover no detail that the views lack.

## Surface response

The paint supplies base colour only.

- **Take roughness and metalness from the part's library material,** and vary them with the paint only inside that material's range.
- **Never read paint brightness as height.** Derive height for relief below the modelled scale from the delit colour together with the surface's openness and curvature, and derive the normal from that height.
- **Do not ask an image model for material maps.** It draws them instead of measuring them: the edges of one drawn height map agreed with the surface at 0.52, where a predicted map agreed at 0.84.
- **Bake ambient occlusion and a bent normal from the geometry,** not from the paint. The **bent normal** is the mean open direction at a point, and it lets sky light and reflections be dimmed by direction.
- **Use parallax occlusion mapping only for close relief on a flat part.** It moves the apparent surface in the shader and changes no silhouette, collision or cast shadow, so relief that the score sees stays geometry.
- **Add weathering as the library does,** as masks from openness and curvature: dirt in cavities and wear on convex edges.

## Providers and cost

A paint run is tens of views, and repairs add more.

| Provider | Cost | Trade-off |
|---|---|---|
| A local model, such as FLUX through ComfyUI or diffusers, or Hunyuan3D-Paint | Free | Slow on a laptop, large downloads, and one job at a time under the GPU lock. |
| A hosted model | About 1 to 4 US cents a view; whole scenes ran from 0.78 to 1.76 US dollars | Fast, and the larger edit models hold the clay render better. Needs a key and the user's approval. |

- **Default to a local model,** as [toolkit.md](toolkit.md) says.
- **Before any paid call, print the plan without painting:** the views, the model and the cost. Ask the user for approval with a spending cap, and stop at the cap.
- **Run as planner, actor and critic under one budget:** plan the views and their cost, paint, score the defects, and repair until the budget or the keep rule ends the run.
- **Save each view as it lands,** so a crash or a full queue loses one view and no money is spent twice.
- **Mix the two when the budget is small:** hosted views for the first and largest views, which set the look, and local views for repairs.

## Geometry proposals

Views can also show where geometry is missing.
Use the solved reference photos for this, and painted views of one unit only.

1. **Estimate metric depth and normals for each calibrated view,** and subtract the model's own depth from the geometry buffer.
2. **Lift per-view part masks into 3D.** Match the masks between views by reprojection, and fuse each matched group into its own volume, so neighbouring protrusions stay separate instead of joining into one lump.
3. **Route each residual by its size against the depth noise.** One depth model's noise was 26 to 45 mm on clean renders and 71 to 103 mm on painted views at 20 m. Treat a residual above three times the noise as a volume to add. Treat a shallower one as a recess read from normals. Move the camera closer to lower the noise.
4. **Aim the next views at what is unseen:** undersides, porches and concave corners that the first ring of cameras missed.
5. **Build each accepted proposal as a named part** with the techniques in [construction.md](construction.md), as watertight solids joined by exact booleans, not as a fused scan.
6. **Audit the result before scoring:** no open edges, no self-intersections, no part floating free, each part resting on a support under its centre of mass, and nothing inside a volume reserved as clear, such as a road or a door's swing.
7. **Score and apply the keep rule,** and write the pass's record with its cost, its audit results and the decision.

A proposal from a painted view is a hypothesis, because the image model invented what it shows.
Build it only when a real photo shows the same feature, or when the subject is imagined.
Run the same steps on the solved reference photos first, since their residuals are facts.
Keep segmenter prompts narrow: a loose prompt, such as a stone type, matched a whole facade and joined every volume into one.

## Sources

- [wrong-nebula/potemkin3D](https://github.com/wrong-nebula/potemkin3D) at commit `6626577`, Apache 2.0, which extends [Patch-gg/trompe](https://github.com/Patch-gg/trompe): camera planning, clay and geometry-buffer renders, sequential painting, the fidelity check, projection by quality, view labels, atlas layout, surface response, providers and the measured figures for them.
- [wrong-nebula/coevolution](https://github.com/wrong-nebula/coevolution) at commit `3918b0e`, Apache 2.0: registration by edges, metric depth and its noise, mask lifting into separate volumes, next views, the audits and the per-pass record.
