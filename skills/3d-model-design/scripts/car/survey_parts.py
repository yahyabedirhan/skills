"""Survey a placed base model's pieces, to plan its split into hinged parts (the build lock: renders nothing).

Usage: blender -b <placed.blend> --python tools/survey_parts.py -- <out.json>

Splits every mesh into its loose parts (connected pieces), and lists each piece with its material, its triangle count
and its box in the car frame (nose +y, x the car's right, z up). A door, a bonnet or a tailgate that the base modelled
as its own panel shows as a large painted piece whose box matches the panel's place: the doors at |x| near the body's
side between the axles, the bonnet on top ahead of the windscreen, the tailgate at the tail. Writes the list, the
largest first, and prints the painted pieces over 1 % of the paint.
"""

import json
import sys

import bmesh
import bpy
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
pieces = []
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bm.faces.ensure_lookup_table()
    seen = set()
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, comp = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        vs = {v for g in comp for v in g.verts}
        co = [v.co for v in vs]
        lo = Vector([min(c[i] for c in co) for i in range(3)])
        hi = Vector([max(c[i] for c in co) for i in range(3)])
        mat = o.material_slots[comp[0].material_index].material.name if o.material_slots and o.material_slots[comp[0].material_index].material else ""
        area = sum(g.calc_area() for g in comp)
        pieces.append({"object": o.name, "material": mat, "faces": len(comp), "area_m2": round(area, 4),
                       "min": [round(v, 3) for v in lo], "max": [round(v, 3) for v in hi]})
    bm.free()
pieces.sort(key=lambda p: -p["area_m2"])
json.dump(pieces, open(out, "w"), indent=0)
paint = [p for p in pieces if not any(k in p["material"].lower() for k in ("glass", "vitre", "wheel", "tire", "tyre", "int", "black", "chrome", "carbon", "led", "rouge", "clignot"))]
total = sum(p["area_m2"] for p in paint)
print(f"{len(pieces)} pieces; painted area {total:.2f} m2")
for p in paint:
    if p["area_m2"] > 0.01 * total:
        print(f"  {p['area_m2']:6.3f} m2 {p['faces']:6d} faces  x {p['min'][0]:+.2f}..{p['max'][0]:+.2f}  y {p['min'][1]:+.2f}..{p['max'][1]:+.2f}  z {p['min'][2]:.2f}..{p['max'][2]:.2f}  {p['material'][:30]}")
