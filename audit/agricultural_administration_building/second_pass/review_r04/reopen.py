"""Check the exact saved AGAD candidate with independent geometry and circulation probes."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

digest, gis_path, report_path = sys.argv[sys.argv.index("--") + 1:]
file = Path(bpy.data.filepath)
assert hashlib.sha256(file.read_bytes()).hexdigest() == digest and bpy.app.version[:2] == (5,3)
scene = bpy.context.scene
asset = bpy.data.collections["Asset_agricultural_administration_building"]
root = asset.all_objects["AssetRoot"]
print("Exact scene and basis",scene.name,root.matrix_world)
assert scene.name == "Scene" and root.matrix_world == Matrix.Identity(4)
active = [o for o in asset.all_objects if o.type == "MESH" and o.visible_get() and not o.hide_render]
assert {o.name for o in active} <= {o.name for o in scene.objects}
active_names = {o.name for o in active}
deps = bpy.context.evaluated_depsgraph_get()
materials_missing, empty_meshes, points = [], [], []
for o in active:
    ev = o.evaluated_get(deps)
    mesh = ev.to_mesh()
    try:
        points.extend(ev.matrix_world @ v.co for v in mesh.vertices)
        if not mesh.polygons:
            empty_meshes.append(o.name)
        if not ev.material_slots or any(slot.material is None for slot in ev.material_slots):
            materials_missing.append(o.name)
    finally:
        ev.to_mesh_clear()
images = [im.filepath for im in bpy.data.images if im.source == "FILE" and not im.packed_file]
links = [lib.filepath for lib in bpy.data.libraries]
assert not any((empty_meshes, materials_missing, images, links)), (empty_meshes, materials_missing, images, links)
bounds = [[round(min(v[i] for v in points),5),round(max(v[i] for v in points),5)] for i in range(3)]

gis = json.loads(Path(gis_path).read_text(encoding="utf-8"))
assert int(gis["feature"]["attributes"]["FID"]) == 267
ring = gis["feature"]["geometry"]["rings"][0]
origin_x,origin_y = -57.69633181530767,-443.67338239975965
scale_x = 111412.84*math.cos(math.radians(40.4274))
ref = {((lon+86.9137)*scale_x-origin_x,(lat-40.4274)*111040.0-origin_y) for lon,lat in ring}
shell = asset.all_objects["AGAD_GIS_outline_primary_shell"]
model = [(v.x,v.y) for vertex in shell.data.vertices if abs((v:=shell.matrix_world@vertex.co).z) < .00001]
def hausdorff(a,b):
    return max(max(min(math.dist(p,q) for q in b) for p in a),
               max(min(math.dist(q,p) for p in a) for q in b))
error = hausdorff(ref,model)
assert len(ref)==len(model)==24 and error < .002, (len(ref),len(model),error)

def ray(start, direction, max_dist):
    origin = Vector(start)
    direction=Vector(direction).normalized()
    for _ in range(35):
        hit, loc, _, _, obj, _ = scene.ray_cast(deps,origin,direction,distance=max_dist)
        if not hit:
            return None
        if obj.name in active_names:
            return {"object":obj.name, "world_location_m":[round(v,5) for v in loc]}
        max_dist -= (loc-origin).length+.002
        origin=loc+.002*direction
        if max_dist<=0:
            return None
    raise RuntimeError("Probe did not converge")

def ray_between(start,end):
    delta=Vector(end)-Vector(start)
    return ray(start,delta,delta.length)

datums = {}
for name, z in (("basement",.025),("first",2.5),("second",7.53),("attic",12.48)):
    samples = [(8.8,9.2),(-18.15,5.55),(7.8,-.44),(-24.50,-8.45),(19.53,-18.77)]
    datums[name] = [{"sample_xy_m":[x,y],"hit":ray((x,y,z+.09),(0,0,-1),.23)} for x,y in samples]

stairs = {}
for direction,x0,x1,y0,y1 in (("east",24.56,28.86,2.10,6.68),("middle",-4.59,-.82,-3.65,1.82),
                              ("west",-33.92,-29.62,4.29,7.62)):
    levels = [.025,2.5,7.53]+([12.48] if direction=="middle" else [])
    w=x1-x0
    span=y1-y0-.97
    for j,(z0,z1) in enumerate(zip(levels,levels[1:])):
        stations=[]
        lane=(x0+w*.25,x0+w*.75)
        rise=(z1-z0)/2
        step_count=max(5,round(rise/.181))
        for leg in (0,1):
            for step in range(step_count):
                y=y0+.49+(step+.5)*span/step_count if leg==0 else y1-.49-(step+.5)*span/step_count
                z=z0+rise*(leg+(step+1)/step_count)
                x=lane[leg]
                floor=ray((x,y,z+.065),(0,0,-1),.16)
                overhead=ray((x,y,z+.085),(0,0,1),1.78)
                stations.append({"x":x,"y":y,"design_top_z":z,"tread_hit":floor,"clearance_hit":overhead})
        stairs[direction+str(j)]=stations

paths = {
    "formal_inner_assembly":((-2.02,12.46,3.78),(-2.02,11.40,3.78)),
    "formal_inner_clear_width_left":((-3.22,12.46,3.78),(-3.22,11.40,3.78)),
    "formal_inner_clear_width_right":((-0.83,12.46,3.78),(-0.83,11.40,3.78)),
    "east_inner_assembly":((26.53,4.44,1.48),(25.74,4.44,1.48)),
    "formal_upper_landing":((-2.02,12.22,2.53),(-2.02,11.90,2.53)),
    "basement_north_corridor":((-27.7,5.70,1.48),(-6.4,5.33,1.48)),
    "first_north_corridor":((-27.7,5.70,3.97),(-6.4,5.33,3.97)),
    "second_east_corridor":((6.95,5.32,9.11),(24.35,4.81,9.11)),
    "east_basement_stair_entrance":((26.75,4.54,1.42),(29.01,4.54,1.42)),
    "west_first_stair_to_corridor":((-31.28,4.12,3.77),(-29.26,4.12,3.77)),
    "north_upper_arched_window_interior":((-2.05,14.25,9.48),(-2.05,13.07,9.48)),
}
routes={k:{"start_m":a,"end_m":b,"hit":ray_between(a,b)} for k,(a,b) in paths.items()}
lateral_landings={}
for zone,x,y in (("east",24.72,4.94),("west",-29.86,5.60)):
    for ordinal,level in enumerate((2.50,7.53),1):
        lateral_landings[f"{zone}_{ordinal}"]=ray((x,y,level+.12),(0,0,-1),.25)
report = {"lateral_landings":lateral_landings,"asset_sha256":digest,"blender":bpy.app.version_string,"scene":scene.name,"collection":asset.name,
          "root_identity":True,"active_mesh_count":len(active),"active_bounds_m":bounds,
          "empty_meshes":empty_meshes,"materials_missing":materials_missing,"unpacked_images":images,"linked_libraries":links,
          "gis_fid_267_ring":{"source_vertices":len(ref),"model_vertices":len(model),"max_symmetric_xy_offset_m":error},
          "floor_datums":datums,"stairs":stairs,"routes":routes,
          "interior_collections":{c.name:len(c.all_objects) for c in asset.children}}
Path(report_path).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print("Independent Blender 5.3 reopen",digest, bounds, len(active),error)
