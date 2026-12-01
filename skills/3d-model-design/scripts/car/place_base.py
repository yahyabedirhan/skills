"""Place a published base model in the car frame and write it for the scorer and the review: the base-first technique.

Usage (the build lock: it renders nothing):
    blender -b --factory-startup --python tools/place_base.py -- <base.glb> <out.blend> <out.obj>

The base-first rule: start from the best real model of the car and refine it to the photos; the
blueprint stays the measuring fact. This imports the base, drops the scene's helpers (cameras, empties without meshes),
finds the wheels (meshes whose material names say wheel, tyre or tire, or `facts.json` > `base` > `wheel_pattern`),
and from them the axles and the ground. Then it turns the car so its nose is +y (the axle nearer the longer overhang is
the rear, unless `facts.json` > `base` > `nose` says), scales it so its length is `facts.json` > `dims` >
`length_m` (or the wheelbase, with `base` > `scale_by`), and puts the origin on the ground midway between the axles, x the car's right.
`base` > `mirror_x` mirrors a base built the wrong way round across the car's length, such as a bus with its doors on
the traffic side. Writes the .blend (materials kept, for the review shots and the GLB) and a grouped OBJ (groups by
material class: body, glass, tyre, rim, lamp, trim) for tools/score.py, and prints the placed size against the facts,
with the height twice: to the top piece, and the body's own height, the 99.5th percentile of the tops of 5 cm plan
cells, which an antenna or a roof sign does not raise. Check the body height against the facts.
"""

import json
import math
import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
src, blend_out, obj_out = args
ROOT = Path(blend_out).resolve().parents[2] if ".scratch" in blend_out else Path.cwd()
ROOT = Path.cwd()
facts = json.loads((ROOT / "facts.json").read_text())
base = facts.get("base", {})
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.type in ("CAMERA", "LIGHT"):
        bpy.data.objects.remove(o, do_unlink=True)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
for o in list(meshes):  # a mesh with no faces is a helper: its points would widen the measured box
    if not o.data.polygons:
        meshes.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)
if base.get("keep_z"):  # a file with more than one vehicle: keep the meshes whose centre height is in this range of the file's own metres
    bpy.context.view_layer.update()
    kz = base["keep_z"]
    for o in list(meshes):
        cz = sum((o.matrix_world @ Vector(c)).z for c in o.bound_box) / 8
        if not kz[0] <= cz <= kz[1]:
            meshes.remove(o)
            bpy.data.objects.remove(o, do_unlink=True)
    print(f"kept {len(meshes)} meshes with their centre between z {kz[0]} and {kz[1]}", flush=True)
if base.get("unyaw"):  # a base that stands at an angle in its file: turn its longest horizontal direction onto an axis first
    import numpy as np
    bpy.context.view_layer.update()
    P = np.array([(o.matrix_world @ v.co)[:2] for o in meshes for v in o.data.vertices])
    w_, v_ = np.linalg.eigh(np.cov((P - P.mean(axis=0)).T))
    ang = math.atan2(v_[1, -1], v_[0, -1])
    R_ = Matrix.Rotation(math.pi / 2 - ang, 4, "Z")
    for o in bpy.data.objects:
        if o.parent is None:
            o.matrix_world = R_ @ o.matrix_world
    bpy.context.view_layer.update()
    print(f"unyawed: the long direction stood at {math.degrees(ang):.1f} deg", flush=True)
if base.get("weld_m"):  # a triangle soup: weld the corners that share a place, so connected pieces mean panels again
    import bmesh
    before = after = 0
    for o in meshes:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        before += len(bm.verts)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=base["weld_m"])
        after += len(bm.verts)
        if base.get("smooth_deg"):  # the weld leaves the base's per-corner normals on the wrong corners: shade from the faces instead
            lim = math.radians(base["smooth_deg"])
            for f in bm.faces:
                f.smooth = True
            for e in bm.edges:
                e.smooth = len(e.link_faces) != 2 or e.link_faces[0].normal.angle(e.link_faces[1].normal, 0) < lim
        bm.to_mesh(o.data)
        bm.free()
        if base.get("smooth_deg") and "custom_normal" in o.data.attributes:
            o.data.attributes.remove(o.data.attributes["custom_normal"])
    print(f"welded: {before} corners to {after} vertices", flush=True)
bpy.context.view_layer.update()

WHEEL = re.compile(base.get("wheel_pattern", r"wheel|tyre|tire|rim|brake"), re.I)
CLASS = [("glass", r"glass|vitre|window|windscreen"), ("tyre", r"tyre|tire|rubber"), ("rim", r"rim|wheel|brake"),
         ("lamp", r"lamp|light|led|clignot|indicator|feu|phare"), ("trim", r"black|trim|carbon|plastic|grill|chrome|int")]


def cls(o):
    n = " ".join([o.name] + [s.material.name for s in o.material_slots if s.material])
    for c, pat in CLASS:
        if re.search(pat, n, re.I):
            return c
    return "body"


def corners(o):
    """The corners of the mesh's box along the world's axes, from its vertices: a turned object's own box is larger."""
    co = [o.matrix_world @ v.co for v in o.data.vertices]
    l_ = [min(c[i] for c in co) for i in range(3)]
    h_ = [max(c[i] for c in co) for i in range(3)]
    return [Vector((x, y, z)) for x in (l_[0], h_[0]) for y in (l_[1], h_[1]) for z in (l_[2], h_[2])]


wheels = [o for o in meshes if WHEEL.search(" ".join([o.name] + [s.material.name for s in o.material_slots if s.material]))]
allc = [c for o in meshes for c in corners(o)]
lo = Vector([min(c[i] for c in allc) for i in range(3)])
hi = Vector([max(c[i] for c in allc) for i in range(3)])
size = hi - lo
# the car's long axis is the longest horizontal one; Blender's glTF import makes z up
long_ax = 0 if size.x >= size.y else 1
wc = [c for o in wheels for c in corners(o)]
AX = base.get("axles")  # a base whose wheels are not meshes of their own: both axles on the model's long axis, the ground at its lowest point
if not wc and not AX:
    raise SystemExit("no wheel meshes found: set facts.json > base > wheel_pattern, or base > axles")
if AX == "auto":  # read both axles from the tyres' ground contact: the lowest 3 cm of the model, fore and aft of its middle
    low = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices if (o.matrix_world @ v.co).z < lo.z + 0.03 * size[long_ax] / 4.4]
    midl = (lo[long_ax] + hi[long_ax]) / 2
    fore = [c[long_ax] for c in low if c[long_ax] > midl]
    aft = [c[long_ax] for c in low if c[long_ax] <= midl]
    AX = [(min(fore) + max(fore)) / 2, (min(aft) + max(aft)) / 2]
    print(f"axles from the ground contact: {AX[0]:.3f} and {AX[1]:.3f} on the model's long axis", flush=True)
if AX:
    one = Vector((0, 0, 0))
    wv = []
    for a_ in AX:
        v_ = one.copy()
        v_[long_ax] = a_
        wv.append(v_)
else:
    wv = [sum((Vector(c) for c in corners(o)), Vector()) / 8 for o in wheels]
coords = sorted(v[long_ax] for v in wv)
mid = (coords[0] + coords[-1]) / 2
front_g = [v for v in wv if v[long_ax] > mid]
rear_g = [v for v in wv if v[long_ax] <= mid]
a1 = sum((v[long_ax] for v in front_g)) / len(front_g)
a2 = sum((v[long_ax] for v in rear_g)) / len(rear_g)
ground = lo.z if base.get("ground") == "model_min" or AX else min((o.matrix_world @ v.co).z for o in wheels for v in o.data.vertices)  # the vertices, not the box corners: a rotated wheel's box hangs below its tyre;  # `base` > `ground`: "model_min" when the named wheel meshes are rims only
# the nose: the overhang beyond an axle; a car's front overhang is the longer one
over_hi = hi[long_ax] - max(a1, a2)
over_lo = min(a1, a2) - lo[long_ax]
nose_positive = over_hi > over_lo if base.get("nose") is None else base["nose"] == "+"
wb_model = abs(a1 - a2)
# `facts.json` > `base` > `scale_by`: "length" (the default: a base's wheel meshes can include brakes and arches that
# move the axles it reads) or "wheelbase"
s = facts["dims"]["wheelbase_m"] / wb_model if base.get("scale_by") == "wheelbase" else base.get("length_m", facts["dims"]["length_m"]) / size[long_ax]  # `base` > `length_m`: a donor is placed at its own length
centre = Vector((0, 0, ground))
centre[long_ax] = (a1 + a2) / 2
other = 1 - long_ax if long_ax < 2 else 0
centre[other] = (lo[other] + hi[other]) / 2
# rotation: the long axis to +y, nose positive
yaw = {(1, True): 0.0, (1, False): math.pi, (0, True): -math.pi / 2, (0, False): math.pi / 2}[(long_ax, nose_positive)]
M = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-centre)
for o in bpy.data.objects:
    if o.parent is None:
        o.matrix_world = M @ o.matrix_world
bpy.context.view_layer.update()
if base.get("mirror_x"):  # a base built mirrored, such as a bus with its doors on the traffic side: mirror it across the car's length
    for o in meshes:
        o.data = o.data.copy()  # two objects can share one mesh, and each must move once
        o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)) @ o.matrix_world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        o.data.flip_normals()
    bpy.context.view_layer.update()
    print("mirrored across the car's length", flush=True)
allc = [c for o in meshes for c in corners(o)]
lo = Vector([min(c[i] for c in allc) for i in range(3)])
hi = Vector([max(c[i] for c in allc) for i in range(3)])
d = facts["dims"]
print(f"placed: {hi.y - lo.y:.3f} long (facts {d['length_m']}), {hi.x - lo.x:.3f} wide with mirrors (facts {d['width_m']} without), "
      f"{hi.z:.3f} high to its top piece (facts {d['height_m']}); scale {s:.5f}; {len(wheels)} wheel meshes, nose {'+' if nose_positive else '-'} on axis {'xy'[long_ax]}", flush=True)
# the body's own height: an antenna or a roof sign on top makes the box read high. The top of each 5 cm cell of the
# plan, and the 99.5th percentile of those tops: a mast covers a cell or two, a roof hundreds.
import numpy as np
P = np.array([tuple(o.matrix_world @ v.co) for o in meshes for v in o.data.vertices])
cell = np.floor(P[:, :2] / 0.05).astype(np.int64)
key = (cell[:, 0] - cell[:, 0].min()) * 100000 + (cell[:, 1] - cell[:, 1].min())
order = np.lexsort((P[:, 2], key))
last = np.r_[key[order][1:] != key[order][:-1], True]
tops = P[order][last, 2]
body_top = float(np.percentile(tops, 99.5))
top = max(meshes, key=lambda o: max((o.matrix_world @ v.co).z for v in o.data.vertices))
print(f"body height {body_top:.3f} (facts {d['height_m']}) without a mast or a sign; the top piece is {top.name}, class {cls(top)}", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=blend_out)

# the grouped OBJ for the scorer: world-space triangles per material class
groups = {}
dg = bpy.context.evaluated_depsgraph_get()
for o in meshes:
    me = o.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    mw = o.matrix_world
    v = [mw @ x.co for x in me.vertices]
    groups.setdefault(cls(o), []).extend([[v[i] for i in t.vertices] for t in me.loop_triangles])
Path(obj_out).parent.mkdir(parents=True, exist_ok=True)
with open(obj_out, "w") as f:
    n = 0
    for g, tris in groups.items():
        f.write(f"g {g}\n")
        for t in tris:
            for p in t:
                f.write(f"v {p.x:.5f} {p.y:.5f} {p.z:.5f}\n")
            f.write(f"f {n + 1} {n + 2} {n + 3}\n")
            n += 3
print("groups:", {g: len(t) for g, t in groups.items()}, flush=True)
