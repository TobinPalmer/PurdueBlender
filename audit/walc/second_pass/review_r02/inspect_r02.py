import bpy
import json
import math
import mathutils
import os
import sys

out_path = sys.argv[sys.argv.index("--") + 1]

scene = bpy.context.scene

# Check scenes and collections
scenes_info = [s.name for s in bpy.data.scenes]
colls_info = {}
for c in bpy.data.collections:
    colls_info[c.name] = {
        "objects": len(c.objects),
        "all_objects": len(c.all_objects),
        "children": [ch.name for ch in c.children],
    }

# Check root objects
root_info = {}
for o in bpy.data.objects:
    if "AssetRoot" in o.name or o.parent is None:
        root_info[o.name] = {
            "type": o.type,
            "location": [round(v, 5) for v in o.location],
            "rotation_euler": [round(v, 5) for v in o.rotation_euler],
            "scale": [round(v, 5) for v in o.scale],
            "is_identity": (
                all(abs(v) < 1e-5 for v in o.location)
                and all(abs(v) < 1e-5 for v in o.rotation_euler)
                and all(abs(v - 1.0) < 1e-5 for v in o.scale)
            ),
            "children_count": len(o.children),
        }

# Linked libraries & images (portability check)
libs = [{"name": l.name, "filepath": l.filepath} for l in bpy.data.libraries]
images_info = []
external_unpacked = []
missing_images = []
for img in bpy.data.images:
    packed = img.packed_file is not None
    info = {
        "name": img.name,
        "filepath": img.filepath,
        "source": img.source,
        "size": list(img.size),
        "packed": packed,
    }
    images_info.append(info)
    if img.source == 'FILE' and not packed:
        external_unpacked.append(info)
        abs_p = bpy.path.abspath(img.filepath)
        if not os.path.exists(abs_p):
            missing_images.append({"name": img.name, "filepath": img.filepath, "abspath": abs_p})

# Objects & evaluated bounds
depsgraph = bpy.context.evaluated_depsgraph_get()
objs_summary = []
all_xs, all_ys, all_zs = [], [], []
below_zero_objs = []
no_mat_objs = []
no_uv_objs = []
total_verts = 0
total_polys = 0

for o in sorted(bpy.data.objects, key=lambda x: x.name):
    entry = {
        "name": o.name,
        "type": o.type,
        "parent": o.parent.name if o.parent else None,
        "collections": [c.name for c in o.users_collection],
        "modifiers": [m.name for m in o.modifiers],
        "hide_render": o.hide_render,
        "hide_viewport": o.hide_viewport,
    }
    if o.type == 'MESH':
        eo = o.evaluated_get(depsgraph)
        me = eo.to_mesh()
        vcount = len(me.vertices)
        pcount = len(me.polygons)
        total_verts += vcount
        total_polys += pcount
        entry["verts"] = vcount
        entry["polys"] = pcount
        entry["uv_layers"] = [u.name for u in me.uv_layers]
        entry["materials"] = [m.name if m else None for m in o.data.materials]
        if not o.data.materials or all(m is None for m in o.data.materials):
            no_mat_objs.append(o.name)
        if not me.uv_layers:
            no_uv_objs.append(o.name)
        if vcount > 0:
            xs, ys, zs = [], [], []
            mw = eo.matrix_world
            for v in me.vertices:
                co = mw @ v.co
                xs.append(co.x)
                ys.append(co.y)
                zs.append(co.z)
            b = {
                "x": [round(min(xs), 3), round(max(xs), 3)],
                "y": [round(min(ys), 3), round(max(ys), 3)],
                "z": [round(min(zs), 3), round(max(zs), 3)],
            }
            entry["bounds"] = b
            all_xs.extend([b["x"][0], b["x"][1]])
            all_ys.extend([b["y"][0], b["y"][1]])
            all_zs.extend([b["z"][0], b["z"][1]])
            if b["z"][0] < -0.05:
                below_zero_objs.append({"name": o.name, "z_min": b["z"][0], "z_max": b["z"][1]})
        eo.to_mesh_clear()
    elif o.type == 'FONT':
        entry["body"] = o.data.body
        entry["materials"] = [m.name if m else None for m in o.data.materials]
    objs_summary.append(entry)

# Materials summary
mats_info = []
for m in sorted(bpy.data.materials, key=lambda x: x.name):
    m_info = {"name": m.name, "use_nodes": m.use_nodes, "users": m.users, "nodes": []}
    if m.use_nodes and m.node_tree:
        for n in m.node_tree.nodes:
            nd = {"type": n.type, "name": n.name}
            if n.type == 'BSDF_PRINCIPLED':
                bc = n.inputs.get("Base Color")
                if bc:
                    nd["base_color"] = [round(c, 3) for c in bc.default_value]
                    nd["base_color_linked"] = bc.is_linked
                r = n.inputs.get("Roughness")
                if r:
                    nd["roughness"] = round(r.default_value, 3)
                    nd["roughness_linked"] = r.is_linked
                met = n.inputs.get("Metallic")
                if met:
                    nd["metallic"] = round(met.default_value, 3)
                tr = n.inputs.get("Transmission Weight")
                if tr:
                    nd["transmission"] = round(tr.default_value, 3)
                al = n.inputs.get("Alpha")
                if al:
                    nd["alpha"] = round(al.default_value, 3)
                em = n.inputs.get("Emission Strength")
                if em and em.default_value > 0:
                    nd["emission_strength"] = round(em.default_value, 3)
            elif n.type == 'TEX_IMAGE':
                nd["image"] = n.image.name if n.image else None
            m_info["nodes"].append(nd)
    mats_info.append(m_info)

result = {
    "blender_version": bpy.app.version_string,
    "filepath": bpy.data.filepath,
    "scenes": scenes_info,
    "active_scene": scene.name,
    "collections": colls_info,
    "roots": root_info,
    "linked_libraries": libs,
    "images": images_info,
    "external_unpacked_images": external_unpacked,
    "missing_images": missing_images,
    "total_objects": len(bpy.data.objects),
    "total_meshes": sum(1 for o in bpy.data.objects if o.type == 'MESH'),
    "total_verts": total_verts,
    "total_polys": total_polys,
    "overall_bounds": {
        "x": [round(min(all_xs), 3), round(max(all_xs), 3)] if all_xs else None,
        "y": [round(min(all_ys), 3), round(max(all_ys), 3)] if all_ys else None,
        "z": [round(min(all_zs), 3), round(max(all_zs), 3)] if all_zs else None,
    },
    "below_zero_objects": below_zero_objs,
    "objects_without_material": no_mat_objs,
    "objects_without_uv": no_uv_objs,
    "materials_count": len(mats_info),
    "materials": mats_info,
    "objects": objs_summary,
}

os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, "w") as f:
    json.dump(result, f, indent=2)
print("WROTE:", out_path)
print("Objects:", result["total_objects"], "Meshes:", result["total_meshes"], "Polys:", total_polys)
print("Bounds:", result["overall_bounds"])
print("Images:", len(images_info), "External unpacked:", len(external_unpacked), "Missing:", len(missing_images))
