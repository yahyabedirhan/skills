# People

People in a scene are figures from a base model, dressed, groomed and moved, and checked in motion, never only at rest.
`construction.md` > 'Base models' has the search, the licence and the size of a base figure.

The rules here are adapted from the `blender-clothing`, `blender-hair-grooming`, `blender-animation` and `blender-game-optimization` skills of EL4CTEO/blender-skills at `ab601e2`, MIT.

## Clothing

- **Build a fitted garment from the body:** copy the body's faces under it, push them out along their normals by the ease, then give them thickness outward. Ease is 5 to 10 mm for fitted cotton, 10 to 20 mm for a jacket, 15 to 30 mm for armour; thickness is 2 to 4 mm for fabric, 5 to 10 mm for leather.
- **Layer from the skin out,** each layer offset from the one below, and copy every layer's weights from the body, not from the layer below, so the layers move together.
- **Copy the weights from the body,** then limit them to four influences, normalise them and drop the tiny ones. Smooth them only on loose parts, such as a skirt or a coat.
- **Hide the body under the garment:** delete or mask the covered faces, and keep one ring of skin under cuffs and collars. It saves triangles and stops the skin poking through.
- **Give each body shape key a matching garment shape key,** so a body morph moves the garment with it. Measured in the source: a 30 % body morph poked through 346 vertices; with the matching garment key, none.
- **Check for poke-through in stress poses:** cast a ray along each covered body vertex's normal; a garment hit from inside, or closer than 0.5 mm, is a fault. Run it in each extreme pose, such as an elbow at 140 degrees and a knee at 150.
- **Bake folds into a normal map** and keep the garment mesh light.

## Hair

A crowd's hair is cards, not strands, because strands cost too much to draw in real time.

- **Lay cards in layers from the scalp out:** dense, wide, opaque cards that hide the skin, then middle layers, then thin flyaways on top.
- **Bend each card in an S or C shape,** never a flat plane, and check it from every angle, because a flat card vanishes edge-on.
- **Run each card's V from root 0 to tip 1,** so a root-to-tip map can darken roots and fade tips.
- **Draw cards with alpha test or dither,** with no back-face culling. Alpha blending sorts wrongly in a crowd.
- **Budget the cards:** 20k to 60k triangles for a hero, 5k to 15k for a figure in a crowd, and far less for a far level.
- **Convert cards to a solid where alpha cannot be sorted,** such as a far level, as `construction.md` > 'Base models' says.

## Motion

- **Retarget a motion clip by each bone's world rotation from its rest pose,** applied on the target bone's own rest orientation. Bone rolls, axes and proportions then do not matter. Scale the hips' travel by the ratio of hip heights.
- **Match the rest poses first:** a T pose and an A pose differ most at the shoulders.
- **Check the bone map before the bake,** and map fingers and props by hand.
- **Keep one action per clip,** named after the rig and the clip, and make a loop's first and last frames equal: measure the pop between them per bone in degrees and metres.
- **Carry root motion on the root bone,** and leave the hips their bob and sway; an in-place clip keeps its root at the origin.
- **Bake constraints and IK to keys before export,** and export only the deforming bones, with at most four influences per vertex.
- **Clean captured motion:** thin the keys, smooth the curves, and pin the feet where they should not slide.

## Crowds

Measure a crowd's cost at the real viewer's position, with its levels of detail and impostors, against the frame budget, as `webgl-delivery.md` says.
