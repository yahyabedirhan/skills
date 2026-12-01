# Materials and textures

Materials make a correct shape read as a real thing.
Use PBR materials throughout, because Blender, glTF and three.js all speak base colour, roughness, metalness and normal the same way.

## Choosing how a surface gets its look

| Surface | Approach |
|---|---|
| Large plain areas, such as paint, concrete, grass or glass | A material with constant values or a tiling texture. |
| Repeated detail, such as seats, cladding panels or bricks | A tiling texture or a trim sheet shared by every module. |
| Unique detail in known places, such as lamps, signs, crests or markings | An atlas or decals, placed from the references. |
| Surface detail that a plain material lacks, such as stains, repairs and uneven stone, on a model that is already measured | Painted projection of one material tile or one component unit, as [painted-projection.md](painted-projection.md) says. |
| Fine geometry that is too costly to model, such as grooves, vents or bolts | A normal map baked from a detailed model or drawn. |

Free CC0 textures and HDRIs from Poly Haven and ambientCG cover most generic surfaces, such as concrete, steel, grass and asphalt.

## Geometry, not wallpaper

Shape stays geometry, and a texture carries material only.
A photo projected on a wall looks like wallpaper: its baked light and shadows disagree with the scene's light, and the user rejects it.

- **Copy no photo pixels onto the model.** Take positions, proportions and colours from photos, and build the look from your own materials. The one exception is an inscription or an emblem, as [painted-projection.md](painted-projection.md) > 'Inscriptions and emblems' says. Take a letter's shape from a font and only its place from the photo, and check that the font has every glyph, because a missing glyph draws nothing.
- **Model what casts a shadow.** A normal map casts no crisp shadow: plain walls with painted openings scored lines of 5.9 where modelled openings scored 36.8, and stepped blocks read as pixels.
- **Model a moulding as the shadow line the photo shows,** one strong edge at the right height, before you add its profile.
- **Use a normal map for relief below the modelled scale,** such as carving: read the fine part of a pattern as height. On one carved surface a normal map raised lines from 16 to 37, where 17 passes of part-scale geometry had reached 14.
- **When a colour fails on one side only, the light is wrong, not the material.** When two views want opposite colours on one surface, a shape is missing there.

## The material library

Build reusable PBR materials once and use them on every model, so stone, plaster, metal, tile and glass look alike everywhere and look real under light.

- **Author each material as a procedural node group in Blender,** periodic in UV space, and bake it headless with Cycles to a tileable set: base colour, normal, and one packed map of occlusion, roughness and metalness.
- **Use CC0 scans only as grain inputs** to the procedural material, not as the material, so the look stays your own and tiles cleanly.
- **Measure each material's base colour from the photos,** as the median of its class under a known exposure, and keep it in the facts with its source, together with its roughness, metalness and tile size.
- **Bake weathering per model** into vertex colours or a second UV set: dirt in crevices, wear at edges and rain streaks under sills. A tiling material plus a weathering mask looks used, and one material still serves every model.
- **Bake an occlusion mask on a merged watertight shell, or use shader occlusion.** On a wall built from abutting boxes, the hidden faces bake black and bleed into the visible ones: every wall of one building rendered grey.
- **Lay class materials by world position on a ground,** not a satellite photo draped over it. Six tiled materials by class raised one ground's score from 22 to 39.
- **Recolour a textured base asset by class and keep only its occlusion.** A garment's diffuse map can carry a print or a logo; a class colour tinted by its occlusion keeps the folds and drops the print.
- **Test a tile's seams against a step inside the tile that crosses the same feature,** not against the mean step. A stone tile whose edge lies on a course joint shows a seam step 2.2 times the mean but equal to the step across an inner joint, so the mean flags a good tile.
- **Make a window two materials:** the frame and the glass. Glass, lead and polished metal take their look from reflection and gloss, not from base colour, so tune their roughness against the sky they reflect.
- **Fit the exposure on a probe whose base colours come from the photos,** and refit it after a texture lands. Skip the sun's direction on overcast photos.

## Materials part by part

Apply materials along the part tree, leaf first, one part per pass, so each change has one cause and one ruler that can judge it.

1. Give the part its own UVs at the object's one shared texel density, so no part looks sharper or softer than its neighbour.
2. Assign a library material to the part, and record the material's version in the part's notes, as an object pins a component.
3. Bake the part's own weathering mask.
4. Judge the pass with the part's ruler and a close view's texture measure, as [parts-and-components.md](parts-and-components.md) > 'The part ruler' says.
5. Check the seams where the part meets its neighbours, then guard with the whole object's score.

A component carries its material and its version with it, so every place that uses the component matches.

## Traced material maps

When a reference shows where each material is, such as an orthographic capture, trace the material layout rather than the pixels:

1. Sort each reference pixel into a material class with fixed colour rules.
2. Clean the class map: fill badges and other unwanted marks from their surroundings, remove speckles with a majority filter, and make it symmetric when the subject is.
3. Paint your own colour for each class into an atlas, with lines in a slightly different tone of the same class where the reference shows design lines, such as lamp internals or panel seams.
4. Give every face atlas UVs by projecting it onto the reference view it faces most directly.

This keeps the model's look your own while every detail lands where the reference has it.
Its limits: the detail is flat, so it reads best from a distance, and a face seen by two views can take only one view's colour.
A trace from sunlit photos bakes the cast shadows in, and the render casts its own on top, so trace from overcast photos or remove the sun's shadows first.
Score a traced texture on photos it was not traced from, because a texture traced from the score views and scored on them is circular.

## Values that read correctly

- Keep each material's rendered value inside its class, with margin, under the score light. Check it from the rendered values per class after each material pass.
- Real paint, plastic and glass reflect about 4 % at facing angles and much more at grazing angles. A dark material in a bright reflective environment turns grey at its edges.
- Cap a water surface's grazing reflectance, and let a facet that turns away from the viewer mirror the water instead of the sky. Plain Fresnel rising to 1 made a sea seen from a few metres a mirror of the pale horizon; a cap of 0.35 and a dark reflection for facets facing away raised its colour measure from 33 to 86, because a wind-roughened surface hides part of its own grazing reflection.
- Measure an HDRI's sun from its brightest point, not from its capture time: a time-based estimate said 49 degrees where the image showed 40. When a directional light is the sun, clamp the HDRI's sun disc, or the scene is lit by two suns.
- Measure a ground material's colour as the median of its whole mask, not of a patch. A patch that mirrored the sky set a paving too bright, and the exposure fitted on it made every vertical face 2.4 to 3.6 times too dark.
- Look at dark parts brightened: a base colour under 0.01 renders as flat black and hides the geometry.
- Raise a black measured below any real albedo to the floor of real dielectrics, about 0.02 linear, and record why.
- Keep a material that computes its own light out of the renderer's tone mapping, or the tone curve lifts and greys it.
- Real-world base colours are darker than they look: fresh snow is about 0.8, concrete about 0.35, asphalt about 0.05. Bright base colours make a model look like a toy.
- **Keep metalness at 0 or 1.** Painted metal is a dielectric; values between 0 and 1 belong only on the pixels where rust or dust meets bare metal.
- **Read every data map as non-colour:** roughness, metalness, normal, occlusion, height and packed maps. A data map read as sRGB is the most common wrong material: washed-out normals and wrong roughness.
- **Break up roughness by 0.1 to 0.2 across a surface.** One constant roughness reads as CG before any colour does.
- **Judge base colours under a neutral view transform,** such as Khronos PBR Neutral, which shows albedo as it is and matches three.js `NeutralToneMapping`. Judge the look under the delivery's own transform.

The last four rules are adapted from the `blender-pbr-materials` skill of EL4CTEO/blender-skills at `ab601e2`, MIT.

## Atlases and texel density

- Pack the textures of parts that share a material into one atlas, so the parts can join into one mesh and one draw call.
- Keep texel density even across parts at the size the model is seen. Raise it only where the camera goes close, such as the seats near a viewing position.
- Leave padding around each region in an atlas, because texture filtering samples beyond the edges: about 4 px at 1k, 8 px at 2k and 16 px at 4k.
- **Measure the density, do not estimate it:** pixels per metre per island, from its UV area, its surface area and the texture's size. Keep the spread inside one asset under 1.3, and a hero asset within twice the scene's density.
- **Set the density from the viewer's distance.** Studio baselines are 1024 to 2048 px/m for an object a first-person viewer touches, 512 to 1024 for its surroundings, 512 for a third-person game and 128 to 256 for a top-down view.
- **Make every hard edge of a game mesh a UV seam,** from about 60 degrees, so the normal map never has to bend across a split.

The density figures and the seam rule are adapted from the `blender-retopology-uv` skill of EL4CTEO/blender-skills at `ab601e2`, MIT.

## Baking

Bake when the delivered model must look like a heavier one: normals from a detailed model onto a light one, or ambient occlusion into the base colour of static parts.
Bake in Blender with Cycles, then check the baked result under the delivery renderer, because a bake that looks right in Blender can show seams in three.js.

Prepare the light model first, because most bake faults start here:

1. UVs with no overlaps, and stacked or mirrored islands moved one tile to the side for the bake.
2. Hard edges on UV seams only.
3. Triangulated the way the engine will triangulate it, so the bake and the engine share tangents.
4. The detailed model covers the light one and stands out of it by less than the ray distance. Set the ray distance just above the largest gap; use a cage, an inflated copy of the light model, where one distance fails.
5. Neighbouring parts baked apart, or moved apart for the bake, so one does not project onto the other.

| Fault in the bake | Cause | Cure |
|---|---|---|
| Wavy lines on round parts | Too few segments on the light model | More segments, or a cage |
| Details that lean | Rays follow the averaged normals | Hard edges with seams, a cage, or bake the detail apart |
| Black areas | Rays miss or hit back faces | A longer ray distance; fix flipped faces |
| Seams in the engine | Thin padding, a hard edge inside an island, or other tangents | More padding, seams at hard edges, the same tangent basis |
| Another part's detail | Parts too close | Bake each part apart |
| Relief that looks inverted | The green channel's convention | OpenGL for glTF, Godot and three.js; DirectX for Unreal |
| Bands on smooth gradients | 8-bit depth | Bake at 16 bits |

- **Pack occlusion, roughness and metalness as R, G and B** in one map, as glTF and Unreal read it.
- **Derive a curvature map from the baked normal,** convex light and concave dark, and drive edge wear with it, as 'Wear, grime and decals' says.

The checklist and the table are adapted from the `blender-texture-baking` skill of EL4CTEO/blender-skills at `ab601e2`, MIT.

## Wear, grime and decals

Weathering is a stack of masks, each with a physical cause, over the clean library material:

| Layer | Mask | Look |
|---|---|---|
| Edge wear | Convex curvature, broken by noise: edges get hit | The material underneath: bare metal, primer, raw wood |
| Rust | Cavities and worn edges, with blotches | Orange-brown, metalness 0, roughness about 0.85 |
| Grime | Concave curvature and low occlusion: dirt stays where nothing wipes it | Darker and rougher |
| Dust | Faces that look up, in patches | Lighter, roughness about 0.9 |
| Run-off | Below sills, copings and roofs | Darker streaks, as the photos show them |

- **Break every mask with noise in object space,** so wear is heavy in some places and absent in others, and stays on the object when it moves. Curvature alone looks even and procedural.
- **Set the curvature band to the bevel's width:** 1 to 3 cm on a prop, 5 to 10 cm on a building. It needs the bevels in the mesh; on a coarse mesh, bake curvature from the detailed model.
- **Keep the amount low:** 0.2 to 0.4 reads as used, and 0.7 and more as abandoned. Take the amount from the photos of this place.
- **Bake the stack into the delivered textures,** because an engine runs no Blender node tree.
- **Lift a decal off its surface,** about 2 mm, and never place one at zero offset, which is certain z-fighting. On a convex crease, subdivide the decal until no triangle dips under the surface.
- **Merge decals that share an atlas into one mesh,** because each decal mesh costs a draw call. Use the engine's decal projector for a decal that moves.
- **Map a trim sheet by rows:** unwrap each strip, then move its island onto the trim row the layout gives, and let it run past the tile in U to repeat.

The layers other than run-off, the amounts and the decal rules are adapted from the `blender-texturing` skill of EL4CTEO/blender-skills at `ab601e2`, MIT.
