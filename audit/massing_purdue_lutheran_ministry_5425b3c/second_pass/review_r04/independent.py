"""Reopen the exact PLM candidate, sample geometry and render untouched model views."""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

out = Path(__file__).parent
asset = Path(bpy.data.filepath)
digest = hashlib.sha256(asset.read_bytes()).hexdigest()
assert digest == "78442a805f97c755233a5d162b41b2c3384f116b518e67e05edcfc8240b78d96"
assert bpy.app.version[:2] == (5, 3)
scene = bpy.context.scene
collection = bpy.data.collections["Asset_" + asset.stem]
root = collection.all_objects["AssetRoot_" + asset.stem]
assert scene.name == "Building_" + asset.stem and root.matrix_world == Matrix.Identity(4)
objects = [ob for ob in collection.all_objects if ob.visible_get() and not ob.hide_render]
deps = bpy.context.evaluated_depsgraph_get()
mesh_objects = [ob for ob in objects if ob.type == "MESH"]
pts = [ob.matrix_world @ v.co for ob in mesh_objects for v in ob.data.vertices]
bounds = [[round(fn(vert[i] for vert in pts), 5) for i in range(3)] for fn in (min, max)]
missing = [ob.name for ob in objects if ob.type in ("MESH", "FONT") and (not ob.material_slots or any(slot.material is None for slot in ob.material_slots))]
external = [img.filepath for img in bpy.data.images if img.source == "FILE" and not img.packed_file]
libraries = [lib.filepath for lib in bpy.data.libraries]
assert not (missing or external or libraries)
assert bounds[0][2] == 0

def hits(point, direction, limit):
    ok, xyz, _, _, obj, _ = scene.ray_cast(deps, point, direction, distance=limit)
    return {"name": obj.name, "z": round(xyz.z, 5), "hit_m": [round(c, 5) for c in xyz]} if ok else None

stairs = {}
for name, risers, positions, nominal in (
    ("south_entry", 6, lambda i, t: (-3.95+2.2*t, -8.95+(i+.43)*.2), lambda i: (i+1)*.18),
    ("interior", 16, lambda i, t: (.055+.89*t, -5.61+(i+.43)*.2475), lambda i: 1.08+(i+1)*.1775),
    ("rear", 20, lambda i, t: (-.20+(i+.43)*.1525, 6.10+1.18*t), lambda i: 3.92-i*.196),
):
    stations = []
    for i in range(risers):
        for t in (.20, .50, .80):
            x, y = positions(i, t)
            z = nominal(i)
            tread = hits((x,y,z+.045), (0,0,-1), .11)
            overhead = hits((x,y,z+.09), (0,0,1), 1.86)
            stations.append({"i": i+1, "x": x, "y": y, "target_z": z, "tread": tread, "overhead": overhead,
                             "ok": tread is not None and abs(tread["z"] - z) < .002 and overhead is None})
    stairs[name] = stations

transitions = {
    "interior_foyer": hits((-.19,-5.47,1.46),(1,0,0),.62),
    "interior_upper_landing": hits((.52,-1.74,5.24),(0,1,0),.48),
    "vestibule_passage": hits((-2.40,-6.04,2.34),(0,1,0),.42),
    "dining_to_pantry": hits((-1.65,3.16,2.34),(0,1,0),.48),
    "rear_door": hits((-1.10,3.31,5.1),(0,1,0),.50),
    "rear_landing_outboard_guard": hits((-1.07,6.69,4.70),(0,1,0),.78),
    "rear_landing_west_guard": hits((-1.39,6.67,4.70),(-1,0,0),.76),
    "upper_stair_west_guard_south": hits((-.31,-4.58,4.58),(1,0,0),.52),
    "upper_stair_west_guard_north": hits((-.31,-2.15,4.58),(1,0,0),.52),
}
prop_probes = {
    "dining_pantry": hits((-1.63,3.22,2.86),(0,1,0),.42),
    "lounge_south": hits((2.89,-1.30,2.59),(0,-1,0),.46),
}
aperture_probes = {}
for name, xs, y, direction, limit in (
    ("dining_pantry", (-2.055,-1.90,-1.63,-1.41,-1.225), 3.22, 1, .39),
    ("lounge_south", (2.835,2.89,3.19,3.44,3.625), -1.30, -1, .46),
):
    aperture_probes[name] = [{"start": (x,y,z), "hit": hits((x,y,z),(0,direction,0),limit)}
        for x in xs for z in (1.36,1.98,2.59,2.86,3.00)]
assert all(row["hit"] is None for rows in aperture_probes.values() for row in rows)
assert all(value is None for value in prop_probes.values())
guard_probes = {
    "rear_north": [hits((x,6.80,4.88),(0,1,0),.55) for x in (-1.80,-1.47,-1.07,-.69,-.33)],
    "rear_west": [hits((-1.50,y,4.88),(-1,0,0),.50) for y in (6.19,6.41,6.67,6.91,7.12)],
    "upper_west": [hits((-.35,y,4.82),(1,0,0),.50) for y in (-5.42,-4.60,-3.60,-2.60,-1.90)],
}
assert all(row is not None and "fall guard" in row["name"] for rows in guard_probes.values() for row in rows)
logo = bpy.data.images["PLM public sign graphic"]
artwork = collection.all_objects["Rebranded entry sign artwork"]
assert logo.packed_file and len(artwork.data.uv_layers) == 1
logo_node = next(node for node in artwork.active_material.node_tree.nodes if node.type == "TEX_IMAGE")
assert logo_node.image == logo
south_shutters = [ob for ob in mesh_objects if ob.name.startswith("South upper louvered shutters")]
assert len(south_shutters) == 2
brick_uv = {ob.name: len(ob.data.uv_layers) for ob in mesh_objects if ob.name.startswith(("Dual-flue chimney","Staff chimney"))}
assert brick_uv and all(brick_uv.values())
landings = {
    "entry": hits((-3.07,-7.70,1.25),(0,0,-1),.45),
    "interior_top": hits((.55,-1.45,4.16),(0,0,-1),.45),
    "rear_lower": hits((2.94,6.75,.30),(0,0,-1),.45),
    "rear_upper": hits((-1.12,6.80,4.11),(0,0,-1),.45),
}
named = {}
for name in ("Main foundation", "Vestibule foundation", "Rear foundation", "Measured four-sided main hip", "Three-sided vestibule hip",
             "Dual-flue chimney", "Rear membrane deck", "Rear stair landing"):
    ob = collection.all_objects[name]
    points = [ob.matrix_world @ vert.co for vert in ob.data.vertices]
    named[name] = [[round(fn(v[i] for v in points), 5) for i in range(3)] for fn in (min, max)]
roof = collection.all_objects["Measured four-sided main hip"]
pitches = [round(polygon.normal.angle(Vector((0,0,1))) * 180 / 3.14159265, 2) for polygon in roof.data.polygons]
report = {"sha256": digest, "blender": bpy.app.version_string, "scene": scene.name, "collection": collection.name,
          "active_meshes": len(mesh_objects), "active_other": len(objects)-len(mesh_objects), "bounds_m": bounds,
          "material_gaps": missing, "external_images": external, "libraries": libraries,
          "modeled_components_m": named, "roof_pitch_degrees": pitches, "stair_stations": stairs,
          "stair_pass_counts": {name: sum(row["ok"] for row in rows) for name, rows in stairs.items()},
          "transition_samples": transitions, "landing_samples": landings, "guard_probes": guard_probes,
          "south_shutter_pair_meshes": len(south_shutters), "packed_sign_px": list(logo.size), "brick_uv_layers": brick_uv, "prop_probes": prop_probes, "aperture_probes": aperture_probes}
(out / "reopen.json").write_text(json.dumps(report, indent=2) + "\n")

def freeze(value):
    if isinstance(value, (str, int, float, bool, type(None))):
        return value
    if hasattr(value, "name"):
        return value.name
    return tuple(value)

def snapshot():
    catalog = bpy.data.collections["Asset_" + Path(bpy.data.filepath).stem]
    objects, materials, packed = {}, {}, {}
    for obj in catalog.all_objects:
        shape = None
        if obj.type == "MESH":
            shape = (
                tuple(tuple(v.co) for v in obj.data.vertices),
                tuple((tuple(f.vertices), f.material_index, f.use_smooth) for f in obj.data.polygons),
                tuple((layer.name, tuple(tuple(item.uv) for item in layer.data)) for layer in obj.data.uv_layers),
            )
        elif obj.type == "FONT":
            shape = (obj.data.body, obj.data.size, obj.data.extrude, obj.data.bevel_depth, obj.data.align_x)
        elif obj.type == "LIGHT":
            shape = (obj.data.type, obj.data.energy, tuple(obj.data.color), obj.data.shape, obj.data.size, obj.data.size_y)
        objects[obj.name] = (
            obj.type, tuple(tuple(row) for row in obj.matrix_world), tuple(slot.material.name for slot in obj.material_slots),
            obj.hide_viewport, obj.hide_render, shape, tuple((m.name, m.type) for m in obj.modifiers),
        )
    for mat in bpy.data.materials:
        nodes = () if mat.node_tree is None else tuple(
            (node.name, node.bl_idname,
             tuple((sock.identifier, freeze(sock.default_value)) for sock in node.inputs if hasattr(sock,"default_value")),
             freeze(node.image) if node.type == "TEX_IMAGE" else None)
            for node in mat.node_tree.nodes
        )
        links = () if mat.node_tree is None else tuple(
            (link.from_node.name, link.from_socket.identifier, link.to_node.name, link.to_socket.identifier)
            for link in mat.node_tree.links
        )
        materials[mat.name] = (tuple(mat.diffuse_color), nodes, links)
    for image in bpy.data.images:
        if image.packed_file:
            packed[image.name] = hashlib.sha256(image.packed_file.data).hexdigest()
    return objects, materials, packed

if "--reopen-only" in sys.argv:
    current_objects, current_materials, current_packed = snapshot()
    prior = asset.parent.parent / "r03" / asset.name
    prior_hash = hashlib.sha256(prior.read_bytes()).hexdigest()
    assert prior_hash == "ddfdd16f67453ab9c1dcf98bc69bd7e2b82c3f403441ee6a903a3846400fa923"
    bpy.ops.wm.open_mainfile(filepath=str(prior), load_ui=False)
    old_objects, old_materials, old_packed = snapshot()
    assert current_objects.keys() == old_objects.keys()
    changed = sorted(name for name in current_objects if current_objects[name] != old_objects[name])
    assert changed == sorted(("Coffee Station nameplate","Coffee Station lettering","Black Purdue lounge pennant","Purdue gold letter")), changed
    assert current_materials == old_materials and current_packed == old_packed
    report["prior_comparison"] = {"sha256": prior_hash, "changed_objects": changed, "unchanged_objects": len(current_objects)-len(changed),
                                 "materials_identical": True, "packed_images_identical": True}
    (out / "reopen.json").write_text(json.dumps(report, indent=2) + "\n")
    sys.exit(0)

world = bpy.data.worlds.new("Independent review daylight")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (.73,.82,.93,1)
world.node_tree.nodes["Background"].inputs[1].default_value = .53
scene.world = world
sun = bpy.data.lights.new("Independent review sun", "SUN")
sun.energy = 1.8
sun.angle = .12
sun_object = bpy.data.objects.new(sun.name, sun)
scene.collection.objects.link(sun_object)
sun_object.rotation_euler = (.53,-.48,-.25)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.005))
ground = bpy.context.object
ground.name = "Independent review grade"
material = bpy.data.materials.new("Neutral grade")
material.diffuse_color = (.27,.27,.25,1)
ground.data.materials.append(material)
camera = bpy.data.objects.new("Independent review camera", bpy.data.cameras.new("Independent review camera"))
scene.collection.objects.link(camera)
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.samples = 5
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 760, 520
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
scene.view_settings.view_transform = "AgX"

views = {
    "independent_street": ((-10.4,-22,2.3),(0,-1.3,4.55),36),
    "independent_rear_access": ((-2.9,12,5.55),(-.4,5.6,2.75),30),
    "independent_dining": ((-3.33,.10,2.63),(-1.89,2.77,2.30),17),
    "independent_lounge": ((1.02,3.10,2.61),(2.22,-.16,2.24),16),
    "independent_upper_landing": ((.49,.42,5.50),(.36,-3.64,4.47),17),
}
metadata = {"sha256": digest, "blender": bpy.app.version_string, "views": {}}
for name, (eye, target, lens) in views.items():
    camera.location = eye
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.lens = lens
    scene.render.filepath = str(out / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)
    metadata["views"][name] = {"eye": eye, "target": target, "lens": lens, "cutaway": False}
    (out / "render_meta.json").write_text(json.dumps(metadata, indent=2) + "\n")
