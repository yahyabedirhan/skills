"""Render the visual gate's review shots of a parts .blend (the render lock).

Usage: blender -b <parts.blend> --python render_review.py -- <out_dir> [--open | --both] [--close wheel,front,cladding] [--hdri <file.hdr> [--hdri-rot <radians>]] [--street <file.hdr> [--street-rot <radians>] [--plain-ground]] [--path-trace <samples>] [--size 1600x1000]
       [--long <length m>] [--target-z <m>] [--nose <y>] [--wheel x,y,z] [--colours]

`--street` puts the car in the HDRI's own street: the HDRI is the only light and the backdrop, and the ground is a
disc that carries the HDRI's lower half projected from its capture point (1.6 m up), with its albedo scaled by the
sky's measured irradiance so the unshadowed ground matches the backdrop and the car's shadow falls on real asphalt.
`--plain-ground` keeps the HDRI light and sky but lays plain asphalt. The exposure is set from the sky's irradiance
so white paint lands just under white. `--path-trace <samples>` path-traces (denoised) so paint, glass and chrome
mirror the street; without it the shots are Eevee.

The gate's shots: front three-quarter, rear three-quarter, side and front at eye level (1.5 m); with `--open`, every
empty that carries `open_deg` (tools/split_parts.py) is turned to it first and the shots are named `open-*`.
The light is a soft sky with a clear sun and a medium-high contrast look, so black plastic and tyres read black; the floor a mid-grey studio plane that catches the shadows. Eevee,
so a shot takes seconds. The car frame: nose +y, x the car's right, z up.
A long vehicle, such as a bus, passes `--long <length m>` so the cameras stand back by its length over 4.4 m,
`--target-z` for the height they aim at, and `--nose <y>` and `--wheel x,y,z` for its close views.
`--colours` renders the front three-quarter in the first four palette colours.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0])
out.mkdir(parents=True, exist_ok=True)
OPEN = "--open" in args
BOTH = "--both" in args  # the closed shots, then the open shots, in one run: one render-lock job
W, H = (1600, 1000)
if "--size" in args:
    W, H = [int(v) for v in args[args.index("--size") + 1].split("x")]
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
if "--path-trace" in args:
    scene.render.engine = "CYCLES"
    scene.cycles.samples = int(args[args.index("--path-trace") + 1])
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.glossy_bounces = 4
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for dev in prefs.devices:
            dev.use = dev.type == "METAL"
        scene.cycles.device = "GPU"
    except Exception as e:  # no GPU: the CPU renders the same picture, slower
        print("cycles: cpu,", e, flush=True)
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.view_settings.view_transform = "AgX"
try:  # daylight contrast: the flat look washed black plastic and tyres to a mid grey
    scene.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
world = bpy.data.worlds.new("sky")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.82, 0.85, 0.9, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
scene.world = world
HDRI = args[args.index("--hdri") + 1] if "--hdri" in args else None
if HDRI:  # an outdoor sky as the light: it gives the paint, glass and chrome something to reflect
    nt = world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI)
    mapping = nt.nodes.new("ShaderNodeMapping")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping.inputs["Rotation"].default_value[2] = float(args[args.index("--hdri-rot") + 1]) if "--hdri-rot" in args else 0.0
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = 1.0
for attr, val in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
    if hasattr(scene.eevee, attr):
        setattr(scene.eevee, attr, val)
STREET = args[args.index("--street") + 1] if "--street" in args else None
KL = float(args[args.index("--long") + 1]) / 4.4 if "--long" in args else 1.0  # `--long <length m>`: a bus or a van; the cameras stand back in proportion
fm = bpy.data.materials.new("floor")
fm.use_nodes = True
if STREET:
    import numpy as np
    img = bpy.data.images.load(STREET)
    w_, h_ = img.size
    px = np.empty(w_ * h_ * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h_, w_, 4)[::4, ::4, :3]  # row 0 is the nadir
    el = (np.arange(px.shape[0]) + 0.5) / px.shape[0] * math.pi - math.pi / 2
    up = el > 0
    wts = (np.cos(el) * np.sin(el))[up]  # solid angle times the cosine to the ground's normal
    irr = (px[up].mean(axis=1) * wts[:, None]).sum(axis=0) * (math.pi / px.shape[0]) * 2 * math.pi  # per channel
    white = float(irr.mean()) / math.pi  # a white diffuse face's radiance under this sky
    scene.view_settings.exposure = math.log2(0.8 / (0.85 * white))  # 0.62 read too dark beside the photos
    print(f"street: irradiance {irr.round(3).tolist()}, exposure {scene.view_settings.exposure:+.2f}", flush=True)
    rot = float(args[args.index("--street-rot") + 1]) if "--street-rot" in args else 0.0
    nt = world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = img
    geo = nt.nodes.new("ShaderNodeTexCoord")
    vr = nt.nodes.new("ShaderNodeVectorRotate")
    vr.rotation_type = "Z_AXIS"
    vr.inputs["Angle"].default_value = rot
    nt.links.new(geo.outputs["Generated"], vr.inputs["Vector"])
    nt.links.new(vr.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = 1.0
    # the ground
    gt = fm.node_tree
    bsdf = gt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    noise = gt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 260.0
    noise.inputs["Detail"].default_value = 6.0
    gco = gt.nodes.new("ShaderNodeNewGeometry")
    nt2 = gt
    nt2.links.new(gco.outputs["Position"], noise.inputs["Vector"])
    bump = gt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.004
    gt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    gt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    grain = gt.nodes.new("ShaderNodeMapRange")  # aggregate: the asphalt's fine light and dark stones
    grain.inputs["To Min"].default_value = 0.72
    grain.inputs["To Max"].default_value = 1.28
    gt.links.new(noise.outputs["Fac"], grain.inputs["Value"])
    if "--plain-ground" in args:
        rgb = gt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (0.05, 0.05, 0.052, 1)
        base = rgb.outputs[0]
    else:
        sub = gt.nodes.new("ShaderNodeVectorMath")
        sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = (0, 0, 1.6)
        gt.links.new(gco.outputs["Position"], sub.inputs[0])
        gvr = gt.nodes.new("ShaderNodeVectorRotate")
        gvr.rotation_type = "Z_AXIS"
        gvr.inputs["Angle"].default_value = rot
        gt.links.new(sub.outputs["Vector"], gvr.inputs["Vector"])
        genv = gt.nodes.new("ShaderNodeTexEnvironment")
        genv.image = img
        gt.links.new(gvr.outputs["Vector"], genv.inputs["Vector"])
        sc = gt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "MULTIPLY"
        sc.inputs[1].default_value = tuple(math.pi / max(float(v), 1e-6) for v in irr)
        gt.links.new(genv.outputs["Color"], sc.inputs[0])
        # only the near ground carries the projection: farther out, standing things (parked cars, bollards) smear
        # along a flat ground, so it fades to plain asphalt between 4.5 m and 7.5 m
        sepg = gt.nodes.new("ShaderNodeSeparateXYZ")
        gt.links.new(gco.outputs["Position"], sepg.inputs[0])
        comb = gt.nodes.new("ShaderNodeCombineXYZ")
        gt.links.new(sepg.outputs[0], comb.inputs[0])
        gt.links.new(sepg.outputs[1], comb.inputs[1])
        ln = gt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        gt.links.new(comb.outputs[0], ln.inputs[0])
        fade = gt.nodes.new("ShaderNodeMapRange")
        fade.interpolation_type = "SMOOTHSTEP"
        fade.inputs["From Min"].default_value = 4.5
        fade.inputs["From Max"].default_value = 7.5
        gt.links.new(ln.outputs["Value"], fade.inputs["Value"])
        mixg = gt.nodes.new("ShaderNodeMix")
        mixg.data_type = "RGBA"
        # the far asphalt takes the projected street's own mean colour at the fade ring, so the road reads as one
        # road out to the horizon and not as a grey wall behind the car
        ring = px[int(np.argmin(np.abs(el + math.atan(1.6 / 6.0))))].mean(axis=0) * math.pi / np.maximum(irr, 1e-6)
        mixg.inputs["B"].default_value = (float(ring[0]), float(ring[1]), float(ring[2]), 1)
        print(f"street: far asphalt {ring.round(3).tolist()}", flush=True)
        gt.links.new(fade.outputs["Result"], mixg.inputs["Factor"])
        gt.links.new(sc.outputs["Vector"], mixg.inputs["A"])
        base = mixg.outputs["Result"]
    mul = gt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    gt.links.new(base, mul.inputs[0])
    gt.links.new(grain.outputs["Result"], mul.inputs["Scale"])
    cl = gt.nodes.new("ShaderNodeVectorMath")
    cl.operation = "MINIMUM"
    cl.inputs[1].default_value = (0.9, 0.9, 0.9)
    gt.links.new(mul.outputs["Vector"], cl.inputs[0])
    gt.links.new(cl.outputs["Vector"], bsdf.inputs["Base Color"])
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=160, fill_type="NGON", location=(0, 0, 0))
else:
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 1.5 if "--hdri" in args else 3.5
    sun.data.angle = math.radians(15)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    scene.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.32, 0.33, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
floor = bpy.context.active_object
floor.data.materials.append(fm)
cd = bpy.data.cameras.new("cam")
cd.lens = 50
NAME = (args[args.index("--suffix") + 1] if "--suffix" in args else "")
cam = bpy.data.objects.new("cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, float(args[args.index("--target-z") + 1]) if "--target-z" in args else 0.75))
CLOSED = {"front-three-quarter": (35, 1.6, 7.5), "rear-three-quarter": (145, 1.6, 7.5), "side": (90, 1.2, 8.0),
          "front-eye-level": (0, 1.5, 7.0)}
OPENED = {"open-front-three-quarter": (40, 2.0, 8.0), "open-rear-three-quarter": (140, 2.2, 8.5), "open-side": (90, 1.6, 8.5)}
if KL != 1.0:
    CLOSED = {k: (az, h, d * KL) for k, (az, h, d) in CLOSED.items()}
    OPENED = {k: (az, h, d * KL) for k, (az, h, d) in OPENED.items()}


def pose(opened):
    for o in bpy.data.objects:
        if "open_deg" in o and "axis" in o:
            o.rotation_euler["xyz".index(o["axis"])] = math.radians(o["open_deg"]) if opened else 0.0
    bpy.context.view_layer.update()


# Close views for a pass on one part: `--close <set>`, each a camera position and its target in the car frame.
# The wheel sits at the front right axle (`--wheel x,y,z`, the hub, default a compact SUV's); a car with other axles passes its own.
hub = Vector([float(v) for v in args[args.index("--wheel") + 1].split(",")]) if "--wheel" in args else Vector((0.78, 1.33, 0.34))
NOSE = float(args[args.index("--nose") + 1]) - 2.1 if "--nose" in args else 0.0  # `--nose <y>`: where the front bumper stands, for the front close views
CLOSE = {
    "wheel": {"close-wheel-side": (hub + Vector((1.6, 0, 0.05)), hub), "close-wheel-three-quarter": (hub + Vector((1.25, 1.0, 0.25)), hub),
              "close-tyre-tread": (hub + Vector((0.9, 0.9, -0.15)), hub + Vector((0.05, 0.15, -0.2)))},
    "front": {"close-grille": (Vector((0.35, 3.4 + NOSE, 0.85)), Vector((0, 2.05 + NOSE, 0.7))), "close-headlamp": (Vector((1.2, 3.0 + NOSE, 0.95)), Vector((0.6, 1.95 + NOSE, 0.85)))},
    "cladding": {"close-sill": (Vector((2.0, 0.3, 0.55)), Vector((0.85, 0.2, 0.32))), "close-rear-arch": (Vector((1.9, -2.2, 0.7)), Vector((0.85, -1.33, 0.45)))},
}
runs = [(False, CLOSED), (True, OPENED)] if BOTH else [(OPEN, OPENED if OPEN else CLOSED)]
if "--only" in args:  # a named few of the shots
    keep = args[args.index("--only") + 1].split(",")
    runs = [(o, {k: v for k, v in sh.items() if k in keep}) for o, sh in runs]
if "--close" in args:
    sets = args[args.index("--close") + 1].split(",")
    runs = [(False, {})]
    close_shots = {k: v for s in sets for k, v in CLOSE[s].items()}
    cd.lens = 50
    pose(False)
    for name, (loc, tgt) in close_shots.items():
        cam.location = loc
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / f"{name}{NAME}.png")
        (None if "--dry" in args else bpy.ops.render.render(write_still=True))
        print("wrote", scene.render.filepath, flush=True)
for opened, SHOTS in runs:
    pose(opened)
    for name, (az, h, d) in SHOTS.items():
        a = math.radians(az)
        cam.location = Vector((d * math.sin(a), d * math.cos(a), h))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / f"{name}{NAME}.png")
        (None if "--dry" in args else bpy.ops.render.render(write_still=True))
        print("wrote", scene.render.filepath, flush=True)

# `--colours`: the front three-quarter in the first four colours of `facts.json` > `paint_palette` (or a kit's `paint` > `palette`), each
# `{"name", "code", "hex", "finish", "flake", "clearcoat"}`, a real factory colour, set on every material look.py tagged as paint
if "--colours" in args:
    import json as _json
    from pathlib import Path as _Path
    fx_ = _json.loads((_Path.cwd() / "facts.json").read_text())
    pal = fx_.get("paint_palette", fx_["paint"].get("palette", []) if isinstance(fx_.get("paint"), dict) else [])[:4]
    lin_ = lambda c: (c / 255) / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4
    paints = [m for m in bpy.data.materials if m.get("paint") and m.use_nodes]
    pose(False)
    az, h, d = CLOSED["front-three-quarter"]
    a = math.radians(az)
    cam.location = Vector((d * math.sin(a), d * math.cos(a), h))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    for c in pal:
        for m in paints:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b:
                continue
            for lk in list(b.inputs["Base Color"].links):
                m.node_tree.links.remove(lk)
            rgb_ = [int(c["hex"][i:i + 2], 16) for i in (1, 3, 5)]
            b.inputs["Base Color"].default_value = (*[lin_(v) for v in rgb_], 1)
            b.inputs["Metallic"].default_value = 0.0 if c.get("finish", "solid") == "solid" else 0.55 * c.get("flake", 0.5)
            b.inputs["Roughness"].default_value = 0.35 if c.get("finish", "solid") == "solid" else 0.3
            b.inputs["Coat Weight"].default_value = c.get("clearcoat", 1.0)
        slug = "".join(ch if ch.isalnum() else "-" for ch in c["name"].lower()).strip("-")
        scene.render.filepath = str(out / f"colour-{slug}{NAME}.png")
        (None if "--dry" in args else bpy.ops.render.render(write_still=True))
        print("wrote", scene.render.filepath, f"({len(paints)} paint materials)", flush=True)
