"""Independent exact Bailey Hall reopen, source base and circuit probes."""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Matrix, Vector

digest, gis_file, output=sys.argv[sys.argv.index("--")+1:]
asset_id="massing_ralph_bettye_bailey_hall_406c4db"
asset_file=Path(bpy.data.filepath)
assert hashlib.sha256(asset_file.read_bytes()).hexdigest()==digest and bpy.app.version[:2]==(5,3)
scene=bpy.context.scene
asset=bpy.data.collections["Asset_"+asset_id]
root=asset.all_objects["AssetRoot"]
assert scene.name=="Building_"+asset_id and root.matrix_world==Matrix.Identity(4)
deps=bpy.context.evaluated_depsgraph_get()
active=[o for o in asset.all_objects if o.type=="MESH" and not o.hide_render and o.visible_get()]
active_names={o.name for o in active}
shell={"BALY_Main_Walls","BALY_HighBay_Walls","BALY_Well_Walls"}
missing,empty,points,grade_points=[],[],[],[]
for obj in active:
    ev=obj.evaluated_get(deps)
    mesh=ev.to_mesh()
    try:
        world=[ev.matrix_world@v.co for v in mesh.vertices]
        points.extend(world)
        if not mesh.polygons:
            empty.append(obj.name)
        if not ev.material_slots or any(s.material is None for s in ev.material_slots):
            missing.append(obj.name)
        if obj.name in shell:
            grade_points.extend(v for v in world if abs(v.z)<.00001)
    finally:
        ev.to_mesh_clear()
bounds=[[round(min(p[i] for p in points),6),round(max(p[i] for p in points),6)] for i in range(3)]
links=[library.filepath for library in bpy.data.libraries]
images=[im.filepath for im in bpy.data.images if im.source=="FILE" and not im.packed_file]
assert not any((missing,empty,links,images)),(missing,empty,links,images)
feature=next(f for f in json.loads(Path(gis_file).read_text(encoding="utf-8"))["features"] if f["attributes"]["FID"]==411)
ring=feature["geometry"]["rings"][0][:-1]
anchor=(308.0088963323173,-22.748264063867406)
scale=111412.84*math.cos(math.radians(40.4274))
local=[((lon+86.9137)*scale-anchor[0],(lat-40.4274)*111040.0-anchor[1]) for lon,lat in ring]
deviation=[min(math.hypot(v.x-x,v.y-y) for v in grade_points) for x,y in local]
assert len(deviation)==22 and max(deviation)<.003,deviation

def cast(origin,look,distance,names=None):
    origin=Vector(origin)
    look=Vector(look).normalized()
    for _ in range(95):
        hit, p, _, _, ob, _=scene.ray_cast(deps,origin,look,distance=distance)
        if not hit:
            return None
        if ob.name in active_names and (names is None or ob.name in names):
            return {"object":ob.name,"position_m":[round(v,5) for v in p]}
        distance-=(p-origin).length+.00025
        if distance<=0:
            return None
        origin=p+.00025*look
    raise RuntimeError("Too many intervening faces")

def route(a,b,names=None):
    delta=Vector(b)-Vector(a)
    return cast(a,delta,delta.length,names)

stairs=[
    ("Hazleton lower",-2.3,12.65,16.55,.62,2.82),
    ("Hazleton upper",-.60,16.55,12.65,2.82,5.02),
    ("South lower",4.52,-9.72,-6.15,.62,2.82),
    ("South upper",6.52,-6.15,-9.72,2.82,5.02),
]
stair_stations={}
for name,x,first,last,z0,z1 in stairs:
    stations=[]
    for i in range(12):
        y=first+(last-first)*(i+.51)/12
        z=z0+(z1-z0)*(i+1)/12
        stations.append({"expected_z":z,"tread":cast((x,y,z+.075),(0,0,-1),.13),
                         "headroom":cast((x,y,z+.10),(0,0,1),1.84)})
    stair_stations[name]=stations

paths={
    "west_inner_entrance":((-11.39,8.11,1.82),(-8.30,8.11,1.82)),
    "south_inner_entrance":((-.88,-15.65,1.85),(-.88,-13.85,1.85)),
    "smith_internal_threshold":((.78,4.37,1.68),(2.19,4.37,1.68)),
    "north_curtainwall_vision":((-1.64,18.63,7.30),(-1.64,17.51,7.30)),
    "hazleton_upper_landing_toward_lobby":((-.53,12.48,6.43),(-.53,11.45,6.43)),
    "south_upper_landing_transit":((6.48,-9.80,6.44),(6.48,-10.87,6.44)),
}
path_points={name:{"start":a,"end":b,"scene_hit":route(a,b),"masonry_hit":route(a,b,shell)} for name,(a,b) in paths.items()}
floor_points={
 "west_lobby":(-7.72,8.7,.84),"stewart_lounge":(-8.43,14.49,.84),"north_lobby":(-2.15,10.75,.84),
 "smith_rehearsal":(8.26,1.40,.84),"west_upper_office":(-8.20,10.54,5.22),"south_upper_office":(2.03,-13.95,5.22),
}
floor_hits={name:cast(point,(0,0,-1),.34) for name,point in floor_points.items()}
report={"asset_sha256":digest,"blender":bpy.app.version_string,"scene":scene.name,"collection":asset.name,
        "root_identity":True,"active_mesh_count":len(active),"active_bounds_m":bounds,
        "official_gis_fid411":{"vertices":len(deviation),"max_xy_offset_m":max(deviation),"source_offset_by_vertex_m":deviation},
        "empty_meshes":empty,"missing_materials":missing,"linked_libraries":links,"unpacked_external_images":images,
        "stair_samples":stair_stations,"floor_samples":floor_hits,"route_samples":path_points}
Path(output).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(digest,len(active),bounds,max(deviation))
