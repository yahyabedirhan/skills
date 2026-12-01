# Glossary

These are the words this skill uses, each defined once.
Use them the same way every time, and explain one to the user the first time it matters, because a consistent vocabulary is how a newcomer learns the craft.

## Geometry

**Mesh**: the surface of a model, made of vertices joined into polygons. Renderers draw it as **triangles**, so budgets count triangles.

**Topology**: how the polygons of a mesh connect. Clean topology follows the form, such as rings of quads around a wheel arch; messy topology, such as from a voxel remesh, renders fine but is hard to edit by hand.

**Normal**: the direction a surface faces at a point. Smooth shading blends normals across polygons; flat shading shows each polygon as a facet. Wrong normals show as dark patches or ripples in reflections.

**Silhouette**: the outline of a model against the background from one view. It is the most robust thing to compare with a reference.

**Blockout**: the first version of a model, every part in its simplest form at the right size and place, with no detail.

**Part**: a piece of a model that can be built, scored and versioned on its own, such as a roof or a wheel.

**Part tree**: the parts of an object as a tree, grown by splitting a part that plateaus into named children.

**Part mask**: the pixels where one part shows in a view, in the model and in the reference.

**Part ruler**: the score of one part inside its part mask, with close crops where the part is small.

**Object**: a model with its own references, scorecard and checkpoints. A part that outgrows its parent is promoted to an object.

**Assembly**: an object that places its child objects and owns only what joins them.

**Module**: a part that repeats, such as a seat, a column or a window, built once and placed many times.

**Component**: a module shared by several objects, with parameters, versions and a score over every place it is used. An object **pins** the version it uses.

**Instancing**: drawing many copies of one module from one mesh and a list of positions, which costs one draw call instead of one per copy.

**Loft**: a surface swept through a series of cross-sections, such as a car body built from its section at each station along its length.

**Visual hull**: the largest volume consistent with a set of silhouettes: every point that projects inside the outline in every view.

**Boolean**: cutting or joining one mesh with another, such as subtracting a cylinder to cut a wheel arch.

**Modifier**: a non-destructive operation in Blender, such as subdivision, mirror, array, bevel, decimate or smooth, applied when the model is exported.

**Retopology**: rebuilding a messy mesh as a clean one over the same shape.

**Decimation**: reducing the triangle count of a mesh while keeping its shape.

## Surface

**Material**: how a surface responds to light. This skill uses **PBR** (physically based rendering) materials with base colour, roughness, metalness and normal.

**Base colour**: the colour of a surface without lighting, also called albedo.

**Roughness**: how blurred a surface's reflections are, from 0 (mirror) to 1 (chalk).

**Metalness**: whether a surface reflects like a metal (1) or a dielectric such as paint or plastic (0).

**UV map**: the 2D coordinates that place a texture on a 3D surface. **Projection UVs** come from projecting the surface onto an image from a camera.

**Texture**: an image used by a material, such as a base colour, roughness or normal texture.

**Atlas**: one texture that holds the textures of many parts, so they share one material and one draw call.

**Texel density**: texture pixels per metre of surface. Even texel density keeps detail consistent across a model.

**Decal**: a small texture placed on top of a surface, such as a sign, a number or a crest.

**Trim sheet**: a texture of strips (edges, panels, rails) that many parts reuse by mapping their UVs onto a strip.

**Baking**: rendering detail from a high-poly model or a lighting setup into a texture for a low-poly model, such as a normal map or ambient occlusion.

**Ambient occlusion**: the darkening of creases and corners that ambient light reaches less.

**Painted projection**: an image model paints a render of one material tile or one component from a known camera, and the painting is projected back onto that unit's UVs. It never covers a whole facade or object.

**Clay render**: a render of the model in plain grey under overcast light, with no cast shadows, given to an image model to paint.

**Geometry buffer**: a render that stores each pixel's position, normal, UV and part instead of its colour.

**View label**: the one view a texel takes its paint from when several views see it.

**Delighting**: removing the light and shade baked into a photo or a painting, so only base colour remains.

**Bent normal**: the mean open direction at a point of a surface, baked with ambient occlusion.

**Parallax occlusion mapping**: a shader that moves the apparent surface by a height texture. It changes no silhouette and casts no shadow on other parts.

**Material class**: one of the few kinds of surface the scorer tells apart, such as paint, glass, dark plastic, metal and light.

## Light and rendering

**Render**: an image of the model made by a renderer. Blender has **Cycles**, a path tracer, and **EEVEE**, a real-time engine. three.js renders in the browser with WebGL.

**HDRI**: a panoramic image used as the environment light and reflection.

**Orthographic view**: a view without perspective, where size does not shrink with distance. Blueprint views of front, side and top are orthographic.

**Perspective view**: a view like a camera's, set by a **focal length** or field of view.

**Camera solve**: recovering a reference photo's camera position, direction and focal length, so a render from that camera matches the photo.

## Delivery

**GLB**: the binary form of glTF, the standard file for 3D on the web, holding meshes, materials and textures in one file.

**Draw call**: one request from the renderer to the GPU. Fewer draw calls render faster; each material on each mesh costs at least one.

**Level of detail (LOD)**: lighter versions of a model shown when it is small on screen or while the camera moves.

**Budget**: the limits the delivered model must meet: triangles, draw calls, texture memory, file size and frame time.

## Method

**Reference**: an image, model or viewer capture that shows the real subject. A **score view** is a reference the score compares against; a **check view** is one the score never uses, kept to catch overfitting.

**Reference manifest**: the list of references, each with its source, date, content, role and solved camera.

**Scorecard**: the views, measures, targets and plateau rule that define how close the model is.

**Pass**: one change for one named cause, followed by a full score.

**Checkpoint**: the saved record after the blockout and after each pass: the score, the images and one paragraph.

**Diagnosis map**: an image that shows where a measure loses points, such as the pixels where the model's class differs from the reference's.

**Ceiling**: the best score a measure can reach with the current approach, found by scoring the approach's own ideal input, such as the traced material maps, against the reference.

**Plateau**: three scored passes that together raise the overall score, or a part's score, by less than 1 point.

**Ruler**: everything that turns a model into a score: the views, cameras, masks, seeds, score light and measure code. A **ruler step** changes one of them and rescores the kept model.

**Noise band**: how far a score moves when the same model is scored again with fresh renders. A change inside it is noise.

**Texture measure**: a score that compares the statistics of grain, contrast and joint spacing inside each material class, so it needs the camera only for scale.

**Keep rule**: the rule, written before a pass is scored, that decides whether the pass stays or is reverted.

**Base model**: a published 3D model of the subject that a build starts from and improves.

**Leap**: a pass that replaces a part's technique or its source instead of tuning its parameters.

**Fact pass**: a pass that sets a measured fact, kept when its loss stays inside the noise band.

**Method ledger**: the table of every checkpoint of a build, with its method, result, visual verdict and reason.

**Craft checklist**: the details a benchmark-quality model of the subject shows, each counted present or missing.

**Visual gate**: written checks for the subject's class, passed on review shots from fixed angles before a model is sealed or placed.

**Journal**: the HTML page that tells how the model was built.

## Kinds

**Kind**: a class of subject with a playbook of its own, such as car, building, landscape or street.

**The bar**: the quality of a finished object of the kind that the user accepted, written as the numbered lines of the kind's 'The bar'. A new object stands beside it on the review shots.

**Review shots**: the fixed views a kind is judged on, each beside the photo of the same view.

**Track**: one of the two routes of the building kind: landmark or ordinary block.

**Wing**, of a building: one block of a building with its own footprint, height and roof.

**Front**: one face of a building. **Element**: a part of a front, such as a bay, a column or a cornice. **Facade kit**: the shared components that dress the fronts of ordinary blocks.

**Species**: one kind of tree or shrub, with its variants. **Stand**: the trees of one park, wood or street.

**Class material**: a library material laid on every area of one ground class, such as asphalt or lawn.

**Station**: in the street kind, one place with its own photo, such as a bus stop; its furniture is placed and judged there.

**Component kit**: a folder of shared, versioned components. **Family's kit**: a folder of shared tools for one family of models, such as the car kit.

## Cars

The words of [kind-car.md](kind-car.md).

### Identity

**Generation**: one design of a model, sold for several years under one code, such as a second generation with its maker's code.

**Facelift**: a mid-life change inside one generation, mostly to the bumpers, the lamps and the grille. The doors, the roof and the glass usually stay.

**Trim**: the equipment grade of one car, which changes its wheels, lamps, bumpers, chrome and badges.

**Market**: the country a car is sold in, which changes its plates, its trims and sometimes its name.

**Variant**: a use of the car that changes its look, such as a taxi or a police car.

**Identity card**: the record of a car's make, model, generation, facelift, body style, trim, market, colour and variant.

### Body

**Body shell**: the fixed painted structure that the doors, the bonnet and the boot lid hang on.

**Bonnet**: the panel over the engine. **Boot lid**: the panel over a saloon's boot. **Tailgate**: the rear door of a hatchback, an estate or an SUV, hinged at the roof.

**Wing**, of a car: the body panel round a front wheel.

**Greenhouse**: the glass and the pillars above the beltline. **Beltline**: the line along the bottom of the side windows.

**Pillars**: the roof's supports, named A, B, C and D from the windscreen back.

**Shut line**: the visible gap between two panels, also called a panel gap.

**Arch**: the opening in the body round a wheel.

**Wheelbase**: the distance between the front and rear axles. **Track**: the distance between the left and right wheels of one axle. **Overhang**: the body's length ahead of the front axle or behind the rear one.

**Hinge line**: the axis a door, a bonnet or a tailgate turns about.

### Wheels

**Rim**: the metal wheel. **Tyre**: the rubber on it. **Tread**: the grooved surface that meets the road. **Sidewall**: the tyre's side. **Shoulder**: the edge between them. **Sipe**: a thin cut in the tread.

**Hub**: the centre the wheel turns on. **Kingpin line**: the axis a front wheel turns about when it steers.

### Car method

**Donor**: a model of another car that lends parts, such as wheels or an interior, when no base passes.

**Carved blob**: a body fitted to silhouettes or drawings with no real parts. It scores well and fails the visual gate.

**Car frame**: the car's own coordinates: the origin on the ground midway between the axles, the nose along +y, +x to the car's right, +z up, in metres.

**Review set**: the fixed shots a car is judged on: closed, open and close views.

**Beside-the-bar sheet**: one image with this car, the bar car and the photo side by side in each review view.

**The bar**: the quality of the finished car the user accepted, written as the nine lines of `kind-car.md` > 'The bar'.

**Car leap**: the one run from the base model to the first review, which takes a car near the bar. **Polish**: the passes after it, one cause each.
