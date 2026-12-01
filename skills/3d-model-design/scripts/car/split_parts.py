"""Split the placed base model into named, hinged parts (the build lock: renders nothing).

Usage: blender -b .scratch/base/placed.blend --python tools/split_parts.py -- <out.blend> [--open]

The car frame: nose +y, x the car's right, z up, metres (tools/place_base.py). In each mesh, every loose piece (a set of
connected faces) goes to the part whose region in `facts.json` > `parts` holds the piece's centre, the first that
matches, else to `body-shell`; a piece that repeats another (the same face count and box: the base holds its geometry
twice) is dropped. A part's region is a box (`x`, `y`, `z` ranges); with `side` (+1 the car's right, -1 its left) the
`x` range is read as |x| on that side; with `contain` the whole piece's box must lie in the region, not only its centre,
within `tol` metres (default 0.005: a tyre's lowest point lands at -0.0 after the placing, so start a wheel's box below z 0).
`span` (`{"y": 0.9}`) keeps only pieces at least that long on an axis, so a bonnet's box takes the bonnet and its liner and not the engine parts under it.
`drop_materials` lists material name prefixes whose faces are dropped, such as a SketchUp export's edge lines.
`paint` sets plain PBR colours on named materials (the paint, the tyres); with `prefix` a name matches every material it starts. `textures` swaps a material's image for one of ours, such as the number plate. `cut` is a box: the shell's faces whose centres lie in it go to the part, for a panel that the base
modelled inside a bigger piece, such as a tailgate. `hinge_at` gives the hinge point outright, in place of `hinge`'s picks from the part's box. The pieces of each part become one object per material slot group, joined into
the part's collection, so the work stays in bmesh and never makes one object per piece.
A hinged part gets an empty named after it at its hinge (`hinge`: three picks from the part's own box, such as
[`max_x`, `max_y`, `mid_z`]) with its pieces parented to it, `axis` and `open_deg` stored on the empty; `--open` turns
each to its open angle. Prints each part's piece count and box.
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
OPEN = "--open" in args
facts = json.loads((Path.cwd() / "facts.json").read_text())
PARTS = facts["parts"]
NAMES = list(PARTS) + ["body-shell"]


def inside(c, p, tol=0.0):
    reg = p["region"]
    if "side" in p:
        if p["side"] * c.x <= 0:
            return False
        c = Vector((abs(c.x), c.y, c.z))
    return all(reg[a][0] - tol <= c[i] <= reg[a][1] + tol for i, a in enumerate("xyz") if a in reg)


def part_of(c, lo=None, hi=None):
    for n, p in PARTS.items():
        if p.get("contain") and lo is not None:  # the whole piece lies in the region (a long trim strip does not)
            tol = p.get("tol", 0.005)
            if inside(lo, p, tol) and inside(hi, p, tol) and all(hi["xyz".index(a)] - lo["xyz".index(a)] >= v for a, v in p.get("span", {}).items()):
                return n
        elif inside(c, p):
            return n
    return "body-shell"


meshes = [o for o in bpy.data.objects if o.type == "MESH"]
seen = set()
stats = {n: [0, Vector((9, 9, 9)), Vector((-9, -9, -9))] for n in NAMES}
new_objects = {n: [] for n in NAMES}
dropped = 0
for o in meshes:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bm.faces.ensure_lookup_table()
    label = {}
    done = set()
    for f in bm.faces:
        if f.index in done:
            continue
        stack, comp = [f], []
        done.add(f.index)
        while stack:
            g = stack.pop()
            comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in done:
                        done.add(h.index)
                        stack.append(h)
        co = [v.co for g in comp for v in g.verts]
        lo = Vector([min(c[i] for c in co) for i in range(3)])
        hi = Vector([max(c[i] for c in co) for i in range(3)])
        key = (len(comp), tuple(round(v, 3) for v in lo), tuple(round(v, 3) for v in hi))
        if key in seen:
            n = None
            dropped += 1
        else:
            seen.add(key)
            n = part_of((lo + hi) / 2, lo, hi)
            s = stats[n]
            s[0] += 1
            s[1] = Vector(map(min, s[1], lo))
            s[2] = Vector(map(max, s[2], hi))
        for g in comp:
            label[g.index] = n
            if o.material_slots and g.material_index < len(o.material_slots):
                mat = o.material_slots[g.material_index].material
                if mat and any(mat.name.startswith(d) for d in facts.get("drop_materials", [])):
                    label[g.index] = None
        if n == "body-shell":  # a panel the base did not model on its own: cut the shell's faces inside its `cut` region
            for g in comp:
                fc = g.calc_center_median()
                for pn, pp in PARTS.items():
                    if "cut" in pp and inside(fc, {"region": pp["cut"]}):
                        label[g.index] = pn
                        break
    # one new mesh per part from this mesh's faces
    for n in NAMES:
        keep = [f.index for f in bm.faces if label.get(f.index) == n]
        if not keep:
            continue
        b2 = bm.copy()
        b2.faces.ensure_lookup_table()
        ks = set(keep)
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in ks], context="FACES")
        me = bpy.data.meshes.new(f"{n}.{o.name}")
        b2.to_mesh(me)
        b2.free()
        for m in o.data.materials:
            me.materials.append(m)
        ob = bpy.data.objects.new(f"{n}.{o.name}", me)
        new_objects[n].append(ob)
    bm.free()
for o in meshes:
    bpy.data.objects.remove(o, do_unlink=True)
print(f"dropped {dropped} duplicate pieces", flush=True)

root = bpy.data.collections.new(Path.cwd().name)
bpy.context.scene.collection.children.link(root)
for n in NAMES:
    coll = bpy.data.collections.new(n)
    root.children.link(coll)
    for ob in new_objects[n]:
        coll.objects.link(ob)
    cnt, lo, hi = stats[n]
    msg = f"{n}: {cnt} pieces, x {lo.x:+.2f}..{hi.x:+.2f} y {lo.y:+.2f}..{hi.y:+.2f} z {lo.z:.2f}..{hi.z:.2f}"
    p = PARTS.get(n)
    if p and "hinge" in p and cnt:
        pick = {"min": lambda i: lo[i], "max": lambda i: hi[i], "mid": lambda i: (lo[i] + hi[i]) / 2}
        pt = Vector(p["hinge_at"]) if "hinge_at" in p else Vector([pick[h.split("_")[0]]("xyz".index(h.split("_")[1])) for h in p["hinge"]])
        e = bpy.data.objects.new(n, None)
        e.empty_display_size = 0.2
        coll.objects.link(e)
        e.location = pt
        e["open_deg"] = p["open_deg"]
        e["axis"] = p["axis"]
        bpy.context.view_layer.update()
        for ob in new_objects[n]:
            ob.parent = e
            ob.matrix_parent_inverse = e.matrix_world.inverted()
        if OPEN:
            e.rotation_euler["xyz".index(p["axis"])] = math.radians(p["open_deg"])
        msg += f"; hinge ({pt.x:+.2f}, {pt.y:+.2f}, {pt.z:.2f}) about {p['axis']}, opens {p['open_deg']} deg"
    print(msg, flush=True)
# The paint: the base's own paint texture (its Sketchfab colour) gives way to the reference car's paint, a plain PBR
# car paint with a clear coat (`facts.json` > `paint`: material names, sRGB, metallic, roughness).
def lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


for spec in (facts.get("paint") if isinstance(facts.get("paint"), list) else []):  # a list; a dict under `paint` is a kit's factory palette, read by look.py
    for m in bpy.data.materials:
        hit = m.name in spec["materials"] or (spec.get("prefix") and any(m.name.startswith(x) for x in spec["materials"]))
        if not hit or not m.use_nodes:
            continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        for l in list(b.inputs["Base Color"].links):
            m.node_tree.links.remove(l)
        b.inputs["Base Color"].default_value = (*[lin(v) for v in spec["srgb"]], 1)
        b.inputs["Metallic"].default_value = spec.get("metallic", 0.0)
        b.inputs["Roughness"].default_value = spec.get("roughness", 0.3)
        b.inputs["Coat Weight"].default_value = spec.get("coat", 1.0)
        print(f"material: {m.name} set to sRGB {spec['srgb']}", flush=True)
# Textures of our own in place of the base's, such as the number plate (`facts.json` > `textures`).
for t in facts.get("textures", []):
    m = bpy.data.materials.get(t["material"])
    if m is None or not m.use_nodes:
        print(f"texture: no material {t['material']}", flush=True)
        continue
    img = bpy.data.images.load(str(Path.cwd() / t["image"]))
    for nd in m.node_tree.nodes:
        if nd.type == "TEX_IMAGE":
            nd.image = img
    print(f"texture: {t['material']} now {t['image']}", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=out)
