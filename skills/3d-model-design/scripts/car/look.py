"""Give a parts .blend its photographed look: PBR materials per class (the build lock: renders nothing).

Usage: blender -b <parts.blend> --python tools/look.py -- <out.blend>

`facts.json` > `look` is a list of rules, each `{"match": [name prefixes], "preset": <name>, ...overrides}`; the first rule
whose prefix starts a material's name sets it. A preset rebuilds the material's node tree from nothing, so a base's lost
or wrong textures never leak through; `keep_texture: true` keeps the base's colour texture (a badge, a plate, a dial).
Overrides: `srgb` (the base colour), `roughness`, `coat`, `coat_roughness`, `metallic`, `emission` (strength),
`bump` (strength), `bump_scale`, `thin` (a single glass sheet: `tint` sRGB).

Presets: `car_paint` (clear-coated paint), `gloss_black`, `plastic_matte` (black plastic with a fine grain),
`glass` (clear tinted glass), `glass_dark` (privacy glass), `chrome`, `machined` (a rim's cut metal face),
`rim_paint`, `rubber` (tyre rubber), `lens` (a lamp lens over its lit internals), `led`, `brake_disc`, `interior`.

Beside the rules, `facts.json` > `look_fixes` holds:
- `two_sided: true`: every material renders both faces. A glTF import culls back faces, and a base with flipped faces
  then shows holes and shards.
- `roof_paint`: `{"from": material prefix, "to": material name, "min_z": m, "max_abs_x": m, "min_normal_z": n}` moves the
  roof panel's faces to the paint, for a car whose photos show a body-colour roof on a base with a black one.
- `plates`: `{"material": name}` lays each number plate's UVs out again so the text reads from outside, left to right.
- `tread`: `{"match": [material prefixes], "tyre_radius_m": r, "tyre_width_m": w, "rim_radius_m": r}` gives each wheel
  collection (`wheel-*`) its own tyre material with a tread and sidewall relief around that wheel's own axle.
- `regions`: a new material for the faces of one material in a box, optionally only on some objects (`objects`); see the code's comment; `add_plates`: `{"image": path, "front_z": m, "rear_z": m}` adds both number plates to a base without them; `tread` > `rim_material` splits a one-material wheel into tyre and rim by radius.
- `taxi_sign`: `{"image": path, "y": m}` sets a lit sign box on the roof. A rule's `image` gives a material a texture of ours.
A `car_paint` rule's materials are named `paint`, and the facts' palette goes into the root nodes' extras for the glTF.
Prints each thing it set.
"""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
facts = json.loads((Path.cwd() / "facts.json").read_text())
FIX = facts.get("look_fixes", {})


def lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


PRESETS = {
    "car_paint": dict(srgb=[238, 238, 235], roughness=0.35, coat=1.0, coat_roughness=0.02, metallic=0.0),
    "gloss_black": dict(srgb=[6, 6, 7], roughness=0.2, coat=1.0, coat_roughness=0.02),
    "plastic_matte": dict(srgb=[20, 20, 22], roughness=0.55, bump=0.2, bump_scale=1400.0),
    "interior": dict(srgb=[34, 34, 37], roughness=0.7, bump=0.15, bump_scale=900.0),
    "glass": dict(thin=True, tint=[205, 225, 215], roughness=0.0),
    "glass_dark": dict(thin=True, tint=[52, 60, 62], roughness=0.0),
    "chrome": dict(srgb=[240, 240, 244], metallic=1.0, roughness=0.05),
    "machined": dict(srgb=[215, 217, 222], metallic=1.0, roughness=0.18, anisotropic=0.5),
    "rim_paint": dict(srgb=[14, 14, 16], metallic=0.0, roughness=0.22, coat=1.0, coat_roughness=0.04),
    "rubber": dict(srgb=[13, 13, 14], roughness=0.8, bump=0.2, bump_scale=700.0),
    "lens": dict(srgb=[190, 12, 10], roughness=0.08, coat=1.0, emission=0.5),
    "led": dict(srgb=[255, 250, 240], roughness=0.1, emission=3.0),
    "alloy": dict(srgb=[196, 198, 202], metallic=1.0, roughness=0.3, coat=0.5, coat_roughness=0.05),
    "plate": dict(srgb=[255, 255, 255], roughness=0.4),
    "lens_clear": dict(srgb=[235, 238, 240], roughness=0.05, metallic=1.0),
    "brake_disc": dict(srgb=[130, 128, 125], metallic=1.0, roughness=0.4, bump=0.1, bump_scale=300.0),
}


def build(m, p, keep_texture):
    tex = None
    if keep_texture:
        tex = next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image), None)
    nt = m.node_tree
    nt.nodes.clear()
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    if p.get("thin"):  # one sheet of glass: it tints what is behind it and mirrors the sky at grazing angles
        mix = nt.nodes.new("ShaderNodeMixShader")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (*[lin(v) for v in p["tint"]], 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Roughness"].default_value = p.get("roughness", 0.0)
        fr = nt.nodes.new("ShaderNodeFresnel")
        fr.inputs["IOR"].default_value = 1.52
        boost = nt.nodes.new("ShaderNodeMath")  # a real pane has two faces: about twice one face's mirror
        boost.operation = "MULTIPLY"
        boost.inputs[1].default_value = 1.9
        boost.use_clamp = True
        nt.links.new(fr.outputs["Fac"], boost.inputs[0])
        nt.links.new(boost.outputs[0], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(gl.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], outn.inputs["Surface"])
        m.diffuse_color = (*[lin(v) for v in p["tint"]], 0.4)
        return None
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs["BSDF"], outn.inputs["Surface"])
    col = (*[lin(v) for v in p["srgb"]], 1.0)
    b.inputs["Base Color"].default_value = col
    m.diffuse_color = col
    if p.get("image"):  # a texture of our own, such as the number plate
        tex = bpy.data.images.load(str(Path.cwd() / p["image"]))
    if tex is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = tex
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = p.get("roughness", 0.5)
    b.inputs["Metallic"].default_value = p.get("metallic", 0.0)
    b.inputs["Coat Weight"].default_value = p.get("coat", 0.0)
    b.inputs["Coat Roughness"].default_value = p.get("coat_roughness", 0.03)
    if "Anisotropic" in b.inputs:
        b.inputs["Anisotropic"].default_value = p.get("anisotropic", 0.0)
    if p.get("emission"):
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = p["emission"]
    if p.get("bump"):
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = p.get("bump_scale", 500.0)
        noise.inputs["Detail"].default_value = 4.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.name = "grain"
        bump.inputs["Strength"].default_value = p["bump"]
        bump.inputs["Distance"].default_value = 0.0005
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return b


# A base painted from a palette image, each face's UVs on one flat swatch, gives no class per material: split such a
# material by the swatch each face sits on (`look_fixes` > `palette`: `{"match": [material prefixes], "step": 32}`), into
# `<material>#rrggbb` with the swatch's colour rounded to the step, so the rules can name each swatch.
pal = FIX.get("palette")
if pal:
    import numpy as np
    stat = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data.uv_layers.active:
            continue
        me = o.data
        uvs = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uvs)
        uvs = uvs.reshape(-1, 2)
        for si, sl in enumerate(list(o.material_slots)):
            m = sl.material
            if not m or not any(m.name.startswith(x) for x in pal["match"]) or not m.use_nodes:
                continue
            bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            lk = bs.inputs["Base Color"].links if bs else []
            node = lk[0].from_node if lk else None
            while node and node.type != "TEX_IMAGE":  # through a mix or a factor node to the image
                ins = [l.from_node for s_ in node.inputs for l in s_.links]
                node = ins[0] if ins else None
            if not node or not node.image:
                continue
            im = node.image
            w, h = im.size
            px = np.empty(w * h * 4, np.float32)
            im.pixels.foreach_get(px)
            px = px.reshape(h, w, 4)
            made = {}
            for pl in me.polygons:
                if pl.material_index != si:
                    continue
                u, v = uvs[pl.loop_start:pl.loop_start + pl.loop_total].mean(axis=0)
                c = px[int((v % 1) * h) % h, int((u % 1) * w) % w, :3]
                srgb = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 0), 1 / 2.4) - 0.055) * 255
                q = tuple(int(min(255, round(float(x) / pal.get("step", 32)) * pal.get("step", 32))) for x in srgb)
                name = f"{m.name}#{q[0]:02x}{q[1]:02x}{q[2]:02x}"
                if name not in made:
                    nm = bpy.data.materials.get(name) or m.copy()
                    nm.name = name
                    if name not in [s_.material.name for s_ in o.material_slots if s_.material]:
                        me.materials.append(nm)
                    made[name] = [s_.material.name if s_.material else "" for s_ in o.material_slots].index(name)
                pl.material_index = made[name]
                st = stat.setdefault(name, [0.0, [9, 9, 9], [-9, -9, -9]])
                st[0] += pl.area
                cw = o.matrix_world @ pl.center
                st[1] = [min(a, b) for a, b in zip(st[1], cw)]
                st[2] = [max(a, b) for a, b in zip(st[2], cw)]
    for name, (a, lo_, hi_) in sorted(stat.items(), key=lambda kv: -kv[1][0]):
        print(f"palette: {name} {a:.2f} m2 x{lo_[0]:+.2f}..{hi_[0]:+.2f} y{lo_[1]:+.2f}..{hi_[1]:+.2f} z{lo_[2]:.2f}..{hi_[2]:.2f}", flush=True)

# Regions first: a base with one material for many classes gets a new material for the faces in a box
# (`look_fixes` > `regions`: `{"from": prefix, "name": new material, "region": {x, y, z ranges; "abs_x": true reads |x|}}`),
# and the rules below then set the new material by its name. `exact: true` takes the material whose name is `from`, not
# every name it starts; `"objects": [name prefixes]` takes only those objects' faces, such as the wheels' share of a
# material the base also uses on trim (`"objects": ["wheel-"]` for rim faces); an empty `region` then takes them all.
for rg in FIX.get("regions", []):
    new = bpy.data.materials.new(rg["name"])
    new.use_nodes = True
    reg, n = rg["region"], 0
    for o in bpy.data.objects:
        if o.type != "MESH" or ("objects" in rg and not any(o.name.startswith(x) for x in rg["objects"])):
            continue
        src = [i for i, sl in enumerate(o.material_slots) if sl.material and (sl.material.name == rg["from"] if rg.get("exact") else sl.material.name.startswith(rg["from"]))]
        if not src:
            continue
        hit = []
        for pl in o.data.polygons:
            if pl.material_index not in src:
                continue
            c = o.matrix_world @ pl.center
            v = (abs(c.x) if reg.get("abs_x") else c.x, c.y, c.z)
            if all(reg[a][0] <= v[i] <= reg[a][1] for i, a in enumerate("xyz") if a in reg):
                hit.append(pl)
        if hit:
            o.data.materials.append(new)
            ti = len(o.material_slots) - 1
            for pl in hit:
                pl.material_index = ti
            n += len(hit)
    print(f"region: {n} faces of {rg['from']} now {rg['name']}", flush=True)

rules = facts.get("look", [])
done = 0
for m in bpy.data.materials:
    if not m.use_nodes:
        m.use_nodes = True
    for r in rules:
        if any(m.name.startswith(x) for x in r["match"]):
            p = dict(PRESETS[r["preset"]])
            p.update({k: v for k, v in r.items() if k not in ("match", "preset", "keep_texture", "note", "fixed_paint")})
            build(m, p, r.get("keep_texture", False))
            if r["preset"] == "car_paint" and not r.get("fixed_paint"):
                m["paint"] = True  # the body paint: one material a game recolours; `fixed_paint: true` on a rule keeps a painted trim out
            done += 1
            print(f"look: {m.name} -> {r['preset']}", flush=True)
            break
    else:
        print(f"look: {m.name} has no rule", flush=True)
print(f"look: {done} materials set", flush=True)

if FIX.get("two_sided"):
    for m in bpy.data.materials:
        m.use_backface_culling = False
        if hasattr(m, "use_backface_culling_shadow"):
            m.use_backface_culling_shadow = False
    print("fix: every material two-sided", flush=True)

rp = FIX.get("roof_paint")
if rp:
    to = bpy.data.materials[rp["to"]]
    moved = 0
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        src = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name.startswith(rp["from"])]
        if not src:
            continue
        rot = o.matrix_world.to_3x3()
        hit = [pl for pl in o.data.polygons if pl.material_index in src
               and (o.matrix_world @ pl.center).z >= rp["min_z"] and abs((o.matrix_world @ pl.center).x) <= rp["max_abs_x"]
               and abs((rot @ pl.normal).normalized().z) >= rp["min_normal_z"]]
        if hit:
            if to.name not in [s.material.name for s in o.material_slots if s.material]:
                o.data.materials.append(to)
            ti = [s.material.name if s.material else "" for s in o.material_slots].index(to.name)
            for pl in hit:
                pl.material_index = ti
            moved += len(hit)
    print(f"fix: {moved} roof faces moved to {to.name}", flush=True)

pf = FIX.get("plates")
if pf:
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data.uv_layers.active:
            continue
        idx = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name == pf["material"]]
        polys = [pl for pl in o.data.polygons if pl.material_index in idx]
        if not polys:
            continue
        uv = o.data.uv_layers.active.data
        pts = {l: o.matrix_world @ o.data.vertices[o.data.loops[l].vertex_index].co for pl in polys for l in pl.loop_indices}
        for sign in (1, -1):  # the front plate (y > 0) and the rear plate
            ls = [l for l, c in pts.items() if c.y * sign > 0]
            if not ls:
                continue
            xs = [pts[l].x for l in ls]
            zs = [pts[l].z for l in ls]
            for l in ls:  # seen from outside, the reader's right is -x at the front and +x at the rear
                u = (pts[l].x - min(xs)) / (max(xs) - min(xs))
                uv[l].uv = ((1 - u) if sign > 0 else u, (pts[l].z - min(zs)) / (max(zs) - min(zs)))
            print(f"fix: {'front' if sign > 0 else 'rear'} plate laid out on {o.name}", flush=True)

ap = FIX.get("add_plates")
if ap:  # a base without plates: a 520 x 110 mm plate on the surface a ray from the front and from the rear meets
    dg = bpy.context.evaluated_depsgraph_get()
    pm = bpy.data.materials.new("plate")
    pm.use_nodes = True
    pb = build(pm, dict(PRESETS["plate"]), False)
    tex = pm.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(Path.cwd() / ap["image"]))
    pm.node_tree.links.new(tex.outputs["Color"], pb.inputs["Base Color"])
    u0, u1, v0, v1 = ap.get("uv", [0.02, 0.977, 0.305, 0.6875])  # the plate inside its image
    for name, z, d in (("front", ap["front_z"], -1), ("rear", ap["rear_z"], 1)):
        ok, loc, nrm, idx, ob, mx = bpy.context.scene.ray_cast(dg, Vector((0, -d * 30, z)), Vector((0, d, 0)))
        if not ok:
            print(f"fix: no surface for the {name} plate", flush=True)
            continue
        nrm = Vector((0, -d, nrm.z if abs(nrm.z) < 0.5 else 0)).normalized()  # facing out, leaning as the surface leans
        right = Vector((0, 0, 1)).cross(nrm).normalized()
        up = nrm.cross(right)
        # a curved bumper: stand the flat plate on the surface's foremost point under its width, so no end sinks in
        fore = max((h[1].y * -d for h in (bpy.context.scene.ray_cast(dg, Vector((sx_ * 0.25, -d * 30, z)), Vector((0, d, 0))) for sx_ in (-1, -0.5, 0, 0.5, 1)) if h[0]), default=loc.y * -d)
        if abs(fore - loc.y * -d) < 0.08:  # a hit far in front of the middle is a mirror or a lamp, not the bumper
            loc = Vector((loc.x, fore * -d, loc.z))
        c = loc + nrm * 0.006
        pts = [c + right * sx * 0.26 + up * sz * 0.055 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        me = bpy.data.meshes.new(f"plate-{name}")
        me.from_pydata(pts, [], [(0, 1, 2, 3)])
        me.uv_layers.new()
        for li, (u, v) in enumerate(((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
            me.uv_layers.active.data[li].uv = (u, v)
        me.materials.append(pm)
        po = bpy.data.objects.new(f"plate-{name}", me)
        host = ob.users_collection[0]
        host.objects.link(po)
        if ob.parent:  # on a hinged panel: it swings with it
            po.parent = ob.parent
            po.matrix_parent_inverse = ob.parent.matrix_world.inverted()
        print(f"fix: {name} plate on {ob.name} at ({c.x:+.2f}, {c.y:+.2f}, {c.z:.2f}) in {host.name}", flush=True)

for m in bpy.data.materials:  # a plate drawn by tools/plate.py has its embossing beside it, as <name>-height.png
    if not m.use_nodes:
        continue
    for tx in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]:
        if not tx.image.filepath:  # an image packed in the base has no file
            continue
        hp = Path(bpy.path.abspath(tx.image.filepath))
        hp = hp.with_name(hp.stem + "-height.png")
        bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not hp.exists() or not bs:
            continue
        ht = m.node_tree.nodes.new("ShaderNodeTexImage")
        ht.image = bpy.data.images.load(str(hp))
        ht.image.colorspace_settings.name = "Non-Color"
        for lk in tx.inputs["Vector"].links:
            m.node_tree.links.new(lk.from_socket, ht.inputs["Vector"])
        bp = m.node_tree.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.6
        bp.inputs["Distance"].default_value = 0.0015
        m.node_tree.links.new(ht.outputs["Color"], bp.inputs["Height"])
        m.node_tree.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        print(f"fix: embossing on {m.name} from {hp.name}", flush=True)

ts = FIX.get("taxi_sign")
if ts:  # a taxi's roof sign: a lit box across the roof, its text on the front and rear faces
    dg = bpy.context.evaluated_depsgraph_get()
    ok, loc, nrm, idx, ob, mx = bpy.context.scene.ray_cast(dg, Vector((0, ts["y"], 5)), Vector((0, 0, -1)))
    w, dp, h = ts.get("size", [0.62, 0.17, 0.15])
    z0 = loc.z - 0.004
    sm = bpy.data.materials.new("taxi-sign")
    sm.use_nodes = True
    sb = build(sm, dict(srgb=[250, 205, 20], roughness=0.35, image=ts["image"]), False)
    img = next(n for n in sm.node_tree.nodes if n.type == "TEX_IMAGE")
    sm.node_tree.links.new(img.outputs["Color"], sb.inputs["Emission Color"])
    sb.inputs["Emission Strength"].default_value = ts.get("emission", 0.35)
    plain = bpy.data.materials.new("taxi-sign-shell")
    plain.use_nodes = True
    build(plain, dict(srgb=[250, 205, 20], roughness=0.35, emission=ts.get("emission", 0.35)), False)
    x, y = w / 2, dp / 2
    yc = ts["y"]
    v = [(-x, yc - y, z0), (x, yc - y, z0), (x, yc + y, z0), (-x, yc + y, z0),
         (-x * 0.9, yc - y * 0.7, z0 + h), (x * 0.9, yc - y * 0.7, z0 + h), (x * 0.9, yc + y * 0.7, z0 + h), (-x * 0.9, yc + y * 0.7, z0 + h)]
    faces = [(3, 2, 6, 7), (1, 0, 4, 5), (0, 3, 7, 4), (2, 1, 5, 6), (4, 7, 6, 5)]  # front (+y), rear, left, right, top
    me = bpy.data.meshes.new("taxi-sign")
    me.from_pydata(v, [], faces)
    me.uv_layers.new()
    me.materials.append(sm)
    me.materials.append(plain)
    for pi, pl in enumerate(me.polygons):
        pl.material_index = 0 if pi < 2 else 1
        for li, uvc in zip(pl.loop_indices, ((1, 0), (0, 0), (0, 1), (1, 1))):
            me.uv_layers.active.data[li].uv = uvc
    so = bpy.data.objects.new("taxi-sign", me)
    ob.users_collection[0].objects.link(so)
    print(f"fix: taxi sign on {ob.name} at y {yc:+.2f}, z {z0:.2f}", flush=True)

tr = FIX.get("tread")
if tr:
    R, Wd, Rr = tr["tyre_radius_m"], tr["tyre_width_m"], tr["rim_radius_m"]
    for coll in bpy.data.collections:
        if not coll.name.startswith("wheel-"):
            continue
        obs = [o for o in coll.objects if o.type == "MESH"]
        tyre = [(o, i) for o in obs for i, s in enumerate(o.material_slots)
                if s.material and any(s.material.name.startswith(x) for x in tr["match"])]
        if not tyre:
            continue
        if tr.get("rim_material"):  # a base with one material for tyre and rim: the faces inside the rim's radius are rim
            rimm = bpy.data.materials[tr["rim_material"]]
            allco = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
            cy = (min(c.y for c in allco) + max(c.y for c in allco)) / 2
            cz = (min(c.z for c in allco) + max(c.z for c in allco)) / 2
            moved = 0
            for o, i in tyre:
                o.data.materials.append(rimm)
                ri = len(o.material_slots) - 1
                # by connected piece where the pieces are apart, so the rim's edge is the model's own edge; a piece
                # that spans both tyre and rim is still cut by each face's radius
                import bmesh
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.faces.ensure_lookup_table()
                rad = lambda f: math.hypot((o.matrix_world @ f.calc_center_median()).y - cy, (o.matrix_world @ f.calc_center_median()).z - cz)
                seen_f = set()
                rr = tr["rim_radius_m"]
                for f0 in bm.faces:
                    if f0.index in seen_f or f0.material_index != i:
                        continue
                    comp, stack = [], [f0]
                    seen_f.add(f0.index)
                    while stack:
                        g = stack.pop()
                        comp.append(g)
                        for e in g.edges:
                            for h in e.link_faces:
                                if h.index not in seen_f and h.material_index == i:
                                    seen_f.add(h.index)
                                    stack.append(h)
                    rs = [rad(f) for f in comp]
                    if max(rs) < rr * 1.06:
                        take = comp
                    elif min(rs) > rr * 0.94:
                        take = []
                    else:
                        take = [f for f, r in zip(comp, rs) if r < rr * 1.02]
                    for f in take:
                        o.data.polygons[f.index].material_index = ri
                    moved += len(take)
                bm.free()
            print(f"fix: {coll.name}: {moved} faces inside the rim's radius now {rimm.name}", flush=True)
        co = [o.matrix_world @ o.data.vertices[vi].co for o, i in tyre for pl in o.data.polygons if pl.material_index == i for vi in pl.vertices]
        if not co:
            continue
        lo = Vector([min(c[i] for c in co) for i in range(3)])
        hi = Vector([max(c[i] for c in co) for i in range(3)])
        hub = bpy.data.objects.new(f"hub.{coll.name}", None)
        hub.location = (lo + hi) / 2
        hub.empty_display_size = 0.1
        coll.objects.link(hub)
        r_real = (hi.z - lo.z) / 2
        mat = bpy.data.materials.new(f"tyre.{coll.name}")
        mat.use_nodes = True
        b = build(mat, dict(PRESETS["rubber"]), False)
        nt = mat.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.object = hub
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])

        def M(op, a, bb=None, clamp=False):
            n = nt.nodes.new("ShaderNodeMath")
            n.operation = op
            n.use_clamp = clamp
            for k, v in enumerate((a, bb)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    n.inputs[k].default_value = v
                else:
                    nt.links.new(v, n.inputs[k])
            return n.outputs[0]

        x, y, z = sep.outputs[0], sep.outputs[1], sep.outputs[2]
        rad = M("SQRT", M("ADD", M("MULTIPLY", y, y), M("MULTIPLY", z, z)))
        ang = M("ARCTAN2", z, y)
        ax = M("ABSOLUTE", x)
        # the tread: four grooves round the tyre, and slanted shoulder and centre sipes, 72 blocks round
        w = Wd / 2
        g1 = M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", ax, 0.16 * w)), 0.045 * w)
        g2 = M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", ax, 0.52 * w)), 0.05 * w)
        saw = M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("ADD", M("MULTIPLY", ang, 72 / (2 * math.pi)), M("MULTIPLY", ax, 9.0))), 0.5))
        sipe = M("MULTIPLY", M("LESS_THAN", saw, 0.09), M("GREATER_THAN", ax, 0.6 * w))
        saw2 = M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("ADD", M("MULTIPLY", ang, 96 / (2 * math.pi)), M("MULTIPLY", x, -14.0))), 0.5))
        sipe2 = M("MULTIPLY", M("LESS_THAN", saw2, 0.06), M("LESS_THAN", ax, 0.47 * w))
        groove = M("MAXIMUM", M("MAXIMUM", g1, g2), M("MAXIMUM", sipe, sipe2))
        on_tread = M("GREATER_THAN", rad, r_real * 0.955)
        tread_h = M("MULTIPLY", M("SUBTRACT", 1.0, groove), on_tread)
        # the sidewall: a raised lettering band and fine rings, as moulded rubber has
        band = M("MULTIPLY", M("GREATER_THAN", rad, r_real * 0.80), M("LESS_THAN", rad, r_real * 0.90))
        letters = M("GREATER_THAN", M("SINE", M("MULTIPLY", ang, 46.0)), 0.25)
        gap = M("GREATER_THAN", M("SINE", M("ADD", M("MULTIPLY", ang, 4.0), 0.6)), -0.2)  # four groups of marks round the wall
        rings = M("MULTIPLY", M("ADD", M("SINE", M("MULTIPLY", rad, 2200.0)), 1.0), 0.06)
        side_h = M("MULTIPLY", M("ADD", M("MULTIPLY", M("MULTIPLY", band, letters), M("MULTIPLY", gap, 0.35)), rings), M("SUBTRACT", 1.0, on_tread))
        height = M("ADD", tread_h, side_h)
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 1.0
        bump.inputs["Distance"].default_value = 0.006
        nt.links.new(height, bump.inputs["Height"])
        grain = nt.nodes.get("grain")
        if grain:
            nt.links.new(grain.outputs["Normal"], bump.inputs["Normal"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        # grooves read darker and the tread face a touch greyer and rougher than the wall, as a used tyre does
        mixc = nt.nodes.new("ShaderNodeMix")
        mixc.data_type = "RGBA"
        mixc.inputs["A"].default_value = (0.012, 0.012, 0.013, 1)  # 006: 0.0035 rendered pure black under AgX
        mixc.inputs["B"].default_value = (0.028, 0.028, 0.029, 1)
        nt.links.new(tread_h, mixc.inputs["Factor"])
        nt.links.new(mixc.outputs["Result"], b.inputs["Base Color"])
        mat.use_backface_culling = False
        for o, i in tyre:
            o.material_slots[i].material = mat
        print(f"fix: {coll.name} tyre material round hub ({hub.location.x:+.2f}, {hub.location.y:+.2f}, {hub.location.z:.2f}), radius {r_real:.3f} m, {len(tyre)} pieces", flush=True)

# The paint for a game: every body-paint material is named `paint`, and the factory colours ride in the root nodes'
# extras (`facts.json` > `paint_palette`, `paint_default`, `paint_fixed`; a kit's older dict form `paint` >
# `palette`, `default`, `fixed` is read too). Each palette entry drops its `source` on export.
paint_mats = [m for m in bpy.data.materials if m.get("paint")]
for i, m in enumerate(paint_mats):
    m.name = "paint" if i == 0 else f"paint.{i:03d}"
old = facts.get("paint") if isinstance(facts.get("paint"), dict) else {}
palette = facts.get("paint_palette", old.get("palette", []))
if palette:
    for o in bpy.data.objects:
        if o.parent is None:
            o["paint_palette"] = json.dumps([{k: v for k, v in c.items() if k != "source"} for c in palette])
            o["paint_default"] = facts.get("paint_default", old.get("default", ""))
            o["paint_fixed"] = bool(facts.get("paint_fixed", old.get("fixed", False)))
    print(f"paint: {len(paint_mats)} materials named paint, {len(palette)} palette colours on the root nodes", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=out)
