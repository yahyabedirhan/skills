# Toolkit

Every tool here is free.
Install what a project needs and record what you installed in the project's README, so the user knows what is on their machine.
Ask before using a paid service; none is a default.

## Building and rendering

- **Blender, headless:** `blender -b --factory-startup --python build.py -- <args>` runs a build script without a window. Keep each script deterministic, so the same inputs give the same model. Blender 4 and later name the Principled BSDF inputs `Coat Weight`, `Emission Color` and `Specular IOR Level`.
- **Cycles:** use it for score renders, because its light paths can be controlled exactly: a world that lights diffuse rays evenly and shows glossy rays a dim colour, set with the Light Path node. Use the GPU, such as Metal on a Mac; the first render compiles kernels for several minutes.
- **One GPU lock:** when several agents or jobs share a machine, serialise GPU renders through one lock, build on the CPU outside it, and start GPU tool sessions inside it. Never edit a job's inputs while it waits for the lock, because it builds what it finds when it gets the lock.
- **Before a job queues for the lock,** run its build with no render, and test its arguments: a job fails only when its turn comes, and one failed on its first import after an hour's wait. Queue it from a snapshot of its inputs when the files must keep changing. In zsh, split a list held in a variable with `${=VAR}` or use an array.
- **Blender's Python API at scale:** some lookups, such as `Object.children`, scan the whole scene, so a loop over them is quadratic. Batch removals and build a parent map once; one cleanup fell from 35 minutes to 7.
- **Exact booleans:** a cutter that overlaps itself, such as a niche's half-dome on its hemicycle, empties the mesh unless `use_self` is set. Apply each cut in turn.
- **Check `HEAD` before `git commit --amend`,** and never chain an amend after a command that can fail, or the amend rewrites the commit before it.
- **Preview a new camera's first frame before a long queue.** One review camera sat inside a row of seats, and its job was wasted.
- **Waiting on a process:** match it by its PID or a lock file. `pgrep -f` with the command's own name also matches the waiting loop, so the wait never ends.
- **Float bakes:** read Blender's EXR bakes back in Blender and hand them on as `.npy` arrays, because a Python OpenCV wheel may lack the EXR codec and an array keeps the float values exactly.
- **EEVEE:** fast previews and turntables. It ignores some light-path tricks, so it is not the score renderer.
- **blender-mcp** (`ahujasid/blender-mcp`): a Blender add-on and MCP server that let an agent run Python in a live Blender window and look at the viewport. Useful for interactive sessions and visual checks; the headless scripts stay the source of truth.
- **ffmpeg:** turntable videos and GIFs from rendered frames.

## Measuring and image work

- **Python with numpy, scipy, scikit-image, pillow and opencv-python:** masks, class maps, edges, scores, diagnosis maps and image composites. Keep it in a project virtual environment, made with `uv`, and run scripts with `python -I`.
- **OpenCV calibration:** `solvePnP` and `calibrateCamera` solve a reference photo's camera from known points.
- **fSpy** with its Blender importer: solves a camera from vanishing lines in a photo of a building.
- **SAM 2** and **DINOv2**, run locally: part masks for photos whose colours vary, and a semantic similarity tiebreak.

## Capturing references

- **Playwright:** drives web viewers headless with fixed window sizes and scripted cameras, for repeatable captures.
- **The user's Chrome,** through Claude in Chrome: pages that need the user's session or a real browser, such as Google Earth's 3D view. Hide the interface and fix the window size before capturing.
- **Web search and fetch:** facts and image sources.

## Delivering

- **Blender's glTF exporter:** GLB with JPEG or WebP textures.
- **glTF Transform with KTX-Software:** converts a GLB's textures to KTX2.
- **three.js:** the runtime. Load a GLB with `GLTFLoader`, instance modules with `InstancedMesh`, switch detail with `LOD`.
- **3D Studio,** through `studio3d` and `/3d-studio`: components, versions, variants, checks, shots, performance measures and the user's app.

## Generating

- **TRELLIS and Hunyuan3D,** run locally where the machine allows: a rough starting mesh from images, for organic one-off objects only.
- **FLUX through ComfyUI or diffusers, and Hunyuan3D-Paint,** run locally: the image models for painted projection. Run them inside the GPU lock.
- **potemkin3D** (`wrong-nebula/potemkin3D`, Apache 2.0): a painted-projection engine with a CLI and an MCP server. Its hosted painting is paid and needs `allowPaid`; plan with `--plan-only` first.
- **coevolution** (`wrong-nebula/coevolution`, Apache 2.0): depth residuals, mask lifting, proposals, audits and a bake from calibrated views. Every stage but painting and its sculptor agent is free; start with `python3 coevolution/cli.py doctor`.
- **MoGe and MapAnything,** run locally: depth and normals from a view, for the fidelity check and geometry proposals.
- **xatlas:** automatic UV unwrapping. **manifold3d:** watertight booleans in Python. **CoACD with MuJoCo:** a support and gravity audit of parts.
