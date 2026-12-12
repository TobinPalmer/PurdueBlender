"""Independent exact-file PGSC reopen, portable exterior digests, and interior spots."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

expected, gis_path, output = sys.argv[sys.argv.index("--")+1:]
asset_id = "massing_purdue_graduate_student_center_af9c5c7"
stamp = Path(bpy.data.filepath)
digest=hashlib.sha256(stamp.read_bytes()).hexdigest()
assert digest==expected and bpy.app.version[:2]==(5,3)
scene=bpy.context.scene
asset=bpy.data.collections["Asset_"+asset_id]
root=asset.all_objects["AssetRoot_"+asset_id]
assert scene.name=="Building_"+asset_id and root.matrix_world==Matrix.Identity(4)
active=[o for o in asset.all_objects if o.type=="MESH" and o.visible_get() and not o.hide_render]
assert {o.name for o in active} <= {o.name for o in scene.objects}
deps=bpy.context.evaluated_depsgraph_get()

def stable(value):
    if value is None or isinstance(value,(str,int,bool)):
        return value
    if isinstance(value,float):
        return round(value,7)
    if isinstance(value,bpy.types.ID):
        return (value.bl_rna.identifier,value.name)
    try:
        return tuple(stable(c) for c in value)
    except TypeError:
        return str(type(value))

def material_signature(mat):
    nt=mat.node_tree
    if not nt:
        return (mat.name,stable(mat.diffuse_color))
    data=[]
    for node in nt.nodes:
        properties={p.identifier:stable(getattr(node,p.identifier,None)) for p in node.bl_rna.properties
                    if p.identifier.startswith(("offset","squash","blend_type","distribution","operation","data_type",
                        "noise_dimensions","normalize","interpolation","extension","projection","space")) or p.identifier in ("invert","vector_type")}
        inputs=[(s.identifier,stable(getattr(s,"default_value",None))) for s in node.inputs if hasattr(s,"default_value")]
        ramp=getattr(node,"color_ramp",None)
        colors=(ramp.interpolation,[(stable(e.position),stable(e.color)) for e in ramp.elements]) if ramp else None
        data.append((node.name,node.bl_idname,properties,inputs,colors))
    wires=sorted((link.from_node.name,link.from_socket.identifier,link.to_node.name,link.to_socket.identifier)
                 for link in nt.links)
    return (mat.name,stable(mat.diffuse_color),data,wires)

shell_digests, materials_missing, empty, coords = {}, [], [], []
for o in active:
    ev=o.evaluated_get(deps)
    mesh=ev.to_mesh()
    try:
        world=[ev.matrix_world @ v.co for v in mesh.vertices]
        coords.extend(world)
        if not mesh.polygons:
            empty.append(o.name)
        if not ev.material_slots or any(s.material is None for s in ev.material_slots):
            materials_missing.append(o.name)
        role=o.get("pgsc_role")
        if role and role!="interior":
            points=[tuple(round(c,6) for c in v) for v in world]
            faces=[(tuple(p.vertices),p.material_index) for p in mesh.polygons]
            mats=[material_signature(s.material) for s in ev.material_slots]
            textures=[(layer.name,[tuple(round(c,6) for c in loop.uv) for loop in layer.data]) for layer in mesh.uv_layers]
            shell_digests[o.name]=hashlib.sha256(repr((points,faces,mats,textures)).encode()).hexdigest()
    finally:
        ev.to_mesh_clear()
unpacked=[im.filepath for im in bpy.data.images if im.source=="FILE" and not im.packed_file]
libs=[lib.filepath for lib in bpy.data.libraries]
assert not any((materials_missing,empty,unpacked,libs)),(materials_missing,empty,unpacked,libs)
bounds=[[round(min(v[i] for v in coords),5),round(max(v[i] for v in coords),5)] for i in range(3)]

geo=json.loads(Path(gis_path).read_text(encoding="utf-8"))
ring=next(f["geometry"]["coordinates"][0] for f in geo["features"] if int(f["id"])==526)
lon_scale=111412.84*math.cos(math.radians(40.4274))
world=[((lon+86.9137)*lon_scale,(lat-40.4274)*111040.0) for lon,lat in ring[:-1]]
anchor=[(min(p[i] for p in world)+max(p[i] for p in world))/2 for i in range(2)]
assert max(abs(float(v)-anchor[i]) for i,v in enumerate(scene["placement_origin_xy_m"])) < .002
ref=[(x-anchor[0],y-anchor[1]) for x,y in world]
wall_obj=next(o for o in active if "garage-side enclosure walls" in o.name)
wall_base=[p for v in wall_obj.data.vertices if abs((p:=wall_obj.matrix_world@v.co).z) < .00001]
footprint={str(i):round(min(math.hypot(p.x-ref[i][0],p.y-ref[i][1]) for p in wall_base),5)
           for i in (0,1,2,6,7,8)}

uaxis=Vector((.6455,-.7638)).normalized()
vaxis=Vector((.7638,.6455)).normalized()
def uv(u,v,z):
    p=uaxis*u+vaxis*v
    return (p.x,p.y,z)

active_names={o.name for o in active}
def cast(start,direction,distance,allowed=None):
    origin=Vector(start)
    look=Vector(direction).normalized()
    for _ in range(55):
        hit,pos,_,_,obj,_=scene.ray_cast(deps,origin,look,distance=distance)
        if not hit:
            return None
        if obj.name in active_names and (allowed is None or obj.name in allowed):
            return {"object":obj.name,"hit_m":[round(x,5) for x in pos]}
        distance-=(origin-pos).length+.0002
        if distance<=0:
            return None
        origin=pos+.0002*look
    raise RuntimeError("Ray probe exhausted active geometry candidates")

def ray_between(a,b,allowed=None):
    diff=Vector(b)-Vector(a)
    return cast(a,diff,diff.length,allowed)

rooms={
 "lobby":uv(-5.75,-10.6,.15),"boardroom_108":uv(.1,-10.2,.15),"conference_105":(1.7,-8.46,.15),
 "kitchen":(1.76,-1.71,.15),"lounge_120":(10.8,-8.87,.15),"small_meeting_112":(-3.32,3.38,.15),
 "north_center":(0.65,3.54,.15),"south_east":(12.6,-12.20,.15),"rear_east":(12.56,.31,.15),
 "outside_arcade":uv(-5.45,-12.63,.15),
}
floor_names={o.name for o in active if "interior floor" in o.name}
floor={name:cast(sample,(0,0,-1),.31,floor_names) for name,sample in rooms.items()}
routes={
 "storefront_to_lobby":(uv(-3.61,-12.27,1.54),uv(-3.61,-9.86,1.54)),
 "lobby_door_to_boardroom":(uv(-3.14,-7.44,1.56),uv(-1.66,-7.44,1.56)),
 "boardroom_to_rear":(uv(-.28,-7.19,1.56),uv(-.28,-6.18,1.56)),
 "conference_door":((6.20,-5.83,1.58),(7.77,-5.83,1.58)),
 "kitchen_door":((3.2,.66,1.56),(4.40,.66,1.56)),
 "lounge_door":((7.93,-6.82,1.56),(9.22,-6.82,1.56)),
 "small_meeting_door":((-3.08,1.6,1.56),(-3.08,2.96,1.56)),
}
samples={k:{"a_m":a,"b_m":b,"hit":ray_between(a,b)} for k,(a,b) in routes.items()}
stair=[]
for i in range(20):
    rise=(.03+3.40)/20
    expected_z=.03-(i+1)*rise
    y=2.32+(i+.51)*.257
    for x in (-.86,-.42,.07):
        stair.append({"position_xy_m":[x,y],"target_z":expected_z,
                      "tread":cast((x,y,expected_z+.105),(0,0,-1),.19),
                      "headroom":cast((x,y,expected_z+.10),(0,0,1),1.85)})
access={
    "upper_approach":cast((-.42,2.25,.155),(0,0,-1),.23),
    "lower_landing":cast((-.44,7.65,-3.26),(0,0,-1),.24),
    "study_floor_south":cast((-5.89,-.95,-3.26),(0,0,-1),.24),
    "study_floor_north":cast((-5.89,7.57,-3.26),(0,0,-1),.24),
    "study_door_passage":ray_between((-1.45,6.70,-1.90),(-2.65,6.70,-1.90)),
    "return_lane_passage":ray_between((-1.49,7.68,-1.90),(-1.49,6.65,-1.90)),
    "stair_width_edge_return":ray_between((-1.49,6.72,-3.10),(-.89,6.72,-3.10)),
    "wall_width_edge_return":ray_between((-1.49,7.50,-3.10),(-2.28,7.50,-3.10)),
}
return_floor={str(y):cast((-1.48,y,-3.24),(0,0,-1),.23) for y in (5.71,6.31,6.92,7.32)}
report={"return_floor":return_floor,"basement_stair_points":stair,"basement_access":access,"asset_sha256":digest,"blender":bpy.app.version_string,"scene":scene.name,"collection":asset.name,
        "root_identity":True,"active_meshes":len(active),"active_bounds_m":bounds,"shell_fingerprints":shell_digests,
        "unpacked_images":unpacked,"linked_libraries":libs,"missing_materials":materials_missing,"empty_meshes":empty,
        "fid526_retained_base_vertices_max_distance_m":footprint,"floor_plate_probes":floor,"door_and_wall_probes":samples}
Path(output).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(digest,len(active),len(shell_digests),bounds,footprint)
