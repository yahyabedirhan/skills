# WebGL delivery

Detail and speed are separate concerns: build the model at full detail, then deliver it so a browser draws it fast.
Measure the delivered file against the brief's budgets, and render the score views from it again, because export steps can lose detail.

## Budgets

Rough figures for one model on a modern laptop in WebGL, to adjust in the brief:

| Kind of model | Triangles | Draw calls | Texture memory |
|---|---|---|---|
| A prop or vehicle in a scene | 20k–100k | under 20 | under 32 MB |
| A hero building viewed alone | 0.5M–3M with instancing | under 200 | under 256 MB |

Count instanced triangles separately: a million seats from one instanced module cost one draw call but still cost vertex work.

## Making it light

- **Decimate** where the detail is invisible, and compare the silhouette before and after.
- **Join by material:** merge every part that shares a material into one mesh, because each material on each mesh costs a draw call.
- **Instance** modules: three.js `InstancedMesh` in code, or the `EXT_mesh_gpu_instancing` glTF extension in a GLB. Check that the exporter and the loader in use support it before relying on it.
- **Compress textures:** JPEG or WebP for colour, and halve any texture whose texels are larger than the pixels it covers on screen.
- **Use KTX2 textures for large atlases,** such as a painted atlas: they stay compressed on the GPU, where a JPEG expands in full. One engine measured a quarter of the GPU memory and a third of the file size against PNG. Load them with three.js `KTX2Loader`, and check that the target engine reads `KHR_texture_basisu`.
- **Levels of detail:** a lighter mesh for far views, chosen by screen size with three.js `LOD`. Bound the decimation error in metres, protect thin features, and allow collapse across UV and material seams; without that, one far mesh of 308k triangles stayed at 308k. Render the far copy beside the near one from its switching distance.
- **Bake a far level for a group of parts with their own textures,** such as vehicles or boats: merging by material barely cuts calls when the parts carry many distinct looks. Four ferries drew 407 calls; merged by material, 370; as a far level with each part's mean colour baked into vertex colours, 9.
- **Choose the level of detail before the frame,** not in a mesh's render callback, because a renderer that culls the empty meshes never calls it.
- **Parent instances to one node before a GPU-instanced export.** One export fell from 36,642 nodes to 3, and from 7.8 MB to 1.5 MB.
- **Measure frame time on the target GPU,** not triangle counts. Ten thousand trees as one `BatchedMesh` drew at 120 fps on one machine and cost 1.5 to 6 ms a frame on another, where an `InstancedMesh` per species cost about 1 ms.
- **Measure a whole-scene light change twice, in separate runs, before a keep decision.** One draft gave 10.4 ms and then 13.1 ms at the 95th percentile. Measure an environment map apart from the shadows, because it costs on every material on its own.
- **Measure each full-screen pass alone against the frame budget.** At world scale, bloom added 12 ms and ambient occlusion with reflections ran at 60 to 98 ms a frame.
- **Count the draw calls of a planar reflection before you choose it,** because it draws the scene a second time: one mirror image of a shore took a sea view from 6.5 to 11 ms.
- **Make a far impostor face the eye and carry the lit tone of what it replaces.** Cards that were paler than their figures, and edge-on from the side, failed on sight.
- **Put a camera at each real viewer position among the frame-time cameras,** such as street level, and count triangles per level at the loader's draw distance.
- **Draw a still scene's shadow map once and keep it.** One kept 4,096 px map cost no measurable frame time.
- **Give each part of an assembly its own triangle budget.**
- **Keep the old look as a variant when a leap changes the look,** so a review compares the two under one camera.
- **Progressive quality:** draw a light version while the camera moves and the full one when it stops, or lower the pixel ratio during motion. This keeps orbiting smooth without lowering the model's detail.

## Checks before export

Check each delivered asset with numbers before the review shots, and fix or accept each finding with its reason:

- **Z-fighting:** two surfaces that face the same way within 1 mm and overlap; 5 mm in a large scene.
- **Back-to-back faces:** boxes glued face to face. They waste triangles and bake black.
- **Floating parts:** a piece that touches nothing within a small tolerance, unless it is meant to float.
- **Inside-out parts:** a closed piece whose faces point in.
- **Broken surfaces:** edges with more than two faces, stray edges, collapsed faces and unwelded duplicates.
- **Scale:** unapplied or negative object scale. A negative scale flips the faces on export.
- **Materials:** an empty slot, a data map read as colour, a missing image.
- **Ground:** a prop's lowest point at z 0, so it neither floats nor sinks.

The list is adapted from the `blender-asset-qa` skill of EL4CTEO/blender-skills at `ab601e2`, MIT.

## Engine targets

Keep one model and write each engine's file from it, so the plan stays engine-neutral:

| Target | File | Normal map | Packed map | Collision |
|---|---|---|---|---|
| three.js and the web | GLB | OpenGL | R occlusion, G roughness, B metalness | none |
| Godot | GLB | OpenGL | as the web | mesh name suffix `-col`, `-colonly` or `-convcolonly` |
| Unreal | FBX, or GLB through Interchange | DirectX: flip green | as the web | `UCX_<mesh>_<nn>` meshes |
| Unity URP | FBX | OpenGL | R metalness, A smoothness, which is 1 minus roughness | a simplified mesh collider |

- **Count the vertex splits.** The GPU draws one vertex per unique position, normal, UV and colour, so every UV seam and hard edge duplicates vertices: an engine's count is often 1.5 to 3 times Blender's.
- **Halve the triangles per level of detail,** and switch at about 0.5, 0.25 and 0.125 of the screen. Keep the pivot, the bounds and the materials, or fewer materials, at every level.
- **Count texture memory before compression:** RGBA8 with mipmaps takes 5.3 MB at 1k, 21 MB at 2k and 85 MB at 4k. GPU compression cuts that four to eight times, and packing three grey maps into one cuts it three times.
- **Reopen every exported file,** and check its size, its scale, its counts of meshes, materials, images and animations, and, for FBX, an armature at scale 1 and not 100.
- **Use Blender 5.3's names for compressed images in glTF:** `export_image_add_compressed_images` with `export_compressed_images_type` set to `WEBP` or `KTX2` replaced the WebP options.

The table and these rules are adapted from the `blender-export-pipelines` and `blender-game-optimization` skills of EL4CTEO/blender-skills at `ab601e2`, MIT.

## Exporting a GLB from Blender

- glTF is Y-up: the exporter turns Blender's Z-up scene, so turn it back in the loader when the target is Z-up.
- Every node a modifier or a material needs must be exportable: the exporter keeps image textures linked to the Principled BSDF, and drops procedural nodes and mix nodes, so bake those to images first.
- Hidden objects still count in bounds in many tools; remove an optional part from the scene instead of hiding it.
- Check the exported file's contents: the primitives per material, the vertex and triangle counts, and the image sizes and formats.
- Check the maps in the delivered GLB, not in Blender, because the export converts them. Watch the active UV layer, glTF's flipped V axis, and maps applied by hand in three.js: set `flipY = false` and a normal scale of (1, −1), as `GLTFLoader` does for its own.
- Ship a texture shared by several parts once: export the parts without images and load the maps once in the viewer. Five parts that each embedded the same maps held 25.7 MB on the GPU; shared, they held 5.1 MB.

## Other engines

A GLB from three.js's `GLTFExporter` needs fixes before a game engine such as Godot reads it right:

- Write float attributes and plain meshes when the engine refuses a required `KHR_mesh_quantization` or `EXT_mesh_gpu_instancing`; carry instance matrices in the node's extras and rebuild them as the engine's multi-mesh.
- Export only the finest level of a `THREE.LOD`, because the exporter writes every level and the engine draws them on top of each other; let the engine make its own levels.
- Drop an emissive map under a black emissive colour: the exporter leaves the black factor out, and an engine that reads the missing factor as white makes the surface glow.
- Turn on the engine's use of vertex colours as albedo when the model's colour lives in `COLOR_0`, or the surfaces come out white.
- Time a frame by the wall clock with vsync off where the engine reports no GPU time, as on Metal.

## 3D Studio

Deliver into 3D Studio with `/3d-studio`: one component per part and one for the whole model, a version per delivered take, variants for looks or levels of detail.
A sealed version copies the library files it imports, including GLB files, so keep heavy files few and reuse them across versions.
Check every variant, measure it with `perf`, shoot it, and seal it; show the user with `app show`.
